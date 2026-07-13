# ADO Agentic Build Example

A port of the OpenShell agent-first build workflow to **Azure DevOps** (Boards
work items + Azure Repos), keeping the same file structure and skill split.

## Layout

- `AGENTS.md` — agent instructions, skill table, state model, ADO differences.
- `ado.config.yml` — the single config seam (org/project/repo, state tags,
  verify commands). Fill this in first.
- `.agents/skills/`
  - `create-spike/` — stateful spike lifecycle: investigates a problem,
    records findings on a Spike work item, iterates on feedback; a human
    resolves it into PBI stubs or drops it (prequel to `refine-workitem`).
  - `refine-workitem/` — turns PBI stub(s) or no-spike units (human-authored
    PBIs) into buildable PBIs with testable acceptance criteria + child Tasks
    (prequel to `build-from-workitem`).
  - `build-from-workitem/` — orchestrator (state machine over a work item:
    Definition-of-Ready gate → plan + critique → human gate → build → PR).
  - `review-workitem-pr/` — fresh-session advisory review of a PR against the
    work item's acceptance criteria and the approved plan.
  - `pipeline-retro/` — feeds escaped defects / human corrections back into the
    pipeline's own files.
  - `azure-devops/` — integration layer (the only skill that runs `az`).
  - `workitem-templating/` — comment markers, work-item/PR bodies, the AC
    format, and the Definition of Ready checklist.

## Getting started

1. Fill in `ado.config.yml` for your organization, project, and repository.
2. Complete the setup in `.agents/skills/azure-devops/SKILL.md`
   (`az extension add --name azure-devops`, `az login`, `az devops configure`).
3. Chain the skills: `create-spike` (investigate → findings → human review →
   resolve into stubs) →
   `refine-workitem` (also the entry point for a human-authored PBI — no
   spike) →
   `build-from-workitem` (human applies `agent-ready`) → `review-workitem-pr`
   → human merge; `pipeline-retro` when something slips through.
