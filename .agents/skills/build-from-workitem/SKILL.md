---
name: build-from-workitem
description: Given an Azure DevOps work item ID, plan and implement the work described in it. Operates iteratively - creates an implementation plan, responds to feedback, and only builds when the 'agent-ready' tag is applied. Includes tests, documentation updates, and PR creation. Trigger keywords - build from work item, implement work item, work on work item, build work item, start work item, build from ado.
---

# Build From Work Item

Plan, iterate on feedback, and implement work described in an Azure DevOps work
item.

This skill operates as a stateful workflow — it can be run repeatedly against
the same work item. Each invocation inspects the work item's **tags**, plan
comment, and discussion history to determine the correct next action.

This is an **orchestrator** (the "when"): every ADO call goes through the
`azure-devops` skill, every piece of posted content through the
`workitem-templating` skill (see `AGENTS.md`, "Skills").

## Configuration

Read `ado.config.yml` at the example root — connection details, state tag
names, and marker/token values; every tag or marker name in this skill means
the value configured there (`tags.*` / `markers.*` / `tokens.*`). This skill
also uses the `verify.precommit` / `verify.e2e` commands and
`docs_impact_paths`.

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- You must be in a git repository backed by the configured Azure Repos repo.
- **The code repo is a *separate* directory from this example** (which holds the
  skills + `ado.config.yml`). All `az` runs from the example dir; all git
  operations run from the code repo, whose local path is `code_repo` in
  `ado.config.local.yml` (machine-local, gitignored — layering rule in the
  `ado.config.yml` header). `verify.precommit` must be a **real command that is
  green on a clean checkout** — smoke-run `scripts/verify.sh` once before
  building. A placeholder or missing command means Step 10 can never pass;
  stop and report rather than build blind.
- **All verification runs through `scripts/verify.sh [precommit|e2e]`** (the
  Step 10 runs and any per-Task checks). The script owns the two-directory
  toolchain split: it resolves the toolchain from this example's mise env,
  reads `code_repo`, and runs the configured command inside the code repo.
  Never run a bare `uv run …` in the code repo yourself — it has no mise
  config, so the toolchain is not on `PATH` there (`command not found`). The
  split cuts both ways: the pinned `az` lives in *this example's* mise env, so
  `az` fails from the code repo — run every `az` command from the example dir,
  per the "all `az` runs from the example dir" rule above.

## Provenance: spike → stub → buildable unit → tasks

The buildable work item this skill targets usually sits in a chain:

```
Spike (investigation) ──spike-pbi──▶ PBI stub ──refine-workitem──▶ buildable unit  ← the build target
                                                                     ├─ Task 1
                                                                     ├─ Task 2
                                                                     └─ Task 3
```

(On a `refine-workitem` split, a container Feature/Epic additionally parents
the buildable unit and its sibling stubs.)

The **buildable unit** is the Scrum *Product Backlog Item*, Agile *User Story*,
or Basic *Issue* (use the `azure-devops` `detect-process` op — never hardcode the
type). It is decomposed into child **Tasks**, each an independently implementable
slice. This skill plans against the buildable unit and implements its Tasks one
at a time (see Branch A and Branch C). A Spike is never the build target — the
buildable unit refined from its stubs is.

The Spike → buildable-unit hop is split: `create-spike`'s resolve branch turns
accepted findings into **PBI stubs**, and the **`refine-workitem`** skill makes
a stub buildable — it writes the acceptance criteria (`AC-n`), child-Task
slices, and the Definition of Ready record that this skill's **Step A0 gate**
re-checks before planning. Hand-written PBIs that skipped refinement still hit
the same gate.

The child Tasks are **provisional until plan approval** (this section owns
that contract — other skills link here rather than restating it): refinement
slices by AC against the spike's snapshot of the code, while planning (A1 step
2a) is where the slicing first meets real code. The plan carries any
corrections in its **Proposed Task Changes** section; the human's
`agent-ready` approves them, and the build applies them before implementing
(Step 7a) — so the Tasks the build drives, and the board state they report,
stay true.

## Critical: the `agent-ready` Tag Is Human-Only

The `agent-ready` tag is a **human gate**. It signals that a human has reviewed
the plan and authorized the agent to build. Under **no circumstances** should
this skill or any agent:

- Apply the `agent-ready` tag
- Ask the user to let the agent apply it
- Suggest automating its application
- Bypass the check by proceeding without it

If the tag is not present, the agent **must stop and wait**. This is a
non-negotiable safety control — it ensures a human explicitly authorizes every
build.

## Agent Comment Markers

