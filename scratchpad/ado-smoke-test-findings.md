# ADO Agentic Build — Smoke-Test Findings

Running log of friction points hit while driving the full
spike → feature → buildable-unit → tasks → PR flow through the three skills
(`build-from-workitem`, `azure-devops`, `workitem-templating`). Appended across
runs; each run is dated/labelled below.

Each finding records: **what I was doing**, **what the skill said (or failed to
say)**, the **workaround**, and the **proposed skill fix**.

---

## Run 1 — 2026-07-11 (Full run)

Code repo: `/home/mxmz/Documents/GIT/max-assistant` (matches `repository: max-assistant`).
adotest (skills + config + az toolchain): `/home/mxmz/Documents/GIT/adotest`.

### Phase 0 — Preflight

**F1 — `azure-devops` / setup.md — verify snippet emits a spurious auto-detect warning.**
- Doing: running the skill's "Verify auth before doing anything" snippet
  `az devops project show --project "$PROJECT" -o none && echo "ADO reachable"`.
- Skill said: run exactly that. It succeeds but prints
  `WARNING: Auto-detect was enabled but no Azure DevOps remote was found…` because
  the command is run from a non-ADO git repo and the snippet omits `--detect false`.
- Workaround: confirmed `az devops project show` **does** accept `--detect false`;
  adding it suppresses the warning. Reachability still returns true either way.
- Proposed fix: setup.md — add `--detect false` to the `az devops project show`
  verify line (and note `az account show` needs no flag). Severity: cosmetic.

**F2 — `build-from-workitem` prerequisites — verify toolchain (`uv`) is not on the
code repo's PATH; the two-directory split has no documented bridge.**
- Doing: smoke-running `verify.precommit` (`uv run ruff … && … pytest`) from the
  code repo per the skill's Prerequisites ("smoke-run it once before building").
- Skill said: "the toolchain (e.g. `uv`, `npm`) [must be] on PATH in the code
  repo." It does not say how, given the split where `uv` is provisioned by the
  **adotest** mise env (`mise.toml` pins `uv`), while verify runs in the **code
  repo**, which has no mise config — so bare `uv run …` fails `command not found`.
- Workaround: resolved the binary from adotest's mise
  (`UVBIN=$(cd adotest && mise which uv)`) and invoked it directly from the code
  repo. verify then passes: `ruff` clean, 5 files formatted, 12 tests pass.
- Proposed fix: `build-from-workitem` Prerequisites (and/or Step 10) — add a note
  that when the verify toolchain is provided by adotest's mise env, run verify via
  `mise exec --` from adotest's config or resolve the binary with `mise which`,
  since the code repo has no toolchain of its own. Severity: real (Step 10 fails
  with a bare invocation). May be partly environmental, but the flow hits it.

**Process detection — MATCHES.** `detect-process` → **Scrum**. Buildable unit =
Product Backlog Item, container = Feature, leaf = Task — exactly the skill's
table. PBI states `New → Approved → Committed → Done` and Task states
`To Do → In Progress → Done (→ Removed)` both match the skill's "validated
workflows" table. No workaround needed.

**F3 — `azure-devops` / work-item-operations.md — the "validated state workflows"
table wrongly lumps Feature with PBI.**
- Doing: `list-work-item-type-states` for Feature during process detection.
- Skill said (state table): `Product Backlog Item / Feature | New → Approved →
  Committed → Done`.
- Actual (live Scrum org): **Feature = New → In Progress → Done** (+ Removed) —
  Feature does NOT have the Approved/Committed workflow; that is PBI-only.
- Workaround: none needed here — this flow never transitions the Feature's state
  (only child Tasks are driven). Latent doc error, but a real mismatch between the
  skill's assumption and the org.
- Proposed fix: work-item-operations.md — split the row: `Product Backlog Item |
  New → Approved → Committed → Done` and `Feature | New → In Progress → Done`.
  Severity: low (doc accuracy; would bite if a future flow drove Feature states).

Phase 0 preflight: **PASS.** az/auth/reachability OK; code repo clean on main,
correct remote, git PAT present; verify green (with F2 PATH fixup); process
detected (Scrum) with only the F3 Feature-state doc mismatch.

