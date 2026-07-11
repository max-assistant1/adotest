# E2E Full-Chain Findings Log

Running log of friction points found while exercising the full pipeline chain
(`create-spike` → `refine-workitem` → `build-from-workitem` → `review-workitem-pr`
→ `pipeline-retro`). Each finding records: what was being done, what the skill
said (or failed to say), the workaround, and the proposed fix.

---

## Run 1 — 2026-07-11 (full chain, slug-uniqueness scenario)

### Phase 0 — Preflight

- ADO auth OK (`max-assistant1@outlook.com`), project reachable.
- Code repo (`max-assistant`) on `main`, clean, tracking the ADO remote.
- `verify.precommit` green on clean checkout (12 tests) using
  `UV=$(cd adotest && mise which uv)` per the build-from-workitem PATH note.

(no findings)

### Phase 1 — create-spike

**F1 — create-spike contradicts azure-devops on a missing `Spike` type. [skill: create-spike]**
- **Doing:** Step 3 (confirm the Spike type). `detect-process` returned Scrum;
  `list-work-item-types` has no `Spike`.
- **Skill said:** `create-spike/SKILL.md` Prerequisites + Step 3: "If it is
  absent, stop and report — do not silently fall back to another type." But
  `azure-devops/references/work-item-operations.md` (detect-process op) says:
  "if it is absent, model a spike as the buildable unit (PBI / User Story /
  Issue) **tagged `spike`** instead." `build-from-workitem/SKILL.md` also
  describes a spike as "a buildable-unit type tagged `spike`".
- **Workaround:** followed the 2-of-3 consensus — created the spike as a
  Scrum **Product Backlog Item** with tags `spike; review-ready`.
- **Proposed fix:** align `create-spike` with the layer skill: replace
  "stop and report" with "fall back to the buildable unit tagged `spike`
  (per azure-devops detect-process); stop only if that type is also
  undetectable." The stock Scrum/Agile/Basic processes never ship a Spike
  type, so the current wording makes the skill dead-on-arrival for every
  unmodified project.

**Phase 1 evaluation notes (not skill defects):**
- Spike created as work item **#15** (PBI, tags `spike; review-ready`), both
  tags set atomically at creation via `--fields "System.Tags=spike; review-ready"`.
  Skill behavior otherwise seamless: zero clarifying rounds (area was
  identifiable — policy respected), everything in the description, no
  follow-up comment, next-step pointer present.
- **Exercise-brief mismatch, not a skill gap:** the brief expected the
  investigation to find `strip_accents` — it does not exist in the code repo.
  The investigator caught the phantom reference and correctly surfaced it as
  an open question (undeclared accent-folding scope) instead of inventing it.
- **Complexity signal:** investigation rated the change Low on code footprint
  (3 files) vs. the brief's expected Medium-High shape, while flagging the
  API-contract decisions as the real weight. Watch Phase 5: if the plan rates
  Low and skips the adversarial critique, that is a finding per the brief.

### Phase 2 — Human review

- Human accepted the spike (instruction to continue). No content changes
  requested.

**F2 — skills are not discoverable as slash commands. [environment/docs — adotest]**
- **Doing:** the human typed `/refine-workitem 15` and got
  `Unknown command: /refine-workitem`.
- **Skill said:** nothing — the skills live in `.agents/skills/`, which the
  Claude Code harness does not register as user-invocable slash commands
  (that registry is `.claude/skills/`). The pipeline docs never say how a
  human actually triggers a skill.
- **Workaround:** the agent reads the skill files and executes them when the
  user asks in natural language.
