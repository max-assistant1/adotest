# Feedback Response & Completion Comments

Both are **HTML** (work-item comments) and use the **conversation marker**. See
SKILL.md for the HTML-vs-Markdown rule and markers.

## Feedback Response Comment

One comment per unanswered human comment. Quote the relevant portion, then
respond.

```html
<blockquote>🏗️ <b>build-from-workitem-agent</b></blockquote>
<blockquote>&lt;quoted portion of the human's comment&gt;</blockquote>
<p>&lt;response addressing the feedback&gt;</p>
```

(`create-spike` reuses this template with the spike-conversation marker and an
optional findings-updated line — see [spike-findings.md](spike-findings.md).)

## Completion Comment

Posted on the work item after the PR is opened.

```html
<blockquote>🏗️ <b>build-from-workitem-agent</b></blockquote>
<h2>Implementation Complete</h2>
<p>PR: <a href="&lt;pr-web-url&gt;">&lt;pr-web-url&gt;</a> (linked via <code>--work-items &lt;id&gt;</code>)</p>
<h3>What was built</h3>
<p>&lt;1-2 sentence summary&gt;</p>
<h3>Child Tasks</h3>
<ul>
  <li>Task #&lt;id&gt; — &lt;title&gt; — ✅ Done</li>
  <li>Task #&lt;id&gt; — &lt;title&gt; — ✅ Done</li>
</ul>
<p><i>Each Task was driven To&nbsp;Do → In&nbsp;Progress → Done with its own
<code>AB#&lt;id&gt;</code> commit; the PR was gated on all Tasks being Done.</i></p>
<!-- Omit the Child Tasks section (list + footnote) if the unit had no child
     Tasks. -->
<h3>Tests</h3>
<ul>
  <li>Unit: &lt;count&gt; tests added</li>
  <li>Integration: &lt;count or N/A&gt;</li>
  <li>E2E: &lt;count or N/A&gt;</li>
</ul>
<h3>Docs updated</h3>
<ul><li>&lt;list of updated docs, or "None needed"&gt;</li></ul>
<p>The work item will close per this project's PR-completion policy when the PR
merges.</p>
```

Note the closing line: there is no `Closes #N` auto-close — closure is
governed by the board's PR-completion policy, not a magic string.