### Phase 1–2 — Spike / Feature / buildable unit / Tasks

Work items created: Spike **#9** (PBI tagged `spike`), Feature **#10**, buildable
unit PBI **#11**, Tasks **#12/#13/#14**. Links: #11 child of #10; #12/#13/#14
children of #11; Spike #9 `related` to Feature #10 (provenance).

**No friction.** `create-work-item`, `link-work-items` (parent + related), and
`list-child-work-items` all worked exactly as documented — including the skill's
warning that `relation add` output is unreliable (verified via
`--expand relations` instead). No `az` invocation was needed beyond the named ops.
`spike` is a plain tag (not a state tag); the "spike = buildable-unit type tagged
`spike`" model held.

### Phase 3 — Plan (Branch A)

Ran the orchestrator against PBI #11. Branch A behaved **exactly as promised**:
fetched item + comments + child Tasks → found no plan → analyzed via
`principal-engineer-reviewer` (run in the code repo, config values passed inline
per A1) → posted the HTML build-plan comment (id 26694454; the `build-plan` token
survives HTML encoding, so classification works) → added `review-ready` → STOP.
The plan maps 1:1 onto Tasks #12/#13/#14 and states the Spike #9 → Feature #10 →
PBI #11 provenance. The reviewer even surfaced a real risk (stdlib NFKD silently
drops ß/ø/æ) — good signal that passing child-Task context inline works.

**F4 — `build-from-workitem` / plan.md A3 — mislabels an `add-tag` as
"read-modify-write".**
- Doing: A3 "Add the `review-ready` Tag".
- Skill said: "Use the `azure-devops` skill's `add-tag` op to add `review-ready`
  (remember: tag writes are read-modify-write)."
- Reality: per the `azure-devops` `add-tag` op, tag **adds** are a union
  (`--fields "System.Tags=review-ready"`) and need only the tag itself — **not**
  read-modify-write. RMW is required only for **removal** (`remove-tag`). The
  parenthetical contradicts the integration skill and could mislead an
  implementer into an unnecessary fetch-rebuild for an add.
- Workaround: followed the `azure-devops` op (plain union add); worked first try.
- Proposed fix: plan.md A3 — change the parenthetical to "(an `add-tag` is a
  simple union add; only removals are read-modify-write)". Severity: low (doc
  accuracy). Same wording appears correctly in build.md, so this is plan.md only.

### Phase 5 — Build (Branch C), task-by-task

Ran the full build. Worked end to end: scope check (Low/High → no warn) →
conflict detection (none) → branch `feat/11-slugify-accents/max-assistant1` →
`in-progress` tag → Tasks #12/#13/#14 each driven To Do → In Progress → Done with
one `AB#11` Conventional Commit apiece → Step 9a gate (all Done) → full
`verify.precommit` green (18 tests) → push → PR #2 `--work-items 11` (link
verified = [11]) → completion comment → tag replace to `agent-ready; pr-opened`.
The most complex documented op — `remove-tag` via REST `op: replace` + freshly
minted `vso.work_write` MSA PAT (`X-VSS-ForceMsaPassThrough`, api-version 7.1) —
worked first try (HTTP 200), preserving `agent-ready`.

**F2 recurred (every verify run).** Each `verify.precommit` / per-Task check
needed `uv` resolved from adotest's mise (`$(cd adotest && mise which uv)`); a bare
`uv` / `mise which uv` from the code repo returns nothing. Confirms F2 is a real,
repeated seam, not a one-off. (See F2 for the fix.)

**F5 — `azure-devops` / repo-and-pr-operations.md `detect-conflicts` (and
build.md Branch D) — the branch grep `grep -i "<id>"` is too loose.**
- Doing: Step 5 conflict detection for id `11`.
- Skill said: `git branch -r | grep -i "<id>"`.
- Reality: bare `grep -i 11` matches ANY branch containing "11" anywhere
  (`feat/1123-*`, `.../v1.1`, another item `#110`), producing false positives —
  especially for low/short numeric ids like these.
