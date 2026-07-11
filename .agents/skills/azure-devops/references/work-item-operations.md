# Azure DevOps — Work-Item Operations

> Global constraints these operations depend on (restated from `SKILL.md` so
> this file is safe to open in isolation):
> - **Pass `--detect false` and `--organization "$ORG_URL"` on every
>   `az boards` / `az repos` command.** Do not rely on `az devops configure`
>   defaults being set — fresh contexts (sub-agents, new sessions) may not have
>   them. All commands below include both.
> - **Work-item comments are HTML, not Markdown.** The discussion stores and
>   renders HTML; Markdown is escaped and shown literally. Emit HTML comment
>   bodies (from `workitem-templating`), and classify comments by an
>   HTML-surviving literal (e.g. `build-plan`), not a Markdown prefix. (Azure
>   Repos **PR** descriptions do render Markdown — only work-item comments are
>   HTML.)
> - **`az devops invoke` api-version:** use `7.1-preview`, **not**
>   `7.1-preview.3` — it mis-parses the numeric sub-revision suffix.

## Operations

### op: fetch-work-item

Fetch the work item's core fields as JSON.

```bash
az boards work-item show --id <id> --detect false \
  --organization "$ORG_URL" --output json
```

Read these fields from `.fields`:

| Field | Meaning |
| --- | --- |
| `System.Title` | Title |
| `System.Description` | Body (HTML) |
| `System.State` | Lifecycle state (New/Active/…); **not** used to drive the agent |
| `System.Tags` | `; `-separated tag string — the state machine driver |
| `System.WorkItemType` | User Story / Bug / Issue / Task / PBI — treat as opaque |
| `System.AssignedTo` | Assignee |

If the work item is in a closed/removed state, report that and let the
orchestrator decide to stop.

### op: detect-process / list-work-item-types

Which work-item types exist depends on the project's **process template**
(Basic / Agile / Scrum). Never assume the type names — detect them. There is no
`az boards work-item-type` command; use the REST API through `az devops invoke`.

```bash
# Process template name (Basic | Agile | Scrum | custom)
az devops invoke \
  --organization "$ORG_URL" --area core --resource projects \
  --route-parameters projectId="$PROJECT" \
  --query-parameters includeCapabilities=true \
  --api-version 7.1-preview --http-method GET \
  --query "capabilities.processTemplate.templateName" -o tsv

# Available work-item types
az devops invoke \
  --organization "$ORG_URL" --area wit --resource workitemtypes \
  --route-parameters project="$PROJECT" \
  --api-version 7.1-preview --http-method GET \
  --query "value[].name" -o json
```

Hierarchy / type mapping per process (container → buildable unit → leaf):

| Process | Container | Buildable unit | Leaf |
| --- | --- | --- | --- |
| **Scrum** | Feature | **Product Backlog Item** | Task |
| **Agile** | Feature | **User Story** | Task |
| **Basic** | Epic | **Issue** | Task |

No stock process (Basic / Agile / Scrum) ships a **`Spike`** type. A project
**may add one as a custom type**, though — always trust `list-work-item-types`,
not the stock table. If `Spike` is present, the `create-spike` skill creates
work items of that type directly; if it is absent, model a spike as the buildable
unit (PBI / User Story / Issue) **tagged `spike`** instead. Same `7.1-preview`
api-version caveat as `fetch-comments`.

### op: list-work-item-type-states

The valid `System.State` values (and their names) are process- and type-specific.
Discover them before transitioning — do not hardcode `New`/`Active`.

```bash
az devops invoke \
  --organization "$ORG_URL" --area wit --resource workitemtypestates \
  --route-parameters project="$PROJECT" type="Product%20Backlog%20Item" \
  --api-version 7.1-preview --http-method GET \
  --query "value[].{name:name,category:category}" -o json
```

`type` in the route must be **URL-encoded** (e.g. `Product%20Backlog%20Item`).
Validated state workflows:

| Type (Scrum) | States |
| --- | --- |
| Task | **To Do → In Progress → Done** (→ Removed) |
| Product Backlog Item | New → Approved → Committed → Done (→ Removed) |
| Feature | New → In Progress → Done (→ Removed) |
| Task (Agile) | New → Active → Closed |

Note the **PBI and Feature workflows differ** (Feature has no Approved/Committed) —
another reason to detect states per type rather than assume. This build flow drives
only child **Task** states; the buildable unit's and Feature's states are left to the
board's PR-completion policy.

