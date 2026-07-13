# Flow-finalization plan

A **design/architecture** plan for the refinement phase and its boundaries with
the neighbours — distinct from [`skilloptimizing.md`](skilloptimizing.md),
which only condenses/dedupes existing text without changing the flow. This one
**changes the division of labour**, so it lands first and separately.

> **Revision 2 (2026-07-13).** Reworked after an adversarial review
> (fresh `principal-engineer-reviewer`, verdict NEEDS REWORK on rev 1).
> All five decisions are now **ratified by the human**. Major changes from
> rev 1: Decision 2's mechanism replaced (sequential per-unit rounds, not one
> shared batch — the shared batch collided with interrogation.md's 4-question
> cap and the one-decision-set-per-PBI axiom); the review-workitem-pr cost
> rule is **dropped** (the drafted gate was dead code with inverted risk);
> ten missing consumer files added to the Files sections; the plain-language
> fallback no longer creates below the bar; the stub contract is genericized
> for non-spike splits; a death/resume rule added for multi-unit sessions.

Trigger for this plan (2026-07-13 review):

1. `refine-workitem` is the fattest orchestrator (SKILL.md 235 lines vs
   create-spike 162 / build-from-workitem 189) and carries a **vestigial
   raw-Spike input mode** plus a **spike-splitting Step 2a** that now duplicate
   `create-spike`'s resolve branch.
2. The intended role of refinement has moved: `create-spike` now *delivers PBI
   stubs*, so refine's job is "turn **stub(s) or human-authored PBI(s)** into
   buildable unit(s)" — **one or more per session, but related** — not "digest
   a raw spike".
3. Two standing design tensions to settle: **where task-slicing lives**
   (refine vs plan — settled: refine, see Decision 3) and **whether the
   fresh-session PR review needs an A1a-style cost rule** (settled: no, see
   Decision 5).

Conventions match `skilloptimizing.md`: every step lists **Files**, **Change**,
**Done when**.

---

## Target flow (what "finalized" means)

```
                         ┌─ human writes PBI(s) directly ──┐
Spike ──spike-pbi──▶ PBI stub(s) ──┐                       │
   (create-spike owns partitioning) │                      ▼
                                    └──▶ refine-workitem (1+ related units/session,
                                              │            sequential per-unit rounds)
                                              │  ACs + DoR + provisional slices
                                              ▼
                                         build-from-workitem
                                              │  plan (reconciles slices vs real code)
                                              │  ─ agent-ready gate ─
                                              ▼  build → PR
                                         review-workitem-pr (advisory, human-triggered)
```

Crisp division of labour (this plan's core deliverable — the boundary
statements go verbatim into the skills):

- **create-spike** owns **partitioning**: the findings' *Recommended Outcome*
  decides how many buildable units, and resolve emits one provenance-linked
  **stub per unit**. Splitting spike-origin work is done *here*, once.
- **refine-workitem** owns **the contract**: testable ACs, non-goals, defined
  terms, the DoR record — plus a **provisional slice into child Tasks** whose
  structural role is DoR-9 (a Hard item: Tasks exist / explicitly
  single-slice) and DoR-13 (sizing signal). It consumes **stub(s) or human
  PBI(s)**, never a raw spike. One session handles **one or more related
  units**, each with its own interrogation round.
- **build-from-workitem (plan phase)** owns **committing the shape to
  reality**: A1 step 2a is the one place the snapshot slices meet real code;
  Proposed Task Changes reconciles them, `agent-ready` approves, Step 7a
  applies. The "slicing happens 1.5×" is *snapshot-then-reconcile*, governed
  by the Child-Task Contract — intended, not a defect (Decision 3).

---

## Decisions (all ratified 2026-07-13)

### Decision 1 — Drop the raw-Spike input mode from refine  **[RATIFIED: YES]**

Refine inputs become **stub(s)** or **human-authored PBI(s)** only. A raw
Spike is routed back: "resolve it via `create-spike` first (human applies
`spike-pbi`)". Rationale: create-spike's resolve branch now owns spike →
stub partitioning; a second path through refine duplicates it and is the sole
justification for the spike-splitting Step 2a.

Reviewed fallout (accepted):

- **`docs/e2e-full-chain.md` is rewritten, no carve-out.** Its Phase 2→3
  "compatibility path" (refine run directly against the spike, avoiding the
  outcome tag) is replaced with the real flow: Phase 2 human review **+
  applies `spike-pbi`** (the human is already stopped there — one extra
  action), new Phase 2b runs create-spike resolve, Phase 3 refines the
  stub(s). Side benefit: the exercise gains coverage of the resolve branch
  (C-PBI), which the current e2e never tests.
- **Orphaned spikes** (closed without resolution — manual close or
  pre-stub-era): recovery is manual and documented in one sentence — human
  reopens the spike, applies `spike-pbi`, resolve runs. Rare by construction.
