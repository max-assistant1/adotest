# Spike Context Block (inline sub-agent prompt)

Format: **Markdown**, passed inline inside the planner's and the
plan-critique's sub-agent prompts (`build-from-workitem` Branch A, A1 and
A1a). Never posted to the tracker — no marker, and the HTML rule does not
apply (see SKILL.md).

Composed by `build-from-workitem` when the build target's provenance leads to
a spike carrying a marked findings comment (marker detection: SKILL.md,
"Detecting markers"). The orchestrator owns the provenance walk and the fetch;
this file owns **what is quoted and how it is framed**.

Why it exists: the PBI's ACs are deliberately implementation-free (DoR-10,
[definition-of-ready.md](definition-of-ready.md)), so the spike's engineering
knowledge — the chosen direction, the alternatives set aside, the patterns
and test landscape — does not survive into the PBI body **by design**. The
findings comment ([spike-findings.md](spike-findings.md)) is the only
artifact carrying the human decisions made during the spike review loop; the
planner can re-derive the codebase mapping from code, but never those
decisions.

## Sections quoted

Quote these findings-comment sections **verbatim** (skip a section only when
the findings omit it):

- **Proposed Approach**
- **Alternative Approaches Considered** — including which options were set
  aside and why
- **Patterns to Follow**
- **Test Considerations**
- **Code References** — the file:line table; these are the plan's starting
  localization pointers
- **Risks & Open Questions** — the engineering entries (product decisions
  were already resolved into the ACs by refinement)

## The block

```markdown
## Spike context (advisory — Spike #<id> findings, as of <findings comment's last modified date>)

Engineering facts below are a snapshot: re-verify against the live code,
which is ground truth. Human decisions below are not yours to silently
reverse: if the plan departs from the spike's proposed approach, or adopts an
alternative the findings set aside, the plan must say so explicitly in its
Risks & Open Questions so the human sees the departure before approving.

<quoted sections>
```

## Content contract

- **Quote, don't summarize.** A paraphrase of a set-aside alternative is how
  it gets silently un-set-aside.
- **No-spike unit → no block.** The prompt instead states, verbatim:
  `No spike provenance — no investigation context exists; localize from the
  work item and the code alone.` — so the planner knows nothing was lost, as
  opposed to omitted.
- **The same block goes to both A1 (planner) and A1a (critique).** The
  critique cannot catch a silent approach reversal it has never seen.
- The framing header is part of the block — never drop it; it is what makes
  the content advisory-with-declared-departures rather than binding or
  ignorable.