### op: create-work-item

Create a work item of a given type. `--description` is **HTML** (like the
discussion). Set tags at creation via `--fields "System.Tags=..."`.

```bash
az boards work-item create --type "<type>" --detect false \
  --organization "$ORG_URL" --project "$PROJECT" \
  --title "<title>" --description "<HTML body>" \
  --fields "System.Tags=<tag>" \
  --output json
```

Returns JSON with `.id`, `.fields.System.State` (defaults to the type's first
state, e.g. `New` / `To Do`), and `.fields.System.WorkItemType`. Read the type
name from `detect-process` first — passing an unavailable type errors.

### op: link-work-items (parent / child hierarchy)

ADO models the Feature → PBI → Task tree with hierarchy relations. Set the link
on the **child**, pointing at the parent:

```bash
# Make <child> a child of <parent>:
az boards work-item relation add --id <child> \
  --relation-type parent --target-id <parent> \
  --detect false --organization "$ORG_URL"

# Non-hierarchy link (e.g. spike --produces--> feature provenance):
az boards work-item relation add --id <a> \
  --relation-type related --target-id <b> \
  --detect false --organization "$ORG_URL"

# Valid relation-type names:
az boards work-item relation list-type --detect false \
  --organization "$ORG_URL" --query "[].name" -o tsv
#   Parent = System.LinkTypes.Hierarchy-Reverse
#   Child  = System.LinkTypes.Hierarchy-Forward   Related, etc.
```

**Gotcha:** the `relation add` JSON output does not reliably echo the new
relation. Verify with `list-child-work-items` (or
`work-item show --expand relations`), not the add command's return value.

### op: list-child-work-items

Enumerate a parent's child work items (a PBI's Tasks). Children are
`Hierarchy-Forward` relations; the id is the last URL segment:

```bash
az boards work-item show --id <parent> --detect false \
  --organization "$ORG_URL" \
  --expand relations --output json \
  | python3 -c 'import sys,json; d=json.load(sys.stdin); print([r["url"].split("/")[-1] for r in (d.get("relations") or []) if r["rel"]=="System.LinkTypes.Hierarchy-Forward"])'
```

**Zero-relations gotcha:** when the item has no relations at all,
`--expand relations` returns `"relations": null` (key present, value null) —
so it must be `(d.get("relations") or [])`, not `d.get("relations", [])`;
the default-arg form returns `None` and raises `TypeError` on iteration.
This is exactly the case the DoR gate must handle (DoR-9: no child Tasks).

(Alternative: a WIQL query via `az boards query --wiql "SELECT [System.Id] FROM
WorkItemLinks WHERE [Source].[System.Id] = <parent> ..."`.)

### op: set-state

Transition a work item's lifecycle state (e.g. a Task To Do → In Progress →
Done). Use the exact state name from `list-work-item-type-states`.

```bash
az boards work-item update --id <id> --detect false \
  --organization "$ORG_URL" --state "In Progress"
```

Unlike Tags (see `add-tag`/`remove-tag`), `--state` replaces cleanly — no
read-modify-write and no PAT needed.

### op: fetch-comments

The discussion is **not** returned by `work-item show`. Use the Comments REST
API through `az devops invoke` (preview endpoint):

```bash
az devops invoke \
  --organization "$ORG_URL" \
  --area wit --resource comments \
  --route-parameters project="$PROJECT" workItemId=<id> \
  --api-version 7.1-preview \
  --http-method GET \
  --output json
```

Each element of `.comments[]` has `id`, `text` (**HTML**), `createdBy.displayName`,
`createdDate`, `modifiedDate`. Record the `id` of the build-plan comment — it is
required to edit it in place.

> **api-version:** use `7.1-preview`, **not** `7.1-preview.3`. `az devops invoke`
> mis-parses the numeric sub-revision suffix (`could not convert string to
> float: '7.1.3'`). The plain `-preview` form resolves to the current revision.

### op: read-tags

Tags are a single `; `-separated string. Parse into a set:

```bash
az boards work-item show --id <id> --detect false \
  --organization "$ORG_URL" \
  --query "fields.\"System.Tags\"" -o tsv
# e.g. "review-ready; agent-ready"  →  {review-ready, agent-ready}
# An untagged work item returns null/empty — treat as no tags.
```

### op: add-tag  (union add — `--fields`)

