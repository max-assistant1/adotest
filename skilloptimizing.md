# Skill-set optimization plan

Working plan for condensing and tightening `.agents/skills/` (excluding
`port-skill` and `pipeline-retro`), from the 2026-07-13 review. Process the
phases in order — Phase 1 changes meaning and must land before the
text-shuffling phases, so later diffs are reviewed against corrected content.

Conventions used below:

- Every step lists **Files**, **Change**, and **Done when** (the check to run
  before ticking the box).
- Steps marked **[DECIDE]** need a human policy choice before editing.
- Keep each phase to one commit (or one commit per step where noted) so
  `pipeline-retro` can reference them individually.
- Nothing here changes behavior of `scripts/` or config *values* — only
  documentation/skill text, plus one possible config *addition* (Step 1.1
  option B).

---

## Phase 1 — Meaning-changing staleness (fix first)

### 1.1 [DECIDE] Resolve the Spike-type fallback contradiction

The single most consequential fix. Three files disagree about what happens
when a project has no `Spike` work-item type, and the `spike` tag the
fallback relies on exists in no config.

Current state:

- `azure-devops/references/work-item-operations.md` (~L75-79, `detect-process`):
  says to fall back to "the buildable unit **tagged `spike`**".
- `create-spike/SKILL.md` Prerequisites (~L33-35) and
  `create-spike/references/investigate.md` A1.1: say **stop and report — never
  fall back**.
- Read-side acceptance of the fallback: `create-spike/SKILL.md` ~L110 and
  `refine-workitem/SKILL.md` ~L80 ("or a buildable-unit type tagged `spike`").
- `ado.config.yml` has no `tags.spike`; AGENTS.md State Model doesn't list it.
- `build-from-workitem/SKILL.md` Step 1 "a Spike is never a build target"
  guard checks the *type* only — a `spike`-tagged PBI would slip through.

**Option A — no fallback (recommended, smaller diff):** (JT - DONE)

- [x] `work-item-operations.md`: delete the fallback sentence in
      `detect-process`; keep "no stock process ships a Spike type; a project
      may add one as a custom type — trust `list-work-item-types`".
- [x] `create-spike/SKILL.md` ~L110: drop "(or a buildable-unit type tagged
      `spike`)".
- [x] `refine-workitem/SKILL.md` ~L80: drop "or a buildable-unit type tagged
      `spike`".

**Option B — keep the fallback, make it real:**

- [ ] `ado.config.yml`: add `spike: spike` under `tags:` with a comment.
- [ ] `AGENTS.md` State Model table: add the `spike` tag row.
- [ ] `create-spike/SKILL.md` Prerequisites + `investigate.md` A1.1: replace
      "stop and report" with the fallback procedure (create as buildable unit,
      set `tags.spike` at creation).
- [ ] `build-from-workitem/SKILL.md` Step 1: extend the Spike guard to also
      stop on the `tags.spike` tag, not just the `Spike` type.

**Done when:** `grep -rn "tagged \`spike\`\|tags.spike" .agents/skills/ AGENTS.md ado.config.yml`
returns a consistent set — either zero fallback mentions (A) or fallback
mentions all backed by `tags.spike` + a tag-aware build guard (B).

### 1.2 Fix the DoR checklist cap (JT - DONE)

- **Files:** `workitem-templating/references/definition-of-ready.md` (~L111)
- **Change:** "Keep it lean — ≤ 12 items" contradicts the 13-item checklist
  (DoR-1…13). Either bump the cap (e.g. "≤ 15 items") or merge two items.
  Recommended: bump the cap — the items are all pulling weight.
- **Done when:** the stated cap ≥ the actual row count of the checklist table.

### 1.3 Repair the garbled opening sentence in create-spike (JT - DONE)

- **Files:** `create-spike/SKILL.md` (~L8)
- **Change:** "Investigate a problem or a new **,** map it to the codebase" —
  restore the lost words, e.g. "Investigate a problem or a new feature idea,
  map it to the codebase, …".
- **Done when:** the sentence parses.

### 1.4 Correct AGENTS.md's tag-semantics line (JT - DONE, verified)

