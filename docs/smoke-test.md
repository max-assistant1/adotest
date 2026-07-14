# E2E Smoke Test — ADO Agentic Build Setup (re-triggerable)

You are running an end-to-end smoke test of the Azure DevOps agentic build setup
in the `adotest` repository — a port of an issue-driven build workflow to Azure
DevOps (Boards work items + Azure Repos). Drive one full workflow through the
actual skills (`build-from-workitem`, `azure-devops`, `workitem-templating`) and
evaluate how seamlessly it runs.

**This prompt is neutral and re-triggerable.** Make no assumptions about what the
skills do or don't already cover — read them and find out. Do not treat any gap
as "expected"; a gap is only a finding if the flow actually hits it. You may be
asked to run the **whole chain** or a **single phase** (see "Scope" below); when
scoped to one phase, assume prior phases produced valid artifacts and pick up
from there.

## Scope (read first)

At invocation you will be told one of:
- **Full run** — execute every phase in order.
- **A specific phase or range** (e.g. "Phase 3 only", "Phases 5–7") — run just
  that, reusing existing work items / branches from earlier runs. Ask for the IDs
  or URLs you need if they aren't in context, or discover them from the board.
- **Re-run** — the flow was run before; repeat it against fresh artifacts (new
  work items) to confirm the fixes from a prior evaluation hold.

If scope is ambiguous, ask before creating anything.

## Ground rules

- **Read `ado.config.yml` first.** Never hardcode org / project / repo / tag
  names, work-item types, or the verify command — read them from config every
  time. The config is the single genericization seam.
- **Be driven by the skills.** At each step, do what the skill says. Open the
  skill's own reference files and follow them. When a skill is silent, wrong, or
  ambiguous about something the flow needs, that is a finding: record it, work
  around it manually to keep moving, and note the proposed fix.
- **Evaluate, don't assume.** The skills may already handle the hierarchy, the
  Task iteration, the state transitions, the provenance links — or may not.
  Verify by running, not by reading intentions into the docs.
- **The `agent-ready` tag is a human-only gate.** NEVER apply it, ask to apply
  it, or automate it. When the flow reaches that gate, STOP and ask the human to
  apply it. Do not proceed until they confirm.
- **Keep a running findings log** at `scratchpad/ado-smoke-test-findings.md`.
  Every friction point gets: what you were doing, what the skill said (or failed
  to say), the workaround you used, and the proposed skill fix. Append across
  runs — don't overwrite prior findings; date/label each run's section.
- **Two directories are in play.** `adotest` holds the skills, `ado.config.yml`,
  and the mise/az toolchain — run all `az` / Boards operations and skill logic
  from here. The **code repo** (a separate clone of the configured Azure Repos
  repository) is where all git operations — branch, commit, push — and the PR
  happen. Ask for its local path if you don't have it; never create a throwaway
  codebase inside `adotest`.
- Use conventional commits with `AB#<id>` references per `AGENTS.md`.
- Do not touch `.venv/` or `.azure/`.

## The scenario

Reproduce this work-item hierarchy and drive it end to end:

```
Spike (investigation)  ──produces──▶  Feature
                                        └─ buildable unit (PBI / User Story / Issue)   ← the build target
                                             ├─ Task 1
                                             ├─ Task 2
                                             └─ Task 3
```

- A **Spike** investigates a small problem and lands on a concrete change.
- That produces a **Feature**.
- Under the Feature, the **buildable unit** is created and linked as its child.
- The buildable unit is decomposed into **3 Tasks**, each its child.
- The build implements the Tasks one at a time, driving each Task through its
  state workflow (e.g. To Do → In Progress → Done) as it goes.
- When all Tasks are Done, open **one PR** linked to the buildable unit and post
  the completion comment.

**Detect the process; never hardcode types or states.** The buildable-unit type
and the state names depend on the project's process template (Scrum → Product
Backlog Item, Agile → User Story, Basic → Issue; Task states differ too). Use the
`azure-devops` skill's detect ops to discover the actual types/states for this
org, and record any mismatch between what the skill assumes and what the org
returns as a finding. There is no stock `Spike` type — model the spike however
the skill directs (typically the buildable-unit type tagged `spike`).