- Workaround: anchored the pattern to the branch-name convention:
  `grep -iE '/(feat|fix|refactor|chore|perf|docs)/<id>-'`.
- Proposed fix: repo-and-pr-operations.md + build.md — use an anchored pattern
  tied to the `<prefix>/<id>-` branch convention rather than a bare substring.
  Severity: low (heuristic; would only bite on a name collision).

**F6 — independent-slice import ordering not addressed (implementation nuance).**
- Doing: Task #12 (add helper) vs Task #14 (export helper) as independent slices.
- Skill said (Step 8): each child Task is "an independently implementable slice";
  gate 9a re-verifies each. The reviewer's plan literally suggested Task #12 tests
  `import strip_accents` at the package level (`from textkit import …`).
- Reality: the package export is Task #14, so a Task #12 test importing from the
  package would fail until #14 lands — breaking the "each Task independently
  testable" invariant and any per-Task check.
- Workaround: Task #12 tests import from the module (`from textkit.normalize
  import strip_accents`); the package-level `from textkit import strip_accents`
  assertion is reserved for Task #14 (the slice that delivers the export).
- Proposed fix: build.md Step 9 (or plan.md A1 step 2a) — add a one-line caution
  that per-Task tests should import at the granularity that Task delivers, so
  early Tasks don't depend on a later Task's public surface. Severity: low.

**Observation (not a defect) — tag update can be one PATCH.** Step 14 describes
"add `pr-opened` (union) THEN remove `in-progress`/`review-ready` (replace)". Since
`op: replace` sets the whole Tags string, a single replace to the final rebuilt
string (`agent-ready; pr-opened`) does both at once — fewer calls, still preserves
`agent-ready`. Optional simplification; current wording is not wrong.

Phase 5: **PASS.** PR #2 open and linked; all Tasks Done; tags correct. #11
`System.State` remains `New` by design (state is carried by tags; closure follows
PR-completion policy).

### Phase 6 — Skill edits applied (skills only)

Grouped by skill; three-skill separation preserved (`workitem-templating`
untouched — no content-template findings arose).

**`azure-devops`** (the "how" — all `az` mechanics):
- setup.md — **F1**: added `--detect false` to the `az devops project show` verify
  line (+ note that `az account show` needs no flag).
- work-item-operations.md — **F3**: split the state-workflow table into separate
  PBI (`New → Approved → Committed → Done`) and Feature (`New → In Progress →
  Done`) rows; added a note that they differ.
- repo-and-pr-operations.md — **F5**: replaced the loose `grep -i "<id>"` in
  `detect-conflicts` with an anchored `grep -iE "/(feat|fix|…)/<id>-"`.

**`build-from-workitem`** (the "when" — orchestration):
- SKILL.md Prerequisites — **F2**: added "Toolchain PATH across the two-directory
  split" — resolve a mise-provided verify toolchain via
  `UV=$(cd <example> && mise which uv)` and invoke it in the code repo.
- build.md Step 10 — **F2**: pointed the verify run at that note.
- plan.md A3 — **F4**: corrected the `add-tag` description (union add, not
  read-modify-write; only removal is RMW).
- build.md Step 8 — **F6**: added "Keep each Task's tests independent" (import at
  the granularity the Task delivers, so early Tasks don't depend on a later Task's
  public surface).
- build.md Branch D — **F5**: anchored the resume-branch grep.
- build.md Step 14 — **Observation**: noted that a single `op: replace` to the
  final tag string does both the add and the removals in one call.

**`workitem-templating`** — no edits. All templates (HTML build-plan / feedback /
completion, Markdown PR body) rendered correctly; the `build-plan` /
`build-from-workitem-agent` tokens survived HTML encoding and classified cleanly.

### Overall

The flow ran **end to end with no hard blockers** — every phase completed, the PR
is open and linked, provenance is intact. All findings were low/cosmetic doc or
ergonomic issues (F1–F6), the most impactful being **F2** (verify toolchain PATH),
which recurs on every verify run and is the one a fresh operator would most likely
trip on. No `az` invocation was needed beyond the skill's named ops, and the
hardest documented op (tag removal via MSA `vso.work_write` PAT) worked first try.
