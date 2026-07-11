# Agent Instructions

This example ports the OpenShell agent-first build workflow to **Azure DevOps**
(Boards work items + Azure Repos), keeping the same file structure and skill
decomposition. It is a standalone reference — fill in `ado.config.yml` for your
org, project, and repository.

## Skills

Agent skills live in `.agents/skills/`. The build path is split into three
concerns so each can evolve independently:

| Skill | Concern | Responsibility |
| --- | --- | --- |
| `create-spike` | Orchestration (the "when") | Investigates a plain-language problem via `principal-engineer-reviewer`, then creates a **Spike** work item with the findings. Prequel to `build-from-workitem`. Delegates all tracker calls and content to the two skills below. |
| `build-from-workitem` | Orchestration (the "when") | Stateful state machine over a work item's tags + comments. Delegates all tracker calls and content to the two skills below. |
| `azure-devops` | Integration (the "how") | The only skill that runs `az`. Fetch/update work items, read/write tags, add/edit comments, detect conflicts, create linked PRs, resolve identity. |
| `workitem-templating` | Templating (the "what") | Comment markers, Spike work-item body, build-plan body, feedback/completion comments, E2E attestation, PR title/body, branch naming. No tracker calls. |

## Workflow Chain

- **Spike path:** `create-spike` investigates a plain-language problem → calls
  `azure-devops` to create a **Spike** work item → calls `workitem-templating`
  for the work-item body. Its output feeds the build path.
- **Build path:** `build-from-workitem` orchestrates → calls `azure-devops` for
  every ADO operation → calls `workitem-templating` for every posted comment and
  PR body.

Triage and security chains are out of scope for this example.

## State Model

GitHub `state:*` labels map to Azure DevOps **work-item Tags** (configured in
`ado.config.yml`):

| Tag | Meaning |
| --- | --- |
| `triage-needed` | Not yet triaged — build skill stops. |
| `review-ready` | Plan posted, awaiting human review. |
| `agent-ready` | **Human-only gate.** Authorizes the agent to build. An agent must never apply this tag. |
| `in-progress` | Build underway. |
| `pr-opened` | PR created and linked to the work item. |

## Key ADO ≠ GitHub Differences

- **No `Closes #N`.** PRs link via `az repos pr create --work-items <id>` and
  `AB#<id>` mentions; closure follows the board's PR-completion policy.
- **Tag writes are read-modify-write**, not atomic add/remove.
- **Comment editing** (the in-place build-plan comment) uses the preview
  Comments REST API via `az devops invoke`.
- **Auth is Microsoft Entra ID** via `az login` — no PAT.

## Configuration

`ado.config.yml` at the repo root is the single genericization seam: connection
details, the state tag names, the `verify.precommit` / `verify.e2e` commands
(replacing OpenShell's hardcoded `mise run …`), and `docs_impact_paths`.

## Commits

- Use [Conventional Commits](https://www.conventionalcommits.org/):
  `<type>(<scope>): <description>`.
- Reference the work item with `AB#<id>` in the commit body.