- **Files:** `AGENTS.md` (~L98, "Key ADO ≠ GitHub Differences")
- **Change:** "Tag writes are read-modify-write, not atomic add/remove" is
  wrong for adds (union, no read needed) and dangerously incomplete for
  removes (a rebuilt shorter string via `--fields` silently removes nothing).
  Replace with the owner's phrasing: "Tag *adds* are a union; tag *removes*
  need the REST `op: replace` path — see the `azure-devops` skill."
  (This step shrinks further in 2.3 — fine to do both at once.)
- **Done when:** AGENTS.md no longer implies removal works via `--fields`.

### 1.5 Fix the stale "Git-transport PAT above" pointer (Claude - DONE; recipe dedup deferred to 2.2)

- **Files:** `azure-devops/references/work-item-operations.md` (~L266)
- **Change:** "mint it exactly like the Git-transport PAT **above**" — the
  recipe is in `references/setup.md`, not above in this file. Repoint:
  "…exactly like the Git-transport PAT in `setup.md`, changing only the
  scope". (Full dedup of the recipe itself is Step 2.2 — do together.)
- **Done when:** no intra-file "above" refers to content in another file.

### 1.6 Update workitem-templating's stale consumer + format table (Claude - DONE)

- **Files:** `workitem-templating/SKILL.md` (~L12, ~L26-29)
- **Change:**
  - "The orchestrator (`build-from-workitem`) decides *when*" → "The
    orchestrator skills decide *when*" (four skills consume this layer).
  - Format table: replace the enumerations with categories — "Work-item
    comments **and descriptions** (all of them) | HTML" and "PR title/body and
    PR comments | Markdown" — so newly added templates can't fall out of sync.
- **Done when:** no template list in SKILL.md needs updating when a template
  is added.

### 1.7 Settle stub-contract ownership (Claude - DONE)

- **Files:** `create-spike/references/resolve.md` (~L25-27),
  `workitem-templating/references/spike-resolution.md` (~L12-14),
  `refine-workitem/references/split.md` (step 4)
- **Change:** resolve.md says spike-resolution.md owns the contract;
  spike-resolution.md defers to split.md; split.md restates it in full.
  Make **spike-resolution.md** the owner (it's the "what" layer): move the
  full contract text there (story + non-goals only, no ACs, no child Tasks,
  no `review-ready`, no DoR Record Block, deliberately fails DoR). split.md
  step 4 and resolve.md become one-line pointers.
- **Done when:** the contract is spelled out in exactly one file; the other
  two link to it.

### 1.8 Sweep of minor stale wording (one commit)

- [x] `build-from-workitem/references/build.md` Step 14: drop "so the user
      can monitor the PR's pipeline" (vestige of OpenShell's Actions-watching
      step) — end at "Report the PR web URL and the work-item URL".
- [x] `workitem-templating/references/e2e-attestation.md` L6: "(see
      `build-from-workitem` Step 10)" → "(ran in Step 10, posted in Step 14)".
- [x] `workitem-templating/references/definition-of-ready.md` ~L68-69: the
      waiver's "human-only rule class is defined in that skill's 'Critical'
      section" — build-from-workitem's Critical covers `agent-ready` only.
      Repoint to the `ado.config.yml` tokens comment (which defines the class).
- [x] Same file, Record Block (~L75-78): "Hard items DoR-1…9 pass" → "all
      Hard items pass" (won't drift if the Hard set changes). Also fixed the
      garbled Soft-items list (duplicated DoR-10, listed Hard DoR-9) → generic
      "one entry per Soft row".
- **Done when:** all four edits applied.

---

## Phase 1b — Operational-path fixes (second audit, 2026-07-13) (Claude - DONE)

Bugs an executing agent would hit, found by the four-lens audit; not covered
by Phase 1/2. All applied in one batch.

- [x] **1b.1 `update-work-item` op added** to `work-item-operations.md` (+
      command-reference.md row); the three raw/orphaned call sites now route
      to it: `investigate.md` A3.2, `refine-workitem/SKILL.md` Step 5
      stub-fill, `build.md` Step 7a `edit`.
- [x] **1b.2 `related`-link verification** — `link-work-items` gotcha now
      splits hierarchy (`list-child-work-items`) from `related`
      (`--expand relations` filtered for `System.LinkTypes.Related`);
      `resolve.md` C-PBI step 3 no longer verifies `related` links with the
      hierarchy-only op.
