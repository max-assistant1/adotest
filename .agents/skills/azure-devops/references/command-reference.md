# Azure DevOps — Command Reference

> Quick one-line lookup for every operation. Full details, gotchas, and auth
> notes live in `work-item-operations.md` and `repo-and-pr-operations.md`.
> Two constraints apply throughout: pass `--detect false` on every
> `az boards` / `az repos` command, and work-item comment bodies are HTML while
> PR descriptions are Markdown.

## Command Reference

| Operation | Command |
| --- | --- |
| Auth check | `az account show` / `az devops project show` |
| Detect process | `az devops invoke --area core --resource projects --query-parameters includeCapabilities=true` |
| List work-item types | `az devops invoke --area wit --resource workitemtypes` |
| List type states | `az devops invoke --area wit --resource workitemtypestates … type=<urlenc>` |
| Fetch work item | `az boards work-item show --id <id> --output json` |
| Create work item | `az boards work-item create --type <type> --title … --description <html>` |
| Update title/description | `az boards work-item update --id <id> --title … --description <full html>` |
| Link parent/child | `az boards work-item relation add --id <child> --relation-type parent --target-id <parent>` |
| List child items | `az boards work-item show --id <parent> --expand relations` → `Hierarchy-Forward` rels |
| Set state | `az boards work-item update --id <id> --state "<state>"` |
| Fetch comments | `az devops invoke --area wit --resource comments …` |
| Read tags | `az boards work-item show --id <id> --query "fields.\"System.Tags\""` |
| Add tag (union) | `az boards work-item update --id <id> --fields "System.Tags=<tag>"` |
| Remove tag | REST PATCH `op: replace` `/fields/System.Tags` + `vso.work_write` PAT |
| Add comment | `az boards work-item update --id <id> --discussion "…"` |
| Edit comment | `az devops invoke … --resource comments --http-method PATCH` |
| Current user | `az account show --query user.name -o tsv` (sanitize handle) |
| List PRs | `az repos pr list --repository <repo> --status active` |
| Create PR | `az repos pr create --repository <repo> --work-items <id> …` |
| Fetch PR + links + diff | `az repos pr show --id <prId>` / `az repos pr work-item list --id <prId>` / `git diff origin/<target>...origin/<source>` |
| List PR threads | `az devops invoke --area git --resource pullRequestThreads … --http-method GET` |
| Add/update PR comment | `az devops invoke --area git --resource pullRequestThreads … --http-method POST` (update: `pullRequestThreadComments` + PATCH) |
| PR web URL | `echo "$ORG_URL/$PROJECT/_git/$REPO/pullrequest/<prId>"` |
