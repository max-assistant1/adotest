# Create Spike — Step 2: Deep Codebase Investigation

> **Global context (from [SKILL.md](../SKILL.md)).** This is the core of the
> `create-spike` skill. The findings this reviewer returns populate the **Spike
> work-item body** (HTML description, from `workitem-templating`) — everything
> goes in the description, no follow-up comment. The reviewer runs in the **code
> repo**, which does **not** contain `ado.config.yml`; pass any config-derived
> values (e.g. `docs_impact_paths`) inline.

Use the Agent tool with the `principal-engineer-reviewer` sub-agent:

```
Agent tool with subagent_type="principal-engineer-reviewer"
```

## What the reviewer must be instructed to do

The prompt **must** instruct the reviewer to:

1. **Identify which components/subsystems are involved.** Don't guess from names
   — read the code to confirm.
2. **Read the relevant source files thoroughly.** Not just grep for keywords —
   actually read and understand the logic. Follow the call chain from entry
   point through to the relevant behavior.
3. **Map the current architecture for the affected area.** How do the components
   interact? What's the data flow? Where are the boundaries?
4. **Identify the exact code paths that would need to change.** Provide file
   paths and line numbers. Name the functions, classes, and modules.
5. **Assess feasibility and complexity:**
   - **Low**: Isolated change, < 3 files, clear path forward.
   - **Medium**: Multiple files/components, some design decisions, well-scoped.
   - **High**: Cross-cutting changes, architectural decisions needed, significant
     unknowns.
6. **Identify risks, edge cases, and design decisions that need human input.**
   What could go wrong? What trade-offs exist? What decisions shouldn't be made
   by an agent?
7. **Check for existing patterns in the codebase that should be followed.** If
   there's a convention for how similar features are implemented, note it — the
   implementation should be consistent.
8. **Look at relevant tests to understand coverage expectations.** What test
   patterns exist? What level of coverage is expected for this area?
9. **Assess documentation impact.** If the change would touch any path in
   `docs_impact_paths` (from `ado.config.yml` — pass the resolved list to the
   reviewer inline, since the code repo has no config), call out that the docs at
   those paths must be updated. If `docs_impact_paths` is empty, note "no
   configured docs-impact paths" and flag any other user-facing docs the change
   would obviously affect.
10. **Determine the issue type:** one of `feat`, `fix`, `refactor`, `chore`,
    `perf`, or `docs`. This becomes the `<type>:` prefix on the work-item title.

## What makes a good investigation prompt

Include in the prompt to the reviewer:

- The user's problem statement (verbatim or lightly paraphrased).
- Any constraints the user mentioned.
- The resolved `docs_impact_paths` from `ado.config.yml` (the reviewer can't read
  the config).
- A clear instruction to return: component list, file references with line
  numbers, architecture summary, feasibility assessment, risks, patterns to
  follow, test considerations, and the issue type.

## What to do with the results

The reviewer returns a detailed analysis. Use it to populate the **Spike
work-item body** (Step 4) via the `workitem-templating` template — both the
stakeholder-readable summary and the full technical investigation, all in the
one HTML description. Do **not** post it as a follow-up comment.
