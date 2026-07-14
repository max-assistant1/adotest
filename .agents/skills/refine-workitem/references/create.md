# Refine Work Item — Step 5: Create the Work Items

> Opened from [SKILL.md](../SKILL.md) Step 5. This file **owns** the op
> sequence for turning one authored unit (Step 4's output) into work items.
> Every call goes through the `azure-devops` skill.

## Per-unit timing (the death/resume rule)

Steps 4–5 run **per unit, immediately after that unit's interrogation round**
— never batched at the end of a multi-unit session. That timing is the
session's resume mechanism: if the session dies after unit 1 of 3, unit 1 is
complete and `review-ready`, the remaining units are still stubs safely
blocked by the DoR gate, and a re-run against the remaining IDs starts clean
(re-passing an already-completed ID is caught by SKILL.md Step 1's
already-refined guard). Refinement stays stateless — no tags or markers track
session progress. (The refinement-summary comment, item 5 below, is a decision
*record*, not state: nothing reads it to decide a next action.)

## The op sequence

1. **Detect the buildable-unit type** — the `detect-process` /
   `list-work-item-types` ops own the process → type mapping. Never hardcode.
   Once per session, not per unit.
2. **Fill or create the buildable unit:**
   - **Stub or human-PBI input** (the normal path): do **not** create a new
     item — fill it in place with the completed PBI body (`update-work-item`)
     and add the `review-ready` tag (`add-tag`). Its title and any provenance
     links already exist; retitle only if the title is not in
     conventional-commit format (`<type>: <concise description>`, `<type>` ∈
     config `commit_types`).
   - **Split (Step 2a):** the first partition is the input unit **narrowed in
     place** — the same fill semantics, with body *and title* updated to the
     first partition's scope ([split.md](split.md) owns the sibling stubs and
     optional container).
   - **Plain-language fallback** (no existing item): `create-work-item` with
     the HTML PBI body and a conventional-commit title; set `review-ready` at
     creation.

   In every variant: do **not** apply `agent-ready` (human-only — restated
   deliberately; owner: `build-from-workitem`) or `triage-needed`.
3. **Create each child Task** — `create-work-item --type Task` with the Task
   body, then `link-work-items` (relation `parent`, pointing at the buildable
   unit). Verify the links via `list-child-work-items`, not the add command's
   return value (known gotcha). **On a re-refinement** (authorized by
   SKILL.md Step 1's already-refined guard): reconcile with the unit's
   existing children instead of creating blind — update a Task whose slice
   persists (`update-work-item`), create only genuinely new slices, and list
   any existing Task the new slicing no longer covers for the human to close
   (never close or delete work items yourself).
4. **Provenance links** — `link-work-items` (relation `related`) from the
   buildable unit to the originating spike, and parent it under the Feature if
   one exists (including a container created by a Step 2a split). For a
   stub-fill, the `related` link already exists — a no-op. A human-authored
   PBI with no spike has no `related` link to make.
5. **Post the refinement summary** — the `workitem-templating`
   **Refinement Summary** comment
   ([refinement-summary.md](../../workitem-templating/references/refinement-summary.md),
   HTML, `markers.refinement_summary`), posted via the `azure-devops`
   `add-comment` op. It records the unit's round: every question asked (with
   the options offered and the answer), every recommended default accepted
   without a question — both slot-losers and critique findings resolved as
   defaults — and any shared-preamble answers folded into this unit. This is
   the durable rationale record `pipeline-retro` uses to trace a
   refinement-stage decision; the PBI body carries the *outcomes* and must
   still stand alone (SKILL.md Design Principle 3). On a re-refinement, post a
   **new** summary — never edit the previous one (multiple-comment semantics:
   `workitem-templating` "Comment Markers").

A trivially small unit may be created **single-slice** (no child Tasks) — then
the PBI body must say so explicitly (DoR-9).

## Delegating the write batch

Items 3–4 (and a Step 2a split's container + sibling stubs) are a pure write
batch — prefer the `ado-ops` sub-agent per the `azure-devops` skill's
*Delegated batch writes* section (mechanism, thresholds, and partial-failure
recovery live there). Item 1 stays inline — its output drives this skill's own
decisions. Item 2's fill variant is an update to an existing item plus an
`add-tag`, neither of which the ado-ops manifest expresses — run it inline and
delegate only items 3–4. Item 5 also stays inline: comments are not in the
ado-ops manifest, and the summary's content comes from this session's round.
Likewise on a re-refinement: the reconcile's Task
updates run inline; delegate only the creates. Fold the returned IDs into
Step 6.

## The slicing contract

The child Tasks are **provisional until plan approval** — why refinement
slices from a snapshot and who may adjust the Tasks, when, and how are owned
by `build-from-workitem`'s *Child-Task Contract* section; do not treat a
later Task adjustment as a refinement failure.