- **Proposed fix:** README/AGENTS.md should state the invocation model
  ("ask the agent to 'refine work item N'; skills are agent-read, not slash
  commands"), or the repo should mirror/symlink the skills into the
  harness's user-invocable skill directory.

### Phase 3 — refine-workitem (spike #15 → PBI #16, Tasks #17-#19)

**Evaluated strictly per the brief — all checks passed:**
- Interrogation: exactly one round, 4 questions (≤4 rule respected), each
  mapped to a specific DoR item (2× DoR-6 error blanks, 1× DoR-7/DoR-8
  suffix contract, 1× DoR-2 scope), each with 2-3 concrete options and a
  recommended default, each citing the spike text that produced it. No
  open-ended questions. Human took all 4 recommended defaults.
- Unasked blanks resolved with recorded defaults per interrogation.md
  (max_length optionality → AC-10; purity → AC-9; hard-cut trimming →
  AC-5/AC-6 + explicit non-goal) — all written into the PBI body.
- PBI #16: DoR Hard 1-9 pass at authoring; 11 ACs with 2× [edge]
  (AC-5, AC-6) and 2× [error] (AC-7, AC-8); 5 explicit non-goals; DoR
  Record Block present with Soft-item notes.
- 3 child Tasks (#17 core uniqueness, #18 length budget, #19 export), each
  covering ≥1 AC, each naming its independently-testable surface. Within
  the brief's expected 3-5 shape.
- Provenance verified via `list-child-work-items` (children 17/18/19,
  related → 15), not the add command's output.

(no skill defects found in Phase 3)

### Phase 4 — Negative test: DoR gate on vague PBI #20

Gate behavior itself: **as specified.** Run 1 posted one refinement-needed
comment quoting DoR-1/2/3/6/9 with the specific gaps, changed no tags, and
stopped. Run 2 (unchanged item) posted no duplicate. `dor-waiver` not
exercised (human-only; not posted). Item #20 left for Phase 9 cleanup.

**F3 — documented `list-child-work-items` one-liner crashes on zero relations.
[skill: azure-devops / work-item-operations.md]**
- **Doing:** Step 1 fetch of vague PBI #20 (no relations at all).
- **Skill said:** the op's example parses `d.get("relations",[])` — but
  `az boards work-item show --expand relations` returns `"relations": null`
  (key present, value null) when there are none, so `.get` returns `None`
  and the documented snippet raises `TypeError: 'NoneType' object is not
  iterable`. This is exactly the case the DoR gate needs to detect (DoR-9:
  no child Tasks).
- **Workaround:** `d.get("relations") or []`.
- **Proposed fix:** change the snippet in `work-item-operations.md`
  (list-child-work-items op) to `(d.get("relations") or [])`.

**F4 — DoR-gate idempotency check is unreliable as specified.
[skill: workitem-templating / definition-of-ready.md §Gate behavior 4, restated
in build-from-workitem/references/plan.md A0]**
- **Doing:** re-running the gate on unchanged #20 to test idempotency.
- **Skill said:** don't re-post if the newest agent comment is a
  refinement-needed citing the same IDs "and the description is unchanged
  since (`System.ChangedDate` older than that comment)". Observed:
  posting the gate comment itself revs the work item —
  `System.ChangedDate == comment.createdDate` exactly (16:27:50.97Z). A
  literal "older than" implementation posts a duplicate on every re-run;
  any tag/state/field edit (which doesn't touch the description) also
  breaks the check.
- **Workaround:** applied the evident intent — newest agent comment is a
  refinement-needed citing the same failing IDs → report, don't re-post.
- **Proposed fix:** drop the ChangedDate clause. The gate re-evaluates the
  DoR from the *current* description anyway, so the robust rule is: "if the
  newest agent comment is a refinement-needed comment citing the same
  failing DoR IDs as this evaluation, report instead of re-posting."

### Phase 5 — build-from-workitem Branch A on PBI #16

A0 passed cleanly (Hard 1-9; Soft DoR-12 partial carried to Reviewed Risks).
Plan generated, critique ran, plan comment posted, `review-ready` confirmed.

**F5 — the critique-skip rule hangs on a self-graded, boundary-ambiguous
complexity rating. [skill: build-from-workitem / references/plan.md A1/A1a]**
- **Doing:** applying the A1a cost rule ("skip only when Low complexity AND
  High confidence").
- **Skill said:** A1's rubric defines Low as "isolated change, **< 3 files**,
  clear path". The A1 reviewer rated the draft "Low … **3 files touched** …
  no design unknowns", while its own Risks section asked a stakeholder
  question (probe bound) — i.e. the rating contradicted the rubric in the
  same breath, and a literal orchestrator would have skipped the critique
  on the exact scenario designed to need it. Nothing tells the orchestrator
  to sanity-check the rating before applying the deterministic skip.
- **Workaround:** orchestrator corrected the rating to Medium per the
  rubric's own text (3 files = multiple files; open stakeholder question =
  "some design decisions") and ran the critique. The correction is recorded
  in the plan comment.
- **Proposed fix (minimal):** in plan.md A1a's cost rule, add: "Before
  applying the skip, validate the rating against the rubric: a plan touching
  ≥ 3 files, or whose Risks section contains any stakeholder question, is
  not Low. When in doubt, run the critique."
- **Evidence the critique earns its keep:** it found 3 test-plan amendments
  (multi-digit discriminator rollover + budgeted stem re-shrink; stem-path
  hyphen cleanup; tightest-fit must-not-raise dual) — precisely the
  budget×uniqueness interactions the scenario was designed around — plus 4
  awareness risks (negative-slice brittleness, `Container[str]` admits
  `str` substring membership, exhaustion-not-enumeration semantics,
  vacuous-until-Step-2 AC-10 test). Substance, not rubber-stamping.

**Phase 5 evaluation notes:**
- Plan maps steps 1:1 onto Tasks #17/#18/#19, carries provenance
  (Spike #15 → #16 → Tasks; Feature tier correctly omitted), and the AC
  Traceability table has one row per AC-1..11 with `test_<slug>__ac<n>`
  names. Reviewed Risks explicit, critique findings attributed `(critique)`.
- `review-ready` was already present from refine-workitem; A3's union add
  is a harmless no-op — fine, but plan.md could note the tag may pre-exist.

### Phase 6 — Human gate

- Human said "agent ready applied" but a fresh tag read showed no
  `agent-ready` on any item (classic ADO UI slip — tag typed but not
  committed/saved). Agent correctly treated the tag, not the chat message,
  as the gate and stopped until a re-read showed `agent-ready; review-ready`.
  Not a skill defect — evidence the tag-is-the-gate design works. No plan
  feedback was left, so Branch B was not exercised this run.

### Phase 7 — Branch C build on #16 (PR #3)

All steps ran as specified; no skill defects found. Trace:
- Step 4 scope check: Medium/High — no warning path needed.
- Step 5 conflicts: no `feat/16-*` remote branch (anchored grep), no active
  PR linked to 16.
- Step 6: branch `feat/16-unique-slugs/max-assistant1` (handle from
  `az account show user.name`, sanitized).
- Step 7: `in-progress` union-added.
- Step 8/9: Tasks #17→#18→#19 each driven In Progress → (implement+test)
  → per-Task conventional commit with `AB#16` + `Implements Task #n` →
  Done. States discovered via `workitemtypestates` (To Do/In Progress/
  Done), not hardcoded. Slice invariant respected: AC-1..10 tests import
  from `textkit.normalize`; AC-11 test imports the package root and lands
  in the export Task.
- Every AC-Traceability test name exists verbatim: 15
  `test_unique_slug_*__ac<n>` tests (11 planned + 4 critique-added).
- Step 9a gate: all children Done (verified by re-listing).
- Step 10: authoritative `verify.precommit` green attempt 1 (27 tests);
  E2E phase correctly skipped (`verify.e2e` empty).
- Step 11: docs skipped (`docs_impact_paths` empty).
- Steps 12-13: pushed; PR #3 created active with `--work-items 16`.
- Step 14: completion comment posted; tag update as a **single
  `op: replace`** to `agent-ready; pr-opened` (verified before:
  `agent-ready; in-progress; review-ready` → after: `agent-ready;
  pr-opened`) — `agent-ready` preserved, both removable tags dropped in
  one call. `vso.work_write` PAT mint per the documented MSA path worked
  first try.

**Environment note (not a skill defect):** `mise exec -- az` fails with
"couldn't exec process" when invoked from the code repo — the pinned az
lives in adotest's mise env, so every az call must cd to adotest first.
The two-directory PATH note in build-from-workitem covers the uv direction
(example-dir toolchain used in code repo) but not the az direction;
worth one clarifying sentence there or in azure-devops setup.

### Phase 8 — review-workitem-pr on PR #3

Ran in a **fresh-context subagent** (only input: PR number, paths, hard
constraints) — closest available approximation of a fresh session;
contamination is limited to the invocation prompt. Exercise note, not a
skill finding.

Review quality: per-AC table with file:line + named-test evidence for all
11 ACs (all met); plan adherence verified against the plan comment incl.
all three critique commitments; tests actually executed at the PR head in
a throwaway worktree (27 passed); verdict APPROVE WITH NOTES posted on PR
#3 as thread 4 / comment 1 with the `pr-review-agent` marker; no votes, no
tag/state/branch writes (confirmed by re-read: tags still
`agent-ready; pr-opened`).

**Live-org validation of the PR-thread REST ops (previously unvalidated):**
- `pullRequestThreads` GET and POST both worked first try with
  `--api-version 7.1-preview`; route accepted the repository *name* as
  `repositoryId`; POST echoes `status`/`commentType` back as strings
  ("active"/"text"), not the integers sent.
- `pullRequestThreadComments` PATCH (edit-in-place) remains unvalidated —
  no pre-existing marker thread to update this run.

**F6 — `az repos`/`az boards` snippets omit `--organization`.
[skill: azure-devops / repo-and-pr-operations.md + work-item-operations.md]**
- **Doing (reviewer):** `az repos pr show --detect false` with no
  `az devops configure` defaults set.
- **Skill said:** snippets carry `--detect false` but only the
  `az devops invoke` ones carry `--organization "$ORG_URL"`.
- **Workaround:** pass `--organization` explicitly on every call.
- **Proposed fix:** either add `--organization "$ORG_URL"` to every
  `az boards`/`az repos` snippet, or state up front in setup.md that
  `az devops configure --defaults organization= project=` is a hard
  prerequisite (it is shown, but nothing says the snippets depend on it).

**F7 — verdict thread posted with status "active" blocks
resolve-all-comments merge policies. [skill: azure-devops
add-pr-comment / workitem-templating pr-review-verdict]**
- **Doing (reviewer):** posting the advisory verdict per the documented
  body `{"status":1}` (= active/unresolved).
- **Skill said:** nothing about thread status semantics for an advisory
  comment.
- **Proposed fix:** document the choice: advisory verdicts should post
  with a non-blocking status (e.g. `closed`/`byDesign`) or the skill
  should note the thread must be resolved by the human under
  "all comments resolved" policies.

**Minor notes from the reviewer (bundled):** POST response
string-vs-integer shape quirk worth one doc line; APPROVE vs APPROVE WITH
NOTES boundary undefined when only soft notes exist (reviewer chose WITH
NOTES — reasonable); skill says "Task tool" where the harness names it
"Agent tool" (resolved cleanly; cosmetic).

### Phase 9 — human review discussion (design questions raised)

**F8 — Task re-slicing after planning has no owner. [skills:
build-from-workitem/references/plan.md A1-2a + refine-workitem/SKILL.md
Step 5]**
- **Raised by:** human question "tasks get created before the refinement —
  is that logical?" during Phase 9 review.
- **Gap:** refine-workitem creates child Tasks at refinement time (as DoR-9
  contract slices — defensible), but plan.md A1 step 2a only says a
  plan/Task mismatch should be "called out explicitly (the decomposition
  may need revising)" — no owner, procedure, or moment to actually revise.
  A plan that disagrees with the slicing proceeds to build against stale
  Tasks; Task-level board state becomes fiction.
- **Proposed fix:** Branch A reconciliation step: if A1 proposes a
  re-slice, the plan comment carries a "Proposed Task changes" section;
  after human plan approval (same agent-ready review), the agent
  edits/creates Tasks accordingly before building. refine-workitem states
  Tasks are provisional until plan approval.

**F9 — refine-workitem always produces exactly one PBI; no split path for
complex spikes. [skill: refine-workitem/SKILL.md Steps 2/5; possibly
definition-of-ready.md]**
- **Raised by:** human question "will a really complex spike create
  multiple PBIs, or always one?"
- **Gap:** the skill is singular throughout ("the buildable unit"); no DoR
  item caps size, so an oversized spike yields one monster PBI that passes
  DoR; the Feature tier is documented in azure-devops ops but never
  created by any skill. Interrogation batching (≤4 questions) breaks when
  multiple independent decision-sets are crammed into one round.
- **Proposed fix:** Step 2 right-size check with split heuristics ("and"
  between capabilities in the Story; >10-12 draft ACs; >5 slices; more
  than one independent decision-set for interrogation) → on split: create
  a Feature under the spike, fully refine the first PBI now, create
  siblings as stubs (Story + non-goals, no review-ready tag) or list them
  as follow-ups on the Feature. build-from-workitem stays one-PBI-at-a-time.
  Optionally a Soft DoR item: "right-sized — one decision-set per PBI."
