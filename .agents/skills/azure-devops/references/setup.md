# Azure DevOps — Prerequisites & Setup

> This is the one-time install/auth setup for the `azure-devops` skill (the
> "setup section" other skills refer to). The two cross-cutting environment
> gotchas (`--detect false` on every `az boards`/`az repos` command;
> work-item comments are HTML, not Markdown) live in the skill's `SKILL.md`
> global rules — they apply to every operation, not just setup.

## Prerequisites & Setup

Authentication is **Microsoft Entra ID via `az login`** (no PAT).

### Isolated install (recommended — mise + uv)

This example provisions the Azure CLI into a project-local venv so nothing is
installed system-wide. From the example root:

```bash
mise install         # provisions Python + uv, creates the .venv
mise run setup-az    # installs azure-cli + the azure-devops extension into .venv
```

`mise.toml` pins `azure-cli` and keeps `az` config, credentials, and extensions
project-local via `AZURE_CONFIG_DIR` / `AZURE_EXTENSION_DIR`. All `az` commands
below assume the mise environment is active (mise auto-activates the venv in the
example directory; otherwise prefix with `mise exec --`).

Gotchas the task already handles (documented here in case you install manually):

- Pin the version — an unpinned `pip install azure-cli` backtracks to an ancient
  release. Use `azure-cli==2.88.0` (or the current pin) with `--prerelease=allow`.
- `setuptools<80` — the `az` launcher imports `pkg_resources`, removed in
  setuptools 80+.
- Install `pip` into the venv — `az extension add` shells out to
  `python -m pip`, which uv-created venvs omit by default.

### System install (alternative)

If you prefer a system-wide install on Ubuntu instead of the venv:

```bash
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash
az extension add --name azure-devops
```

### Sign in and target your org/project

```bash
# Sign in with Entra ID (interactive, or a service principal in CI)
az login
#   CI / non-interactive:
#   az login --service-principal -u <appId> -p <secretOrCert> --tenant <tenantId>

# Point the CLI at your org/project (values from ado.config.yml)
az devops configure --defaults \
  organization="$ORG_URL" \
  project="$PROJECT"
```

### Git transport auth (clone / push) — separate from API auth

`az login` (Entra) authenticates the **Boards/Repos REST API** (every op below),
but Azure DevOps **rejects that same Entra token for Git transport** — `git
clone`/`push` over HTTPS return `403`. Git needs its own credential. Three paths:

- **Git Credential Manager** — handles the interactive (incl. MSA) browser flow;
  best for a developer workstation.
- **SSH key** — upload a public key to the ADO profile; no PAT, no browser.
- **Programmatic PAT** — mint a short-lived, code-scoped PAT from the Entra token
  and hand it to Git. This is the only fully non-interactive path, validated here
  for a **personal Microsoft account (MSA)** org:

```bash
# 1. Mint a code-scoped PAT. MSA orgs REQUIRE the X-VSS-ForceMsaPassThrough
#    header, and the endpoint is /_apis/tokens/pats (plural).
TOKEN=$(az account get-access-token \
  --resource 499b84ac-1321-427f-aa17-267ca6975798 --query accessToken -o tsv)
PAT=$(curl -s -X POST \
  "https://vssps.dev.azure.com/<ORG>/_apis/tokens/pats?api-version=7.1-preview.1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "X-VSS-ForceMsaPassThrough: true" \
  -H "Content-Type: application/json" \
  -d '{"displayName":"agent-git","scope":"vso.code_write","validTo":"<UTC-expiry>","allOrgs":false}' \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["patToken"]["token"])')

# 2. Hand it to Git as Basic auth (username empty, PAT as password).
git -C <repo> config http.extraHeader \
  "Authorization: Basic $(printf ':%s' "$PAT" | base64 -w0)"
```

The PAT is short-lived — re-mint when it expires. Never commit it; it lives only
in the repo's local `.git/config`. (For an Entra-org, not MSA, drop the
`X-VSS-ForceMsaPassThrough` header — everything else is identical.)

### Verify auth before doing anything

```bash
az account show --query user.name -o tsv        # confirms az login (no --detect)
# --detect false suppresses the spurious "no Azure DevOps remote was found"
# warning when this runs from a non-ADO cwd (e.g. the skills/example dir).
az devops project show --project "$PROJECT" --detect false -o none && echo "ADO reachable"
```

If either fails, stop and report that ADO is not reachable / not authenticated.
Do not fall back to a PAT.
