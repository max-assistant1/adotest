# Refine Work Item — Step 3: the Interrogation Round

> Opened from [SKILL.md](../SKILL.md) Step 3. This file **owns** the round's
> rules — question derivation, batching and format, the follow-up policy, and
> folding answers back into the draft. SKILL.md routes here; it does not
> restate these rules.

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