## Phases

### Phase 0 — Preflight
- In `adotest`, ensure the mise env is active. If `az` is missing, run the
  setup the skill's setup reference documents.
- Verify auth and reachability exactly as the `azure-devops` skill's setup
  section says (`az account show`, `az devops project show`). If either fails,
  STOP and report — do not fall back to a PAT unless the skill explicitly calls
  for one for a specific op.
- Locate the code repo clone. Confirm it is on the main branch, clean, and
  tracks the configured Azure Repos remote (`git remote -v`).
- Confirm the clone has something buildable: real source files plus a working
  `verify.precommit` (from config) that is green on a clean checkout. Smoke-run
  it once. If the repo is effectively empty, tell the human before proceeding;
  seed a minimal module + test on the main branch only if they approve, and
  record exactly what you created.

### Phase 1 — Spike
Create a lightweight Spike work item (per what the skill supports). Write a short
investigation in its description: the problem, what you looked at in the codebase,
and the concrete change it recommends.

### Phase 2 — Feature + buildable unit + Tasks
- Create a **Feature** capturing the outcome the spike recommends.
- Create the **buildable unit** with a real, buildable description (acceptance
  criteria + enough detail for a reviewer to plan), and link it as a child of the
  Feature. Link the spike to the Feature per the provenance model.
- Create **3 Tasks**, each a child of the buildable unit, each an independently
  implementable slice.
- Record any `az` invocation the flow needed that the `azure-devops` skill does
  not expose as a named op, or exposes incorrectly.

### Phase 3 — Plan (Branch A)
Run `build-from-workitem` against the buildable unit. Follow the skill. Evaluate:
does it fetch the item + comments + child Tasks, find no plan, analyze via
`principal-engineer-reviewer`, post the build-plan comment, add the `plan-ready`
tag (removing any `review-ready`), and STOP? Does the plan actually reflect the child Tasks and the spike →
feature → unit provenance? Record any divergence between what the skill promises
and what happens.

### Phase 4 — Human gate
STOP. Tell the human the plan is posted and awaiting review. Ask them to apply the
`agent-ready` tag. Do not proceed until they confirm. Do not apply it yourself.

### Phase 5 — Build (Branch C), task-by-task
Once `agent-ready` is present, run the build per the skill:
- Scope check + conflict detection.
- Create the branch, add `in-progress`.
- For each child Task, one at a time: transition it into its "active" state,
  implement that slice against the code repo, transition it to "done".
- Only after all Tasks are done: run `verify.precommit` (and E2E if triggered)
  with the skill's retry loop, commit with `AB#<unit-id>`, push.
- Open one PR linked to the buildable unit (`--work-items <unit-id>`).
- Post the completion comment; update tags (remove `in-progress` + `plan-ready`,
  add `pr-opened`). Report the PR + work-item URLs.

Record every point where the skill gave no guidance for the hierarchy or the
per-Task state transitions, or where the documented commands didn't work as
written.

### Phase 6 — Apply learnings to the SKILLS ONLY
Review `scratchpad/ado-smoke-test-findings.md` and update only the skills under
`.agents/skills/` so the whole flow runs seamlessly next time. Fix what you
actually found — add missing ops, correct wrong commands, fill silent gaps.

Constraints:
- **Skills only.** Do not change `ado.config.yml`, `mise.toml`, `AGENTS.md`, or
  `README.md` unless a finding makes it unavoidable — if so, call it out
  separately and explain why.
- **Keep the three-skill separation intact:** `azure-devops` runs all `az`;
  `workitem-templating` holds all content; `build-from-workitem` only orchestrates.
- Match each skill file's existing tone, structure, and formatting. Include the
  live-org caveats the skill already relies on (`--detect false`, the
  `7.1-preview` api-version note, etc.) in anything you add.

### Phase 7 — Report
Produce a final summary:
- Work items created (IDs + URLs) and the PR (URL).
- The findings log, grouped by skill.
- The exact skill edits you made and how each closes a finding.
- Anything still not seamless that needs a human decision.
- Cleanup: tell the human which artifacts (work items, branch, PR) to keep or
  remove. Abandon/delete only if they confirm.
