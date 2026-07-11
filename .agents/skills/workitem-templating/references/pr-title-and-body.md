# PR Title & Body

Both are **Markdown** (Azure Repos PR). See SKILL.md for the HTML-vs-Markdown
rule.

## PR Title

Conventional Commits, `<type>` from the plan's work-item type:

```
<type>(<scope>): <short description>
```

## PR Body

```markdown
> **🏗️ build-from-workitem-agent**

## Summary
<1-3 sentences describing what was built and the approach taken>

## Related Work Item
AB#<work-item-id>

Provenance: Spike #<id> → Feature #<id> → **#<id>** (this PR) → Tasks #<id>/#<id>/…
<!-- omit any tier that doesn't exist -->

## Child Tasks (all Done)
- **#<id>** <title> — ✅ Done
- **#<id>** <title> — ✅ Done
<!-- omit this section if the unit had no child Tasks -->

## Changes
- `<file1>`: <what changed and why>
- `<file2>`: <what changed and why>

### Deviations from Plan
<any deviations from the approved plan, or "None — implemented as planned">

## Testing
- [x] Project checks pass (`verify.precommit`)
- [x] Unit tests added/updated
- [x] E2E tests added/updated (if applicable)

**Tests added:**
- **Unit:** <test file(s) and what they cover>
- **Integration:** <test file(s), or "N/A">
- **E2E:** <test file(s), or "N/A">

## Checklist
- [x] Follows Conventional Commits
```

`AB#<id>` is the Azure Boards mention syntax; combined with the PR's
`--work-items` link it associates the PR with the work item.
