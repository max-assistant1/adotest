---
name: textkit-pr-reviews
description: Review outcomes and conventions for textkit ADO PRs (AB#16 / PR #3 reviewed clean 2026-07-11)
metadata:
  type: project
---

PR #3 (branch feat/16-unique-slugs, head 7a00c27) implementing AB#16 `unique_slug` was reviewed 2026-07-11: all 11 ACs met, zero plan deviations, no correctness defects; PR body's "Deviations from Plan: None" was accurate.
**Why:** This repo's workflow reviews PRs against work-item acceptance criteria plus an approved build-plan comment (with Task IDs, e.g. #17-#19), not just code quality.
**How to apply:** For future textkit PRs, expect AC-named tests (`test_x__acN` convention), stdlib-only constraint, byte-identical existing helpers, and verify plan docstring commitments literally (e.g. documented pitfalls). Tests run via `uv run pytest -q` with uv resolved through `mise exec` in /home/mxmz/Documents/GIT/adotest.

Spike #33 (locale transliteration/uniqueness/version-pinning) investigated 2026-07-13: recommended 3 PBIs, sequenced version-pinning registry rework FIRST (transliteration policies must register into the versioned registry; adding transliteration also bumps versions, so pinning is the enabler). Key facts: fallback prefix is `t-`+8hex (spike text wrongly said `x-`); str.translate already handles one-to-many (ß→ss) so Greek/Cyrillic fit the existing pre-NFKD hook, but accented Greek needs either exhaustive table keys or a second post-mark-strip substitution pass; kanji romanization impossible under the stdlib-only constraint — scope decision required. Uniqueness PBI may reduce to docs/API convention (taken is caller-owned).

Plan drafted 2026-07-13 for WI #43 (policy version pinning, Tasks #46-#48): registry re-key to (tag,version)+latest-pointer in policies.py; pins ride existing string params so normalize.py needs only docstring edits; synthetic-bump tests need a new tests/conftest.py registry snapshot/restore fixture; decomposition confirmed 3 tasks as-is.

Plan drafted 2026-07-12 for WI #27 (grapheme-safe `truncate`, child Tasks #40/#41): hand-rolled UAX #29 approximation as a private helper in normalize.py, no new public API; decomposition confirmed as two slices (#40 core ZWJ+combining, #41 RI pairs + modifiers/VS). Open interpretation flagged: AC-4 "byte-identical for all suffix values" read as ASCII text with 1-grapheme==1-codepoint suffixes; a multi-codepoint suffix necessarily shifts the cut under grapheme counting.
