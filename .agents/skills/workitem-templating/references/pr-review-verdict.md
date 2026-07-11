# PR Review Verdict (PR comment)

Format: **Markdown** (Azure Repos **PR** comment — PRs render Markdown; only
work-item comments are HTML. See SKILL.md.)

Used by the `review-workitem-pr` skill, posted via the `azure-devops`
`add-pr-comment` op. Carries the **PR-review marker** — the literal token
`pr-review-agent` — so a re-run can find its own previous verdict and update
rather than duplicate.

**Thread status:** the verdict is advisory, so post the thread with a
**non-blocking** status (`closed` = 4 or `byDesign` = 5, per the
`add-pr-comment` op) — an `active` (1) thread blocks merge under an "all
comments must be resolved" branch policy, forcing the human to resolve a
comment that needs no action. Exception: post a `REQUEST CHANGES` verdict as
`active` — there, blocking-until-addressed is the point.

```markdown
> 🔎 **pr-review-agent**

## Review verdict: <APPROVE | APPROVE WITH NOTES | REQUEST CHANGES>

Reviewed against work item **AB#<id>** (acceptance criteria) and its approved
build plan, at commit `<sha>`.

### AC verification

| AC | Verdict | Evidence |
| --- | --- | --- |
| AC-1 | ✅ met | `<file>:<line>` + `test_<slug>__ac1` |
| AC-2 | ✅ met | … |
| AC-3 | ⚠️ partial | <what is missing — be specific> |
| AC-4 | ❌ not met | <what the diff actually does instead> |

<!-- One row per AC in the work item — an AC with no row is a review gap, not
     an implementation pass. -->

### Plan adherence

<"Matches the approved plan." | List each deviation: what the plan said, what
the diff does, whether the deviation is justified and was noted in the PR body.>

### Findings

<Numbered list, most severe first. Each: file:line, the defect, and a concrete
failure scenario. "None." is a valid and common entry — do not pad.>

### Notes

<Optional: soft observations that do not block — naming, docs, test coverage
suggestions. Omit the section if empty.>
```

## Verdict semantics

- **APPROVE** — every AC met, no deviations or only justified+documented ones,
  no findings.
- **APPROVE WITH NOTES** — every AC met; only soft notes or justified
  deviations remain.
- **REQUEST CHANGES** — any AC partial/not-met, any unjustified plan deviation,
  or any correctness finding.

The verdict is **advisory**: the human merge decision remains the gate (the
board's PR-completion policy closes the work item). The reviewer never merges,
never edits the branch, and never applies tags.
