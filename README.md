# ADO Agentic Build Example

A port of the OpenShell agent-first build workflow to **Azure DevOps** (Boards
work items + Azure Repos), keeping the same file structure and skill split.

## Layout

- `AGENTS.md` — agent instructions, skill table, state model, ADO differences.
- `ado.config.yml` — the single config seam (org/project/repo, state tags,
  verify commands). Fill this in first.
- `.agents/skills/`
  - `create-spike/` — investigates a problem and creates a Spike work item
    (prequel to `build-from-workitem`).
  - `build-from-workitem/` — orchestrator (state machine over a work item).
  - `azure-devops/` — integration layer (the only skill that runs `az`).
  - `workitem-templating/` — comment markers and PR/comment/work-item bodies.

## Getting started

1. Fill in `ado.config.yml` for your organization, project, and repository.
2. Complete the setup in `.agents/skills/azure-devops/SKILL.md`
   (`az extension add --name azure-devops`, `az login`, `az devops configure`).
3. Drive a work item with the `build-from-workitem` skill.
