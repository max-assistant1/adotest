# Task Packet (inline sub-agent prompt)

Format: **Markdown**, passed inline as the implementer sub-agent's prompt.
It is never posted to the tracker — no marker, and the HTML rule does not
apply (that rule governs work-item content only; see SKILL.md).

Composed by `build-from-workitem` Branch C Step 8 — one packet per child
Task, from that step's read of the Task body, the current plan comment
(post-reconciliation), and the PBI body. Consumed by the
`senior-swe-implementer` agent definition, which owns the implementer's
**working rules and summary format**; this file owns only the packet's
**content**.

The packet is the implementer's entire knowledge of the work item: the
sub-agent runs in the code repo and cannot read ADO. Every field is therefore
**quoted verbatim from its source artifact**, never paraphrased — a paraphrase
is a silent reinterpretation of a human-approved contract.

```markdown
## Task #<id> — <title>

**Slice:** <the Task body's Slice text, verbatim>
**Covers:** AC-<n>, AC-<m>
**Out of scope:** <the Task body's Out of scope text, verbatim>
**Independently testable via:** <the Task body's surface, verbatim>

## Acceptance criteria (verbatim)

- **AC-<n> (scenario|rule) [edge|error if tagged]:** <the full AC text from
  the PBI body — the contract the named test asserts>
- **AC-<m> …:** <…>

## Plan steps for this Task

<the plan's implementation step(s) mapped to this Task, verbatim, with their
per-step `files:` pointers>

## AC traceability for this Task

| AC | Step | Test(s) |
| --- | --- | --- |
| AC-<n> | Step <k> | `test_<slug>__ac<n>` |

## Binding decisions

**Non-goals** (from the PBI body, verbatim):
- <each non-goal>

**Constraints** (from the PBI body, verbatim):
- <each constraint, or "none">

## Verify

Run: `<absolute path to the example's scripts/verify.sh> precommit`
```

## Content contract

- **Acceptance criteria are quoted in full** for every AC named in
  **Covers** — an `AC-n` ID alone is not a contract; the implementer must see
  the Given/When/Then or rule text its named test asserts, not reconstruct it
  from a plan step's paraphrase. An AC named in Covers but absent from the
  Acceptance-criteria section is a packet defect: the implementer reports it
  rather than guessing.
- **Nothing else goes in**: no discussion history, no prior Tasks' tool
  output, no planning or drafting reasoning. The branch's commits are the
  sibling context, read from the repo just-in-time.
- **The verify path is pre-resolved** by the composer to an absolute path
  (runnable from anywhere, including the code repo) — the implementer never
  resolves config.
- Field sources: Task body and PBI body from the orchestrator's fetch; plan
  steps and traceability rows from the **current** plan comment — after Step
  7a reconciliation, so the packet reflects the Task set that is actually
  live.
