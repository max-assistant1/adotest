> **Global context (from [SKILL.md](../SKILL.md)).** Worked examples for the
> `build-from-workitem` orchestrator, spanning all branches. State is carried by
> **tags** (not `System.State`); the plan comment is identified by the plan
> marker (`markers.plan`); and `agent-ready` is a human-only gate.

## Example Usage

### First run — no plan exists

User: "Build from work item #42"

1. Fetch work item #42 — title: "Add pagination to dataset list endpoint".
2. Fetch comments — no plan marker found.
3. Pass to `principal-engineer-reviewer` for analysis.
4. Reviewer produces a plan: `feat`, Medium complexity, 3 steps, unit +
   integration tests.
5. Post the plan comment with the plan marker.
6. Swap tags: add `plan-ready`, remove refine's `review-ready`.
7. Report: "Plan posted on work item #42. Awaiting review."

### Second run — human left feedback

User: "Check on #42"

1. Fetch work item + comments. Find the plan (Revision 1).
2. Find a new human comment: "Should we also paginate the search endpoint?"
3. Post a response quoting the question, explaining search pagination is out of
   scope for this item but could be a follow-up.
4. Report: "Responded to feedback on #42. Plan unchanged."

### Third run — human revised scope

User: "Check #42"

1. Fetch work item + comments. Find the plan + a new human comment: "Actually,
   include search pagination."
2. Post a response acknowledging the scope change.
3. Edit the plan comment in place to include the search endpoint — Revision 2.
4. Report: "Updated plan to include search pagination (Revision 2)."

### Fourth run — agent-ready applied

User: "Build #42"

1. Fetch work item #42 (+ child Tasks #43/#44) — tags include `agent-ready`.
2. Plan exists (Revision 2), complexity Medium, confidence High. Its Proposed
   Task Changes section (updated with Revision 2's scope change) says:
   `add: Paginate search endpoint — covers AC-5`.
3. No conflicting branches or PRs.
4. Create branch `feat/42-add-pagination/tim`; add `in-progress` tag.
5. Step 7a — reconcile: live children are #43/#44, so the `add` is unapplied.
   Create Task #45 with the Task body, link parent, verify via
   `list-child-work-items`; refresh the plan's Child Tasks + AC Traceability
   with #45 (Revision 3 — Task reconciliation applied).
6. Task #43 → `In Progress`; implement the endpoint slice + tests; commit
   `feat(api): paginate list endpoint` (`AB#42`, Implements Task #43); Task #43 → `Done`.
7. Task #44 → `In Progress`; implement the query slice + tests; commit
   (`AB#42`, Implements Task #44); Task #44 → `Done`.
8. Task #45 → `In Progress`; implement the search slice + tests; commit
   (`AB#42`, Implements Task #45); Task #45 → `Done`.
9. Gate: all three Tasks Done → proceed. `verify.precommit` passes on first attempt.
10. E2E skipped (no changed path matches `e2e_trigger_paths`).
11. Push; create PR linked via `--work-items 42`.
12. Post completion comment on the work item with the PR link.
13. Tags: remove `in-progress` + `plan-ready` (REST replace, preserve
    `agent-ready`), add `pr-opened`.
14. Report the PR (constructed web URL) and work-item URLs.

### Run on a work item with an existing PR

User: "Build #42"

1. Fetch work item #42 — `pr-opened` tag present.
2. Find the linked active PR.
3. Report: "PR already exists for work item #42. Nothing to build."
