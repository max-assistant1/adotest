---
name: refine-workitem
description: Turn a reviewed Spike into a buildable PBI with testable acceptance criteria and child Tasks. Runs one structured interrogation round with the human to pin down edge cases, error behavior, scope boundaries, and terms, then creates the buildable unit only when it passes the Definition of Ready. Prequel to build-from-workitem; sequel to create-spike. Trigger keywords - refine work item, refine spike, backlog refinement, groom work item, create PBI, acceptance criteria, definition of ready, make buildable, refine backlog item.
---

# Refine Work Item

Turn a reviewed **Spike** into the **buildable unit** (`Product Backlog Item` /
`User Story` / `Issue`) with testable acceptance criteria and child Tasks —
ready for `build-from-workitem`.

This skill owns the previously unowned hop in the provenance chain:

```
Spike (investigation) ──refine-workitem──▶ buildable unit + child Tasks ──build-from-workitem──▶ PR
```

It is an **orchestrator** (the "when"). It delegates every ADO call to the
`azure-devops` skill and every piece of content to the `workitem-templating`
skill:

- **`azure-devops`** — fetch the spike, detect the process/types, create the
  PBI and Tasks, link parent/child + provenance relations, add the state tag,
  report URLs.
- **`workitem-templating`** — the **PBI work-item body** (AC format, Task body)
  and the **Definition of Ready** checklist/record block.

## Configuration

Read `ado.config.yml` at the example root: connection details and the state
tag names (`tags.*`). The only tag this skill applies is `review_ready`.

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- A Spike work item that a human has reviewed. Running this skill against a
  spike **is** the human's signal that its findings are accepted — do not
  additionally ask for confirmation of the spike itself.

## Core principle: this skill interrogates the human

`create-spike` maps a vague idea to the *codebase*; this skill maps it to
*decided behavior*. A good refinement is a decision-extraction exercise: the
agent drafts acceptance criteria from the spike, finds the blanks (edge cases,
error behavior, scope boundaries, ambiguous terms), and asks the human to fill
exactly those blanks — **one structured round**. The output must pass the
**Definition of Ready** (`workitem-templating`
[definition-of-ready.md](../workitem-templating/references/definition-of-ready.md));
a PBI that fails a Hard item is never created.

## Workflow Overview

```
User provides a Spike ID (or, fallback, a plain-language description)
  │
  ├─ Step 1: Fetch the spike; extract behavior decisions already made
  │
  ├─ Step 2: Draft — candidate ACs, non-goals, constraints, Task slices
  │
  ├─ Step 3: Interrogation round (ONE round, batched questions)
  │   └─ references/interrogation.md
  │
  ├─ Step 4: Author + self-check against the Definition of Ready
  │   └─ Hard failure → resolve with the human, do NOT create yet
  │
  ├─ Step 5: Create the buildable unit + child Tasks; link hierarchy +
  │   provenance; tag review-ready
  │
  └─ Step 6: Report URLs and next steps
```

## Step 1: Fetch the Spike

The user provides a work-item ID. Strip any leading `#`, fetch via the
`azure-devops` `fetch-work-item` op. Confirm it is a spike (type `Spike`, or a
buildable-unit type tagged `spike`) and not closed/removed — otherwise report
and stop. Read the description carefully; the **What Would Need to Change**,
**Proposed Approach**, **Risks & Open Questions**, and **Test Considerations**
sections are the raw material for ACs and Task slices.

**Fallback — no spike.** The user may give a plain-language description
directly. Proceed, but say explicitly that skipping the spike loses the
codebase investigation, and recommend `create-spike` first for anything
non-trivial. The interrogation round then carries more weight — expect more
blanks.

## Step 2: Draft

Before asking the human anything, draft privately:

1. **Candidate ACs** in the standard format (`workitem-templating`
   [pbi-work-item.md](../workitem-templating/references/pbi-work-item.md)):
   scenario ACs for behavior, rule ACs for invariants, `[edge]`/`[error]` tags.
