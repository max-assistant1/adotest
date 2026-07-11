# Spike Work-Item Body

Format: **HTML** (work-item **description**). See SKILL.md for the
HTML-vs-Markdown rule — work-item descriptions render HTML exactly like
discussion comments, so Markdown would be escaped and shown literally.

Used by the `create-spike` skill as the `--description` when creating a **Spike**
work item (via the `azure-devops` `create-work-item` op). It carries **both** the
stakeholder-readable summary and the full technical investigation — everything in
one place. **No comment marker** is needed: this is the item's description, set
once at creation, not a discussion comment the skill later re-reads. The skill
posts **no follow-up comment**.

The title (set separately, not part of this body) follows conventional commit
format: `<type>: <concise description>`, `<type>` ∈
`feat|fix|refactor|chore|perf|docs`.

```html
<h2>Problem Statement</h2>
<p>&lt;What and why — refined from the user's description. 2-4 sentences. Written
for stakeholders, not just engineers.&gt;</p>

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
  <li><b>Issue type:</b> <code>&lt;feat|fix|refactor|chore|perf|docs&gt;</code></li>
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

<hr>
<p><i>Created by spike investigation. Use <code>refine-workitem</code> to turn
this into a buildable PBI, then <code>build-from-workitem</code> to plan and
implement.</i></p>
```

Keep the body self-contained: it must read on its own after human review, and it
is the input context `build-from-workitem`'s `principal-engineer-reviewer` reads.