Two markers identify this skill's comments: the **plan marker**
(`markers.plan` — the single plan comment, edited in place) and the
**conversation marker** (`markers.conversation` — every other comment).
Formats and detection rules are owned by `workitem-templating` ("Comment
Markers"); token values live in `ado.config.yml`.

## State Machine Overview

Each invocation follows this decision tree. State is carried by **tags**, not by
the work item's `System.State` field.

```
Fetch work item + comments + child Tasks
  │
  ├─ No plan comment (markers.plan) found?
  │   → Definition-of-Ready gate (Step A0): Hard failure without a human
  │       waiver comment (tokens.dor_waiver) → post the Refinement-Needed
  │       comment (tokens.refinement_needed) → STOP
  │   → List child Tasks (azure-devops list-child-work-items)
  │   → Generate plan via principal-engineer-reviewer (steps map onto the
  │       Tasks; AC-Traceability table — one row per AC)
  │   → Adversarial plan critique (fresh reviewer; amend plan / Reviewed Risks)
  │   → Post plan comment (incl. provenance + child-Task mapping +
  │       proposed Task changes + traceability)
  │   → Add 'review-ready' tag
  │   → STOP
  │
  ├─ Plan exists + new human comments since the last agent activity?
  │   → Respond to each comment (quote context, address feedback)
  │   → Update the plan comment if feedback requires plan changes
  │   → STOP
  │
  ├─ Plan exists + 'agent-ready' tag + no 'in-progress' or 'pr-opened' tag?
  │   → Run scope check (warn if high complexity)
  │   → Check for conflicting branches/PRs
  │   → BUILD (Steps 6–14): reconcile child Tasks per the approved plan's
  │       'Proposed Task Changes' (Step 7a), then implement each child Task
  │       one at a time, driving its state To Do → In Progress → Done;
  │       gate the PR on ALL Tasks being Done
  │
  ├─ 'in-progress' tag present?
  │   → Detect existing branch and resume if possible
  │   → Otherwise report current state
  │
  ├─ 'pr-opened' tag present?
  │   → Report that a PR already exists, link to it
  │   → STOP
  │
  └─ Plan exists + no new comments + no 'agent-ready'?
      → Report: "Plan is posted and awaiting review. No new comments to address."
      → STOP
```

## Step 1: Fetch the Work Item

The user provides a work-item ID (e.g., `#42` or `42`). Strip any leading `#`
and fetch it using the `azure-devops` skill's `fetch-work-item` op. Also list
its **child Tasks** via the `azure-devops` `list-child-work-items` op — the build
implements them one at a time and the plan maps onto them. (A buildable unit with
no child Tasks is still valid — treat the whole plan as a single implicit Task.)

If the work item is in a closed/removed state, report that and stop.

If it carries the `triage-needed` tag, report that it has not been triaged yet
and stop. (Triage is out of scope for this build workflow.)

## Step 2: Fetch and Classify Comments

Fetch the discussion using the `azure-devops` skill's `fetch-comments` op.
Classify each comment per `workitem-templating` "Detecting markers": **plan
comment** (`markers.plan` token), **agent comment** (`markers.conversation`
token), **human comment** (matches neither).

Record the plan comment's `id` (needed to edit it in place) and its
`modifiedDate`.

## Step 3: Determine Action

Using the state machine above, decide based on:

1. Whether a plan comment exists.
2. Whether any human comment is newer than the last agent activity (plan
   `modifiedDate` or the newest conversation comment's `createdDate`).
3. Which tags are present (`review-ready`, `agent-ready`, `in-progress`,
   `pr-opened`).

Follow the appropriate branch below.

## Branch Routing

Once Step 3 selects a branch, open its reference for the full procedure — don't
load them all. Each branch is self-contained and restates the global rules it
depends on.

| When you're… | Branch | Reference |
| --- | --- | --- |
| Generating the plan (no plan comment exists) | **Branch A: Generate the Plan** (A0–A3: DoR gate, plan, critique) | [references/plan.md](references/plan.md) |
| Responding to human feedback newer than the last agent activity | **Branch B: Respond to Feedback** (B1–B2) | [references/feedback.md](references/feedback.md) |
| Building (`agent-ready` present, no `in-progress`/`pr-opened`) | **Branch C: Build** (Steps 4–14) | [references/build.md](references/build.md) |
| Resuming an interrupted build (`in-progress` present) | **Branch D: Resume In-Progress Build** | [references/build.md](references/build.md) |
| Wanting worked end-to-end examples of any run | **Example Usage** | [references/examples.md](references/examples.md) |
