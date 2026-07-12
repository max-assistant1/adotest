> **Global context (from [SKILL.md](../SKILL.md)).** This is **Branch C** (Build,
> Steps 4–14) and **Branch D** (Resume) of the `build-from-workitem` orchestrator;
> the state machine and Steps 1–3 live in SKILL.md. Two global rules bind
> everything here:
> - **The `agent-ready` tag is a human-only gate.** Never apply it, ask to apply
>   it, suggest automating it, or bypass the check by proceeding without it. Build
>   only proceeds because a human already applied it; if it is absent, stop and wait.
> - **Tag writes are read-modify-write, and removal is asymmetric.** *Adding* a tag
>   (e.g. `pr-opened`) is a simple `--fields` union add, but *removing* one (e.g.
>   `in-progress`/`review-ready`) requires the REST `op: replace` path with a
>   `vso.work_write` PAT. Always re-read fresh tags first and **preserve the
>   human-applied `agent-ready`**; never drop it.

## Branch C: Build

If the plan exists and the `agent-ready` tag is present (and neither
`in-progress` nor `pr-opened` is set), proceed with implementation.

### Step 4: Scope Check

Read the plan comment's **Complexity** and **Confidence** fields.

- **If Complexity is High or Confidence is Low**, warn the user:

  > "This work item is rated High complexity / Low confidence. The plan includes
  > open questions that may need human decisions during implementation.
  > Proceeding, but flagging this for your awareness."

  Continue — do not hard-stop. The human chose to apply `agent-ready`.

### Step 5: Conflict Detection

Use the `azure-devops` skill's `detect-conflicts` op. If a remote branch
referencing this work-item ID exists, report it and ask whether to continue on
that branch or abort. If an active PR already linked to this work item exists,
report it and stop — do not create a competing PR.

### Step 6: Create Branch

Determine the branch prefix from the plan's work-item type (see the
`workitem-templating` **Branch Naming** table). Get the user handle from the
`azure-devops` skill's `current-user` op, then:

```bash
git checkout main
git pull origin main
git checkout -b <prefix><id>-<short-description>/<user-handle>
```

### Step 7: Add `in-progress` Tag

Use the `azure-devops` skill's `add-tag` op to add `in-progress`.

### Step 7a: Reconcile Child Tasks per the Approved Plan

The plan comment's **Proposed Task Changes** section (see `workitem-templating`
`build-plan.md`) carries the corrections A1 step 2a found when mapping the plan
onto `refine-workitem`'s provisional contract slices. The human's `agent-ready`
on the plan authorized them; apply them now, before any implementation, so
Step 8 builds against a Task set that is true.

- **Section says `Task decomposition confirmed against code.`** → nothing to
  do; proceed to Step 8.
- **Idempotency first:** re-list the live children (`azure-devops`
  `list-child-work-items`) and diff against the proposed changes. Changes
  already applied (e.g. a resumed build) are a no-op — never apply twice.
- **Apply each remaining change** via the `azure-devops` skill:
  - `add` — `create-work-item --type Task` with the Task body format from
    `workitem-templating` `pbi-work-item.md`, then `link-work-items` (relation
    `parent`). Verify via `list-child-work-items`, not the add command's return
    value (known gotcha).
  - `edit #<id>` — update the Task's title/description to the corrected slice.
  - `remove #<id>` — set the Task to the type's *removed* state (discover real
    state names via `list-work-item-type-states`; e.g. Scrum `Removed`) and add
    a comment linking the plan. **Never delete** — a human may have touched it.
- **Re-verify the contract on the resulting set:** every AC still covered by
  ≥ 1 Task, every Task independently implementable and testable (DoR-9). A gap
  here means the proposed changes were incomplete — stop and report rather than
  build against a broken slicing.
- **Refresh the plan comment in place** (`edit-comment`): update the **Child
  Tasks** list and **AC Traceability** rows with the real post-reconciliation
  Task IDs, and add a footer revision line
  (`Revision <N> — Task reconciliation applied`).

The Task set is now settled — Steps 8–9a run against it.

### Step 8: Implement the Child Tasks, One at a Time

The plan's implementation steps map onto the buildable unit's child Tasks (from
Step 1 / plan A1). Implement them **one Task at a time**, driving each Task's
state through its lifecycle as you go. Discover the type's real state names with
the `azure-devops` `list-work-item-type-states` op — **do not hardcode**
`New`/`Active`; Scrum Tasks are `To Do → In Progress → Done`, Agile Tasks are
`New → Active → Closed`.

For **each** child Task, in plan order:

1. **Recite the contract:** re-read the Task's body and the plan's step(s) and
   AC-Traceability rows for this Task, and restate in one line the ACs this
   slice must satisfy. Late in a multi-Task build the plan sits mid-context —
   recitation pulls this Task's contract back into recent attention.