`az boards work-item update --fields "System.Tags=..."` emits a JSON-Patch
**`op: add`** on the Tags field, which ADO treats as a **set union**. So adding
a tag needs only the tag itself (not the rebuilt string), and adding one that is
already present is a harmless no-op:

```bash
az boards work-item update --id <id> --detect false \
  --organization "$ORG_URL" \
  --fields "System.Tags=<tag-to-add>"
```

### op: remove-tag  (REST `op: replace` — `--fields` CANNOT remove)

**Critical:** because `--fields` on Tags is an *add* (union), it can **never
remove** a tag — writing a shorter string silently leaves the old tags in place.
Removal requires a JSON-Patch **`op: replace`** on `/fields/System.Tags` with the
whole rebuilt string, via the REST API. Read fresh tags, rebuild without the
removed tag(s), then PATCH:

```bash
# Rebuild the desired final tag string (fetch fresh first to avoid clobbering
# a concurrent human edit — e.g. never drop a human-applied 'agent-ready').
CURRENT=$(az boards work-item show --id <id> --detect false \
  --organization "$ORG_URL" \
  --query "fields.\"System.Tags\"" -o tsv)
FINAL="<rebuilt '; '-joined string without the removed tags>"

# PATCH with op:replace. Auth: a vso.work_write PAT via Basic auth (see below).
printf '[{"op":"replace","path":"/fields/System.Tags","value":"%s"}]' "$FINAL" > /tmp/tagpatch.json
curl -s -X PATCH \
  "$ORG_URL/$PROJECT/_apis/wit/workitems/<id>?api-version=7.1" \
  -H "Authorization: Basic $WORKITEM_PAT_B64" \
  -H "Content-Type: application/json-patch+json" \
  --data @/tmp/tagpatch.json
```

**Auth for the tag `replace` (validated against a live MSA org):** the Entra
token is rejected for this write. What does NOT work — don't waste time on them:
`az rest` (302 → sign-in), a raw `az account get-access-token` Bearer (302), and
the git `vso.code_write` PAT (401, wrong scope). What **works** is a
`vso.work_write` PAT via Basic auth — mint it exactly like the Git-transport PAT
above, changing only the scope:

```bash
TOKEN=$(az account get-access-token \
  --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
WORKITEM_PAT=$(curl -s -X POST \
  "https://vssps.dev.azure.com/<ORG>/_apis/tokens/pats?api-version=7.1-preview.1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-VSS-ForceMsaPassThrough: true" \
  -H "Content-Type: application/json" \
  -d '{"displayName":"agent-workitem","scope":"vso.work_write","validTo":"<UTC-expiry>","allOrgs":false}' \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["patToken"]["token"])')
WORKITEM_PAT_B64=$(printf ':%s' "$WORKITEM_PAT" | base64 -w0)
```

The PAT is short-lived — re-mint when it expires; never commit it. (For an
Entra-org, not MSA, drop the `X-VSS-ForceMsaPassThrough` header.) `add-tag` does
**not** need this PAT — only removal does.

> **Note:** `az devops invoke --resource workitems` cannot do this update — its
> route template requires a `{type}` param (the *create* route) and fails
> `KeyError: 'type'` on update-by-id. Use the raw `curl` PATCH above.

### op: add-comment

Append a discussion comment (used for feedback responses, completion notices):

```bash
az boards work-item update --id <id> --detect false \
  --organization "$ORG_URL" --discussion "<HTML body>"
```

The discussion stores and renders **HTML** — pass an HTML body from
`workitem-templating` (e.g. `<blockquote><b>🏗️ build-plan</b></blockquote>`).
Markdown is escaped and shown literally, so do not send Markdown here.

### op: edit-comment (in place)

Edit an existing comment — used to keep the **single build-plan comment**
current across revisions. Uses the preview Comments API:

```bash
az devops invoke \
  --organization "$ORG_URL" \
  --area wit --resource comments \
  --route-parameters project="$PROJECT" workItemId=<id> commentId=<commentId> \
  --api-version 7.1-preview \
  --http-method PATCH \
  --in-file <path-to-json> \
  --output json
# <path-to-json> contains: {"text": "<updated HTML body>"}
```

Write the HTML body to a temp file first (avoids shell-quoting issues). Preserve
the revision-history footer in the body. Same `7.1-preview` api-version caveat
as `fetch-comments`.
