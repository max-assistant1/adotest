# workitem-templating optimization plan

Follow-up to `skilloptimizing.md` (2026-07-13), scoped to one question: is
`workitem-templating` the pure canonical template store it claims to be
("Pure content; contains no Azure DevOps calls"), or has it accumulated rules
and procedures that belong elsewhere? Same conventions as the parent plan:
**Files / Change / Done when** per step, **[DECIDE]** where a human policy
choice is needed, one commit per phase.

---

## Verdict (read this before editing anything)

The hypothesis is **half right, and the wrong half is dangerous**.

1. **Right:** the skill is not pure content. Of its ~885 lines, roughly 80–90
   are procedures (gate algorithms, idempotency logic, read-side comment
   classification, thread-status mechanics) and another ~80 are shared policy
   (DoR checklist, stub contract, verdict semantics). The frontmatter's "Pure
   content" claim is false today.
2. **Wrong:** the rules are **not** "already in the other skills". With five
   small exceptions (Phase T2), the orchestrators deliberately *delegate* to
   this skill instead of restating:
   - `build-from-workitem/references/plan.md` A0: "Follow its *Gate behavior*
     section **verbatim**" — the DoR gate procedure exists **only** in
     `definition-of-ready.md`.
   - `create-spike/references/feedback.md` B3: "per the amendment rules in
     `workitem-templating`" — the findings-amendment rules exist **only** in
     `spike-findings.md`.
   - All three comment-reading orchestrators: "Classify each comment per
     `workitem-templating` 'Detecting markers'" — the detection algorithm
     exists **only** in `SKILL.md`.

   **Deleting rules from this skill on the assumption they're duplicated would
   leave the DoR gate, the amendment procedure, and marker detection owned by
   nobody.** Every step below is therefore a *move-and-repoint* or a
   *trim-to-pointer* — never a plain delete.
3. **Also wrong (over-correction risk):** some rules genuinely belong here.
   The DoR checklist has two consumers (`refine-workitem` authoring-time,
   `build-from-workitem` gate-time); the stub contract has two
   (`create-spike` resolution, `refine-workitem` split). The only shared
   layers are `azure-devops` (the "how") and this skill (the "what").
   Moving a two-consumer contract into one orchestrator creates
   orchestrator→orchestrator coupling, which is worse than the current
   impurity. Those stay (see the KEEP list). The honest fix for them is
   Phase T4: stop claiming "pure content" and state the real charter.

Net expected motion: ~60–90 lines moved or cut, a charter rewrite, and two
[DECIDE] items. This is a tidy-up, not a restructure. If a step below balloons
past that, stop and re-review — the three-skill separation itself is sound.

---

## Phase T1 — Move single-consumer procedures to their sole consumer

These are orchestration ("when/how the flow behaves"), consumed by exactly one
skill, and only historically parked in the templating layer. Direction of the
move matters: the *template bodies* they surround stay put.

### T1.1 Move the DoR gate procedure into build-from-workitem A0

The largest and clearest misplacement. `definition-of-ready.md` "Gate behavior
(build-from-workitem Step A0)" is a 4-step branch procedure — including the
re-run idempotency test and the `System.ChangedDate` trap analysis — that
executes only inside `build-from-workitem`. Note this deliberately reverses
`skilloptimizing.md` 2.7's "pointer pattern done right" entry: that review
blessed the *single-sourcing*, not the *direction*; single-sourcing is
preserved, the owner changes.

- **Files:** `workitem-templating/references/definition-of-ready.md`
  (remove "Gate behavior" §, ~L41–58, and the gate-mechanics half of the
  waiver §), `build-from-workitem/references/plan.md` (A0 absorbs).