2. **Candidate non-goals** — everything the spike flagged as adjacent but out
   of scope, plus anything the proposed approach deliberately doesn't handle.
3. **Constraints** — compatibility/perf/security notes from the spike.
4. **Task slices** — independently implementable, independently testable
   slices, each covering ≥ 1 AC (see the Task body format and slice invariant
   in `pbi-work-item.md`).

Then audit the draft against the **DoR** and mark every blank: an `[edge]` or
`[error]` AC you had to invent, a term with two readings, a scope boundary the
spike left open. Those blanks — not open-ended questions — are what Step 3 asks
about.

## Step 3: Interrogation Round

Run **one** structured, batched question round with the human. The full
question-derivation spec, batching rules, and how to fold answers back into the
draft live in **[references/interrogation.md](references/interrogation.md)**.

Hard rules:

- One round. Follow-ups are allowed only when an answer directly contradicts
  the spike or another answer.
- Every question must map to a specific DoR item or a specific blank AC field.
  No "anything else I should know?".
- Offer a recommended default with each question where one exists — the human
  should be able to answer with picks, not essays.

## Step 4: Author and Self-Check (authoring-time DoR)

Fill the **PBI work-item body** and **child Task bodies** from
`workitem-templating` with the decided content. Run the **Definition of Ready**
checklist:

- **All Hard items pass** → append the **Record Block** (from
  `definition-of-ready.md`) to the PBI body and proceed to Step 5.
- **Any Hard item still fails** → do **not** create the PBI. Tell the human
  which DoR items fail and exactly what decision is missing; resolve and
  re-check. (This is the one place in the pipeline where blocking on the human
  is the correct behavior — refinement *is* the conversation.)

## Step 5: Create the Work Items

All via the `azure-devops` skill:

1. **Detect the buildable-unit type** — `detect-process` /
   `list-work-item-types` (Scrum → `Product Backlog Item`, Agile →
   `User Story`, Basic → `Issue`). Never hardcode.
2. **Create the buildable unit** — `create-work-item` with the HTML PBI body.
   Title in conventional-commit format: `<type>: <concise description>`
   (`<type>` from the spike's Scope Assessment). Set the `review-ready` tag at
   creation. Do **not** apply `agent-ready` (human-only) or `triage-needed`.
3. **Create each child Task** — `create-work-item --type Task` with the Task
   body, then `link-work-items` (relation `parent`, pointing at the buildable
   unit). Verify the links via `list-child-work-items`, not the add command's
   return value (known gotcha).
4. **Provenance links** — `link-work-items` (relation `related`) from the
   buildable unit to the Spike; to the parent Feature too if one exists.

A trivially small unit may be created **single-slice** (no child Tasks) — then
the PBI body must say so explicitly (DoR-9).

## Step 6: Report

Report via the `azure-devops` `report-urls` op:

- The buildable unit's web URL (clickable) and the child Task IDs.
- A 2–3 sentence summary: what was decided in refinement (the answers that
  became ACs/non-goals), not a restatement of the spike.
- Next step:

> Review the PBI. When you're satisfied, run `build-from-workitem` on it — the
> plan will be generated against these acceptance criteria, and building still
> requires a human to apply the `agent-ready` tag.

## Design Principles

1. **Decisions in, ambiguity out.** Every question asked must convert directly
   into an AC, a non-goal, or a defined term in the PBI body. If an answer
   doesn't change the artifact, the question was noise.
2. **Never create below the bar.** A PBI failing a Hard DoR item is not created
   — there is no "create it now, refine it later"; that recreates the unowned
   hop this skill exists to close.
3. **The PBI must stand alone.** `build-from-workitem`'s DoR gate re-checks it
   from the body text only; anything agreed in conversation but not written
   into the description does not exist.
4. **Don't re-investigate.** The spike owns the codebase mapping. This skill
   reads it; it does not launch its own code exploration (at most, spot-check a
   file to phrase an AC precisely).
