# Agent Instructions

This example ports the OpenShell agent-first build workflow to **Azure DevOps**
(Boards work items + Azure Repos), keeping the same file structure and skill
decomposition. It is a standalone reference — fill in `ado.config.yml` for your
org, project, and repository.

## Skills

Agent skills live in `.agents/skills/`. The pipeline is split into
orchestrators (the "when") over two shared layers (the "how" and the "what")
so each can evolve independently:

| Skill | Concern | Responsibility |
| --- | --- | --- |
| `create-spike` | Orchestration (the "when") | Investigates a plain-language problem via `principal-engineer-reviewer`, then creates a **Spike** work item with the findings. Prequel to `refine-workitem`. Delegates all tracker calls and content to the two layer skills. |
| `refine-workitem` | Orchestration (the "when") | Turns a reviewed Spike into the **buildable unit** + child Tasks: one interrogation round with the human, testable `AC-n` acceptance criteria, Definition-of-Ready self-check. Splits an oversized spike into a container Feature + sibling PBI stubs, refining one PBI at a time. Prequel to `build-from-workitem`. |
| `build-from-workitem` | Orchestration (the "when") | Stateful state machine over a work item's tags + comments: DoR gate → plan (+ adversarial critique, AC traceability, proposed Task changes) → human `agent-ready` gate → Task reconciliation → build → verify → PR. Delegates all tracker calls and content to the two layer skills. |
| `review-workitem-pr` | Orchestration (the "when") | Fresh-session, advisory review of a PR against its work item's ACs and the approved plan; posts a verdict comment on the PR. Never merges, never tags. |
| `pipeline-retro` | Orchestration (the "when") | Learning loop: maps an escaped defect or human correction to the pipeline file that let it through and proposes the minimal edit (human-approved, via PR). |
| `azure-devops` | Integration (the "how") | The only skill that runs `az`. Fetch/update work items, read/write tags, add/edit comments, hierarchy/provenance links, detect conflicts, create linked PRs, PR threads/comments, resolve identity. |
| `workitem-templating` | Templating (the "what") | Comment markers, Spike + PBI work-item bodies, AC format, Definition of Ready checklist, build-plan body, feedback/completion comments, E2E attestation, PR review verdict, PR title/body, branch naming. No tracker calls. |

## Workflow Chain

This section is the **single owner** of the pipeline chain. Skills link here
("`AGENTS.md`, Workflow Chain") instead of describing their neighbors'
internals — keep next-step prose in the skills to one sentence.

- **Spike path:** `create-spike` investigates a plain-language problem → creates
  a **Spike** work item. Human reviews the findings.
- **Refine path:** `refine-workitem` interrogates the human against the spike's
  blanks → creates the buildable unit (testable ACs, Definition-of-Ready
  record) + child Tasks, linked to the spike.
- **Build path:** `build-from-workitem` gates on the Definition of Ready, plans
  (with adversarial critique + AC-traceability table + proposed Task changes —
  the child Tasks are provisional until plan approval), waits for the human-only
  `agent-ready` tag, reconciles the Tasks per the approved plan, builds Task by
  Task, verifies, opens the linked PR.
- **Review path:** `review-workitem-pr` (fresh session) posts an advisory
  verdict on the PR against the ACs and plan. The human merges.
- **Retro path:** `pipeline-retro` feeds escaped defects and human corrections
  back into the skill/template/config files above, via a reviewed PR.

Every orchestrator calls `azure-devops` for every ADO operation and
`workitem-templating` for every piece of posted content. Triage and security
chains are out of scope for this example.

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

Two states ride on **comment tokens** rather than tags (to avoid tag
proliferation): `tokens.refinement_needed` (posted by the build skill's DoR
gate when a work item fails the Definition of Ready) and `tokens.dor_waiver`
(**human-only**, overrides the gate for deliberately below-standard items —
same rule class as `agent-ready`). Token and marker values live in
`ado.config.yml`; formats live in `workitem-templating`.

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