- **Plain-language fallback keeps its current shape.** No spike and no PBI
  yet → refine proceeds from the description and **creates the PBI only at
  Step 5, after the DoR self-check passes** — exactly as today. (Rev 1's
  "create a PBI first, then refine it" violated Design Principle 2, "never
  create below the bar", and risked orphaned below-DoR items. Withdrawn.)

### Decision 2 — Multi-unit sessions: sequential per-unit rounds  **[RATIFIED: sequential]**

One session accepts a **list** of stub/PBI IDs (recommend ≤ 3 — session
hygiene, not a hard invariant; more is allowed if the human insists).

**Mechanism (replaces rev 1's shared batch):**

1. **Relatedness gate.** All units share the same originating spike (via
   `related` links) *or* the same parent Feature — both mechanically
   checkable — *or* the human explicitly asserts relatedness, in which case
   the assertion is **recorded in each unit's Context section** (otherwise the
   gate is unauditable after the fact). Unrelated → tell the human to run
   separate sessions.
2. **Shared context is read once** (the spike findings, the parent Feature)
   — this is the actual economy of the multi-unit session.
3. **Shared-blank preamble (optional).** Blanks common to the whole set
   (e.g. one error policy for all siblings) are asked **once**, in a preamble
   batch, before the per-unit rounds. Each shared answer folds into **every**
   unit's body — each PBI must still stand alone (Design Principle 3).
4. **Then one interrogation round per unit, sequentially** — each round
   honors interrogation.md unchanged: ≤ 4 questions, options with recommended
   defaults, one decision-set. No cap arithmetic across units.
5. **Fill-and-create immediately per unit** (Steps 4–5 run per unit, right
   after its round — not batched at the end). This is also the
   **death/resume rule**: if the session dies after unit 1 of 3, unit 1 is
   complete and `review-ready`; units 2–3 are still stubs, safely blocked by
   the DoR gate, and a re-run against the remaining IDs starts clean. No new
   tags or markers needed — refine stays stateless.

Why not one shared batch (rev 1): 3 units ≈ 3 independent decision-sets
(DoR-13's axiom) ≈ 9+ blanks in interrogation.md's 4-question cap — the
overflow rule would silently convert human decisions into agent defaults, the
exact failure DoR-6 exists to prevent.

### Decision 3 — Task-slicing stays in refine  **[RATIFIED: KEEP]**

The "1.5×" (refine slices by AC against the spike snapshot; plan A1 step 2a
reconciles against real code) is *snapshot-then-reconcile*, not rework. The
decisive argument — per the adversarial review, stronger than rev 1's
"sizing instrument" claim — is **structural: DoR-9 is Hard**. Moving slicing
to plan would gut a Hard checklist item, ripple into the A0 gate for
hand-written PBIs, and break the e2e Phase 4 negative test. (The sizing
argument is softer: refine slices without reading code — Design Principle 4 —
so its ≤ 5-slice count is an estimate. Keep it as secondary rationale only.)

Consequence: **no behavior change**; Phase B tightens the boundary prose so
the 1.5× reads as intended and nobody "optimizes" it away later.

### Decision 4 — Repurpose split.md as sibling-splitting  **[RATIFIED: follows 1+2]**

`split.md` stops being "spike → container + stubs" and becomes: **an
oversized input unit (DoR-13 heuristics fire) is split into related sibling
PBIs**, optionally under a container Feature — the same sibling set a
multi-unit session refines, so the two features share one mechanism. The
reject-split arm stays (DoR-13 Record Block row `fail — split proposed and
declined`, the 1b.7 behaviour).

Reviewed fallout (accepted):

- **The stub contract must be genericized.** `spike-resolution.md` (the
  contract's owner) hardcodes spike provenance in the mandatory footer
  ("*Stub created from Spike #<spike-id> findings*") — unfillable for a
  human-authored PBI with no spike. Add a provenance-neutral variant:
  "*Stub created by splitting #<origin-id> (`refine-workitem` Step 2a)*";
  the container (if created) carries the origin item's problem statement and
  links `related` to the **origin item**, not "the spike".
- **Fate of the original oversized item (previously unspecified):** it is
  **narrowed in place to the first partition** — stub-fill semantics: body
  and title updated to partition 1's scope, siblings created as new stubs.
  This preserves the item's history, links, and any human watchers; nothing
  is closed or orphaned.
- **Cap interaction:** a split mid-session may push the unit count past the
  recommended 3. Rule: finish the **current** unit's round and creation;
  newly created sibling stubs join the session's remaining queue only if the
  human says so, otherwise they await a later session (they are stubs — the
  DoR gate protects them either way).

### Decision 5 — review-workitem-pr cost rule: **DROPPED**  **[RATIFIED: drop]**

Rev 1 proposed a lightweight-review mode gated on "no `[edge]`/`[error]` AC".
The adversarial review killed it three ways, all accepted:

1. **Dead code / inverted risk:** DoR-6 (Hard) guarantees every
   pipeline-refined PBI has `[edge]`+`[error]` ACs — the gate could only fire
   for DoR-waived or hand-written items, giving the *least-vetted* PRs the
   *lightest* review (the inverse of A1a, which refuses to skip under a
   waiver).
2. **Overstated savings:** Step 3's "three passes" are already **one**
   sub-agent call returning three sections.
3. **Template collision:** the verdict mandates one row per AC regardless;
   a "condensed pass" saves little unless that invariant is also relaxed.

Disposition: **no change to `review-workitem-pr`.** The skill stays
human-triggered (the trim for trivial PRs is "don't invoke it"). Revisit only
if `pipeline-retro` data ever shows the verdicts never catch anything — that
evidence, not a hypothetical, justifies a gate.

### Already resolved (no action) — the A1a tension

A1a-runs-on-every-plan is fixed in the code: `plan.md` A1a has a mechanical
4-check skip rule (file count < 3, no open questions, edge/error ACs traced,
slicing confirmed). Noted here so it isn't re-opened.

---

## Phase A — De-fat refine-workitem (structure + input model)

Implements Decisions 1, 2, 4. One commit.

### A.1 Drop the raw-Spike input branch
- **Files:** `refine-workitem/SKILL.md` — frontmatter `description`,
  Prerequisites (~L28-31, "A Spike work item that a human has reviewed, or…"),
  Step 1 (~L68-95); `AGENTS.md` — Skills-table refine row (~L17: "Turns a
  reviewed Spike…"), the "Refine path" bullet (~L51-56), and the split
  parenthetical in the chain prose (~L42-43); `docs/e2e-full-chain.md`
  Phases 2–3 (~L95-112: replace the compatibility path per Decision 1).
- **Change:** Step 1 accepts **stub(s)** or **human PBI(s)** only; a raw
  Spike input → report the route-back (resolve via `create-spike`; for a
  closed-unresolved spike: reopen → `spike-pbi` → resolve) and stop. The
  plain-language fallback keeps its current create-at-Step-5 shape (Decision
  1). Update every listed description/diagram line to "accepts stub(s) or
  human-authored PBI(s), one or more related per session". Rewrite the e2e
  doc's Phase 2 (human also applies `spike-pbi`), add Phase 2b (resolve →
  stubs, evaluate the C-PBI branch), and repoint Phase 3 at the stub(s).
- **Done when:** `grep -rn "run directly against the spike\|refine-workitem.*against the spike"`
  over `.agents/ docs/ AGENTS.md` returns nothing; refine's only spike
  handling is the route-back guard and following a stub's `related` link to
  read findings.

### A.2 Move Step 5 (create work items) into a reference
- **Files:** new `refine-workitem/references/create.md`;
  `refine-workitem/SKILL.md` Step 5 (~L164-205);
  `azure-devops/references/work-item-operations.md` ~L142 (caller pointer
  "`refine-workitem` Step 5's stub-fill" → repoint at `create.md`).
- **Change:** move the create/link/tag/delegation detail (detect-type, create
  buildable unit, child Tasks, provenance links, ado-ops delegation +
  stub-fill exception) into `create.md`; leave a one-paragraph Step 5 in
  SKILL.md + a routing-table row, matching how Step 3 points at
  `interrogation.md`. `create.md` gains the per-unit loop framing (Decision
  2 step 5: fill-and-create immediately after each unit's round) and the
  narrowed-in-place rule for splits (Decision 4).
- **Done when:** SKILL.md Step 5 is ≤ ~8 lines + a pointer; `create.md` owns
  the op sequence; the work-item-operations pointer resolves.

### A.3 Multi-unit session handling (sequential rounds)
- **Files:** `refine-workitem/SKILL.md` (Steps 1, 3, 4, 6 + workflow
  overview), `refine-workitem/references/interrogation.md`;
  consumers advertising the old one-run-per-stub next step:
  `create-spike/references/resolve.md` ~L36-38,
  `create-spike/references/examples.md` ~L40,
  `workitem-templating/references/spike-resolution.md` ~L17, ~L41-42, ~L57-58
  (stub-contract prose, stub footer, resolution comment).
- **Change:** input is a list; add the relatedness gate with the
  recorded-assertion rule (Decision 2 step 1); Step 3 becomes: optional
  shared-blank preamble (asked once, folded into every unit) then **one
  interrogation round per unit, sequentially**, each honoring
  interrogation.md's existing caps unchanged; Steps 4–5 run per unit
  immediately after its round (death/resume rule); Step 6 reports the whole
  set. `interrogation.md` gains a short "multi-unit sessions" note: what
  qualifies as a shared blank, and that per-unit rounds are otherwise
  unchanged. Consumer files: change "each stub needs its own
  `refine-workitem` run" to "each stub needs refinement via
  `refine-workitem` before it can build (related stubs may be refined
  together in one session)" — keep the template footers short.
- **Done when:** SKILL.md describes N-in/N-out with per-unit rounds and
  per-unit creation; `grep -rn "its own .refine-workitem. run"` over
  `.agents/` returns nothing.

### A.4 Repurpose split.md → sibling-splitting
- **Files:** `refine-workitem/references/split.md`;
  `refine-workitem/SKILL.md` Step 2a (~L116-137);
  `workitem-templating/references/spike-resolution.md` (stub footer — add
  the provenance-neutral split variant, Decision 4);
  `pipeline-retro/SKILL.md` ~L50 (ownership map: "a wrong split decision on
  an oversized spike" → "on an oversized unit").
- **Change:** Step 2a becomes "right-size check on the input unit(s)" —
  DoR-13 heuristics fire → split *this unit* into related sibling PBIs
  (optionally under a container Feature that carries the origin item's
  problem statement and links `related` to the origin item). Original item
  narrowed in place to partition 1; siblings created as stubs per the
  genericized contract; cap-interaction rule per Decision 4. Keep the
  reject-split arm (1b.7). Remove all "split a spike" framing.
- **Done when:** split.md contains no spike partitioning; the stub contract
  has exactly one owner (`spike-resolution.md`) with both provenance
  variants; a human-authored oversized PBI can be split with every mandatory
  template field fillable.

**Phase A target:** refine SKILL.md body from 235 → ~150 lines, references
`interrogation.md` + `create.md` + `split.md` via a routing table.

---

## Phase B — Boundary prose (finalize refine ↔ plan)

Implements Decision 3. No behavior change. One commit.

### B.1 State the slicing boundary in both skills
- **Files:** `refine-workitem/references/create.md` (the slicing paragraph),
  `build-from-workitem/SKILL.md` "The Child-Task Contract",
  `build-from-workitem/references/plan.md` A1 step 2a.
- **Change:** the Child-Task Contract stays the single owner of "provisional
  until plan approval" and gains one sentence naming refine as the
  snapshot-slicer and plan as the reconciler, grounded in **DoR-9's Hard
  structural role** (not slice-count accuracy — Decision 3). Refine and plan
  each carry ≤ 1 sentence + pointer (consistent with `skilloptimizing.md`
  step 2.5, already DONE — verify this edit doesn't regress it).
- **Done when:** the snapshot-then-reconcile rationale appears once (the
  Contract); grep for "provisional until plan approval" still returns one
  full statement + pointers.

---

## Phase C — Verification

- [ ] **Line-count** — refine SKILL.md body ≤ ~150; no orchestrator SKILL.md
      larger than build-from-workitem's.
- [ ] **Link check** — run the `skilloptimizing.md` Phase 5 link-check script
      (extend the walk to `docs/` for this plan).
- [ ] **Ownership check** — partitioning logic exists in exactly two places
      with distinct scopes: `create-spike` resolve (spike → stubs) and refine
      `split.md` (oversized unit → siblings); the stub contract in exactly
      one (`spike-resolution.md`, both provenance variants); "provisional
      until plan approval" rationale in exactly one (the Contract).
- [ ] **Consumer sweep** — `grep -rn "against the spike\|its own .refine-workitem. run\|oversized spike"`
      over `.agents/ docs/ AGENTS.md` returns only intended matches
      (create-spike's own files may legitimately say "the spike").
- [ ] **Config-key + lint** — `scripts/lint-pipeline.sh`; every referenced
      `tags.*`/`markers.*`/`tokens.*` still resolves. No new tags or markers
      were introduced (refine stays stateless — Decision 2 step 5).
- [ ] **Chain coherence** — AGENTS.md "Workflow Chain" + Skills table match
      the target flow above; `docs/e2e-full-chain.md` exercises resolve
      (Phase 2b) and multi-unit-capable refine (Phase 3).

---

## Suggested sequence

1. ~~Settle Decisions 1–5~~ — **done, all ratified 2026-07-13** (adversarial
   review + human calls recorded above).
2. `refactor(refine): stub/PBI-only input, per-unit rounds, extract create.md, sibling-split` (Phase A)
3. `docs(pipeline): finalize refine↔plan slicing boundary` (Phase B)

Interaction with `skilloptimizing.md`: Phase A here **supersedes** that file's
refine-related steps and must land **before** its remaining text passes
(Phases 3–4 there), so the phrasing work runs against the restructured skill.
Its DONE items (1.7 stub-contract ownership, 2.5 contract slimming) are
load-bearing inputs here — A.4 and B.1 build on them and must not regress
them.
