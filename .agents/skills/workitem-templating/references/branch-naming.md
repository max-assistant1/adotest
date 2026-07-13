# Branch Naming

Prefix from the plan's work-item type: `<type>/`, where `<type>` is one of the
config `commit_types` values (defaults: `feat`, `fix`, `refactor`, `chore`,
`perf`, `docs` — e.g. `feat` → `feat/`).

Full form:

```
<prefix><work-item-id>-<short-description>/<user-handle>
```

The `<user-handle>` is the portion of the signed-in UPN before `@` (from the
`azure-devops` skill's `current-user` op). Example: `feat/1234-add-pagination/tim`.
