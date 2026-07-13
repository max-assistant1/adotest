---
name: port-skill
description: Port an OpenShell agent skill into the adotest ADO example, preserving the OpenShell agentic content and structure while adapting every GitHub/tracker mechanic to Azure DevOps (Boards work items + Azure Repos). Keeps the three-skill separation (orchestration / azure-devops / workitem-templating) and produces the port already in progressive-disclosure shape (lean SKILL.md + focused references). Trigger keywords - port skill, port openshell skill, convert skill to ado, adapt skill to azure devops, openshell to ado, new ado skill.
---

# Port an OpenShell Skill to the ADO Example

Port one or more additional agent skills from the **OpenShell** repo into the
**adotest** ADO example, keeping the OpenShell agentic content and structure as
the backbone while adapting every GitHub/tracker mechanic to Azure DevOps
(Boards work items + Azure Repos). The ported skill must land **already in the
progressive-disclosure shape** — a lean, always-loaded `SKILL.md` plus focused
`references/` docs — not as a monolith to be split later.

This prompt combines two approaches that worked well before:
- **Porting** (the OpenShell→ADO conversion): stay close to OpenShell's file
  content and structure for the agentic part; keep ADO integration and content
  templating as separate concerns; propose a plan and let me grill it before
  building.
- **Progressive disclosure** (the SKILL.md restructure): keep the always-loaded
  body lean; push verbose, phase-specific, or rarely-co-used content into
  `references/`; drive it all from a routing table.

## Inputs (fill in at invocation)

- **Skill(s) to port:** `<openshell skill name(s)>` — e.g. `create-spike`,
  `triage-issue`, `review-security-issue`, `create-github-pr`. If not given, ask.
- **OpenShell repo path:** `openshell_repo` in `ado.config.local.yml`
  (machine-local, gitignored) — the source of truth for the agentic content;
  read the skill there, don't reconstruct from memory. If unset, ask.
- **ADO example path:** the root of this repo (the directory holding
  `ado.config.yml`) — the target.

If porting several skills, do them one at a time: full analyse → plan → grill →
build → verify loop per skill, unless I say otherwise.

## Ground rules

- **Read first, don't assume.** Read the OpenShell source skill in full, and read
  the existing ADO skills (start with `build-from-workitem`, `azure-devops`,
  `workitem-templating`) and `ado.config.yml` to learn the conventions already in
  place. Reuse what exists; don't reinvent it.
- **`ado.config.yml` is the only genericization seam.** Never hardcode org /
  project / repo / tag names / types / verify commands — read them from config,
  exactly as the existing skills do.
