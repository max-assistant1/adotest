---
name: refine-workitem
description: Turn a reviewed Spike or a spike-produced PBI stub into a buildable PBI with testable acceptance criteria and child Tasks. Runs one structured interrogation round with the human to pin down edge cases, error behavior, scope boundaries, and terms, then creates the buildable unit only when it passes the Definition of Ready. Prequel to build-from-workitem; sequel to create-spike. Trigger keywords - refine work item, refine spike, refine stub, backlog refinement, groom work item, create PBI, acceptance criteria, definition of ready, make buildable, refine backlog item.
---

# Refine Work Item

Turn a reviewed **Spike** — or a spike-produced **PBI stub** — into the
**buildable unit** (`Product Backlog Item` / `User Story` / `Issue`) with
testable acceptance criteria and child Tasks — ready for
`build-from-workitem`.

This skill owns the previously unowned hop in the provenance chain:

```
Spike ──create-spike resolve──▶ PBI stub ──refine-workitem──▶ buildable unit + child Tasks ──build-from-workitem──▶ PR
```

It is an **orchestrator** (the "when"): every ADO call goes through the
`azure-devops` skill, every piece of posted content through the
`workitem-templating` skill (see `AGENTS.md`, "Skills").

## Configuration

Read `ado.config.yml` at the example root — connection details, state tag
names, and marker/token values; every tag or marker name in this skill means
the value configured there (`tags.*` / `markers.*` / `tokens.*`). The only tag
this skill applies is `review-ready` (`tags.review_ready`).

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- A Spike work item that a human has reviewed, or a PBI stub a human created
  via `create-spike`'s resolve branch. Running this skill against either
  **is** the human's signal that the findings are accepted — do not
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
User provides a Spike or PBI-stub ID (or, fallback, a plain-language description)
  │
  ├─ Step 1: Fetch the input item; extract behavior decisions already made
  │
  ├─ Step 2: Draft — candidate ACs, non-goals, constraints, Task slices
  │
  ├─ Step 2a: Right-size check — split an oversized spike
  │   (container Feature/Epic + refine first PBI, siblings as stubs)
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

## Step 1: Fetch the Input Item

The user provides a work-item ID. Strip any leading `#`, fetch via the
`azure-devops` `fetch-work-item` op, and confirm the item itself is not
closed/removed — otherwise report and stop. Two accepted inputs:

- **A Spike** (type `Spike`, or a buildable-unit type tagged `spike`). The
  investigation lives in the spike's **findings comment** (`markers.findings`
  — fetch the comments, not just the description; the description holds only
  the problem statement).
- **A PBI stub** produced by `create-spike`'s resolve branch or a Step 2a
  split: a buildable unit whose body is story + non-goals only, linked
  `related` to its originating spike. Follow that provenance link to the
  spike and read its findings comment — the *spike* being closed is expected
  (resolve closes it); only the stub itself must be open. The stub's story
  bounds this refinement's scope, and its non-goals (including sibling stubs'
  scopes) carry into the PBI unchanged.

In both cases read the findings carefully; the **What Would Need to Change**,
**Proposed Approach**, **Risks & Open Questions**, and **Test Considerations**
sections are the raw material for ACs and Task slices. A stub with no
`related` spike, or a spike with no findings comment, gets the fallback
treatment below.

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

## Step 2a: Right-Size Check (split oversized spikes)

A spike is not guaranteed to fit one PBI. The size caps are owned by **DoR-13**
(`workitem-templating`
[definition-of-ready.md](../workitem-templating/references/definition-of-ready.md));
this step applies them at authoring time, before the interrogation round.
Check the **split heuristics** — any one firing means the spike is carrying
more than one buildable unit:

- The one-sentence story needs an **"and" joining two capabilities**.
- The draft exceeds a **DoR-13 cap** (AC count or Task-slice count — the
  numbers live only there).
- The blanks form **more than one independent decision-set** (answers to one
  set don't constrain the other) — the single batched round in Step 3 cannot
  honestly cover two sets.

**No heuristic fires** → proceed to Step 3 as one PBI (the normal path).

**Any heuristic fires** → follow the split procedure in
**[references/split.md](references/split.md)** (propose the partition, create
the container, refine the first partition, stub the siblings), then continue
with Steps 3–6 for the first partition only.

## Step 3: Interrogation Round

Run **one** structured, batched question round with the human. The round's
rules — question derivation, batching and format, the follow-up policy, and
how answers fold back into the draft — are owned by
**[references/interrogation.md](references/interrogation.md)**; open it now
and follow it.

One orchestration constraint lives here: on a split (Step 2a), the round
covers **only the first partition's** decision-set — sibling stubs get their
own round when they are refined.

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

1. **Detect the buildable-unit type** — the `detect-process` /
   `list-work-item-types` ops own the process → type mapping. Never hardcode.
2. **Create the buildable unit** — `create-work-item` with the HTML PBI body.
   Title in conventional-commit format: `<type>: <concise description>`
   (`<type>` ∈ config `commit_types`, taken from the spike's Scope
   Assessment). Set the `review-ready` tag at creation. Do **not** apply
   `agent-ready` (human-only — restated deliberately; owner:
   `build-from-workitem`) or `triage-needed`.
   **Stub input (Step 1):** do not create a new item — fill the stub in place
   with the completed PBI body (`az boards work-item update --description`,
   run through the `azure-devops` skill) and add the `review-ready` tag; its
   title and `related` spike link already exist, so item 4's spike link is a
   no-op.
3. **Create each child Task** — `create-work-item --type Task` with the Task
   body, then `link-work-items` (relation `parent`, pointing at the buildable
   unit). Verify the links via `list-child-work-items`, not the add command's
   return value (known gotcha).
4. **Provenance links** — `link-work-items` (relation `related`) from the
   buildable unit to the Spike; parent it under the Feature if one exists
   (including a container created by a Step 2a split).

A trivially small unit may be created **single-slice** (no child Tasks) — then
the PBI body must say so explicitly (DoR-9).

**Delegating this step.** Items 2–4 (and a Step 2a split's container + stubs)
are a pure write batch — prefer the `ado-ops` sub-agent per the `azure-devops`
skill's *Delegated batch writes* section (mechanism, thresholds, and
partial-failure recovery live there). Item 1 (`detect-process`) stays inline —
its output drives this skill's own decisions. Fold the returned IDs into
Step 6.

The child Tasks are the **contract slicing** — by AC, from the spike's snapshot
of the code — and are **provisional until plan approval**. That contract (who
may adjust them, when, and how) is owned by `build-from-workitem`'s
*Child-Task Contract* section; do not treat a later Task adjustment as a
refinement failure.

## Step 6: Report

Report via the `azure-devops` `report-urls` op:

- The buildable unit's web URL (clickable) and the child Task IDs.
- On a split: the container's URL and the sibling stub IDs, with a reminder
  that each stub needs its own `refine-workitem` run before it can build.
- A 2–3 sentence summary: what was decided in refinement (the answers that
  became ACs/non-goals), not a restatement of the spike.
- Next step:

> Review the PBI. When you're satisfied, run `build-from-workitem` on it —
> building still requires a human to apply the `agent-ready` tag. (The full
> chain is in `AGENTS.md`, "Workflow Chain".)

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
