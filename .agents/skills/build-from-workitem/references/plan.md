> **Global context (from [SKILL.md](../SKILL.md)).** This is **Branch A** of the
> `build-from-workitem` orchestrator; the state machine and Steps 1–3 live in
> SKILL.md. Work-item comments are HTML, so the plan comment carries the **plan
> marker** — the literal token `build-plan` (defined in `workitem-templating`).
> Tag writes are read-modify-write.

## Branch A: Generate the Plan

If no plan comment exists, generate one.

### A1: Analyze the Work Item with Principal Engineer Reviewer

Pass the work item title, description, tags, type, **its child Tasks (id + title +
description, from Step 1)**, and relevant code references to the
`principal-engineer-reviewer` sub-agent (Task tool,
`subagent_type="principal-engineer-reviewer"`). The reviewer runs in the **code
repo**, which does not contain `ado.config.yml` — so also pass the resolved
`docs_impact_paths` and `verify.*` values inline (this skill has already read the
config); do not expect the reviewer to find the config in the code tree.
Instruct the reviewer to:

1. Read the description thoroughly and identify what must change in the codebase.
2. Map the requirements to existing code — read the relevant source files.
2a. **Map the implementation steps onto the child Tasks** — ideally one step per
    Task, in Task order. If a Task has no corresponding change, or a needed change
    has no Task, call it out explicitly (the decomposition may need revising).
3. Determine the **work-item type** for the branch/commit prefix — one of:
   `feat`, `fix`, `refactor`, `chore`, `perf`, `docs`.
4. Propose the minimal set of changes that satisfies the requirements.
5. Sequence the work so each step is independently testable.
6. Identify the tests needed (unit, integration, e2e) and where they live.
7. Assess **complexity**:
   - **Low**: Isolated change, < 3 files, clear path forward.
   - **Medium**: Multiple files/components, some design decisions, well-scoped.
   - **High**: Cross-cutting, architectural decisions, significant unknowns.
8. Call out risks, unknowns, and decisions that need stakeholder input.
9. Assess **documentation impact** — if the change touches any path in
   `docs_impact_paths` (from `ado.config.yml`), the plan must include a docs
   update.

### A2: Post the Plan Comment

Using the `workitem-templating` skill's **Build-Plan Comment** template, fill in
the reviewer's findings and post it via the `azure-devops` skill's `add-comment`
op. This is the canonical plan comment, edited in place as the plan evolves.

### A3: Add the `review-ready` Tag

Use the `azure-devops` skill's `add-tag` op to add `review-ready`. An `add-tag`
is a simple `--fields` **union add** — pass only the tag itself, no fetch-rebuild.
(Only tag *removal* is read-modify-write, via the REST `op: replace` path — see
`azure-devops` `remove-tag`.)

Report to the user that the plan has been posted and is awaiting review. Stop.
