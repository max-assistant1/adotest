# Create Spike — Branch C: Resolve

> **Global context (from [SKILL.md](../SKILL.md)).** Runs only when a
> **human** has applied an outcome tag — `spike-pbi` or `spike-drop`
> (human-only; an agent never applies, requests, or assumes one). Both tags
> present is a conflict: report and stop. Branch B runs first if unanswered
> human comments exist. All templates come from `workitem-templating`
> [spike-resolution.md](../../workitem-templating/references/spike-resolution.md).

## C-PBI: outcome `spike-pbi`

1. **Derive the stub set from the findings comment.** The Recommended Outcome
   section proposes how many buildable units and their one-line stories; the
   human's tag approves the findings as a whole. If a human comment adjusted
   the partition ("make the cache change its own PBI"), follow the comment.
   Each stub gets: a story (no "and" joining two capabilities), context
   distilled from the findings, non-goals (including each sibling's scope),
   and a title typed from the Scope Assessment.
2. **Detect the buildable-unit type** via the `azure-devops` `detect-process` /
   `list-work-item-types` op — never hardcode PBI/User Story/Issue.
3. **Create each stub** (`create-work-item`, HTML stub body, **no tags**) and
   **link provenance** (`link-work-items`, relation `related`, stub → spike).
   Verify via `--expand relations` filtered for `System.LinkTypes.Related`
   (see the `link-work-items` gotcha) — not the add command's return value,
   and not `list-child-work-items`, which is blind to `related` links.
   Stubs follow the stub contract owned by `spike-resolution.md` (they
   deliberately fail the Definition of Ready).
4. **Post the PBI resolution comment** on the spike (lists the created stub
   IDs), via `add-comment`.
5. **Close the spike**: `azure-devops` `set-state` with the Spike type's
   completion state from `list-work-item-type-states` — never hardcode the
   state name.
6. **Report**: the stub URLs (`report-urls`), the closed spike, and the next
   step —

   > Each stub needs refinement via `refine-workitem` (acceptance criteria,
   > child Tasks, Definition of Ready) before it can build — related stubs may
   > be refined together in one session. (The full chain is in `AGENTS.md`,
   > "Workflow Chain".)

**Delegating the write batch.** With two or more stubs, Steps 3 and 5 are a
pure write batch (CREATE / LINK / SET-STATE / VERIFY) — prefer the `ado-ops`
sub-agent per the `azure-devops` skill's *Delegated batch writes* section
(mechanism, thresholds, and partial-failure recovery live there). Step 4 stays
inline either way — the ado-ops manifest has no comment verb; post the
resolution comment after the sub-agent returns, folding in the returned stub
IDs. A single-stub resolve stays entirely inline.

## C-Drop: outcome `spike-drop`

1. **Post the drop resolution comment** (the human's stated reason if they
   left one, else the findings' recommendation — the *why* must be recorded).
2. **Close the spike** (`set-state`, completion state from
   `list-work-item-type-states`).
3. **Report**: the spike is closed, the reasoning is preserved in the
   discussion, and no work items were created.

## Guards

- **Both outcome tags present** → conflict; report and stop. A human removes
  one, then re-run.
- **Outcome tag but no findings comment** → the human tagged an uninvestigated
  stub. Report that resolution requires findings and route to Branch A′
  behavior on the next run — do not fabricate findings to resolve against.
- **Already closed** → Step 1 of SKILL.md stops before reaching this branch;
  resolution is idempotent only in that re-running on a closed spike reports
  rather than re-creates stubs.
