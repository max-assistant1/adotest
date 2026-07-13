---
name: create-spike
description: Investigate a plain-language problem description by deeply exploring the codebase, record the findings on an Azure DevOps Spike work item, and iterate on human feedback until a human resolves the spike into PBI stubs or drops it. Stateful - run it repeatedly against the same spike; tags and the findings comment carry the state. Trigger keywords - spike, investigate, explore, research work item, technical investigation, create spike, new spike, resume spike, resolve spike, spike findings, feasibility, codebase exploration.
---

# Create Spike

Investigate a problem, map it to the codebase, and drive the resulting **Spike**
work item through its lifecycle: investigation → findings → human review loop →
human-decided outcome (**PBI stubs** or **drop**).

A **spike** is an exploratory, code-related investigation. The user has a vague
idea — a feature they want, a bug they've noticed, a performance concern — but
hasn't mapped it to code, assessed feasibility, or decided whether it becomes
work. This skill does the mapping and carries the spike to its resolution. The
deliverable is decided by the *findings*, not at invocation: further PBIs, or a
justified "don't do this."

This skill operates as a **stateful workflow** — run it repeatedly against the
same spike. Each invocation inspects the spike's **tags**, **findings comment**,
and discussion history to determine the correct next action. The spike is
self-contained: its findings live in a marked comment on the spike itself (the
analogue of `build-from-workitem`'s plan comment), owned entirely by this skill.

This is an **orchestrator** (the "when"): every ADO call goes through the
`azure-devops` skill, every piece of posted content through the
`workitem-templating` skill (see `AGENTS.md`, "Skills").

## Configuration

Read `ado.config.yml` at the example root — connection details, state tag
names, and marker/token values; every tag or marker name in this skill means
the value configured there (`tags.*` / `markers.*` / `tokens.*`). The
investigation reviewer runs in the **code repo**, which does not contain
`ado.config.yml`, so pass any config-derived values (e.g. `docs_impact_paths`)
to it inline.

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- The project must define a **Spike** work-item type (confirmed via the
  `azure-devops` `detect-process` / `list-work-item-types` op). If it is absent,
  stop and report — do not silently fall back to another type.

## Critical: the Spike Outcome Tags Are Human-Only

The `spike-pbi` and `spike-drop` tags are **human gates**. They signal that a
human has reviewed the findings and decided the spike's outcome. Under **no
circumstances** should this skill or any agent:

- Apply either outcome tag
- Ask the user to let the agent apply one
- Suggest automating their application
- Resolve a spike without one present

The findings comment *recommends* an outcome; the human *decides* it. If no
outcome tag is present, the resolve branch never runs. This is the same rule
class as `build-from-workitem`'s `agent-ready` tag.

## Agent Comment Markers

Two markers identify this skill's comments: the **findings marker**
(`markers.findings` — the single findings comment, edited in place) and the
**spike-conversation marker** (`markers.spike_conversation` — every other
comment). Formats and detection rules are owned by `workitem-templating`
("Comment Markers"); token values live in `ado.config.yml`.

## State Machine Overview

Each invocation follows this decision tree. State is carried by **tags** and
the findings comment, not by inference from prose. (Where the spike sits in
the wider pipeline is owned by `AGENTS.md`, "Workflow Chain".)

```
Invoked with a problem statement (no work-item ID)
  → Branch A: gather the problem statement (ONE clarification round max)
  → Confirm the Spike type exists (absent → STOP and report)
  → Create the Spike stub (description = problem statement), tag `investigating`
  → Deep investigation via principal-engineer-reviewer
  → Post the findings comment (markers.findings, incl. Recommended Outcome)
  → Swap tags: add `review-ready`, remove `investigating`
  → STOP — report URL, key risks, next step (human review)

Invoked with a spike ID → fetch work item + comments, read tags
  │
  ├─ Closed/removed state?
  │   → Report and STOP (resolved spikes are not reopened by agents)
  │
  ├─ `investigating` tag present, or no findings comment?
  │   → Branch A′: resume — re-run the investigation from the stub's problem
  │     statement (or just repair tags if findings already exist) → STOP
  │
  ├─ Findings exist + new human comments since the last agent activity?
  │   → Branch B: answer from the findings, or run ONE delta-scoped
  │     follow-up investigation; amend the findings comment in place;
  │     post response comments → STOP
  │
  ├─ `spike-pbi` tag present (HUMAN-ONLY)?
  │   → Branch C: create PBI stub(s) from the findings, link provenance,
  │     post the resolution comment, close the spike → STOP
  │
  ├─ `spike-drop` tag present (HUMAN-ONLY)?
  │   → Branch C: post the drop resolution comment, close the spike → STOP
  │
  └─ Findings posted + nothing new + no outcome tag?
      → Report: "Findings posted and awaiting review. No new comments to
        address." → STOP
```

Both outcome tags present is a conflict: report it and stop — a human must
remove one. As in `build-from-workitem`, feedback (Branch B) runs **before**
resolution (Branch C): unanswered comments may be the reason the human's
decision would change.

## Step 1: Determine the Invocation Mode

- **A problem statement** (no ID) → Branch A. Extract **what** they want,
  **why**, and any **constraints**. *Clarification policy — one round max*: ask
  only if the problem is too vague to know which area of the codebase to
  investigate ("make things faster" — which component?); if the area is
  identifiable, start investigating.
- **A spike ID** (e.g. `#42` or `42`) → strip any leading `#`, fetch via the
  `azure-devops` `fetch-work-item` op, and confirm it is a **Spike** (or a
  buildable-unit type tagged `spike`). If it is in a closed/removed state,
  report and stop.

## Step 2: Fetch and Classify Comments (ID mode)

Fetch the discussion via the `azure-devops` `fetch-comments` op. Classify each
comment per `workitem-templating` "Detecting markers": **findings comment**
(`markers.findings`), **agent comment** (`markers.spike_conversation`), **human
comment** (matches no configured marker). Record the findings comment's `id`
(needed to edit it in place) and its `modifiedDate`.

## Step 3: Determine Action

Using the state machine above, decide based on:

1. Whether a findings comment exists (and whether `investigating` is present).
2. Whether any human comment is newer than the last agent activity (findings
   `modifiedDate` or the newest spike-conversation comment's `createdDate`).
3. Which tags are present (`investigating`, `review-ready`, `spike-pbi`,
   `spike-drop`).

Follow the appropriate branch below.

## Branch Routing

Once Step 3 selects a branch, open its reference for the full procedure — don't
load them all.

| When you're… | Branch | Reference |
| --- | --- | --- |
| Starting a new spike, or resuming one still tagged `investigating` | **Branch A / A′: Investigate** (stub → investigation → findings) | [references/investigate.md](references/investigate.md) |
| Responding to human feedback newer than the last agent activity | **Branch B: Respond to Feedback** | [references/feedback.md](references/feedback.md) |
| Resolving (a human applied `spike-pbi` or `spike-drop`) | **Branch C: Resolve** | [references/resolve.md](references/resolve.md) |
| Wanting worked end-to-end examples of any run | **Example Usage** | [references/examples.md](references/examples.md) |

## Design Principles

1. **The findings comment is the single findings artifact.** Posted once,
   edited in place, self-contained. The description stays the problem
   statement; nothing decided in chat exists unless it is written into the
   findings comment.
2. **Do NOT create an implementation plan.** The spike identifies the problem
   space and proposes a direction; planning is `build-from-workitem`'s job.
   Likewise the PBI stubs carry no acceptance criteria — writing ACs is
   `refine-workitem`'s job.
3. **Recommend, never decide.** Every findings comment ends with a Recommended
   Outcome; only a human outcome tag makes it real.
4. **One round of clarification, one follow-up investigation per feedback
   round.** Investigation cost is bounded; depth comes from iteration with the
   human, not unbounded autonomous digging.
5. **"Drop" is a first-class outcome.** A spike that concludes "don't build
   this" and records why is a success, not a failure — close it with the
   reasoning preserved.
