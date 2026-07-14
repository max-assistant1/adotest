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
| `create-spike` | Orchestration (the "when") | Stateful state machine over a **Spike**'s tags + findings comment: stub → deep investigation via `principal-engineer-reviewer` → findings comment → human feedback loop → human-only outcome tags → PBI stubs or drop-close. Delegates all tracker calls and content to the two layer skills. |
| `refine-workitem` | Orchestration (the "when") | Turns PBI stub(s) or no-spike units (human-authored PBIs) — one or more related per session — into **buildable units** + child Tasks: one interrogation round per unit, testable `AC-n` acceptance criteria, Definition-of-Ready self-check. Splits an oversized unit into related sibling PBI stubs. Prequel to `build-from-workitem`. |
| `build-from-workitem` | Orchestration (the "when") | Stateful state machine over a work item's tags + comments: DoR gate → plan (+ adversarial critique, AC traceability, proposed Task changes) → human `agent-ready` gate → Task reconciliation → build → verify → PR. Delegates all tracker calls and content to the two layer skills. |
| `review-workitem-pr` | Orchestration (the "when") | Fresh-session, advisory review of a PR against its work item's ACs and the approved plan; posts a verdict comment on the PR. Never merges, never tags. |
| `pipeline-retro` | Orchestration (the "when") | Learning loop: maps an escaped defect or human correction to the pipeline file that let it through and proposes the minimal edit (human-approved, via PR). |
| `azure-devops` | Integration (the "how") | The only skill that runs `az`. Fetch/update work items, read/write tags, add/edit comments, hierarchy/provenance links, detect conflicts, create linked PRs, PR threads/comments, resolve identity. |
| `workitem-templating` | Templating (the "what") | Comment markers, Spike + PBI work-item bodies, AC format, Definition of Ready checklist, build-plan body, feedback/completion comments, E2E attestation, PR review verdict, PR title/body, branch naming, per-Task implementer packet, planner spike-context block. No tracker calls. |

## Workflow Chain

This section is the **single owner** of the pipeline chain. Skills link here
("`AGENTS.md`, Workflow Chain") instead of describing their neighbors'
internals — keep next-step prose in the skills to one sentence.

```
Spike (investigation) ──spike-pbi──▶ PBI stub ──────┐
                                                    ├──refine-workitem──▶ buildable unit ──build-from-workitem──▶ PR
human-authored PBI (a no-spike unit) ───────────────┘                       ├─ Task 1
                                                                            ├─ Task 2
                                                                            └─ Task 3
```

The **buildable unit** is the process model's Scrum *Product Backlog Item*,
Agile *User Story*, or Basic *Issue* (discover it via the `azure-devops`
`detect-process` op — never hardcode the type), decomposed into child
**Tasks**, each an independently implementable slice. A Spike is never a build
target — the buildable unit refined from its stubs is. (On a `refine-workitem`
split of an oversized unit, an optional container Feature/Epic parents the
narrowed unit and its sibling stubs.)

- **Spike path:** `create-spike` is stateful: creates a **Spike** stub →
  investigates → posts the findings comment → iterates on human comments. A
  human resolves it via the human-only outcome tags: `spike-pbi` creates
  provenance-linked **PBI stubs** (story + non-goals, deliberately below the
  Definition of Ready) and closes the spike; `spike-drop` closes it with the
  reasoning preserved.
- **Refine path:** `refine-workitem` interrogates the human against the
  blanks → produces the buildable unit (testable ACs, Definition-of-Ready
  record) + child Tasks. It accepts **stub(s) or no-spike unit(s)** —
  one or more related units per session, one interrogation round each — never
  a raw Spike (a spike is resolved via `create-spike` first). A stub's
  `related` link leads back to the spike's marked **findings comment**
  (findings live there, not in the description); a stub is filled in place,
  not duplicated. A **no-spike unit** is a human-authored PBI or the
  plain-language fallback — anything without spike provenance. It arrives
  without the spike path's investigation and findings review, so it gets an
  adversarial draft critique before its interrogation round
  (`refine-workitem` Step 2b).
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

Workflow state rides on **work-item Tags** (configured in `ado.config.yml`):

| Tag | Meaning |
| --- | --- |
| `triage-needed` | Not yet triaged — build skill stops. Human-applied; no skill in this example sets it (triage is out of scope). |
| `review-ready` | Refined PBI (refine) or spike findings (spike) posted, awaiting human review. |
| `plan-ready` | Build plan posted, awaiting human review; replaces `review-ready` when the plan lands (build). |
| `agent-ready` | **Human-only gate.** Authorizes the agent to build. An agent must never apply this tag. |
| `in-progress` | Build underway. |
| `pr-opened` | PR created and linked to the work item. |
| `investigating` | Spike investigation underway (stub created, findings pending). |
| `spike-pbi` | **Human-only gate.** Resolves the spike into PBI stub(s). An agent must never apply it. |
| `spike-drop` | **Human-only gate.** Resolves the spike as no-action. An agent must never apply it. |

Two states ride on **comment tokens** rather than tags (to avoid tag
proliferation): `tokens.refinement_needed` (posted by the build skill's DoR
gate when a work item fails the Definition of Ready) and `tokens.dor_waiver`
(**human-only**, overrides the gate for deliberately below-standard items —
same rule class as `agent-ready`). Token and marker values live in
`ado.config.yml`; formats live in `workitem-templating`.

## Configuration

`ado.config.yml` at the repo root is the single genericization seam: connection
details, the state tag names, the `verify.precommit` / `verify.e2e` commands
(replacing OpenShell's hardcoded `mise run …`), and `docs_impact_paths`.
Machine-local values — paths that differ per clone/machine, e.g. `code_repo`
(the local clone of the code repo) — live in `ado.config.local.yml`
(gitignored; template: `ado.config.local.example.yml`). Verification always
runs through `scripts/verify.sh [precommit|e2e]`, which resolves the toolchain
from this repo's mise env and runs the configured command inside the code repo.

## Commits

- Use [Conventional Commits](https://www.conventionalcommits.org/):
  `<type>(<scope>): <description>`.
- Reference the work item with `AB#<id>` in the commit body.
