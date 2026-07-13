#!/usr/bin/env bash
# Executable owner of the two-directory verification split.
#
# Runs the configured verification command (verify.precommit / verify.e2e from
# ado.config.yml) inside the code repo (code_repo from ado.config.local.yml).
# The toolchain (uv) is provisioned by THIS repo's mise env and is not on PATH
# in the code repo, so this script resolves the env here and runs the command
# there. Skills invoke `scripts/verify.sh [precommit|e2e]` instead of
# re-deriving that resolution.
#
# Run from anywhere; exits non-zero on failure (exit 2 = configuration error).
set -euo pipefail

mode="${1:-precommit}"
case "$mode" in
  precommit|e2e) ;;
  *) echo "verify.sh: unknown mode '$mode' (use: precommit | e2e)" >&2; exit 2 ;;
esac

example_dir="$(cd "$(dirname "$0")/.." && pwd)"
config="$example_dir/ado.config.yml"
local_config="$example_dir/ado.config.local.yml"

[ -f "$local_config" ] || {
  echo "verify.sh: $local_config not found — copy ado.config.local.example.yml and set code_repo" >&2
  exit 2
}

# Single-line scalars only; both config files document this constraint.
yaml_value() { # yaml_value <file> <key>
  sed -n "s/^[[:space:]]*$2:[[:space:]]*//p" "$1" | head -n1 \
    | sed 's/[[:space:]]*#.*$//; s/^"\(.*\)"$/\1/; s/[[:space:]]*$//'
}

code_repo="$(yaml_value "$local_config" code_repo)"
[ -n "$code_repo" ] || { echo "verify.sh: code_repo not set in $local_config" >&2; exit 2; }
[ -d "$code_repo" ] || { echo "verify.sh: code_repo '$code_repo' is not a directory" >&2; exit 2; }

cmd="$(yaml_value "$config" "$mode")"
if [ -z "$cmd" ]; then
  if [ "$mode" = e2e ]; then
    echo "verify.sh: verify.e2e is empty — E2E phase disabled" >&2
    exit 0
  fi
  echo "verify.sh: verify.precommit is empty in $config — cannot verify; fix the config before building" >&2
  exit 2
fi

# Export this repo's mise env (uv, python) so the command's toolchain resolves
# in the code repo, which has no mise config. VIRTUAL_ENV must not leak: the
# code repo's own project env has to win.
if command -v mise >/dev/null 2>&1; then
  eval "$(cd "$example_dir" && mise env -s bash)"
  unset VIRTUAL_ENV
fi

cd "$code_repo"
echo "verify.sh: running verify.$mode in $code_repo" >&2
exec bash -c "$cmd"
