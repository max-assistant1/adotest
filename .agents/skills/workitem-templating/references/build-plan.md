# Build-Plan Comment

Format: **HTML** (work-item comment). See SKILL.md for the HTML-vs-Markdown rule.

The implementation plan lives in a **single comment**, edited in place as it
evolves (via the `azure-devops` skill's `edit-comment` op). Keep the full
revision history in the footer.

```html
<blockquote>🏗️ <b>build-plan</b></blockquote>
<h2>Implementation Plan</h2>
<p>
  <b>Work item type:</b> <code>&lt;a type from config commit_types&gt;</code><br>
  <b>Complexity:</b> &lt;Low|Medium|High&gt;<br>
  <b>Confidence:</b> &lt;High — clear path | Medium — some unknowns | Low — needs discussion&gt;
</p>
<h3>Provenance</h3>
<p>Spike #&lt;id&gt; (investigation) → Feature #&lt;id&gt; (outcome) → <b>this #&lt;id&gt;</b> (build target) → Tasks #&lt;id&gt;/#&lt;id&gt;/…</p>
<p>Planned against description rev <code>&lt;System.Rev at the plan's source fetch&gt;</code>.</p>
<!-- Omit any provenance tier that doesn't exist. The rev line is never
     omitted: it anchors the plan-staleness gate (owner: build-from-workitem
     build.md Step 3a). Refresh it on every plan edit that re-read the
     description (owner: build-from-workitem feedback.md B2). -->
<h3>Summary</h3>
<p>&lt;2-3 sentences describing what will be built/changed and the approach&gt;</p>
<h3>Scope</h3>
<ul>
  <li><code>&lt;file1&gt;</code>: &lt;what changes and why&gt;</li>
  <li><code>&lt;file2&gt;</code>: &lt;what changes and why&gt;</li>
</ul>
<h3>Implementation Steps</h3>
<ol>
  <li>&lt;step 1 — independently testable&gt; — files: <code>&lt;paths&gt;</code> <i>(Task #&lt;id&gt;)</i></li>
  <li>&lt;step 2&gt; — files: <code>&lt;paths&gt;</code> <i>(Task #&lt;id&gt;)</i></li>
</ol>
<h3>Child Tasks</h3>
<ul>
  <li>Task #&lt;id&gt; — &lt;title&gt; → Step &lt;n&gt;</li>
  <li>Task #&lt;id&gt; — &lt;title&gt; → Step &lt;n&gt;</li>
</ul>
<p><i>Each Task is an independently testable slice; the build implements them one
at a time, driving each Task To&nbsp;Do → In&nbsp;Progress → Done, and gates the
PR on all Tasks being Done.</i></p>
<!-- Omit the Child Tasks section (list + footnote) if the unit has no child
     Tasks. -->
<h3>Proposed Task Changes</h3>
<ul>
  <li><b>add:</b> &lt;title&gt; — covers AC-&lt;n&gt; — &lt;why the existing slicing misses this&gt;</li>
  <li><b>edit #&lt;id&gt;:</b> &lt;what changes in title/body and why&gt;</li>
  <li><b>remove #&lt;id&gt;:</b> &lt;why this slice has no corresponding change&gt;</li>
</ul>
<!-- Always present. If planning confirmed the slicing, the single entry is
     "Task decomposition confirmed against code." Removals are close-as-Removed
     with a comment, never deletion. (Contract: build-from-workitem SKILL.md,
     "The Child-Task Contract".) -->
<h3>Test Plan</h3>
<ul>
  <li><b>Unit tests:</b> &lt;what will be tested and where the tests live&gt;</li>
  <li><b>Integration tests:</b> &lt;what, or "N/A" with rationale&gt;</li>
  <li><b>E2E tests:</b> &lt;what, or "N/A" with rationale&gt;</li>
</ul>
<h3>AC Traceability</h3>
<table>
  <tr><th>AC</th><th>Step</th><th>Test(s)</th></tr>
  <tr><td>AC-1</td><td>Step &lt;n&gt; (Task #&lt;id&gt;)</td><td><code>test_&lt;slug&gt;__ac1</code></td></tr>
  <tr><td>AC-2</td><td>Step &lt;n&gt;</td><td><code>test_&lt;slug&gt;__ac2</code></td></tr>
</table>
<!-- One row per acceptance criterion in the work item — an AC with no row
     means the plan is incomplete. Mark ACs derived under a dor-waiver as
     "provisional". -->
<h3>Risks &amp; Open Questions</h3>
<ul><li>&lt;risk or unknown that may need human input&gt;</li></ul>
<h3>Reviewed Risks</h3>
<ul>
  <li>&lt;adversarial-critique finding kept for awareness&gt; <i>(critique)</i></li>
  <li>&lt;Soft DoR failure carried forward, e.g. "DoR-11: no constraints recorded"&gt;</li>
</ul>
<!-- Always present. If the critique ran clean, the entry is "Adversarial
     critique ran; no findings." If it was skipped (all four mechanical checks
     passed - see build-from-workitem plan.md A1a), the entry is "Adversarial
     critique skipped (mechanical: <n> files, no open questions, edge/error ACs
     traced, slicing confirmed)." Record any human dor-waiver here with the
     failing DoR IDs. -->
<h3>Documentation Impact</h3>
<ul><li>&lt;docs expected per ado.config.yml docs_impact_paths, or "None expected"&gt;</li></ul>
<hr>
<p><i>Revision 1 — initial plan</i></p>
```

On later revisions, prepend new revision lines above the older ones in the
footer:

```html
<hr>
<p>
  <i>Revision &lt;N&gt; — &lt;brief description of what changed&gt;</i><br>
  <i>Revision &lt;N-1&gt; — &lt;previous change&gt;</i><br>
  <i>Revision 1 — initial plan</i>
</p>
```
