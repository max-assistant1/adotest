# E2E Attestation Comment

Format: **Markdown** (posted on the **PR**). See SKILL.md for the
HTML-vs-Markdown rule.

Posted on the PR only if the E2E phase ran (it runs in `build-from-workitem`
Step 10 and is posted in Step 14).
Serves as the verification record when E2E does not run in CI.

```markdown
> **🏗️ build-from-workitem-agent**

## E2E Test Attestation

Local E2E tests passed. This comment serves as the verification record.

| Field | Value |
|-------|-------|
| **Commit** | `<commit-sha>` |
| **Command** | `<verify.e2e command from ado.config.yml>` |
| **Result** | ✅ All passed |

### Test Summary

<fenced code block containing the test runner's summary line,
e.g. `12 passed, 1 skipped in 45.32s`>

### Tests Executed
- `<test>` — PASSED
- `<test>` — PASSED
```

Include **every** test that ran (not just new ones). Note any skips and why.
