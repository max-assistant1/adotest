# Create Spike — Worked Examples

> **Global context (from [SKILL.md](../SKILL.md)).** Every run is one pass
> through the state machine: tags + the findings comment
> (`markers.findings`) decide the branch; outcome tags are human-only. File
> paths and IDs below are illustrative.

## Full lifecycle: feature spike → feedback → PBI stubs

**Run 1 — Branch A.** User says: "Add rate limiting to the public API"

1. Problem is clear enough — no clarification round.
2. Confirm the `Spike` type; create stub #123 `feat: add rate limiting to the
   public API`, description = problem statement, tag `investigating`.
3. Fire `principal-engineer-reviewer`: finds the request entry point and
   middleware stack, the insertion point for a limiter, no existing
   throttling abstraction. Medium complexity, ~5 files. Recommended outcome:
   **PBI(s)** — two units (limiter middleware; operator-facing config).
4. Post the findings comment; add `review-ready`, remove `investigating`.
5. Report: URL, summary, open question (cache-eviction policy), recommended
   outcome, and how to proceed (comment to iterate, or tag to resolve).

**Run 2 — Branch B.** Human commented: "Does this interact with the existing
per-tenant quotas? Also I think config can fold into the first PBI."

1. Comment 1 is a re-investigation directive; comment 2 adjusts the partition
   (no code reading needed).
2. One delta-scoped reviewer pass on the quota interaction; amend the findings
   comment (Technical Investigation + Recommended Outcome — now one PBI,
   noting the quota layer must be composed with, not bypassed).
3. Post one feedback response quoting each point; report and stop.

**Run 3 — Branch C.** Human applied `spike-pbi`.

1. Findings (as amended) support one buildable unit → one stub:
   `feat: rate-limiting middleware composed with per-tenant quotas`, story +
   context + non-goals, no tags, linked `related` to #123.
2. Post the PBI resolution comment listing the stub; close #123 (completion
   state from `list-work-item-type-states`).
3. Report: stub URL; it awaits refinement via `refine-workitem`.

## Drop: performance concern that doesn't reproduce

**Run 1 — Branch A.** User says: "Response serialization is getting slow for
large payloads — can we cache the compiled serializers?"

Investigation finds serializers are *already* cached at module load; the hot
path is the payload copy, which the platform bounds elsewhere. Findings comment
recommends **Drop**, with the evidence. Tagged `review-ready`.

**Run 2 — Branch C.** Human read the findings and applied `spike-drop`. Post
the drop resolution comment (reasoning preserved), close the spike, report. No
work items created — that is a successful spike.

## Resume: interrupted investigation

User re-runs the skill with `#124`, which is tagged `investigating` and has no
findings comment (the first run died mid-investigation).

Branch A′: re-run the investigation from the stub's problem statement, post
the findings comment, swap the tags, report. Had the findings comment existed
(death between post and tag swap), only the tag repair would run.

## Idle: nothing to do

User re-runs with `#123` while findings are posted, no new human comments, no
outcome tag. Report: "Findings posted and awaiting review. No new comments to
address. Apply `spike-pbi` or `spike-drop` to resolve." Stop.
