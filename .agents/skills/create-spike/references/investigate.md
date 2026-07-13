# Create Spike — Branch A / A′: Investigate

> **Global context (from [SKILL.md](../SKILL.md)).** The stub description
> carries only the problem statement; all findings go into the single
> **findings comment** (`markers.findings`), edited in place thereafter. The
> reviewer runs in the **code repo**, which does **not** contain
> `ado.config.yml`; pass any config-derived values (e.g. `docs_impact_paths`)
> inline. Outcome tags are human-only — this branch never applies them.

## Branch A: new spike

### A1. Create the stub

1. Confirm the **Spike** type exists (`azure-devops` `detect-process` /
   `list-work-item-types`). Absent → stop and report.
2. Render the **Spike stub body** from `workitem-templating`
   ([spike-work-item.md](../../workitem-templating/references/spike-work-item.md))
   with the gathered problem statement and constraints.
3. Create the item via the `azure-devops` `create-work-item` op with
   `--type Spike`, the stub body as the HTML description, and the
   `investigating` tag set at creation. The title's `<type>:` prefix is a best
   guess at this point (`<type>` ∈ config `commit_types`) — A3 corrects it if
   the investigation lands on a different type.

Creating the stub *before* investigating is deliberate: the board shows the
spike while a long investigation runs, and an interrupted run resumes from the
stub (Branch A′) instead of losing everything.

### A2. Deep codebase investigation

The core of the skill. Use the Agent tool with the
`principal-engineer-reviewer` sub-agent:

```
Agent tool with subagent_type="principal-engineer-reviewer"
```

The prompt **must** instruct the reviewer to:

1. **Identify which components/subsystems are involved.** Don't guess from
   names — read the code to confirm.
2. **Read the relevant source files thoroughly.** Not just grep for keywords —
   actually read and understand the logic. Follow the call chain from entry
   point through to the relevant behavior.
3. **Map the current architecture for the affected area.** How do the
   components interact? What's the data flow? Where are the boundaries?
4. **Identify the exact code paths that would need to change.** Provide file
   paths and line numbers. Name the functions, classes, and modules.
5. **Assess feasibility and complexity:**
   - **Low**: Isolated change, < 3 files, clear path forward.
   - **Medium**: Multiple files/components, some design decisions, well-scoped.
   - **High**: Cross-cutting changes, architectural decisions needed,
     significant unknowns.
6. **Identify risks, edge cases, and design decisions that need human input.**
   What could go wrong? What trade-offs exist? What decisions shouldn't be made
   by an agent?
7. **Check for existing patterns in the codebase that should be followed.** If
   there's a convention for how similar features are implemented, note it.
8. **Look at relevant tests to understand coverage expectations.** What test
   patterns exist? What level of coverage is expected for this area?
9. **Assess documentation impact.** If the change would touch any path in
   `docs_impact_paths` (passed inline), call out that those docs must be
   updated. If the list is empty, note "no configured docs-impact paths" and
   flag any other user-facing docs the change would obviously affect.
10. **Determine the issue type** — one of the config `commit_types` values.
    This becomes the `<type>:` prefix on the work-item title.
11. **Recommend an outcome**: **PBI(s)** (the findings support one or more
    buildable units — say how many, with a one-line story each) or **Drop**
    (no action is the right call — say why). This populates the findings
    comment's **Recommended Outcome** section; a human makes the actual call.

A good prompt also includes: the user's problem statement (verbatim or lightly
paraphrased), any constraints they mentioned, the resolved `docs_impact_paths`,
and a clear instruction to return every section the findings comment needs
(component list, file references with line numbers, architecture summary,
feasibility, risks, patterns, test considerations, issue type, recommended
outcome).

### A3. Post the findings and flip the state

1. Render the **findings comment** from `workitem-templating`
   ([spike-findings.md](../../workitem-templating/references/spike-findings.md))
   and post it via the `azure-devops` `add-comment` op. Record its `id`.
2. If the reviewer's issue type differs from the stub title's `<type>:` prefix,
   update the title (`az` update via the `azure-devops` skill).
3. Swap tags — **add `review-ready` first, then remove `investigating`**
   (`add-tag`, then `remove-tag`), so the spike is never tagless if the run
   dies between the two.

### A4. Report

Report the `azure-devops` `report-urls` work-item web URL as a clickable link,
a 2–3 sentence summary of what was found, the key risks/decisions needing human
attention, the **recommended outcome**, and the next step:

> Review the findings comment. Reply on the work item to push back or ask for
> deeper investigation (re-run this skill to have the agent respond). When
> you've decided, apply `spike-pbi` or `spike-drop` and re-run this skill to
> resolve. (The full chain is in `AGENTS.md`, "Workflow Chain".)

## Branch A′: resume (`investigating` tag present, or no findings comment)

- **No findings comment** → the investigation never completed. Re-run A2 from
  the stub description's problem statement (investigations are not
  checkpointed — a fresh run is the resume), then A3–A4.
- **Findings comment exists but `investigating` is still present** → the run
  died between posting and the tag swap. Just repair: A3 step 3, then A4.
- **Investigation fails** (reviewer errors, code repo unreachable) → post a
  spike-conversation comment saying what failed, leave `investigating` in
  place, and report. The stub stays on the board, resumable or human-deletable
  — never silently delete it.