- [x] **1b.3 ado-ops delegation scopes corrected** — `resolve.md` delegates
      Steps 3 and 5 only (Step 4's comment stays inline; the manifest has no
      comment verb); `refine-workitem` Step 5 gets a stub-input exception
      (update + add-tag are outside the manifest — item 2 inline, delegate
      3–4).
- [x] **1b.4 Branch D resume list** now maps state → step across 8–14
      (Step 8 was missing: mid-implementation death livelocked at the 9a
      gate).
- [x] **1b.5 Step 5→6 continue-arm reconnected** — Step 6 checks out the
      existing branch and skips creation when Step 5 chose "continue".
- [x] **1b.6 Advisory carve-out stated** — `review-workitem-pr` Hard
      boundaries now names the deliberate `REQUEST CHANGES`-as-`active`
      exception instead of contradicting the verdict template.
- [x] **1b.7 Split-rejection arm** — `split.md` step 1: on rejection,
      continue as one PBI, DoR-13 Record Block row `fail — split proposed
      and declined`.
- [x] **1b.8 Reviewer code-repo location** — `review-workitem-pr`
      Configuration now points at `ado.config.local.yml` `code_repo`
      (fresh-session premise had no path source).
- [x] **1b.9 Marker matching hardened** — templating SKILL.md: match the
      bolded form (`<b>build-plan</b>`), single-comment markers take
      precedence, oldest-wins on duplicates.
- [x] **1b.10 Small sweeps** — e2e-attestation meta-instruction became a
      `<placeholder>`; `$ORG_URL`/`$PROJECT`/`$REPO` mapping stated in
      azure-devops Configuration; DoR cap reads "≤ 15 items"; build.md
      "Branch Naming table" → "rules".
- **Not done (deliberate):** trigger-keyword collisions in frontmatter
  descriptions — routing changes deserve their own review; revisit with
  Phase 3.

---

## Phase 2 — Drift-prone duplication (collapse to one owner + pointers)

### 2.1 Remove refine-workitem's private pipeline-chain diagram (JT - DONE)

- **Files:** `refine-workitem/SKILL.md` (~L13-17)
- **Change:** AGENTS.md "Workflow Chain" declares itself single owner and
  instructs skills to link there. Delete the ASCII chain; keep one sentence:
  "It owns the previously unowned hop between `create-spike` and
  `build-from-workitem` (see `AGENTS.md`, 'Workflow Chain')."
- **Done when:** AGENTS.md holds the only chain diagram in the repo.

### 2.2 Deduplicate the PAT-minting recipe (Claude - DONE)

- **Files:** `azure-devops/references/setup.md` (owner, keep),
  `azure-devops/references/work-item-operations.md` (`remove-tag`, ~L266-287)
- **Change:** work-item-operations keeps: the "what does NOT work" list
  (az rest / Bearer / code_write PAT), the required scope (`vso.work_write`),
  the Basic-auth b64 line, and a pointer to setup.md's recipe. Delete the
  duplicated token+curl block (~15 lines). Do together with 1.5.
- **Done when:** the `/_apis/tokens/pats` curl recipe exists in exactly one
  file.

### 2.3 Consolidate the "ADO ≠ GitHub" list (Claude - DONE; superseded by JT: the section is deleted outright, not consolidated — the pipeline is ADO-only, no GitHub framing anywhere. The facts already live at their ops (`create-pr`, `add-tag`/`remove-tag`, `edit-comment`, setup.md). GitHub mentions also removed from AGENTS.md State Model intro and feedback-and-completion.md; `port-skill`/`pipeline-retro` keep theirs (out of scope).)

