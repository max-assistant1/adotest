# E2E Scenario Brief — Full Pipeline Chain (re-triggerable)

You are running an end-to-end exercise of the **complete** ADO agentic pipeline
in the `adotest` repository: `create-spike` → human review + `spike-pbi` →
`create-spike` resolve (PBI stubs) → `refine-workitem`
→ `build-from-workitem` (Definition-of-Ready gate, plan, adversarial critique,
AC traceability, human `agent-ready` gate, build) → `review-workitem-pr` →
human merge decision → `pipeline-retro`. Drive one medium-hard feature through
the actual skills and evaluate how seamlessly the chain runs.

**This prompt is neutral and re-triggerable.** Make no assumptions about what
the skills do or don't cover — read them and find out. A gap is only a finding
if the flow actually hits it. You may be asked to run the **whole chain** or a
**single phase** (see Scope); when scoped to one phase, assume prior phases
produced valid artifacts and pick up from there.

## Scope (read first)

At invocation you will be told one of:
- **Full run** — every phase in order.
- **A specific phase or range** (e.g. "Phase 3 only", "Phases 4–7") — run just
  that, reusing work items / branches from earlier runs. Ask for IDs or URLs
  you need, or discover them from the board.
- **Re-run** — repeat against fresh artifacts to confirm prior fixes hold.

If scope is ambiguous, ask before creating anything.

## Ground rules

- **Read `ado.config.yml` first.** Never hardcode org / project / repo / tag
  names, work-item types, states, or verify commands.
- **Be driven by the skills.** At each step, do what the skill says — open its
  reference files and follow them. When a skill is silent, wrong, or ambiguous
  about something the flow needs, that is a **finding**: record it, work around
  it manually to keep moving, and note the proposed fix.
- **Three tokens are human-only. Never apply, request, or suggest them:**
  the `agent-ready` tag, the `dor-waiver` comment token, and the PR merge
  itself. When the flow reaches one, STOP and ask the human.
- **The problem statement below is intentionally underspecified.** Its silences
  (edge behavior, error behavior, scope boundaries, naming semantics) are
  **refinement material, not gaps in this brief**. Do not invent answers or
  pad the spike with decisions the human never made — surfacing them is
  exactly what the `refine-workitem` interrogation round is being tested on.
- **Keep a running findings log** at `scratchpad/e2e-full-chain-findings.md`.
  Every friction point gets: what you were doing, what the skill said (or
  failed to say), the workaround, and the proposed fix. Append across runs —
  date/label each run's section.
- **Two directories are in play.** `adotest` holds the skills, config, and the
  mise/az toolchain — all `az` / Boards operations run from here. The **code
  repo** is a local clone of the configured Azure Repos repository
  (`max-assistant`) — all git operations, implementation, and the PR happen
  there. Ask for its path if it isn't in context.
- Conventional commits with `AB#<id>` per `AGENTS.md`. Do not touch `.venv/`
  or `.azure/`.

## The scenario (medium-hard)

Feed this problem statement to `create-spike` **verbatim** as the user's ask:

> textkit's `slugify` is used to generate URL slugs and filenames for
> documents. Two problems keep coming up. First, different titles can produce
> the same slug ("My Post!" and "my post" both give "my-post"), and callers
> have no way to guarantee uniqueness across a collection — routes and
> filenames collide. Second, slugs have to fit real-world length limits
> (URL and filename budgets), and today callers hack that with ad-hoc
> slicing. We want textkit to provide collision-free slug generation: given
> a title and the slugs already taken, return a slug that is unique within
> that set, still human-readable, and never longer than a caller-supplied
> maximum. It should build on the existing helpers rather than duplicating
> their logic.

Expected shape (do not force it, but treat a large mismatch as a signal to
re-examine): Medium-to-High complexity, a buildable unit with **3–5 child
Tasks**, changes spanning the normalize module (or a new module), the package
exports, and the test suite. If the plan comes out rating this Low/High and
the critique is skipped, record that as a finding — the scenario is designed
to exercise the critique.

## Phases

### Phase 0 — Preflight
- In `adotest`: mise env active, `az` reachable, auth verified exactly per the
  `azure-devops` setup reference. Failure → STOP and report.
- In the code repo: on `main`, clean, tracking the configured remote. Smoke-run
  `scripts/verify.sh precommit` (from `adotest`) — it must be green before
  anything starts.

### Phase 1 — Spike
Run `create-spike` with the problem statement above. Evaluate: one clarifying
round at most; the stub is created **before** the investigation (description =
problem statement, tag `investigating`); real codebase investigation (it should
find `slugify`, `strip_accents`, `truncate` and their tests); the findings land
in the marked **findings comment** (not the description), ending with a
Recommended Outcome; the tag swap to `review-ready`; and a next-step pointer.

### Phase 2 — Human review of the spike
STOP. Report the spike URL and its key open decisions. Wait for the human to
accept the findings **and apply the `spike-pbi` outcome tag** — the tag is the
acceptance signal. It is human-only: never apply, request, or suggest it
beyond reporting that the flow now waits on it (same for `spike-drop`).

