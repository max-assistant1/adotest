# Azure DevOps — Identity, Repos & PR Operations

> Global constraints these operations depend on (restated from `SKILL.md` so
> this file is safe to open in isolation):
> - **Pass `--detect false` on every `az boards` / `az repos` command.** All
>   commands below include it.
> - **PR descriptions render Markdown** (unlike work-item comments, which are
>   HTML) — the `workitem-templating` PR body stays Markdown.
> - **A PR's `.url` is the API URL, not the human-facing web URL.** Construct
>   the web URL from config (`$ORG_URL/$PROJECT/_git/$REPO/pullrequest/<prId>`).

### op: current-user

Resolve the signed-in identity for branch naming:

```bash
# Prefer account user.name — on MSA orgs it is clean (max-assistant1@outlook.com).
az account show --query user.name -o tsv
# az ad signed-in-user show returns an MSA UPN like
#   max-assistant1_outlook.com#EXT#@maxassistant1outlook.onmicrosoft.com
# whose local part contains '#EXT#' — branch-hostile. Avoid it for the handle.
```

Derive a short handle (portion before `@`) and **sanitize** it for a git branch
name — strip `#EXT#` and lowercase/replace anything outside `[a-z0-9-]`:

```bash
HANDLE=$(az account show --query user.name -o tsv \
  | sed 's/@.*//; s/#EXT#//' | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9-' '-' \
  | sed 's/-\+/-/g; s/^-//; s/-$//')
```

### op: detect-conflicts

Before building, check for an in-flight branch or PR for this work item.

```bash
# Existing remote branch referencing the work-item id. Anchor the match to the
# `<prefix>/<id>-` branch convention — a bare `grep -i "<id>"` false-positives on
# any branch that merely contains the digits (e.g. `feat/1123-…` for id 11).
git fetch origin
git branch -r | grep -iE "/(feat|fix|refactor|chore|perf|docs)/<id>-"

# Existing active PR already linked to this work item
az repos pr list \
  --repository "$REPO" --status active --detect false \
  --query "[?contains(to_string(workItemRefs[].id), '<id>')].{id:pullRequestId,title:title,url:url}" \
  --output json
```

If a linked active PR exists, report it and stop — do not open a competing PR.

### op: create-pr (linked to work item)

Create the PR in Azure Repos and link the work item natively:

```bash
az repos pr create \
  --repository "$REPO" \
  --source-branch "<branch>" \
  --target-branch main \
  --detect false \
  --title "<conventional-commit title>" \
  --description "<PR body from workitem-templating>" \
  --work-items <id> \
  --output json
```

`--work-items` establishes the link. There is **no `Closes #N` string** in ADO:
the work item does not auto-close via the description. Closure happens per the
project's PR-completion policy on the linked work item. PR descriptions **do**
render Markdown (unlike work-item comments), so the `workitem-templating` PR body
stays Markdown.

**Report the human-facing web URL — construct it, don't echo `.url`.**
`az repos pr show --id <prId> --query "url"` returns the **API** URL (GUID-based
`_apis/git/repositories/<guid>/pullRequests/<id>`), which is not clickable. Build
the web URL from config instead:

```bash
echo "$ORG_URL/$PROJECT/_git/$REPO/pullrequest/<prId>"
```

### op: report-urls

Surface clickable URLs for the human:

```bash
# Work item (this web URL form is correct)
echo "$ORG_URL/$PROJECT/_workitems/edit/<id>"
# PR — construct the web URL; do NOT echo the API `.url` (see create-pr)
echo "$ORG_URL/$PROJECT/_git/$REPO/pullrequest/<prId>"
```
