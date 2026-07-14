#!/usr/bin/env bash
# Pipeline consistency lint — enforces the "point, don't restate" norm
# (pipeline-retro Growth rules; port-skill progressive-disclosure rules).
#
# Checks:
#   1. every relative .md link in the pipeline docs resolves
#   2. marker/token literals appear only in their owning files
#      (values: ado.config.yml; rendered template defaults: workitem-templating)
#   3. parameter literals (size caps, critique thresholds, the commit-type
#      enum) appear only in their owning file
#
# Run from anywhere; exits non-zero on any failure.
set -u
cd "$(dirname "$0")/.."

fail=0
say_fail() { printf 'FAIL: %s\n' "$*"; fail=1; }

md_files=$(find AGENTS.md README.md docs .agents -name '*.md' -type f 2>/dev/null)

# 1 ── relative links resolve ─────────────────────────────────────────────────
for f in $md_files; do
  while IFS= read -r target; do
    t="${target%%#*}"
    [ -z "$t" ] && continue
    case "$t" in
      http://*|https://*|mailto:*|/*) continue ;;
      *.md) ;;
      *) continue ;;
    esac
    if [ ! -f "$(dirname "$f")/$t" ]; then
      say_fail "$f: broken link -> $t"
    fi
  done < <(grep -oE '\]\([^)]+\)' "$f" 2>/dev/null | sed 's/^](//; s/)$//')
done

# 2 ── token literals only in owners ──────────────────────────────────────────
# Non-owner files must use the config keys (markers.*, tokens.*) instead.
# docs/ is exempt: E2E scenario briefs assert on rendered output by design.
rule_files=$(printf '%s\n' $md_files | grep -v '^docs/')
for tok in build-from-workitem-agent pr-review-agent create-spike-agent refinement-needed dor-waiver; do
  hits=$(printf '%s\n' $rule_files \
        | grep -v '^\.agents/skills/workitem-templating/' \
        | xargs grep -ln -- "$tok" 2>/dev/null || true)
  [ -n "$hits" ] && say_fail "token '$tok' restated outside its owners:" $hits
done
# markers.plan ('build-plan'), markers.findings ('spike-findings'), and
# markers.refinement_summary ('refinement-summary') collide with their
# reference filenames, so only rendered-marker usage is flagged.
hits=$(printf '%s\n' $rule_files \
      | grep -v '^\.agents/skills/workitem-templating/' \
      | xargs grep -ln -e '🏗️ build-plan' -e '<b>build-plan</b>' \
                     -e '🔍 spike-findings' -e '<b>spike-findings</b>' \
                     -e '📋 refinement-summary' -e '<b>refinement-summary</b>' 2>/dev/null || true)
[ -n "$hits" ] && say_fail "rendered plan/findings/refinement marker outside workitem-templating:" $hits

# 3 ── parameter literals only in their owner ─────────────────────────────────
# DoR size caps (DoR-13 + checklist-length cap) → definition-of-ready.md
hits=$(printf '%s\n' $rule_files \
      | grep -v 'workitem-templating/references/definition-of-ready.md' \
      | xargs grep -ln -e '≤ 12' -e '≤ 5' -e '10–12' 2>/dev/null || true)
[ -n "$hits" ] && say_fail "DoR size caps restated outside definition-of-ready.md:" $hits
# A1a critique-skip file threshold → plan.md
hits=$(printf '%s\n' $rule_files \
      | grep -v 'build-from-workitem/references/plan.md' \
      | xargs grep -ln 'fewer than 3' 2>/dev/null || true)
[ -n "$hits" ] && say_fail "critique-skip threshold restated outside plan.md:" $hits
# commit-type enum in prose → config commit_types. Template bodies
# (workitem-templating) and executable command lines (the branch-detection
# greps in build.md / repo-and-pr-operations.md) carry the rendered default.
hits=$(printf '%s\n' $rule_files \
      | grep -v '^\.agents/skills/workitem-templating/references/' \
      | grep -v 'build-from-workitem/references/build.md' \
      | grep -v 'azure-devops/references/repo-and-pr-operations.md' \
      | xargs grep -ln 'feat|fix|refactor|chore|perf|docs' 2>/dev/null || true)
[ -n "$hits" ] && say_fail "commit-type enum restated outside its owners:" $hits

if [ "$fail" -eq 0 ]; then
  echo "lint-pipeline: OK"
else
  echo "lint-pipeline: failures above — parameters belong to exactly one owner file."
fi
exit "$fail"
