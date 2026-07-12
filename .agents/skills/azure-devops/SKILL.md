---
name: azure-devops
description: Talk to Azure DevOps Boards and Repos from an agent workflow. Fetch and update work items, read/write work-item tags, add and edit discussion comments, resolve the signed-in identity, and create pull requests linked to work items. This is the only skill that invokes the `az` CLI. Trigger keywords - azure devops, ado, work item, az boards, az repos, boards work-item, repos pr, work item tags, work item comment.
---

# Azure DevOps Integration

This skill is the **integration layer** for the ADO agentic workflow. It exposes
a set of named operations that other skills (`build-from-workitem`,
`workitem-templating`) call by name. It is the **only** skill that runs `az`.

Two other skills sit on top of it:

- `build-from-workitem` — the orchestrator (the "when")
- `workitem-templating` — the comment/PR bodies (the "what")

This skill is the "how to talk to ADO". It contains no decision logic and no
content templates — only the mechanics.

## Configuration

All connection and naming details come from `ado.config.yml` at the example
root. Read it first. Referenced values below:

- `organization`, `project`, `repository`
- `tags.*` — the state tags (`triage-needed`, `review-ready`, `agent-ready`,
  `in-progress`, `pr-opened`)

## Global rules (apply to every operation)

These two constraints are cross-cutting — they hold for every operation below,
so keep them in mind before opening any reference file.

### Two environment gotchas (validated against a live org)

- **Disable auto-detect.** `az boards` / `az repos` try to infer the org/project
  from the current git remote and print a warning (or fail) when the remote is
  not an Azure DevOps URL — common when the code repo is elsewhere. Pass
  `--detect false` on every `az boards` / `az repos` command — and pass
  `--organization "$ORG_URL"` explicitly rather than relying on
  `az devops configure` defaults, which fresh contexts (sub-agents, new
  sessions) may not have set. All commands below include both.
- **Work-item comments are HTML, not Markdown.** The discussion stores and
  renders HTML. Markdown (`> `, `**`, `##`) is escaped and shown literally. The
  `workitem-templating` skill therefore emits **HTML** comment bodies, and
  comment classification matches an HTML-surviving literal (e.g. the
  `markers.plan` value from config), not a Markdown prefix. (Azure Repos **PR** descriptions do render Markdown —
  only work-item comments are HTML.)

## ADO ≠ GitHub — behaviors to keep in mind

1. **No `Closes #N`.** Link via `--work-items`; closure is governed by the
   board's PR-completion policy, not the PR description.
2. **Tag *adds* are a union; tag *removes* need REST `op: replace`.**
   `--fields "System.Tags=…"` can only add (union), never remove — removal uses a
   `vso.work_write` PAT + JSON-Patch `replace` (see `remove-tag`). Always re-read
   fresh before rebuilding, so a concurrent human edit (e.g. `agent-ready`) is not
   clobbered.
3. **Comment editing uses a preview REST endpoint** (`az devops invoke`), not a
   first-class `az boards` command.
4. **Comments are fetched separately** from the work item, via the Comments API.
5. **Work-item types & states are process-specific** (Basic/Agile/Scrum). Detect
   them (`detect-process`, `list-work-item-type-states`); never hardcode.
6. **PR `.url` is the API URL, not the web URL.** Construct the web URL from config.

## Routing — which reference to open

Each reference file restates the global gotcha(s) it depends on, so it is safe
to open in isolation.

| When you're doing… | Open |
| --- | --- |
| First-time install / auth (`az login`, Entra ID), minting a Git-transport PAT, or verifying ADO is reachable before doing anything | [references/setup.md](references/setup.md) |
| Any Boards work-item operation — `fetch-work-item`, `detect-process` / `list-work-item-types`, `list-work-item-type-states`, `create-work-item`, `link-work-items`, `list-child-work-items`, `set-state`, `fetch-comments`, `read-tags`, `add-tag`, `remove-tag`, `add-comment`, `edit-comment` | [references/work-item-operations.md](references/work-item-operations.md) |
| Identity + Repos/PR operations — `current-user`, `detect-conflicts`, `create-pr`, `fetch-pr`, `list-pr-threads`, `add-pr-comment`, `report-urls` | [references/repo-and-pr-operations.md](references/repo-and-pr-operations.md) |
| A quick one-line command lookup for any operation | [references/command-reference.md](references/command-reference.md) |

## Delegated batch writes — the `ado-ops` agent

An orchestrator may execute a **write phase** (create + link + tag + verify)
through the `ado-ops` sub-agent (Agent tool, `subagent_type="ado-ops"` —
definition in `.claude/agents/ado-ops.md`, pinned to a cheap model; fall back
to running the ops inline if the type isn't available in the session) instead
of running the commands in its own window. The orchestrator authors every body
as an HTML **file** and passes a **write manifest** (CREATE / LINK /
SET-STATE / VERIFY — the shape is owned by the agent definition) referencing
those files; the agent reads this skill's references for command syntax and
returns the created IDs. This keeps the command mechanics and reference reads
out of the orchestrator's context.

Two boundaries:

- **Reads stay inline.** Any op whose output the orchestrator reasons over
  (`fetch-work-item`, `fetch-comments`, `read-tags`, `detect-process`) gains
  nothing from delegation — the data comes back into context anyway.
- **Batch only.** Delegate when the phase has ≥ ~4 write operations; below
  that, the agent's invocation overhead exceeds the savings (e.g.
  `create-spike`'s single create stays inline).
