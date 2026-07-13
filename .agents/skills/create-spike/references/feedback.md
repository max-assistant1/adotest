# Create Spike — Branch B: Respond to Feedback

> **Global context (from [SKILL.md](../SKILL.md)).** Triggered when a human
> comment is newer than the last agent activity (findings `modifiedDate` or
> newest spike-conversation comment). The findings comment is the single
> findings artifact — amendments edit it in place; responses ride
> `markers.spike_conversation`. Outcome tags are human-only — even if a
> comment says "looks good, make it a PBI", the agent responds by pointing at
> the tag, never by applying it.

## B1. Classify each unanswered human comment

Two kinds, handled differently:

- **Answerable from the existing findings** — a question the investigation
  already covers, a misreading, a scope clarification. Answer it directly.
- **A re-investigation directive** — "also check the auth path", "what about
  the async variant?", "does this hold on the v2 endpoint?". The findings
  don't cover it; code must be read.

## B2. Re-investigate — at most ONE follow-up run per invocation

Collect **all** re-investigation directives from the unanswered comments into
a single delta-scoped prompt and run **one** `principal-engineer-reviewer`
pass (same sub-agent and prompt rules as Branch A2 in
[investigate.md](investigate.md), including passing config-derived values
inline). Scope it to the delta only:

- Include the current findings comment as context — the reviewer *extends* it,
  it does not re-derive it.
- Ask only the questions the human raised, not a fresh full investigation.

This cap is the cost boundary: depth comes from iterating with the human, one
bounded pass per round, not from unbounded autonomous digging.

## B3. Amend the findings comment in place

Fold the new findings into the findings comment via the `azure-devops`
`edit-comment` op (comment template: `workitem-templating`
[spike-findings.md](../../workitem-templating/references/spike-findings.md)):
edit only the sections the new findings change, keep the rest intact, and
update **Recommended Outcome** if the recommendation moved. Do not regenerate
the whole comment from scratch — human reviewers diff revisions. Skip this
step when every comment was answerable from the existing findings.

## B4. Respond and stop

Post one **spike feedback response** (template in `spike-findings.md`) per
unanswered human comment: quote the relevant portion, respond, and note which
findings sections changed (if any). Then report to the user: what was asked,
what was answered vs. re-investigated, whether the recommended outcome moved —
and stop. The human's next move is another comment round or an outcome tag.
