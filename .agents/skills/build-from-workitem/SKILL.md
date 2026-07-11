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

This is the **orchestrator** (the "when"). It delegates every ADO call to the
`azure-devops` skill and every piece of content to the `workitem-templating`
skill:

- **`azure-devops`** — fetch work item + comments, read/write tags, add/edit
  comments, detect conflicts, create the PR, resolve identity.
- **`workitem-templating`** — comment markers, build-plan body, feedback and
  completion comments, PR title/body, branch naming.

## Configuration

Read `ado.config.yml` at the example root. It provides the connection details,
the state **tag** names, the `verify.precommit` / `verify.e2e` commands, and
`docs_impact_paths`. Everywhere this skill says a tag name (e.g. `agent-ready`),
it means the value configured under `tags.*`.

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- You must be in a git repository backed by the configured Azure Repos repo.
- **The code repo is a *separate* directory from this example** (which holds the
  skills + `ado.config.yml`). All `az` runs from the example dir; all git/verify
  runs from the code repo. `verify.precommit` must be a **real command that is
  green on a clean checkout** and whose toolchain (e.g. `uv`, `npm`) is reachable
  when verify runs — smoke-run it once before building. A placeholder or missing
  command means Step 10 can never pass; stop and report rather than build blind.
- **Toolchain PATH across the two-directory split.** If the verify toolchain is
  provisioned by *this example's* mise env (this repo's `mise.toml` pins `uv`), it
  is **not** on `PATH` in the code repo, which has no mise config — a bare
  `uv run …` there fails `command not found`. Resolve the binary from the example's
  mise and invoke it in the code repo, e.g.
  `UV=$(cd <example-dir> && mise which uv); (cd <code-repo> && "$UV" run …)`. Do
  this for the Step 10 verify run and any per-Task checks. The split cuts both
  ways: the pinned `az` lives in *this example's* mise env, so `az` (even via
  `mise exec -- az`) fails from the code repo — run every `az` command from the
  example dir, per the "all `az` runs from the example dir" rule above.

## Provenance: spike → feature → buildable unit → tasks

The buildable work item this skill targets usually sits in a hierarchy:

```
Spike (a PBI/Issue tagged `spike` — investigation) ──produces──▶ Feature
                                                                   └─ buildable unit  ← the build target
                                                                        ├─ Task 1
                                                                        ├─ Task 2
                                                                        └─ Task 3
```

The **buildable unit** is the Scrum *Product Backlog Item*, Agile *User Story*,
or Basic *Issue* (use the `azure-devops` `detect-process` op — never hardcode the
type). It is decomposed into child **Tasks**, each an independently implementable
slice. This skill plans against the buildable unit and implements its Tasks one
at a time (see Branch A and Branch C). A *spike* is itself a buildable-unit type
tagged `spike`; it is not the build target — the Feature/PBI it produces is.

The Spike → buildable-unit hop is owned by the **`refine-workitem`** skill: it
writes the acceptance criteria (`AC-n`), child-Task slices, and the Definition
of Ready record that this skill's **Step A0 gate** re-checks before planning.
Hand-written PBIs that skipped refinement still hit the same gate.

The child Tasks are **provisional until plan approval**: refinement slices by
AC against the spike's snapshot of the code, while planning (A1 step 2a) is
where the slicing first meets real code. The plan carries any corrections in
its **Proposed Task Changes** section; the human's `agent-ready` approves them,
and the build applies them before implementing (Step 7a) — so the Tasks the
build drives, and the board state they report, stay true.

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

Two markers identify this skill's comments (defined in `workitem-templating`).
Work-item comments are HTML, so the markers are HTML blockquotes and are
detected by the literal token they contain:

- **Plan marker** — token `build-plan` — the single plan comment, edited in
  place as the plan evolves.
- **Conversation marker** — token `build-from-workitem-agent` — all other
  comments (feedback responses, status updates, completion notices).

## State Machine Overview

Each invocation follows this decision tree. State is carried by **tags**, not by
the work item's `System.State` field.

```
Fetch work item + comments + child Tasks
  │
  ├─ No plan comment (🏗️ build-plan) found?
  │   → Definition-of-Ready gate (Step A0): Hard failure without a human
  │       'dor-waiver' comment → post 'refinement-needed' comment → STOP
  │   → List child Tasks (azure-devops list-child-work-items)
  │   → Generate plan via principal-engineer-reviewer (steps map onto the
  │       Tasks; AC-Traceability table — one row per AC)
  │   → Adversarial plan critique (fresh reviewer; amend plan / Reviewed Risks)
  │   → Post plan comment (incl. provenance + child-Task mapping +
  │       proposed Task changes + traceability)
  │   → Add 'review-ready' tag
  │   → STOP
  │
  ├─ Plan exists + new human comments since last agent response?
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
Comment `text` is **HTML with entities encoded**, so classify by the
HTML-surviving literal substring (not a Markdown prefix — see
`workitem-templating` "Detecting markers"):

- **Plan comment**: `text` contains `build-plan`
- **Agent comment**: `text` contains `build-from-workitem-agent`
- **Human comment**: everything else (matches neither)

Record the plan comment's `id` (needed to edit it in place) and its
`modifiedDate`.

## Step 3: Determine Action

Using the state machine above, decide based on:

1. Whether a plan comment exists.
2. Whether any human comment is newer than the last agent comment (plan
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
| Responding to human feedback newer than the last agent response | **Branch B: Respond to Feedback** (B1–B2) | [references/feedback.md](references/feedback.md) |
| Building (`agent-ready` present, no `in-progress`/`pr-opened`) | **Branch C: Build** (Steps 4–14) | [references/build.md](references/build.md) |
| Resuming an interrupted build (`in-progress` present) | **Branch D: Resume In-Progress Build** | [references/build.md](references/build.md) |
| Wanting worked end-to-end examples of any run | **Example Usage** | [references/examples.md](references/examples.md) |
