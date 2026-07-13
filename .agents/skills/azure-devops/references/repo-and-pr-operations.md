# Azure DevOps — Identity, Repos & PR Operations

> Global constraints these operations depend on (restated from `SKILL.md` so
> this file is safe to open in isolation):
> - **Pass `--detect false` and `--organization "$ORG_URL"` on every
>   `az boards` / `az repos` command.** Do not rely on `az devops configure`
>   defaults being set — fresh contexts (sub-agents, new sessions) may not have
>   them. All commands below include both.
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
# The alternation is config `commit_types`, rendered here with the defaults —
# substitute if config changes.
git fetch origin
git branch -r | grep -iE "/(feat|fix|refactor|chore|perf|docs)/<id>-"

# Existing active PR already linked to this work item
az repos pr list \
  --repository "$REPO" --status active --detect false \
  --organization "$ORG_URL" --project "$PROJECT" \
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
  --organization "$ORG_URL" --project "$PROJECT" \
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

### op: fetch-pr

Fetch a PR's core fields, its linked work items, and its diff:

```bash
# Core fields: sourceRefName, targetRefName, status, lastMergeSourceCommit
az repos pr show --id <prId> --detect false \
  --organization "$ORG_URL" --output json

# Linked work items (ids)
az repos pr work-item list --id <prId> --detect false \
  --organization "$ORG_URL" --output json

# The diff — fetch and diff locally in the code repo (three-dot: changes on the
# source branch relative to the merge base):
git fetch origin
git diff origin/<target>...origin/<source>
```

### op: list-pr-threads

Enumerate a PR's comment threads — used to find an agent's previous comment by
its marker token (e.g. the `markers.pr_review` value) so a re-run updates instead of
duplicating. No first-class `az repos` command; use the REST API:

```bash
az devops invoke \
  --organization "$ORG_URL" \
  --area git --resource pullRequestThreads \
  --route-parameters project="$PROJECT" repositoryId="$REPO" pullRequestId=<prId> \
  --api-version 7.1-preview \
  --http-method GET \
  --output json
```

Each `.value[]` thread has `id` and `comments[]` (`id`, `content` — Markdown).
Same `7.1-preview` api-version caveat as the work-item Comments API.
**Validated live:** the route accepts the repository *name* as `repositoryId`
(no GUID lookup needed).

### op: add-pr-comment

Post (or update) a Markdown comment on a **PR** — used for the E2E attestation
and the `review-workitem-pr` verdict. PR comments render Markdown (unlike
work-item comments). Create a new thread via REST:

```bash
# body.json: {"comments":[{"parentCommentId":0,"content":"<markdown>","commentType":1}],"status":4}
# status 4 = closed (non-blocking) — see the thread-status note below.
az devops invoke \
  --organization "$ORG_URL" \
  --area git --resource pullRequestThreads \
  --route-parameters project="$PROJECT" repositoryId="$REPO" pullRequestId=<prId> \
  --api-version 7.1-preview \
  --http-method POST \
  --in-file body.json \
  --output json
```

**Thread `status` semantics (choose deliberately):** `1` (`active`) means
unresolved and **blocks merge under an "all comments must be resolved" branch
policy**. Advisory comments no human needs to act on — the review verdict, the
E2E attestation — should post with a non-blocking status: `4` (`closed`) or
`5` (`byDesign`). Use `1` (`active`) only when the comment genuinely requires
a human response (e.g. a `REQUEST CHANGES` verdict). Response-shape quirk
(validated live): the POST echoes `status` and `commentType` back as *strings*
(`"closed"`, `"text"`), not the integers sent — don't assert on integers when
parsing the response.

To **update in place** (found via `list-pr-threads` by marker token), PATCH the
comment inside its thread:

```bash
# body.json: {"content": "<updated markdown>"}
az devops invoke \
  --organization "$ORG_URL" \
  --area git --resource pullRequestThreadComments \
  --route-parameters project="$PROJECT" repositoryId="$REPO" pullRequestId=<prId> threadId=<threadId> commentId=<commentId> \
  --api-version 7.1-preview \
  --http-method PATCH \
  --in-file body.json \
  --output json
```

Write bodies to a temp file first (avoids shell-quoting issues).

> **Validation status:** the `pullRequestThreads` GET and POST above are
> validated against a live org (worked first try). The
> `pullRequestThreadComments` PATCH is **not yet validated** — if it fails to
> route, fall back to posting a fresh thread via `pullRequestThreads` and note
> the duplication.

### op: report-urls

Surface clickable URLs for the human:

```bash
# Work item (this web URL form is correct)
echo "$ORG_URL/$PROJECT/_workitems/edit/<id>"
# PR — construct the web URL; do NOT echo the API `.url` (see create-pr)
echo "$ORG_URL/$PROJECT/_git/$REPO/pullrequest/<prId>"
```