2. **Start it:** `azure-devops` `set-state` → the type's *in-progress* state
   (Scrum: `In Progress`).
3. **Implement that slice in a fresh implementer sub-agent** (Agent tool,
   `subagent_type="senior-swe-implementer"` — definition in
   `.claude/agents/senior-swe-implementer.md`; fall back to a general-purpose
   agent if the type isn't available in the session), not in this window —
   the orchestrator's context carries ADO mechanics and every prior Task's
   output, exactly the noise a fresh window avoids. The agent definition owns
   the implementer's working rules and summary format; the packet owns the
   content. Compose the **task packet** from the step-1 read and pass it
   inline:
   - the Task body (Slice / Covers / Out of scope / Independently testable via);
   - the plan's implementation step(s) and AC-Traceability rows for this Task,
     with their per-step `files:` pointers;
   - the PBI's Non-goals and Constraints — the binding decisions;
   - the resolved verify command (SKILL.md Prerequisites, "Toolchain PATH
     across the two-directory split").
   Nothing else goes in: no discussion history, no prior Tasks' tool output —
   the branch's commits are the sibling context, read from the repo
   just-in-time. Instruct the sub-agent to follow the plan (deviate only if
   it must, and report the deviation for the PR description), keep to minimal
   scope (only what this Task calls for; no unrelated refactors), implement
   the slice and its tests (Step 9's rules bind inside the sub-agent), run
   the check, and return a condensed summary: files changed, test names,
   check output, any deviation. Every ADO call, commit, and state transition
   stays in the orchestrator.
4. **Verify the slice:** run `verify.precommit` (commands owned by
   `ado.config.yml`; toolchain resolution per SKILL.md Prerequisites, "Toolchain
   PATH across the two-directory split") in the orchestrator, even though the
   sub-agent already ran it — a returned summary is a claim, not a gate.
   Red → fix it now, while this Task is
   still the active context; never transition a Task to Done on a red check.
   Step 10 remains the authoritative whole-branch gate.
5. **Commit the slice** (recommended — see below): a Conventional-Commit scoped
   to the Task, with `AB#<buildable-unit-id>` and an `Implements Task #<n>` line.
6. **Finish it:** `azure-devops` `set-state` → the *done* state (Scrum: `Done`).

**Per-Task vs single commit:** prefer **one commit per Task**. Each commit maps
1:1 to a Task, every commit carries `AB#<id>` so all associate to the buildable
unit, and the Task's Done transition lines up with its commit — cleaner ADO
provenance than one squashed commit. (A buildable unit with no child Tasks is a
single implicit slice: implement it, then proceed.)

**Keep each Task's tests independent.** Because Step 8 verifies each slice on
its own, a Task's tests must exercise only what that Task delivers — import at the
granularity the Task provides, not a later Task's surface. E.g. if one Task adds a
helper and a *later* Task exports it from the package, the helper Task's tests
should import from the module (`from pkg.module import helper`), and the
package-level import (`from pkg import helper`) belongs to the export Task. Otherwise
an early Task's check fails until a later Task lands, breaking the slice invariant.

Read the relevant source files before making changes.

### Step 9: Write Tests

Write tests per the plan's Test Plan section (for the current Task's slice),
following the project's existing conventions.

**Honor the plan's AC Traceability table:** every test it names
(`test_<slug>__ac<n>`) must exist with exactly that name and assert the AC it
maps to — this is what lets a later PR review verify the contract mechanically.
Additional tests beyond the table are welcome; missing named ones are not.

- **Unit tests** — alongside existing tests for the module. Cover new/changed
  behavior, edge cases, error paths. Ensure prior behavior still works.
- **Integration tests** — in the project's integration test dirs. Cover
  interactions between changed components, including error conditions.
- **E2E tests** — only if the plan calls for them. Cover the full user-facing
  workflow affected.

Use descriptive names that document intent, e.g.
`test_pagination_returns_correct_page_count`,
`test_rejects_negative_offset_parameter`.

### Step 9a: Gate — all child Tasks Done

Before verifying and opening the PR, confirm **every** child Task is in its done
state (re-list via `list-child-work-items` + `fetch-work-item` state). Do **not**
open the PR while any Task is still To Do / In Progress — the PR represents the
whole buildable unit. If a Task cannot be completed, stop and report which Task
and why.

### Step 10: Verify — Tests, Lint (Retry Loop)

Run once over the whole branch **after all Tasks are Done** (each Task already
passed `verify.precommit` in Step 8, but this whole-branch run is the
authoritative gate).

Verification uses the commands from `ado.config.yml`. Up to **3 attempts per
phase**.

#### Phase 1: Pre-commit (unit tests + lint + format)

```bash
# verify.precommit from ado.config.yml — run in the code repo.
# If the toolchain comes from this example's mise env, resolve it first (see
# SKILL.md Prerequisites, "Toolchain PATH across the two-directory split"):
#   UV=$(cd <example-dir> && mise which uv)
#   (cd <code-repo> && "$UV" run <lint/format/unit-test command>)
<your lint/format/unit-test command>
```

**If it fails:** read the errors, fix them (test failures, lint, formatting),
decrement the retry counter, try again. **If all 3 attempts fail**, stop and
report what passed, what failed, the specific errors from the last attempt, and
that manual intervention is needed. Do not proceed if Phase 1 is not green.

#### Phase 2: E2E (Conditional)

**Skip entirely** if `verify.e2e` is empty, or if no changed path matches
`verify.e2e_trigger_paths`. Check the changed paths:

```bash
git diff --name-only main
```

If E2E applies, run `verify.e2e` with the same 3-attempt retry loop. Distinguish
**test bugs** (the test is wrong) from **implementation bugs** (the code is
wrong) and fix accordingly. **If all 3 attempts fail**, stop and report which
tests fail, the output from the last attempt, whether the failures look like test
or implementation issues, and that manual intervention is needed. Do not proceed
if Phase 2 is not green.

### Step 11: Update Documentation

If the implementation touches any path in `docs_impact_paths` (from
`ado.config.yml`), update the affected docs in the same branch. Keep doc changes
scoped to the behavior that changed.

### Step 12: Commit and Push

With per-Task commits (Step 8), the branch already carries one Conventional
Commit per Task — each with `AB#<buildable-unit-id>`. Just push:

```bash
git push -u origin HEAD
```

If you did **not** commit per Task (single-commit fallback), commit the whole
change now (`<type>` from the plan's work-item type) before pushing:

```bash
git add <files>
git commit -m "$(cat <<'EOF'
<type>(<scope>): <short description>

AB#<id>

<brief explanation of what was implemented>
EOF
)"
git push -u origin HEAD
```

`AB#<id>` associates each commit with the Azure Boards work item.

### Step 13: Open PR

Build the PR title and body from the `workitem-templating` **PR Title** and
**PR Body** templates, then create the PR via the `azure-devops` skill's
`create-pr` op (which passes `--work-items <id>`). Display the PR web URL so it
is clickable.

Note: ADO has no `Closes #N` auto-close. The `--work-items` link plus `AB#<id>`
associate the PR; the work item closes per the board's PR-completion policy.

### Step 14: Post-Build Cleanup

#### Post the completion comment on the work item

Use the `workitem-templating` **Completion Comment** template, posted via the
`azure-devops` skill's `add-comment` op.

#### Post the E2E attestation on the PR (conditional)

If the E2E phase ran in Step 10, post the `workitem-templating` **E2E
Attestation** comment on the **PR** via the `azure-devops` skill's
`add-pr-comment` op (PR comments render Markdown). This is the verification
record, since E2E may not run in CI. Collect the tested commit SHA and the
runner summary. Include every test that ran; note skips and why.

#### Update tags

Remove `in-progress` and `review-ready`, and add `pr-opened`. Note the asymmetry
(see `azure-devops` `add-tag` / `remove-tag`): **adding** `pr-opened` is a simple
`--fields` union add, but **removing** `in-progress`/`review-ready` requires the
REST `op: replace` path with a `vso.work_write` PAT — a shorter `--fields` write
will *not* remove them. Always re-read fresh tags first and **preserve the
human-applied `agent-ready`** in the rebuilt string; never drop it.

Since this step both adds and removes, the simplest path is a **single**
`op: replace` to the final rebuilt string (here `agent-ready; pr-opened`): the
replace sets the whole Tags value, so it drops `in-progress`/`review-ready` and
adds `pr-opened` in one call — no separate union add needed.

#### Report

Report the PR web URL and the work-item URL (via the `azure-devops` skill's
`report-urls` op) so the user can monitor the PR's pipeline.

---

## Branch D: Resume In-Progress Build

If the `in-progress` tag is present, the skill was previously started but may not
have completed.

1. Check for an existing branch matching the work-item ID, anchored to the
   `<prefix>/<id>-` convention so a bare digit match doesn't false-positive
   (`git branch -r | grep -iE "/(feat|fix|refactor|chore|perf|docs)/<id>-"`).
2. If found, check it out and inspect state (uncommitted? committed but not
   pushed? pushed but no PR?).
3. Resume from the appropriate step (9, 10, 12, or 13). If any child Task is
   still To Do / In Progress, re-run **Step 7a** first — in its idempotent-apply
   mode only: apply proposed changes not yet reflected in the live children, and
   never re-derive changes from a plan revised after `agent-ready`. The Task set
   settles at plan-approval time.
4. If unrecoverable, report to the user and suggest starting fresh (remove the
   `in-progress` tag and re-run).
