# Plan: implement the finalized flow (`plan_implement.md`)

The **execution layer** on top of [`flow-finalization.md`](flow-finalization.md)
(the design layer — five decisions, all ratified 2026-07-13, rev 2). This plan
does three things that file does not:

1. **Land and close out** the flow-finalization work (Phase A is partially in
   the working tree, uncommitted; Phases B–C not started).
2. Make the **no-spike entry path** first-class. The pipeline has two entries —
   Spike → stubs (research / concept delivery) and **human-authored PBIs with
   no spike** — but the second is only half-visible in the docs and carries a
   vetting asymmetry the flow never names.
3. **Settle adversarial review** for the one artifact that never gets it:
   refine's output, the contract itself. Section 2 is the critical review —
   *should / can / would / how* — Section 3 the implementation.

Conventions match `flow-finalization.md`: every step lists **Files**,
**Change**, **Done when**. Phase letters continue its A–C numbering.

> **Concurrency note (2026-07-13).** The working tree is being edited by
> another session executing flow-finalization Phase A (observed growing from 5
> to 9 changed files mid-review). **Re-verify current state before executing
> any step here** — Phase 0 exists for exactly that.

---

## 1. The finalized flow — two entry paths, one asymmetry

```
ENTRY 1 (spike path — research & concept PBI delivery)
Spike ──investigate──▶ findings ──human review──▶ spike-pbi ──resolve──▶ PBI stub(s)
                                                                            │
ENTRY 2 (no-spike path)                                                     │
  human-authored PBI (by ID) ──────────────────────────────┐                │
  plain-language description (fallback, created at Step 5) ─┤               │
                                                            ▼               ▼
                                                    refine-workitem ◀───────┘
                                                            │  ACs + DoR + slices
                                                            ▼
                                                    build-from-workitem
                                                            │  A0 DoR gate → plan
                                                            │  A1a critique → agent-ready
                                                            ▼  build → PR
                                                    review-workitem-pr (advisory)

ENTRY 3 (escape hatch, not a designed path): a hand-written PBI that skips
refine entirely → caught by A0, refinement-needed comment routes it back
(or a human dor-waiver deliberately pushes it through).
```

