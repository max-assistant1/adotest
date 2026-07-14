> **Global context (from [SKILL.md](../SKILL.md)).** This is **Branch A** of the
> `build-from-workitem` orchestrator; the state machine and Steps 1–3 live in
> SKILL.md. The plan comment is HTML and carries the plan marker
> (`markers.plan` — format owned by `workitem-templating`).

## Branch A: Generate the Plan

If no plan comment exists, run the Definition-of-Ready gate, then generate one.

### A0: Definition-of-Ready Gate

Before any planning, validate the work item against the **Definition of Ready**
(`workitem-templating`
[definition-of-ready.md](../../workitem-templating/references/definition-of-ready.md)
— the single source of truth for the checklist, the Hard/Soft semantics, the
waiver token's definition, and both templates the gate uses). Gate procedure:

1. Evaluate every checklist item against the current PBI description + child
   Tasks.
2. **All Hard items pass** → proceed to A1. Note any Soft failures for the
   plan's **Reviewed Risks** section.
3. **Any Hard item fails** → post the **Refinement-Needed comment** (template
   in definition-of-ready.md) listing each failing ID with the *specific* gap
   (quote the missing/vague text, don't just cite the rule), then **stop**.
   Do not add or change any tag.
4. **Idempotency on re-runs:** before posting, check whether the newest agent
   comment is already a Refinement-Needed comment (contains the
   `tokens.refinement_needed` value from config) citing the **same failing DoR
   IDs as this evaluation**. If so, report to the user without posting a
   duplicate. Do **not** condition on `System.ChangedDate`: posting the gate
   comment itself revs the work item (`ChangedDate` equals the comment's
   `createdDate` exactly), and tag/state edits also rev it without touching
   the description — a date check posts a duplicate on every re-run. The gate
   re-evaluates the DoR from the *current* description anyway, so
   same-failing-IDs is the sufficient test.

**Waiver mechanics:** if a human comment contains the `tokens.dor_waiver`
value (the token's definition and the human-only rule are owned by
definition-of-ready.md), the gate proceeds despite Hard failures, but must
record in the plan's Reviewed Risks section:
`DoR waived by human comment — failing items: <IDs>`.

This gate protects the pipeline even when a PBI was hand-written and never went
through `refine-workitem`. Never plan against a vague PBI.

### A1: Analyze the Work Item with Principal Engineer Reviewer

Pass the work item title, description, tags, type, **its child Tasks (id + title +
description, from Step 1)**, and the **spike-context block** to the
`principal-engineer-reviewer` sub-agent (Agent tool,
`subagent_type="principal-engineer-reviewer"`). The spike-context block —
sections quoted, advisory framing, and the no-spike wording are owned by
`workitem-templating`
[spike-context.md](../../workitem-templating/references/spike-context.md) —
is composed by this step: follow the work item's `related` link (or its
`Refined from Spike #<id>` footer) to the originating spike, detect its
findings comment per `workitem-templating` "Detecting markers", and quote the
block's sections from it. It carries the spike's human decisions and the
plan's starting code references; the reviewer re-verifies everything against
the live code. The reviewer runs in the **code
repo**, which does not contain `ado.config.yml` — so also pass the resolved
`docs_impact_paths` and `verify.*` values inline (this skill has already read the
config); do not expect the reviewer to find the config in the code tree.
Instruct the reviewer to:

1. Read the description thoroughly and identify what must change in the codebase.
2. Map the requirements to existing code — read the relevant source files.
2a. **Map the implementation steps onto the child Tasks** — ideally one step per
    Task, in Task order. This step is where the slice invariant (independently
    implementable, independently testable) first meets real code (contract:
    SKILL.md, "The Child-Task Contract").
    Record every mismatch as an entry in the plan's **Proposed Task Changes**
    section (template in `workitem-templating` `build-plan.md`): a needed change
    with no Task → `add`, a Task whose slice boundary is wrong → `edit #<id>`, a
    Task with no corresponding change → `remove #<id>`. If the slicing survives
    contact with the code, the section's single entry is
    `Task decomposition confirmed against code.` — never omit it, so a reader can
    distinguish "confirmed" from "never checked".
    **Scope guard — re-split is not a Task change.** If the mismatch is really
    that the work item carries more than one buildable unit (the plan-time
    analogue of `refine-workitem` Step 2a's split heuristics), do not propose
    Task changes for it: post the **Refinement-Needed comment** (as in A0,
    citing DoR-13) and **stop** — the re-split belongs to `refine-workitem`.
    Reconciliation edits slices; it never restructures the backlog.
3. Determine the **work-item type** for the branch/commit prefix — one of
   the config `commit_types` values.
4. Propose the minimal set of changes that satisfies the requirements.
5. Sequence the work so each step is independently testable, and name the
   files each step touches — they fill the plan template's per-step `files:`
   pointers and become the implementer's localization pointers (references
   the build resolves against live code, not pasted content).
6. Identify the tests needed (unit, integration, e2e) and where they live.
7. Assess **complexity** — advisory context for the human reader only; it does
   **not** drive the A1a critique-skip decision (that is computed mechanically,
   see A1a):
   - **Low**: Isolated change, < 3 files, clear path forward.
   - **Medium**: Multiple files/components, some design decisions, well-scoped.
   - **High**: Cross-cutting changes, architectural decisions needed,
     significant unknowns.
8. Call out risks, unknowns, and decisions that need stakeholder input.
9. Assess **documentation impact** — if the change touches any path in
   `docs_impact_paths` (from `ado.config.yml`), the plan must include a docs
   update.
10. **Build the AC-Traceability mapping** — one row per acceptance criterion in
    the work item: `AC-n → implementation step → named test(s)` (test-name
    convention `test_<slug>__ac<n>`, from the `workitem-templating` PBI
    template). An AC with no row means the plan is not complete — revise the
    steps or Task decomposition until every AC is covered. If the item has no
    standard-format ACs (possible only under a DoR waiver), derive
    provisional ACs from the description, mark them `provisional`, and flag
    that in Reviewed Risks.

### A1a: Adversarial Plan Critique

Before posting, red-team the draft plan with a **fresh** reviewer instance —
a second `principal-engineer-reviewer` Task call that receives the work item,
the draft plan, the AC-Traceability table, and the same **spike-context
block** A1 received (contract in `workitem-templating`
[spike-context.md](../../workitem-templating/references/spike-context.md)),
but none of the planning conversation. Instruct it to attack, not summarize:

1. Which AC could pass its named test while still violating the human's intent?
2. Which edge cases, failure modes, or interactions does the plan not reach?
3. Where does the step sequencing hide coupling (a step that can't actually be
   verified independently)?
4. What would make this change hard to roll back or partially land?
5. Which spike decision — the proposed approach, or an alternative the
   findings set aside — does the plan contradict or reverse without declaring
   it in Risks & Open Questions? (Skip when no spike-context block exists.)

Disposition of findings: anything that changes the work → **amend the plan**
(steps, scope, test plan, traceability) before posting; anything worth human
awareness but not action → the plan's **Reviewed Risks** section, attributed
`(critique)`. If the critique finds nothing, Reviewed Risks must say so
explicitly — `Adversarial critique ran; no findings.` — so a reader can
distinguish "clean" from "skipped".

**Cost rule (mechanical — computed by the orchestrator from the draft plan
artifact, never taken from the reviewer's self-graded rating):** skip A1a only
when **all four** checks pass:

1. **File count** — the files named in the plan's scope/implementation steps
   number **fewer than 3**. Count them yourself from the plan text; do not
   accept the reviewer's summary count.
2. **No open questions** — the plan's Reviewed Risks (and any risks/unknowns
   prose) contains **no stakeholder question or unresolved decision** (no item
   phrased as a question, marked "needs stakeholder input", or deferring a
   probe/decision) **and no declared departure** from the spike's proposed
   approach — a plan that reverses a spike decision always gets critiqued.
3. **Coverage traced** — every `[edge]` and `[error]` AC on the work item has
   a row in the AC-Traceability table.
4. **Slicing confirmed** — the plan's Proposed Task Changes section reads
   `Task decomposition confirmed against code.` A plan that re-slices deviates
   from the human-reviewed contract slicing and always gets critiqued.

If any check fails, or cannot be evaluated from the plan text, **run the
critique**. The reviewer's Complexity/Confidence self-rating is advisory
context only — a plan that rates itself Low while failing a check above still
gets critiqued. When skipped, Reviewed Risks records
`Adversarial critique skipped (mechanical: <n> files, no open questions,
edge/error ACs traced, slicing confirmed).` Never skip it under a DoR waiver.

### A2: Post the Plan Comment

Using the `workitem-templating` skill's **Build-Plan Comment** template, fill in
the reviewer's findings — including the **AC Traceability** table (A1 step 10),
the **Proposed Task Changes** section (A1 step 2a — always present, even if only
to confirm the slicing), the **Reviewed Risks** section (A0 Soft failures +
A1a findings), and the Provenance section's **planned-against rev** (the
`System.Rev` from the Step 1 fetch — the description this plan was built
from; the build's staleness gate anchors on it, build.md Step 3a) — and post
it via the `azure-devops` skill's `add-comment` op. This is the canonical plan
comment, edited in place as the plan evolves.

### A3: Add the `plan-ready` Tag

Add `plan-ready` — the plan now awaits human review. If the unit still
carries `review-ready` (applied by `refine-workitem`; it meant the *PBI*
awaited review), remove it in the same update: the plan supersedes it, and
the board should show exactly one awaiting-review state, so a human can tell
which review is owed. Removal requires the REST `op: replace` path —
add-vs-remove mechanics are owned by the `azure-devops` skill (`add-tag` /
`remove-tag` ops); re-read fresh tags first and preserve everything else.

Report to the user that the plan has been posted and is awaiting review. Stop.
