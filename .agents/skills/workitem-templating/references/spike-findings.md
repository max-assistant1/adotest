# Spike Findings Comment & Spike Feedback Response

Both are **HTML** (work-item comments). See SKILL.md for the HTML-vs-Markdown
rule and the marker formats. The findings comment uses the **findings marker**
(`markers.findings`); the feedback response uses the **spike-conversation
marker** (`markers.spike_conversation`). Rendered with the default config
values — if config changes a value, substitute it.

## Findings Comment

The spike's investigation lives in a **single comment**, posted by
`create-spike` Branch A and **edited in place** (via the `azure-devops`
`edit-comment` op) whenever a feedback round (Branch B) deepens the
investigation — the spike's analogue of the build-plan comment. It carries both
the stakeholder-readable summary and the full technical investigation. It is
self-contained: it must read on its own, and it is what the resolution branch
distills PBI stubs from.

```html
<blockquote>🔍 <b>spike-findings</b></blockquote>

<h2>Summary</h2>
<p>&lt;What the investigation found, in 2-4 stakeholder-readable sentences: what
is happening today, what would need to change, and the recommended outcome.&gt;</p>

<h2>Technical Context</h2>
<p>&lt;What the investigation found about the current architecture in the affected
area. How things work today and why a change is needed.&gt;</p>

<h2>Affected Components</h2>
<table>
  <tr><th>Component</th><th>Key Files</th><th>Role</th></tr>
  <tr><td>&lt;component&gt;</td><td><code>&lt;file1&gt;</code>, <code>&lt;file2&gt;</code></td><td>&lt;what this component does in the context of this change&gt;</td></tr>
</table>

<h2>Technical Investigation</h2>

<h3>Architecture Overview</h3>
<p>&lt;How the affected subsystems work today. Include data flow, component
interactions, and relevant design decisions.&gt;</p>

<h3>Code References</h3>
<table>
  <tr><th>Location</th><th>Description</th></tr>
  <tr><td><code>&lt;file&gt;:&lt;line&gt;</code></td><td>&lt;what this code does and why it's relevant&gt;</td></tr>
</table>

<h3>Current Behavior</h3>
<p>&lt;What happens today in the code paths that would change. Be specific — name
functions, trace the flow.&gt;</p>

<h3>What Would Need to Change</h3>
<p>&lt;Detailed breakdown of modifications needed, organized by component. Include
specific functions and classes, but stop short of writing an implementation plan
— that's <code>build-from-workitem</code>'s job.&gt;</p>

<h3>Alternative Approaches Considered</h3>
<p>&lt;If the investigation surfaced multiple viable approaches, describe them and
note trade-offs. Flag which decisions need human input.&gt;</p>

<h3>Patterns to Follow</h3>
<p>&lt;Existing patterns in the codebase that the implementation should be
consistent with. Reference specific examples.&gt;</p>

<h2>Proposed Approach</h2>
<p>&lt;High-level strategy — NOT a full implementation plan. Describe the
direction, not the steps. 3-6 sentences.&gt;</p>

<h2>Scope Assessment</h2>
<ul>
  <li><b>Complexity:</b> &lt;Low | Medium | High&gt;</li>
  <li><b>Confidence:</b> &lt;High — clear path | Medium — some unknowns | Low — needs discussion&gt;</li>
  <li><b>Estimated files to change:</b> &lt;count&gt;</li>
  <li><b>Issue type:</b> <code>&lt;a type from config commit_types&gt;</code></li>
</ul>

<h2>Risks &amp; Open Questions</h2>
<ul>
  <li>&lt;risk or unknown that needs human judgment&gt;</li>
  <li>&lt;design decision that could go either way&gt;</li>
</ul>

<h2>Test Considerations</h2>
<ul>
  <li>&lt;what testing strategy makes sense for this change&gt;</li>
  <li>&lt;which test levels are needed: unit, integration, e2e&gt;</li>
  <li>&lt;what tests exist for the affected area today, what patterns to follow, any gaps&gt;</li>
</ul>

<h2>Recommended Outcome</h2>
<p><b>&lt;PBI(s) | Drop&gt;</b> — &lt;1-3 sentences of reasoning. For PBI(s):
how many buildable units the findings suggest and the one-line story of each.
For Drop: why no action is the right call (already works, not feasible, cost
exceeds value…).&gt;</p>
<p><i>This is a recommendation only. A human decides the outcome by applying a
spike outcome tag (<code>spike-pbi</code> or <code>spike-drop</code> — values
from config <code>tags.*</code>); agents never apply them.</i></p>
```

**On amendment (Branch B):** edit the sections the new findings change, keep
the rest intact, and update **Recommended Outcome** if the recommendation
moved. Do not regenerate the whole comment from scratch — human reviewers diff
revisions.

## Spike Feedback Response Comment

One comment per unanswered human comment — use the **Feedback Response**
template from [feedback-and-completion.md](feedback-and-completion.md), with
the **spike-conversation marker** in place of the conversation marker. If the
response required amending the findings comment, append:

```html
<p><i>Findings updated: &lt;sections touched&gt;.</i></p>
```