- **Files:** `AGENTS.md` (~L94-101), `azure-devops/SKILL.md` (owner, ~L43-57)
- **Change:** AGENTS.md's 4-item list shrinks to the one human-relevant fact
  (no `Closes #N` auto-close; closure via the board's PR-completion policy)
  plus "full list: `azure-devops` skill, 'ADO ≠ GitHub'". Depends on 1.4.
- **Done when:** the behavioral list lives only in azure-devops/SKILL.md.

### 2.4 Point Branch D at the detect-conflicts op (Claude - DONE)

- **Files:** `build-from-workitem/references/build.md` Branch D (~L301-304)
- **Change:** delete the restated anchored-grep command and rendered
  `commit_types` alternation; replace with "check for an existing branch via
  the `azure-devops` `detect-conflicts` op (anchored to the
  `<prefix>/<id>-` convention)".
- **Done when:** the rendered alternation `(feat|fix|refactor|chore|perf|docs)`
  appears only in `repo-and-pr-operations.md`.

### 2.5 Slim the Child-Task-contract restatements (largest cut, ~200 words) (Claude - DONE)

- **Files:** owner stays `build-from-workitem/SKILL.md` "The Child-Task
  Contract"; trim `references/plan.md` A1 step 2a,
  `references/build.md` Step 7a preamble,
  `workitem-templating/references/build-plan.md` Proposed-Task-Changes note.
- **Change:** each consumer keeps its *mechanics* (what to record / how to
  apply / what the template row looks like) and loses the repeated *rationale*
  (why slices are provisional, who authorizes, when they settle) in favor of
  "contract: SKILL.md, 'The Child-Task Contract'". refine-workitem Step 5
  already does this correctly — use it as the model.
- **Done when:** the words "provisional until plan approval" (and its
  rationale) appear in one place; consumers carry ≤ 1 sentence + pointer.

### 2.6 De-duplicate inside work-item-operations.md (Claude - DONE)

- **Files:** `azure-devops/references/work-item-operations.md`
- **Change:**
  - `add-comment` (~L298-301): drop the re-explained HTML rule; keep "HTML
    body from `workitem-templating` (see file header)".
  - `fetch-comments`: keep the full `7.1-preview` api-version note **once**
    (it's already in the file header) — reduce the blockquote under
    fetch-comments and the mentions in `detect-process`/`edit-comment` to
    "(api-version caveat: see header)".
- **Done when:** each rule is stated once per file (header) + short refs.

### 2.7 Explicitly KEEP (do not collapse — record as reviewed)

No action; listed so a later pass doesn't "optimize" them away:

- The two global gotchas restated in every azure-devops reference header
  (declared isolation policy in SKILL.md).
- The human-only four-bullet litany in build-from-workitem and create-spike
  Critical sections + one-line reminders in branch headers/templates.
- One-line "verify via `list-child-work-items`, not the add's return value"
  reminders at each write site.
- The Low/Medium/High complexity scale in both plan.md A1.7 and
  investigate.md A2.5 — duplicated in the OpenShell originals; removing it
  would be a fidelity divergence.
- plan.md A0 deferring verbatim to definition-of-ready.md's Gate behavior —
  pointer pattern done right.

---

## Phase 3 — Canonical phrasing (mechanical, one commit)

### 3.1 Human-only rule — one short form

- **Canonical:** "human-only: an agent must never apply it, request it, or
  suggest automating it."
- **Files:** everywhere the rule appears *except* the two full Critical
  sections (which keep the litany): `ado.config.yml` comments, `AGENTS.md`
  State Model, `resolve.md` header, `spike-findings.md` template note,
  `definition-of-ready.md` waiver, `ado-ops.md` hard boundaries,
  `build.md`/`examples.md` headers.
- **Done when:** `grep -rn "never apply"` variants all match the canonical
  string (or the litany).

### 3.2 Slice invariant — name it once, use the name

- **Canonical:** "independently implementable, independently testable slice"
  on first use per file; thereafter "the slice invariant" (coined in
  `pbi-work-item.md`).
- **Files:** `pbi-work-item.md`, `definition-of-ready.md` DoR-9,
  `build-plan.md`, `refine-workitem/SKILL.md`, `build-from-workitem` files,
  `senior-swe-implementer.md`.

### 3.3 Freeze the two "and" rules verbatim

- **AC level:** "An 'and' joining two behaviors means two ACs."
- **Story level:** "No 'and' joining two capabilities — that's two PBIs
  (or two stubs)."
- **Files:** `pbi-work-item.md`, `definition-of-ready.md` (DoR-5, DoR-13),
  `refine-workitem/SKILL.md` 2a, `split.md`, `spike-resolution.md`,
  `resolve.md`.

### 3.4 "Issue type" → "work-item type"

- **Files:** `spike-findings.md` Scope Assessment row, `investigate.md`
  A2.10, `spike-work-item.md`/`spike-resolution.md` if present.
- **Change:** align with `build-plan.md`'s "Work item type"; always suffix
  "(a `commit_types` value)" on first use per file. Accepted fidelity cost:
  one label vs OpenShell.

### 3.5 Reviewer-runs-in-code-repo — one clause

- **Canonical:** "the reviewer runs in the code repo and cannot read
  `ado.config.yml` — pass config-derived values inline."
- **Files:** `create-spike/SKILL.md` Configuration, `investigate.md` header,
  `plan.md` A1, `review-workitem-pr/SKILL.md` Step 3. Owner remains
  `principal-engineer-reviewer.md` "Project context".

### 3.6 create-spike clarification cap — state once

- **Files:** `create-spike/SKILL.md`
- **Change:** Step 1's "Clarification policy" owns the rule; the state-machine
  line and Design Principle 4 shrink to "(one round max — Step 1)".

### 3.7 Reconcile two small rule tensions

- [ ] `ado.config.yml` markers comment: "never restate the literals" → add
      the carve-out "…except `workitem-templating` template bodies, which
      render the default values (substitute if config changes)".
- [ ] `branch-naming.md`: replace "the portion of the signed-in UPN before
      `@`" with "the **sanitized** handle from the `azure-devops`
      `current-user` op" (sanitization rules live only there).

---

## Phase 4 — OpenShell fidelity restorations (small, optional-but-recommended)

- [ ] **4.1 PR body:** restore the "**Documentation updated:**" section from
      OpenShell's Step 13 to `pr-title-and-body.md` (docs info currently only
      reaches the work-item completion comment, not PR reviewers). If the
      drop was deliberate, add an HTML comment saying so instead.
- [ ] **4.2 DCO line:** add a one-line comment in `pr-title-and-body.md`
      noting the DCO checklist line was dropped deliberately (example repo has
      no DCO) so nobody "restores" it for fidelity.
- [ ] **4.3 create-spike principle:** re-add OpenShell design principle 4's
      purpose statement to `create-spike/SKILL.md` Design Principles: the
      findings must be rich enough that `build-from-workitem`'s reviewer
      builds on them rather than re-investigating. (Principle 5 is genuinely
      absorbed by the stub footer — skip.)
- [ ] **4.4 Trivia (optional):** restore the "test infrastructure that may
      need to be added" bullet to `spike-findings.md` Test Considerations and
      the third test-name example
      (`test_retry_succeeds_after_transient_failure`) to `build.md` Step 9.
- **Note:** `review-workitem-pr` has no real OpenShell counterpart
  (`review-github-pr` is a diff summarizer) — no fidelity work applies.

---

## Phase 5 — Verification (after each phase, and once at the end)

- [ ] **Link check** — all relative markdown links resolve:

  ```bash
  cd /home/mxmz/Documents/GIT/adotest && python3 - <<'EOF'
  import os, re
  bad = []
  for root, dirs, files in os.walk('.agents/skills'):
      for f in files:
          if not f.endswith('.md'): continue
          p = os.path.join(root, f)
          for m in re.finditer(r'\[([^\]]*)\]\(([^)]+)\)', open(p).read()):
              t = m.group(2).split('#')[0]
              if t.startswith(('http','mailto')) or not t: continue
              if not os.path.exists(os.path.normpath(os.path.join(root, t))):
                  bad.append((p, m.group(2)))
  print("BROKEN:", bad or "none")
  EOF
  ```

- [ ] **Config-key check** — every `tags.*` / `markers.*` / `tokens.*`
      mentioned in skills exists in `ado.config.yml` (especially after 1.1).
- [ ] **Ownership check** — grep each collapsed rule (PAT recipe, chain
      diagram, stub contract, ADO≠GitHub list, anchored grep) and confirm
      exactly one full statement remains.
- [ ] **Lint** — run `scripts/lint-pipeline.sh` if applicable.
- [ ] **Word-count delta** — expect roughly **1,000–1,500 words** removed
      (~5% of the ~26k corpus), concentrated in `azure-devops/references/`
      and `build-from-workitem/`. If the delta is much larger, check that a
      deliberate restatement from 2.7 wasn't collapsed.

---

## Suggested commit sequence

1. `fix(skills): resolve spike-type fallback contradiction` (1.1)
2. `fix(skills): meaning-level staleness sweep` (1.2–1.8)
3. `refactor(skills): collapse drift-prone duplication to owners` (2.1–2.6)
4. `style(skills): canonical phrasing pass` (3.1–3.7)
5. `docs(skills): openshell fidelity restorations` (4.1–4.4)

Each commit message should cite the step numbers from this file.
