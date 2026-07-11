---
name: create-spike
description: Investigate a plain-language problem description by deeply exploring the codebase, then create a structured Azure DevOps work item (type Spike) with technical findings. Prequel to refine-workitem, which turns the reviewed spike into a buildable PBI — maps vague ideas to concrete, buildable work items. Trigger keywords - spike, investigate, explore, research work item, technical investigation, create spike, new spike, feasibility, codebase exploration.
---

# Create Spike

Investigate a problem, map it to the codebase, and produce a structured Azure
DevOps **work item** ready for `refine-workitem` (which turns the reviewed
spike into the buildable PBI that `build-from-workitem` implements).

A **spike** is an exploratory investigation. The user has a vague idea — a
feature they want, a bug they've noticed, a performance concern — but hasn't
mapped it to code, assessed feasibility, or structured it as a buildable work
item. This skill does that mapping and records it as a work item of type
**Spike**.

This is an **orchestrator** (the "when"). It delegates every ADO call to the
`azure-devops` skill and the work-item body to the `workitem-templating` skill:

- **`azure-devops`** — detect the process/types, create the work item, add the
  state tag, and report the work-item URL. It is the only skill that runs `az`.
- **`workitem-templating`** — the **Spike work-item body** (HTML description).

## Configuration

Read `ado.config.yml` at the example root. It provides the connection details
and the state **tag** names. Everywhere this skill says a tag name (e.g.
`review-ready`), it means the value configured under `tags.*`. The reviewer runs
in the **code repo**, which does not contain `ado.config.yml`, so this skill
reads `docs_impact_paths` from config and passes it to the reviewer inline.

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- The project must define a **Spike** work-item type (confirmed via the
  `azure-devops` `detect-process` / `list-work-item-types` op). If it is absent,
  stop and report — do not silently fall back to another type.

## Global rules (restated so this file stands alone)

- **The work-item description is HTML**, not Markdown (same as work-item
  comments). The body comes from `workitem-templating` as HTML.
- **Detect the type; never hardcode it.** Confirm `Spike` exists via
  `list-work-item-types` before creating.
- **Pass `--detect false`** on every `az boards` / `az repos` command (the
  `azure-devops` ops already do).
- **Everything goes in the work-item description.** Do **not** post a follow-up
  comment — the description carries both the stakeholder summary and the full
  technical investigation.

## Workflow Overview

```
User describes a problem
  │
  ├─ Step 1: Gather the problem statement
  │   └─ Ask ONE round of clarifying questions only if genuinely needed
  │
  ├─ Step 2: Deep codebase investigation via principal-engineer-reviewer
  │   └─ Map the problem to code, assess feasibility, identify risks
  │       → references/investigation.md
  │
  ├─ Step 3: Confirm the Spike type + determine the tag
  │   └─ azure-devops detect-process; tag = review-ready
  │
  ├─ Step 4: Create the Spike work item (HTML body, no follow-up comment)
  │   └─ azure-devops create-work-item + add-tag; body from workitem-templating
  │
  └─ Step 5: Report to the user with the work-item URL and next steps
```

## Step 1: Gather the Problem Statement

The user provides a problem description — a feature idea, a bug report, a
performance concern, or a refactoring goal. Extract:

1. **What** they want (the desired outcome or observed problem)
2. **Why** they want it (motivation, use case, or trigger)
3. **Constraints** they've mentioned (backwards compatibility, perf targets, …)

**Clarification policy — one round max.** If the problem is too vague to know
*which area of the codebase* to investigate, ask **one** round of clarifying
questions; do not over-interrogate. Ask when the ask is "make things faster"
(which component?) or "fix the networking" (what behavior is wrong?). Do **not**
ask when the area is already identifiable (e.g. "the retry logic in the HTTP
client is too aggressive") — start investigating.

## Step 2: Deep Codebase Investigation

The core of the skill. Use the Agent tool with the `principal-engineer-reviewer`
sub-agent to perform a thorough investigation that maps the problem to code,
assesses feasibility, and surfaces risks. The full reviewer-prompt spec (what to
instruct it to return, what makes a good prompt, and what to do with the
results) lives in **[references/investigation.md](references/investigation.md)**.

## Step 3: Confirm the Type and Determine the Tag

- Confirm the **Spike** type exists via the `azure-devops` `detect-process` /
  `list-work-item-types` op. Absent → stop and report.
- The only tag applied is **`review-ready`** (from `ado.config.yml`) — the spike
  is ready for human review on creation. **Do not** apply `agent-ready` (the
  human-only build gate) or `triage-needed`. There is no area-tag taxonomy in
  `ado.config.yml`, so no area tags are applied.

## Step 4: Create the Spike Work Item

Render the **Spike work-item body** from `workitem-templating`
([spike-work-item.md](../workitem-templating/references/spike-work-item.md)) as
the HTML description, then create the item via the `azure-devops`
`create-work-item` op with `--type Spike` and the `review-ready` tag, and add the
tag via `add-tag` if not set at creation. The **title** follows conventional
commit format: `<type>: <concise description>` where `<type>` is one of
`feat|fix|refactor|chore|perf|docs`.

**Do not post a follow-up comment** — all findings live in the description.

## Step 5: Report to the User

Report the `azure-devops` `report-urls` work-item web URL as a clickable link,
a 2–3 sentence summary of what was found, the key risks/decisions needing human
attention, and the next step:

> Review the work item. When you accept the findings, run `refine-workitem` on
> it — one interrogation round turns it into a buildable PBI with testable
> acceptance criteria and child Tasks; `build-from-workitem` then plans and
> builds that PBI.

## Routing — which reference to open

| When you're… | Open |
| --- | --- |
| Writing the investigation prompt for `principal-engineer-reviewer` (the full numbered spec) | [references/investigation.md](references/investigation.md) |
| Wanting worked end-to-end examples (feature / bug / perf spikes) | [references/examples.md](references/examples.md) |
| Rendering the Spike work-item body (HTML) | [workitem-templating spike-work-item.md](../workitem-templating/references/spike-work-item.md) |
| Detecting the type, creating the item, adding the tag, or building the URL | [azure-devops work-item-operations.md](../azure-devops/references/work-item-operations.md) |

## Design Principles

1. **Everything goes in the work-item description.** No follow-up comments. The
   description holds both the stakeholder-readable summary and the full technical
   investigation, in one place.
2. **Do NOT create an implementation plan.** The spike identifies the problem
   space and proposes a direction; the implementation plan is
   `build-from-workitem`'s job, after human review.
3. **One round of clarification max.** If the user gives enough to identify the
   area of the codebase, start investigating.
4. **The spike should save `build-from-workitem` work.** Its investigation
   section should be detailed enough that the build's `principal-engineer-reviewer`
   builds on it rather than starting from scratch.
5. **Cross-reference `refine-workitem`** as the natural next step in the body
   footer (the chain is spike → refine → build).
