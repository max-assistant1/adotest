---
name: review-workitem-pr
description: Independently review an Azure Repos pull request against its linked work item's acceptance criteria and the approved build plan, then post an advisory verdict comment on the PR. Run in a fresh session, separate from the build. Trigger keywords - review PR, review pull request, verify PR against work item, PR verdict, acceptance criteria check, review ado pr.
---

# Review Work-Item PR

Independently review a pull request against the **contract** — the linked work
item's acceptance criteria — and the **approved plan**, then post an advisory
verdict on the PR.

This is the last line of defense against **intent drift**: code that passes
verify but doesn't do what the PBI asked. It is deliberately run in a **fresh
session** — the reviewer must not share context with the agent that built the
change, or it inherits the same misunderstandings.

This is an **orchestrator** (the "when"): every ADO call goes through the
`azure-devops` skill, and the posted content is the `workitem-templating`
**PR Review Verdict** template
([pr-review-verdict.md](../workitem-templating/references/pr-review-verdict.md),
Markdown, PR-review marker `markers.pr_review`). (See `AGENTS.md`, "Skills".)

## Configuration

Read `ado.config.yml` at the example root — connection details, state tag
names, and marker/token values; every tag or marker name in this skill means
the value configured there (`tags.*` / `markers.*` / `tokens.*`). The code
repo's location comes from `ado.config.local.yml` (`code_repo`) — this skill
runs in a fresh session, so resolve that path before Step 2. This skill
**never writes tags** and never touches `agent-ready`.

## Hard boundaries

- **Advisory only.** The verdict informs the human merge decision; it applies
  no tags, casts no vote, and never merges or abandons the PR. One deliberate
  carve-out: a `REQUEST CHANGES` verdict posts as an `active` thread, which
  blocks merge under an "all comments must be resolved" branch policy until a
  human resolves it (see the verdict template's thread-status note).
- **Read-only on the branch.** Never commit to or edit the PR's branch. If a
  finding needs fixing, the human decides who fixes it (typically a re-run of
  `build-from-workitem` Branch D or a manual edit).
- **Fresh eyes.** Do not read the building agent's session or reasoning — only
  the artifacts: work item, plan comment, diff, commits.

## Workflow

### Step 1: Resolve the PR and its contract

The user provides a PR ID or a work-item ID.

- From a **PR ID**: `azure-devops` `fetch-pr` → linked work-item ids (via
  `az repos pr work-item list`). No linked work item → report that this flow
  only reviews work-item-linked PRs, and stop.
- From a **work-item ID**: find the active linked PR (the `detect-conflicts`
  op's PR query). None → report and stop.

Fetch the work item (`fetch-work-item`) and its comments (`fetch-comments`).
Extract:

- The **acceptance criteria** (`AC-n` entries) from the description.
- The **Non-goals** from the description — the review checks that no change
  implements one (Step 3, pass 2).
- The **plan comment** (the `markers.plan` token — detection rules in
  `workitem-templating`, "Detecting markers"), including its
  **AC Traceability** table and any **deviations** noted in the PR body.

A work item with no standard-format ACs, or no plan comment, can still be
reviewed — but say so up front in the verdict's Notes and review against the
description text instead. Do not silently pretend ACs existed.

### Step 2: Read the change

Get the diff via `fetch-pr` (local `git fetch origin` + three-dot diff of
source vs target) and read the commit messages (`AB#<id>`, `Implements Task`
lines). Read the changed files **in full context** in the code repo — not just
hunks — before judging anything.

### Step 3: Verify — three passes

Use the Agent tool with the `principal-engineer-reviewer` sub-agent for the
heavy reading, instructing it to return the three verdicts below with
file:line evidence. It runs in the **code repo**; pass the ACs, the
Non-goals, the plan comment text, and the diff summary inline (it cannot
read ADO).

1. **AC verification** — for each `AC-n`: does the diff implement the behavior,
   and does the named test (`test_<slug>__ac<n>`, per the traceability table)
   actually assert it? Verdict per AC: `met` / `partial` / `not met`, each with
   evidence (`file:line`, test name). Run the named tests if the toolchain is
   available: `scripts/verify.sh precommit` from the example dir — it runs
   `verify.precommit` (`ado.config.yml`) inside the code repo. If the PR
   carries an **E2E attestation** comment (`list-pr-threads`; format in
   `workitem-templating`
   [e2e-attestation.md](../workitem-templating/references/e2e-attestation.md)
   — `markers.conversation` plus its attestation heading), do **not** take it
   on faith: it is the *building agent's* self-attestation, and this review
   exists to be independent of that agent. Re-run `scripts/verify.sh e2e` at
   the PR's head commit. A failing re-run is a **Finding**; if the re-run
   cannot execute here (e.g. `verify.e2e` no longer configured, missing local
   dependency), say so in **Notes** — "attestation present but unverified" —
   never silently treat the attestation as verification.
2. **Plan adherence and scope** — diff vs the plan's Scope + Implementation
   Steps. Every deviation: was it noted in the PR body, and is it justified?
   Then check the work item's **Non-goals**: no change may implement a stated
   non-goal — scope creep is a deviation even when it stays inside the
   planned files, and it is *not* justified by being useful.
3. **Findings** — correctness defects in the changed code, most severe first,
   each with a concrete failure scenario. Quality nitpicks go to Notes, not
   Findings.

### Step 4: Post the verdict

Compose the **PR Review Verdict** (Markdown) from `workitem-templating` —
verdict semantics (`APPROVE` / `APPROVE WITH NOTES` / `REQUEST CHANGES`) are
defined there. Then:

1. `list-pr-threads` — if a comment containing the `markers.pr_review` token
   already exists, **update it in place**
   (`add-pr-comment`'s PATCH path) and note the re-review at the top
   (`Re-reviewed at <sha>`); otherwise create a new thread.
2. Report to the user: the verdict, the 2–3 most important rows/findings, and
   the PR web URL (constructed, not `.url` — see `azure-devops` `report-urls`).

### Step 5: Nothing else

No tag changes, no work-item comments, no branch pushes. The human takes it
from here.

## Design Principles

1. **The contract is the ACs, not the diff.** A beautiful change that misses an
   AC is `REQUEST CHANGES`; an ugly-but-correct one is `APPROVE WITH NOTES`.
2. **Evidence or it didn't happen.** Every per-AC verdict and every finding
   carries `file:line` or a test name. "Looks fine" is not a review.
3. **Don't re-litigate the plan.** The plan was human-approved. Judge the diff
   against it; flag plan *gaps* only when they caused an AC to be missed.
4. **"None." is a valid Findings section.** Do not pad a clean review to look
   thorough.