**The asymmetry.** A spike-origin unit reaches refine already triple-vetted:
codebase investigation grounded the findings, a human reviewed them, and a
human applied `spike-pbi`. A no-spike unit reaches refine with **none** of
that — and refine itself doesn't read code (SKILL.md Design Principle 4),
runs **one** interrogation round of ≤ 4 questions
(`references/interrogation.md`), and self-checks the DoR in the same session
that authored the ACs. Every blank the drafter fails to notice becomes a
silently-recorded agent default (interrogation.md's overflow rule) — the exact
failure class DoR-6 exists to prevent. That asymmetry is what Section 2
evaluates.

---

## 2. Adversarial review — the critical review (should / can / would / how)

### Where independent checks exist today

| Stage | Artifact checked | Check | Fresh context? |
| --- | --- | --- | --- |
| create-spike | findings | human review + feedback loop | human |
| **refine-workitem** | **ACs / DoR / slices** | **self-check by the authoring session + one human round** | **no agent check** |
| build A0 | DoR compliance | mechanical re-check from body text | independent, but form-only |
| build A1a | draft plan | adversarial critique, fresh reviewer, 4-check mechanical skip rule | yes |
| review-workitem-pr | diff vs ACs + plan | fresh-session advisory verdict | yes |
| pipeline-retro | the pipeline files | escaped-defect feedback loop | — |

### The gap, precisely

The contract (the AC set) is the only major artifact no agent ever attacks,
and the downstream checks don't substitute:

- **A0 checks form, not substance.** An AC that is observable, atomic, tagged
  `[edge]`, and *wrong* passes A0 clean.
- **A1a doesn't reach it.** Its question 1 ("which AC could pass its named
  test while violating intent") probes the *plan's traceability against the
  given ACs* — the ACs arrive as the contract, and the reviewer's charter
  (review-workitem-pr Design Principle 3, same doctrine) is *don't re-litigate
  the contract*. It also runs after refine's one human round is already spent.
- **review-workitem-pr amplifies it.** Its Design Principle 1 — "the contract
  is the ACs, not the diff" — means a defective contract propagates through
  the strongest check in the pipeline with an APPROVE.

So a wrong-but-well-formed AC authored at refine survives every gate until a
human notices it at merge, or it escapes.

### SHOULD we add adversarial review of refine's output?

**Split verdict — and the split is the whole answer:**

- **Spike-origin units: NO.** They are already the best-vetted input in the
  pipeline (investigation + human findings review + human interrogation
  round). An unconditional pass here repeats the A1a-on-every-plan mistake
  that the skip rule fixed, and Decision 5's evidence bar applies verbatim:
  add weight only when `pipeline-retro` data shows contract defects escaping
  on this path — not on a hypothetical.
- **No-spike units: YES.** Two arguments, both already ratified elsewhere in
  this pipeline:
  1. **Inverted risk** — the argument that *killed* the Decision 5 gate cuts
     the other way here. Today the least-vetted inputs (no investigation, no
     human findings review) get the *least* scrutiny at refine. A
     provenance-gated critique gives the least-vetted inputs the *most*
     scrutiny — the correct orientation.
  2. **The scarce resource is the one human round.** Refine gets exactly one
     batch of ≤ 4 questions per unit. A critique of the draft *before* that
     round converts drafter blind spots into questions while the human is
     still in the loop — the same protect-the-scarce-resource logic that
     justifies review-workitem-pr spending agent time to protect human merge
     attention.

### CAN it be implemented?

Yes, cheaply — the pattern already exists twice. A fresh
`principal-engineer-reviewer` sub-agent call, shaped exactly like A1a:
receives the Step 2 draft (candidate ACs, non-goals, terms, slices) plus the
source material (the PBI body / plain-language description), **none of the
drafting reasoning**. No new tags or markers — refine stays stateless
(flow-finalization Decision 2). No config change. The provenance check that
gates it is one refine Step 1 already performs (does the unit have a `related`
link to a spike with a findings comment).

### WOULD it earn its cost?

What it catches (each maps to a DoR item and a question shape that already
exists in interrogation.md's derivation table):

- An `[edge]`/`[error]` AC the drafter **invented and presented as decided**
  (DoR-6) — the highest-value class, per the DoR's own design notes.
- A term with two readings where the drafter silently internalized one (DoR-8).
- A scope leak: an adjacent capability neither ruled in nor out (DoR-2).
- A quality-as-outcome AC that survived drafting ("resilient", "gracefully")
  (DoR-4).
- The unit is **un-refinable without investigation** — the critique's evidence
  makes Step 1's soft "recommend create-spike first" warning concrete and
  actionable (route-back with reasons instead of a generic caveat).

Cost: **one sub-agent call per no-spike unit; zero on the spike path** (the
common path in this pipeline's own usage). Compare A1a: same cost per plan,
justified for a smaller defect class.

### HOW — the design decisions (recommendations; ratify before Phase E)

| # | Decision | Recommendation | Rationale |
| --- | --- | --- | --- |
| H-1 | Add the critique at all? | **Yes, for no-spike units only** | Section "SHOULD" above |
| H-2 | Placement: pre-interrogation (Step 2b) vs pre-creation (Step 4b) | **Step 2b, pre-interrogation** | Findings become *questions for the human round*. At Step 4b the round is spent: findings could only trigger a banned second round or become more agent defaults — the exact failure being guarded against. A 4b check also just duplicates A0. |
| H-3 | Trigger: mechanical or judged? | **Mechanical: no spike provenance → run** | Mirrors A1a's rule-not-self-grading doctrine. Spike stub → skip. Split siblings inherit the origin unit's provenance (spike-origin siblings skip; human-PBI siblings run). A human may explicitly request it for a spike unit — allow, cheap. |
| H-4 | May the critique reviewer read code? | **Same allowance as refine itself: spot-check only** | A code-reading critique smuggles a mini-spike into refine and breaks Design Principle 4's ownership line. If the critique finds it *cannot judge the contract without investigation*, that is itself the finding → recommend routing to `create-spike`. |
| H-5 | Disposition of findings | **Each finding becomes a blank in the Step 2 audit** — competing for the 4 question slots under interrogation.md's existing priority rule (edge/error first); losers become recorded defaults, as today | No cap change, no second round, no new mechanism. |
| H-6 | Auditability record | **One line in the DoR Record Block**: `Adversarial draft critique: ran (no spike provenance) — <n> finding(s) folded into the round` / `skipped (spike provenance)` | Same clean-vs-skipped distinguishability rule A1a and Proposed-Task-Changes already enforce ("never omit it, so a reader can distinguish"). Record Block is owned by definition-of-ready.md — one template edit, one owner. |

**Explicit non-goals (do not re-open ratified ground):**

- No cost rule for `review-workitem-pr` — Decision 5 **dropped** it; the
  evidence bar (retro data) stands.
- No change to A1a or its 4-check skip rule — "Already resolved" in
  flow-finalization.
- No adversarial pass for spike-origin units (absent explicit human request).
- No new tags, markers, or session state.

---

## 3. Implementation phases

### Phase 0 — Reconcile and land the in-flight work

- **Files:** the 9 currently-modified files (`git status`), `docs/e2e-full-chain.md`.
- **Change:** verify the concurrent session's Phase A edits against
  flow-finalization A.1–A.4 done-when criteria. Known gap at time of writing:
  `docs/e2e-full-chain.md` still carries the old compatibility path ("run
  directly against the spike", ~L100–103) — rewrite Phase 2 (human also
  applies `spike-pbi`), add Phase 2b (resolve → stubs, exercises the C-PBI
  branch), repoint Phase 3 at the stub(s). Then commit Phase A as one commit
  (flow-finalization suggested sequence #2).
- **Done when:** flow-finalization A.1–A.4 done-when greps all pass;
  `git status` clean after the Phase A commit.

### Phase B — Boundary prose (unchanged from flow-finalization)

Execute flow-finalization **B.1** as written (slicing boundary: Child-Task
Contract owns the rationale; refine/plan carry ≤ 1 sentence + pointer). One
commit. Not restated here — that file owns it.

### Phase D — Make the no-spike path first-class

#### D.1 Name both entries in the chain owner
- **Files:** `AGENTS.md` Workflow Chain (diagram ~L31 + path bullets);
  `README.md` if it sketches the chain.
- **Change:** the chain diagram gains the second entry arrow (human-authored
  PBI → `refine-workitem`), matching flow-finalization's target-flow diagram —
  today AGENTS.md draws only the spike entry. Add one sentence to the Refine
  path bullet naming the vetting asymmetry and its mitigation: *"a no-spike
  unit gets an adversarial draft critique before its interrogation round
  (refine Step 2b)"* — pointer only, refine owns the mechanics. Verify the
  bullet no longer says "accepts either the spike itself" (A.1 fallout;
  in-flight).
- **Done when:** both entries appear in the AGENTS.md diagram; grep
  `"accepts either the spike"` over the repo returns nothing.

#### D.2 Consistent vocabulary
- **Files:** `refine-workitem/SKILL.md`, `refine-workitem/references/*.md`,
  `AGENTS.md`.
- **Change:** one term for entry-2 units, used everywhere: **"no-spike unit"**
  (a human-authored PBI or plain-language fallback — anything without spike
  provenance). Currently the files alternate between "human-authored PBI",
  "hand-written PBI", and the fallback prose. Define it once in refine Step 1;
  everything else uses the term.
- **Done when:** grep for `hand-written PBI|human-authored PBI` in
  `.agents/skills/refine-workitem/` returns only Step 1's definition line.

### Phase E — Adversarial draft critique (implements Section 2; needs H-1…H-6 ratified)

#### E.1 Step 2b in the orchestrator
- **Files:** `refine-workitem/SKILL.md` — workflow-overview ASCII, reference
  routing table, new Step 2b section (~8 lines + pointer, matching Step 3's
  routing style).
- **Change:** insert **Step 2b: Adversarial draft critique (no-spike units)**
  between Step 2a and Step 3. Body: the mechanical trigger (H-3, stated in one
  sentence with the provenance check), the sub-agent call (fresh
  `principal-engineer-reviewer`, receives draft + source body, none of the
  drafting conversation), disposition (findings → Step 2 blanks, H-5), and the
  route-back arm (H-4: critique concludes investigation is required →
  recommend `create-spike`, stop for that unit). Ordering with 2a: right-size
  check first — never critique a draft that is about to be split.
- **Done when:** SKILL.md shows Step 2b in overview + routing table + body;
  the trigger is mechanical (no self-graded "complexity" language); total
  SKILL.md growth ≤ ~15 lines (the detail lives in the reference, E.2).

#### E.2 The critique procedure (reference-owned)
- **Files:** `refine-workitem/references/interrogation.md` — new section
  "The adversarial draft critique (no-spike units)" placed before "Where
  questions come from".
- **Change:** interrogation.md owns question *derivation*, and critique
  findings are question sources — so the procedure lives here, not in a new
  file. Contents: (a) what the sub-agent receives and does not receive; (b)
  the four attack questions, mirroring A1a's attack-don't-summarize framing:
  1. Which AC could be satisfied by a behavior the human would reject?
  2. Which `[edge]`/`[error]` behavior is asserted here that nobody actually
     decided?
  3. Which term or scope boundary has a second reading this body doesn't
     close?
  4. What adjacent capability would a reasonable implementer assume in-scope
     that the non-goals don't rule out?
  (c) disposition: each finding enters the Step 2 blank audit and competes for
  the 4 question slots under the existing priority rule — the cap, the
  follow-up policy, and the one-round rule are **unchanged**; (d) the
  spot-check-only code allowance and the route-to-spike arm (H-4); (e) one
  worked example (reuse the slugify example's shape: a critique finding that
  becomes round question #3).
- **Done when:** the section exists; grep `"4 questions"` still returns one
  owning statement (no cap restatement); the A1a text in
  `build-from-workitem/references/plan.md` is untouched.

#### E.3 The audit record
- **Files:** `workitem-templating/references/definition-of-ready.md` — Record
  Block template; `refine-workitem/SKILL.md` Step 4 (one clause: "including
  the critique line").
- **Change:** the Record Block gains one line per H-6:
  `Adversarial draft critique: ran (no spike provenance) — <n> finding(s) folded into the round` |
  `skipped (spike provenance)` | `skipped (spike provenance; run at human request — <n> finding(s))`.
  Owner stays definition-of-ready.md; refine fills it.
- **Done when:** the template shows the line with all three variants; A0's
  gate procedure needs **no change** (the line is informational — A0 must not
  start failing items over it).

#### E.4 Consumer sweep
- **Files:** `AGENTS.md` (done in D.1), `pipeline-retro/SKILL.md` ownership
  map (add: "a contract defect on a no-spike unit that the draft critique
  missed" → `refine-workitem` interrogation.md critique section),
  `docs/e2e-full-chain.md`.
- **Change:** retro map row so escaped contract defects have a named owner.
  E2e doc: the existing Phase 3 refines a **spike stub** — assert the critique
  is **skipped** there (Record Block line says so). Optionally extend Phase 4:
  instead of only gate-testing the vague hand-written sibling, also run
  `refine-workitem` against it and assert the critique **ran** — this is the
  only e2e coverage of the no-spike path and costs one extra phase step.
- **Done when:** retro map row exists; e2e asserts both Record-Block variants
  (skipped on the stub, ran on the hand-written item if the optional step is
  taken).

### Phase F — Verification (extends flow-finalization Phase C)

- [ ] All flow-finalization **Phase C** checks pass (line count, link check,
      ownership check, consumer sweep, config-key lint, chain coherence).
- [ ] **Critique ownership** — the critique procedure exists in exactly one
      place (interrogation.md); SKILL.md Step 2b is pointer-weight; grep
      `-in "adversarial"` over `.agents/` returns only: plan.md A1a, refine
      Step 2b + interrogation.md, and AGENTS.md's two pointer mentions.
- [ ] **Trigger is mechanical** — Step 2b's run/skip condition mentions only
      provenance (and the human-request override); no complexity/self-rating
      language.
- [ ] **No new state** — `ado.config.yml` unchanged; grep for new
      `tags.`/`markers.`/`tokens.` references returns nothing new;
      `scripts/lint-pipeline.sh` passes.
- [ ] **Caps intact** — interrogation.md still states the ≤ 4-question /
      one-round rule exactly once, unchanged.
- [ ] **Both entries visible** — AGENTS.md diagram shows two entry arrows;
      e2e exercises spike path end-to-end and (optionally) the no-spike
      refine.
- [ ] **Non-goals honored** — `review-workitem-pr/SKILL.md` and plan.md A1a
      have zero diff in Phases D–F commits.

---

## Suggested sequence

1. **Ratify H-1 … H-6** (Section 2's HOW table) — same discipline as
   flow-finalization: an adversarial review of *this plan* by a fresh
   `principal-engineer-reviewer` before the human call is cheap and on-brand.
2. Phase 0 — land in-flight Phase A:
   `refactor(refine): stub/PBI-only input, per-unit rounds, extract create.md, sibling-split`
3. Phase B — `docs(pipeline): finalize refine↔plan slicing boundary`
4. Phase D — `docs(pipeline): name the no-spike entry path`
5. Phase E — `feat(refine): adversarial draft critique for no-spike units`
6. Phase F — verification sweep (no commit; gate on it before merging the branch).

Interaction with `skilloptimizing.md`: unchanged from flow-finalization —
Phase 0 must land before its remaining text passes. Phase E adds ~1 section to
interrogation.md; if skilloptimizing's phrasing passes run afterwards, they
run against the extended file (no conflict — the critique section is new
text, not a restatement).