- **Keep the three-concern separation intact.** This is the core of the ADO port:
  - **Orchestration** (the ported skill's own logic — the "when"): stays as close
    as possible to the OpenShell skill's content, structure, and wording. This is
    where the OpenShell character is preserved.
  - **`azure-devops`** (the "how"): the ONLY skill that runs `az`. Any tracker
    operation the ported skill needs (create/fetch/link/state/tags/comments/PR/
    query) must be a named op here. Add new ops if the port needs them; don't
    inline `az` into the orchestrator.
  - **`workitem-templating`** (the "what"): ALL posted content — comment markers,
    bodies, PR title/body, attestations. Any new content the port needs is a new
    template here; don't inline content into the orchestrator.
- **Map GitHub → ADO faithfully.** Translate every GitHub-ism to its ADO analogue
  (see the mapping table below), and record any that has no clean equivalent as an
  open question for me rather than papering over it.
- **Don't commit unless I ask.**

## GitHub → ADO mapping (the mechanics that change)

| OpenShell / GitHub | Azure DevOps analogue |
| --- | --- |
| `gh issue` / GitHub issue | Boards **work item** (type per process: PBI/User Story/Issue; Feature; Task) |
| `state:*` labels | work-item **Tags** (configured in `ado.config.yml`) |
| Label add/remove (atomic) | Tag add = union (`--fields`); **remove = REST `op:replace`** (read-modify-write, `vso.work_write` PAT) |
| `Closes #N` in PR body | `az repos pr create --work-items <id>` + `AB#<id>` mentions; closure via board policy |
| Issue/PR comments (Markdown) | Work-item comments are **HTML**; Azure Repos **PR** bodies are Markdown |
| `gh` auth (token) | `az login` (Entra ID); a scoped **PAT** only where an op documents it needs one |
| `gh` CLI | `az boards` / `az repos` — always with `--detect false`; `az devops invoke` for preview REST (`7.1-preview`, not `7.1-preview.3`) |
| Hardcoded `mise run …` verify | `verify.precommit` / `verify.e2e` from `ado.config.yml` |

If the source skill leans on a GitHub mechanic not in this table (Actions,
Projects, Discussions, review threads, etc.), surface it in the plan — don't
silently invent an ADO behavior.

## Progressive-disclosure structure (how the ported skill must be shaped)

Produce the port already in this shape — mirror how the existing three ADO skills
are organized:

- **Frontmatter** (`name` + `description` + trigger keywords) is ALWAYS in
  context — keep it tight and accurate; it is the whole basis for the skill
  triggering.
- **`SKILL.md` body** loads in full every time the skill triggers — keep it to:
  the global rules / cross-cutting conventions, the state or decision model, and a
  **routing table** ("when you're doing X → open `references/foo.md`"). This is the
  cost you are keeping low.
- **`references/<topic>.md`** load ONLY when opened — so verbose, phase-specific,
  or rarely-co-used content (per-command detail, full template bodies, worked
  examples, large tables) belongs there. Group content that is always used
  together into one file; keep unrelated content in separate files so each loads
  independently.
- **Point, don't restate** (the pipeline's cross-reference norm — also in
  `pipeline-retro` Growth rules). A reference file *names* the global rules it
  depends on and links their owner; it never re-specifies parameters (numbers,
  token strings, enums — those live in one owner file or `ado.config.yml`).
  Two exceptions: safety rules may be restated where they protect something,
  marked `(restated deliberately; owner: <skill>)`; and executable command
  lines naturally carry their flags (`--detect false`) — that is not
  restatement. Run `scripts/lint-pipeline.sh` after the port.
- **Preserve conceptual names** of templates/ops/sections, because the other
  skills cross-reference them by name.
- **Don't split for its own sake.** If the ported skill is genuinely small, a
  single lean `SKILL.md` is fine — say so rather than manufacturing references.

## Process

1. **Analyse.** Read the OpenShell source skill(s) in full and the existing ADO
   skills. Produce a mapping: which parts are pure agentic orchestration (port
   near-verbatim), which parts are tracker calls (route to / extend
   `azure-devops`), which parts are content (route to / extend
   `workitem-templating`). List every GitHub mechanic that needs an ADO analogue
   and every new `azure-devops` op or `workitem-templating` template the port
   requires.
2. **Propose a plan and let me grill it.** Present: the file layout (new
   `SKILL.md` + `references/*` for the ported skill), the new ops/templates to add
   to the other two skills, the GitHub→ADO decisions, and anything with no clean
   equivalent. STOP and wait for my review — do not build until I approve.
3. **Build** the approved plan:
   - Create the ported skill in progressive-disclosure shape.
   - Add any new named ops to `azure-devops` (with the `--detect false` /
     `7.1-preview` / PAT caveats already used there), and any new templates to
     `workitem-templating`. Keep all `az` out of the orchestrator and all content
     out of it too.
   - Wire cross-references by name via routing tables and relative links.
4. **Verify no breakage.** Grep the `.agents/` tree for references to the skills
   and section/op/template names you added or touched; confirm every name resolves
   via a routing table + reference. Confirm the port reads config, never hardcodes,
   and preserves the OpenShell agentic intent. Report anything that would break.
5. **Summarize.** Report: the new file list (with SKILL.md body line count kept
   lean), the ops/templates added to the other two skills, the GitHub→ADO
   decisions made, cross-references verified, and any open question that still
   needs a human call. Do NOT commit unless I ask.

## Constraints

- Preserve the OpenShell skill's agentic meaning and, where it maps cleanly, its
  wording and structure — this is a port, not a rewrite.
- All `az` lives in `azure-devops`; all posted content lives in
  `workitem-templating`; the ported skill only orchestrates.
- Match the tone, structure, and formatting of the existing ADO skill files.
- Touch `ado.config.yml`, `mise.toml`, `AGENTS.md`, `README.md` only if a port
  genuinely requires it — and if so, call it out separately with the reason.