- **Change:**
  - Move to plan.md A0: the 4 numbered gate steps, the idempotency rule
    (same-failing-IDs test + the ChangedDate warning), and the waiver's
    *gate mechanics* ("gate proceeds, record `DoR waived… failing items:
    <IDs>` in Reviewed Risks").
  - Keep in definition-of-ready.md: the checklist, Hard/Soft semantics, the
    verifiability rule, the waiver token's *definition* (human-only — an agent
    never posts, requests, or suggests it; class defined in the
    `ado.config.yml` tokens comment), the Record Block, the Refinement-Needed
    comment template, and the design notes.
  - Repoint: definition-of-ready.md's "Gate-time" consumer bullet →
    "procedure owned by `build-from-workitem` plan.md A0"; plan.md A0 drops
    "follow its Gate behavior section verbatim" and states the procedure
    directly, still deferring to definition-of-ready.md for checklist +
    semantics + both templates.
- **Why not the reverse (checklist into build-from-workitem):**
  `refine-workitem` self-checks against the same checklist at authoring time;
  the checklist must stay in a layer both orchestrators already load.
- **Done when:** `grep -rn "ChangedDate\|same failing DoR IDs" .agents/skills/`
  matches only under `build-from-workitem/`; plan.md A0 contains the numbered
  gate steps; definition-of-ready.md contains no "Step A0" procedure heading.

### T1.2 Move the findings-amendment rules into create-spike

`spike-findings.md` "On amendment (Branch B)" (edit changed sections, keep the
rest, update Recommended Outcome, never regenerate — humans diff revisions) is
`create-spike` Branch B behavior with exactly one consumer
(`create-spike/references/feedback.md` B3, which currently points here).

- **Files:** `workitem-templating/references/spike-findings.md` (~L100–103),
  `create-spike/references/feedback.md` B3.
- **Change:** move the amendment paragraph into B3 verbatim; spike-findings.md
  keeps one line: "Amendment procedure: `create-spike` feedback.md B3."
- **Done when:** the words "human reviewers diff revisions" appear only under
  `create-spike/`; B3 no longer points at templating for procedure.

### T1.3 Trim the spike title-update sentence to a pointer

`spike-work-item.md` ~L17–20 restates a procedure that
`create-spike/references/investigate.md` A3.2 already owns ("if the reviewer's
issue type differs … update the title via `update-work-item`"). This is one of
the few true duplications — drift-prone, since one names the op and the other
doesn't.

- **Files:** `workitem-templating/references/spike-work-item.md`.
- **Change:** keep "at stub time the type is the orchestrator's best guess";
  replace the confirm-and-update sentence with "(confirmation and title
  update: `create-spike` investigate.md A3.2)".
- **Done when:** the title-update *procedure* is stated once, in investigate.md.

### T1.4 Trim pbi-work-item's detect-process instruction to a pointer

`pbi-work-item.md` ~L9–10 instructs "detect the type via the `azure-devops`
`detect-process` op, never hardcode" — a "how" instruction already owned by
`refine-workitem` SKILL.md Step 5 item 1.

- **Files:** `workitem-templating/references/pbi-work-item.md`.
- **Change:** "(Scrum *PBI*, Agile *User Story*, Basic *Issue* — type detection
  is `refine-workitem` Step 5 / the `detect-process` op; never hardcoded.)"
  One clause, no procedure.
- **Done when:** the imperative "detect the type via" phrasing exists only in
  `refine-workitem`/`azure-devops`.

---

## Phase T2 — Cut the genuine duplications

The only places where the user's "already in others" hypothesis holds.

### T2.1 Thread-status mechanics: one owner (azure-devops)

Stated three times: `pr-review-verdict.md` ~L11–17 (full rule with status
integers), `azure-devops/references/repo-and-pr-operations.md` ~L149–156
(owner — it documents the op and the render-vs-send integer gotcha), and
`review-workitem-pr/SKILL.md` Hard boundaries (the deliberate
REQUEST-CHANGES-as-`active` carve-out, added by skilloptimizing 1b.6 — keep,
it is a boundary statement, not mechanics).

- **Files:** `workitem-templating/references/pr-review-verdict.md`.
- **Change:** shrink the Thread status paragraph to: "Advisory verdicts post
  non-blocking; `REQUEST CHANGES` posts `active` (status values and mechanics:
  `azure-devops` `add-pr-comment`)."
- **Done when:** the integers `closed = 4` / `byDesign = 5` appear in exactly
  one file (`repo-and-pr-operations.md`).

### T2.2 The advisory "never merges/never tags" tail: pointer to the boundary owner

`pr-review-verdict.md`'s closing paragraph ("the reviewer never merges, never
edits the branch, and never applies tags") restates `review-workitem-pr`
SKILL.md "Hard boundaries" — the natural owner of behavioral boundaries.

- **Files:** `workitem-templating/references/pr-review-verdict.md` (~L63–65).
- **Change:** keep "The verdict is **advisory**: the human merge decision
  remains the gate." Replace the rest with "(reviewer boundaries:
  `review-workitem-pr`, Hard boundaries)".
- **Done when:** "never merges" appears only in `review-workitem-pr/SKILL.md`.

---

## Phase T3 — Contested ownership: decide, don't drift

### T3.1 [DECIDE] Marker detection ("Detecting markers when reading comments")

A read-side classification algorithm (entity-encoded HTML, match the bolded
form, single-comment precedence, oldest-wins on duplicates) in SKILL.md
~L79–94. Three consumers point at it (`build-from-workitem`, `create-spike`,
`review-workitem-pr`). It is unambiguously *not content* — but it is
single-sourced and adjacent to the marker formats it depends on.

**Option A — keep in workitem-templating (recommended):** the detection rules
are the read-side half of the marker *contract*, and the formats they match
live ten lines above. Moving them saves nothing today (no duplication) and
splits marker knowledge across two skills. Cost: the "pure content" claim must
die — but that's Phase T4 regardless.

**Option B — move to `azure-devops` fetch-comments:** detection happens at
read time, on data `fetch-comments` returns; the entity-encoding quirk is a
tracker mechanic, and every consumer already reads through that op. Cost: the
formats and their detection rules land in different skills, and `azure-devops`
(the "how") starts owning comment *semantics* (precedence, canonical-oldest) —
a worse boundary breach than the current one.

- **Done when (either):** three consumer pointers updated consistently; the
  algorithm stated exactly once.

### T3.2 [DECIDE] Verdict semantics (APPROVE / APPROVE WITH NOTES / REQUEST CHANGES)

Definitional mapping in `pr-review-verdict.md`; `review-workitem-pr` Step 4
explicitly says "verdict semantics … are defined there".

**Option A — keep (recommended):** the semantics define what the template's
own words mean — a content contract. Single-sourced, pointer exists, zero
drift risk. After T2.1/T2.2 the section is three clean bullets.

**Option B — move to `review-workitem-pr`:** the semantics drive the
reviewer's *judgment* (which verdict to emit), arguably the "when" layer.
Cost: the enum's definitions leave the file that renders the enum; every
future template edit needs a second file open.

### T3.3 Stub contract — reviewed KEEP, one wording tweak

`spike-resolution.md` owning the stub contract was settled **today**
(skilloptimizing 1.7); re-litigating it is churn. One honest impurity remains:
"no `review-ready` tag" is a tag action (orchestration), not body content.

- **Files:** `workitem-templating/references/spike-resolution.md` (~L12–17).
- **Change:** reword that clause descriptively — "created without the
  `review-ready` tag (tag application is the orchestrators' concern)" — so the
  contract describes the stub's *state*, not an action. Nothing moves.
- **Done when:** the contract text contains no imperative tag instruction.

---

## Phase T4 — An honest charter (the actual root fix)

### T4.1 Stop claiming "Pure content"

After T1–T3 the skill still legitimately holds shared contracts (DoR checklist
+ severities, AC format rules, marker formats [+ detection, if T3.1-A], stub
contract, verdict semantics). The lie isn't the contracts — it's the label.

- **Files:** `workitem-templating/SKILL.md` (frontmatter description + intro
  ~L8–15); `AGENTS.md` Skills-table row (verify, likely already accurate —
  it names the checklist).
- **Change:** description: "Pure content; contains no Azure DevOps calls" →
  "All posted content plus the cross-skill content contracts (AC format, DoR
  checklist, marker formats, stub contract). No tracker calls; no workflow
  procedures — those live in the orchestrators." Intro paragraph updated to
  match. This sentence then becomes the test `pipeline-retro` applies when
  someone next parks a procedure here.
- **Done when:** the description's claims are all true by inspection, and a
  one-line boundary rule exists for future additions.

### T4.2 Meta-instruction hygiene inside template fences

A latent-defect class, not an ownership issue: authoring instructions sit
*inside* fenced template bodies styled identically to posted content — e.g.
`build-plan.md` "Always present. If the critique ran clean, say …" and
`feedback-and-completion.md` "(Omit this section if …)" as `<p><i>…</i></p>`,
which a literal-minded filler posts verbatim. skilloptimizing 1b.10 fixed one
instance (e2e-attestation); the class remains. Pick one convention and sweep:
instructions → `<!-- -->` comments (already the pattern in
`pbi-work-item.md`/`pr-review-verdict.md`), fill-ins → `<placeholder>`,
genuinely-posted footnotes stay `<i>`.

- **Files:** `build-plan.md`, `feedback-and-completion.md`,
  `spike-findings.md`, `pbi-work-item.md` (audit all four).
- **Done when:** every `<i>` block inside a fence reads correctly *if posted
  verbatim*; nothing posted tells the agent what to do.

---

## Explicitly KEEP (reviewed — do not "purify" these away)

- **The DoR checklist, Hard/Soft semantics, verifiability rule, design notes,
  and the ≤15 cap line** — two consumers; the shared "what" layer is the only
  correct home.
- **AC format rules** (`pbi-work-item.md`) — canonical, referenced by DoR-3
  and the plan's traceability convention.
- **Record Block + Refinement-Needed comment templates** — content, stays even
  though the *procedure* that posts the latter moves (T1.1).
- **Marker formats + the routing table + HTML-vs-Markdown rule** — the core of
  the skill.
- **Stub contract in spike-resolution.md** — settled by skilloptimizing 1.7.
- **Branch naming** — a format, not a procedure; the user-handle sanitization
  pointer is already skilloptimizing 3.7 (don't redo it here).
- **e2e-attestation's "(ran in Step 10, posted in Step 14)"** — deliberately
  rewritten in skilloptimizing 1.8; one routing clause, not worth a third pass.
- **build-plan.md revision-footer rules** — content-evolution rules for a body
  this skill owns (unlike T1.2, the consumer count is not one: A2 posts it,
  Branch B revises it, review reads it — and the rule describes the artifact,
  not a branch flow).

## Dependencies / sequencing

- Do T1.1 **before** T4.1 (the charter claim "no workflow procedures" is only
  true after the gate moves).
- skilloptimizing.md Phases 3–4 touch some of the same files
  (`branch-naming.md` 3.7, `pr-title-and-body.md` 4.1/4.2, canonical-phrasing
  3.2/3.3 in `pbi-work-item.md`/`definition-of-ready.md`). Land whichever
  goes first; rebase the other — the edits are disjoint at line level but will
  collide at hunk level in definition-of-ready.md.

## Verification

- [ ] Link check — reuse the walker from skilloptimizing.md Phase 5 verbatim.
- [ ] Ownership grep — each moved rule stated exactly once:
      `grep -rn "ChangedDate" .agents/skills/` → build-from-workitem only;
      `grep -rn "diff revisions"` → create-spike only;
      `grep -rn "closed.*= 4\|byDesign" .agents/skills/` → azure-devops only;
      `grep -rn "never merges"` → review-workitem-pr only.
- [ ] Pointer check — every consumer that pointed at a moved section points at
      its new home (search: `Gate behavior`, `amendment rules`,
      `Detecting markers`).
- [ ] Charter check — every claim in the new SKILL.md description is true by
      inspection of the file list.
- [ ] Word-count delta — expect **net ~0 in the corpus** (this plan moves more
      than it deletes; only T2 and the trims cut, ~40–60 words). A large
      negative delta means something was deleted instead of moved — audit it.

## Suggested commit sequence

1. `refactor(skills): move single-consumer procedures out of workitem-templating` (T1.1–T1.4)
2. `refactor(skills): dedupe thread-status and reviewer-boundary restatements` (T2.1–T2.2)
3. `docs(skills): settle contested contract ownership` (T3, after the two DECIDEs)
4. `docs(skills): honest workitem-templating charter + template-fence hygiene` (T4.1–T4.2)

Each commit message should cite the step numbers from this file.
