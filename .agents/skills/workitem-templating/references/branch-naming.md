# Branch Naming

Prefix from the plan's work-item type:

| Work item type | Branch prefix |
| --- | --- |
| `feat` | `feat/` |
| `fix` | `fix/` |
| `refactor` | `refactor/` |
| `chore` | `chore/` |
| `perf` | `perf/` |
| `docs` | `docs/` |

Full form:

```
<prefix><work-item-id>-<short-description>/<user-handle>
```

The `<user-handle>` is the portion of the signed-in UPN before `@` (from the
`azure-devops` skill's `current-user` op). Example: `feat/1234-add-pagination/tim`.
