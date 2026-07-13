# Refine Work Item — Step 3: the Interrogation Round

> Opened from [SKILL.md](../SKILL.md) Steps 2b and 3. This file **owns** the
> round's rules — question derivation, batching and format, the follow-up
> policy, folding answers back into the draft — and the **adversarial draft
> critique** for no-spike units (Step 2b), whose findings are a question
> source. SKILL.md routes here; it does not restate these rules.

## The adversarial draft critique (no-spike units, Step 2b)

A no-spike unit reaches refinement with none of the spike path's vetting —
no codebase investigation, no human findings review — yet the drafter
self-checks its own ACs. The critique gives the least-vetted input the most
scrutiny, and it runs **before** the round so drafter blind spots become
questions while the human is still in the loop.

**Trigger (mechanical).** A unit has **spike provenance** only when its body
carries the stub-contract footer (owned by `workitem-templating`
`spike-resolution.md`) and following that footer's origin chain ends at a
spike whose comments contain the marked findings comment — a split sibling's
footer names its origin item, so walk the chain (bounded: each hop is one
footer) until a spike-with-findings is found or the chain ends. Chain ends
anywhere else, or no footer at all → **run the critique**. A bare `related`
link someone hand-added to a spike is not provenance — link presence is not
vetting. Spike provenance → **skip**, unless the human explicitly requests a
critique — then run it and record the request in the critique line.

**The call.** One fresh `principal-engineer-reviewer` sub-agent per no-spike
unit. It receives the Step 2 draft (candidate ACs, non-goals, terms, slices)
and the unit's source material (the PBI body as the human wrote it, or the
plain-language description for the fallback) — **none of the drafting
reasoning**. Same code allowance as refinement itself: spot-check a file to
test a phrasing, never investigate (SKILL.md Design Principle 4).