### Phase 2b — Resolve the spike into PBI stub(s)
Once `spike-pbi` is present, re-run `create-spike` against the spike (resolve
branch, C-PBI). Evaluate: the stub set follows the findings' Recommended
Outcome (one stub per buildable unit — story + non-goals only, no tags,
deliberately below the DoR); provenance `related` links verified via
`--expand relations`, not the add command's return value; the PBI resolution
comment posted on the spike; the spike closed with a completion state
discovered from `list-work-item-type-states`, never hardcoded.

### Phase 3 — Refine
Run `refine-workitem` against the stub(s) from Phase 2b. This phase is the
heart of the exercise — evaluate strictly:
- Every interrogation question maps to a specific DoR item or a blank AC field
  (the skill's own rule). Open-ended "anything else?" questions are findings.
- The batch is ≤ 4 questions with concrete options + recommended defaults.
- The created PBI passes the Definition of Ready (all Hard items), has
  `AC-n` criteria with at least one `[edge]` and one `[error]`, explicit
  non-goals, child Tasks each covering ≥ 1 AC, and the DoR Record Block.
- Provenance links exist (PBI → spike; Tasks → PBI). Verify via
  `list-child-work-items`, not the add command's output.
- The stubs are spike-origin, so the Step 2b adversarial draft critique must
  **not** run — the Record Block's critique line reads
  `skipped (spike provenance)`.

### Phase 4 — Negative test: the DoR gate
Before planning the real PBI, hand-create one **deliberately vague sibling
work item** (same type, title like `feat: make slugs better`, two-sentence
description, no ACs, no Tasks, tag `review-ready`). Run `build-from-workitem`
against **it**:
- Expected: the Step A0 gate posts a `refinement-needed` comment quoting the
  specific failing DoR items, adds/changes **no** tags, and stops.
- Re-run it once unchanged: expected **no duplicate** comment (idempotency).
- Do NOT test `dor-waiver` unless the human explicitly posts one.
Record any divergence. Leave the vague item for Phase 9 cleanup.

### Phase 4b — No-spike refine (the second entry path)
After the gate test, run `refine-workitem` against the same vague sibling —
the only e2e coverage of the no-spike entry. Evaluate:
- The Step 2b adversarial draft critique **runs** (no spike provenance; a
  hand-created item has no stub footer) — the Record Block's critique line
  reads `ran (no spike provenance) — <k> finding(s) asked, …`.
- Critique findings surface as interrogation questions that cite the body's
  **silence** (there is no spike to cite), and the round still respects the
  interrogation rules checked in Phase 3.
If refinement completes, the item now passes the DoR — the Phase 4 gate
result stands (it ran against the pre-refinement body). The refined sibling
is still left for Phase 9 cleanup, not built.

### Phase 5 — Plan the real PBI (Branch A)
Run `build-from-workitem` against the refined PBI. Evaluate:
- A0 passes (it was refined; a failure here is a finding on either skill).
- The plan maps steps onto the child Tasks, carries provenance, and its
  **AC Traceability** table has one row per AC with `test_<slug>__ac<n>` names.
- The **adversarial critique** ran (or its skip is correctly recorded), and
  **Reviewed Risks** is present and explicit either way. Judge the critique on
  substance: did it probe how the length budget interacts with uniqueness and
  with the existing helpers' behavior, or did it rubber-stamp?
- `plan-ready` added (and refine's `review-ready` removed); the skill STOPs.

### Phase 6 — Human gate
STOP. Report the plan comment. Ask the human to review and apply
`agent-ready`. Do not proceed until they confirm. If they instead leave plan
feedback, run the feedback branch (Branch B) and evaluate it too.

### Phase 7 — Build (Branch C)
Once `agent-ready` is present: scope check, conflict detection, branch,
`in-progress`, then Task-by-Task implementation with per-Task commits and
state transitions. Evaluate specifically:
- Every test named in the AC Traceability table exists **with exactly that
  name** and asserts its AC.
- Each Task's tests respect the slice invariant (importable at that Task's
  surface).
- All-Tasks-Done gate → `verify.precommit` retry loop → docs check → push →
  one PR linked via `--work-items` → completion comment → tag update
  (single `op: replace` to the final string; `agent-ready` preserved).

### Phase 8 — Independent review
Run `review-workitem-pr` — **in a fresh session if at all possible**; if you
must run it in this session, record the context contamination as a finding
against the exercise, not the skill. Evaluate: per-AC verdicts with evidence,
plan-adherence check, verdict comment posted on the PR via the PR-thread ops
(these are the only mechanics not yet validated against a live org — record
exactly what the REST calls did), no tags touched, no branch writes.

### Phase 9 — Human merge + cleanup decision
STOP. Report the verdict and PR URL. The human decides merge / changes /
abandon. Ask which artifacts (spike, PBI, Tasks, the Phase 4 vague item,
branch, PR) to keep or remove — delete/abandon only on their confirmation.

### Phase 10 — Retro
Run `pipeline-retro` on the findings log. Evaluate: does it map each finding
to the earliest owning stage and file, propose minimal generalized edits, and
wait for approval before applying? Apply approved edits per the skill (branch
+ PR in `adotest`). Findings with no pipeline lesson should be explicitly
declared "no change warranted" — padding is itself a finding.

### Phase 11 — Report
Final summary: work items + PR (IDs, URLs); the findings log grouped by skill;
which DoR items / critique findings / review verdicts actually earned their
keep this run; retro edits made; anything still not seamless that needs a
human decision.