**The four attack questions** (attack, don't summarize):

1. Which AC could be satisfied by a behavior the human would reject?
2. Which `[edge]`/`[error]` behavior is asserted here that nobody actually
   decided?
3. Which term or scope boundary has a second reading this body doesn't close?
4. What adjacent capability would a reasonable implementer assume in-scope
   that the non-goals don't rule out?

**Disposition.** Each finding enters the Step 2 blank audit and competes for
the round's question slots under the batching rules below — the cap, the
follow-up policy, and the one-round rule are **unchanged**. Within the same
priority class, a critique finding outranks a drafter-noticed blank: the
drafter's blind spots are the riskier defaults. A finding that qualifies as
a **shared blank** (same answer must hold for every unit in the set) may
feed the shared preamble instead — this is why every unit finishes Step 2b
before Step 3 starts (SKILL.md). On a mid-session sibling join (split.md's
cap rule) the preamble is already spent: that unit's findings are
round-only. Findings that lose a slot become recorded defaults, exactly as
drafter blanks do, and the Record Block's critique line counts both
dispositions (`definition-of-ready.md`).

**Route to spike.** If the critique's honest conclusion is that the contract
cannot be judged without codebase investigation, that *is* the finding: do
not run the round on guesses. Report the critique's reasons to the human,
recommend `create-spike`, and stop for that unit — no PBI is created, and
refinement posts nothing to the tracker (whether to record the route-back on
an existing work item is the human's call; refine stays stateless).

**Worked example.** A human-authored PBI: *"feat: bulk-import contacts from
CSV — reject files that don't parse."* The Step 2 draft invented AC-4
`[error]`: "a row with a malformed email aborts the whole import." Critique
attack question 2 flags it: the body's only decided error behavior is
file-level rejection — row-level abort-vs-skip is asserted, not decided.
The finding becomes round question #3: *"The body is silent on a single row
failing validation. Abort the whole import (recommended — matches the
file-level strictness) or skip the row and report it?"* — citing the body's
silence, since there is no spike to cite.

## Where questions come from

Do not brainstorm questions — **derive** them from the Step 2 draft audit.
Each blank has a canonical question shape:

| Blank found in the draft | DoR item | Question shape |
| --- | --- | --- |
| An `[edge]` AC you had to invent (boundary input, empty input, duplicate, oversized, concurrent) | DoR-6 | "For input `<boundary case>`, should the result be `<option A>` (recommended) or `<option B>`?" |
| An `[error]` AC you had to invent (bad type, missing resource, failed dependency) | DoR-6 | "When `<failure>` happens, should it `<raise X>` (recommended), `<return fallback>`, or `<silently skip>`?" |
| A term with two plausible readings | DoR-8 | "By `<term>`, do you mean `<reading 1>` or `<reading 2>`? The spike suggests `<reading 1>`." |
| A capability adjacent to the ask that the spike didn't rule in or out | DoR-2 | "Is `<adjacent capability>` in scope, or a non-goal for this item?" |
| An outcome stated as a quality, not an observable ("fast", "robust", "clean") | DoR-4 | "How would a test observe `<quality>` — what concrete output/limit makes it pass?" |
| A spike *Risks & Open Questions* entry that is a product decision (not an engineering one) | DoR-7 | Put the decision to the human with the trade-off in one sentence each way. |
| A behavior the spike decided but stated only implicitly | — | Confirm as a closed question ("Confirming: ASCII input passes through unchanged — correct?") so it can be written as a rule AC. |

Engineering-judgment questions (which module, which pattern, how to slice) are
**not** asked — the spike and the plan own those. Ask only what changes the
*contract*.

## Batching and format rules

- **One round, one batch.** Group related blanks into at most **4 questions**;
  each question may carry 2–4 concrete options. If the draft surfaced more
  blanks than fit, ask the highest-impact ones (edge/error behavior first) and
  resolve the rest with a recommended default, recorded explicitly in the PBI
  (a default the human can veto at plan review is better than a second round).
- **Options, not essays.** Every question offers concrete options with a
  recommended default and its one-line rationale. Open-ended questions
  ("anything else I should know?") are banned — every question maps to a
  specific DoR item or a specific blank AC field. Use the harness's structured
  question tool (e.g. `AskUserQuestion`) when available; otherwise a compact
  numbered list in chat.
- **Quote the source.** Each question cites the spike text (or its silence)
  that produced it, in one clause — the human should never wonder why they're
  being asked.
- **Follow-ups** are allowed only when an answer directly contradicts the spike
  or another answer in the same round. State the contradiction and ask which
  side wins. Nothing else earns a second round.

## Multi-unit sessions

When one session refines several related units (SKILL.md Step 1), the rules
above apply **per unit, unchanged** — one round and one decision-set each,
under the same batching caps; no cap arithmetic across units. A blank qualifies for the
**shared preamble** (asked once, before the per-unit rounds) only when the
same answer must hold for every unit in the set — e.g. one error policy for
all siblings, one shared term definition. Anything unit-specific waits for
that unit's round. Every shared answer is folded into **every** unit's body —
each PBI must still stand alone (SKILL.md Design Principle 3).

## Folding answers back in (Step 4 input)

- Every answer becomes exactly one of: a **new/edited AC** (with `[edge]`/
  `[error]` tag where applicable), a **non-goal** bullet, a **defined term** in
  Context, or a **constraint**.
- Defaults the human accepted silently are written into the PBI the same as
  explicit answers — the body must stand alone (Design Principle 3).
- If an answer reopens the spike's proposed approach itself (not just the
  contract), stop and report: the spike needs revisiting, and refinement
  resumes after. Do not quietly absorb an approach change into a PBI.

## Worked example (slugify accent folding, from the spike's findings)

Draft audit found four blanks → one batch of three questions plus one
confirmation:

1. *(DoR-6 edge — invented AC-3)* "The spike doesn't say what a string with
   **no mappable characters** (e.g. `"´¨→"`) should slugify to. Empty string
   (recommended — matches truncate's behavior on empty input) or a placeholder
   like `"untitled"`?"
2. *(DoR-6 error — invented AC-4)* "For non-string input, raise `TypeError`
   (recommended — matches `truncate`) or coerce via `str()`?"
3. *(DoR-2 scope)* "NFKD can't decompose `ß`/`æ`. Transliterate (`ß`→`ss`) or
   declare a non-goal (recommended — keeps this item small; a follow-up spike
   can add transliteration)?"
4. *(implicit-decision confirmation)* "Confirming: pure-ASCII input must pass
   through byte-identical — correct?"

Answers 1–3 became AC-3 `[edge]`, AC-4 `[error]`, and a non-goal bullet; answer
4 became rule AC-2. That is the whole round — no open-ended questions asked.
