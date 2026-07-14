# Refinement Summary Comment

Format: **HTML** (work-item comment). Carries the **refinement-summary
marker** (`markers.refinement_summary` — format and the multiple-comments
semantics in SKILL.md, "Comment Markers").

Posted by `refine-workitem` on the buildable unit, once per refinement
session, after the unit is created/filled (the *when* is owned by
`refine-workitem` `create.md`). It is the durable record of the interrogation
round: which questions were asked, what the human answered, and which
recommended defaults were accepted without a question — the rationale behind
the PBI body, which the body itself deliberately does not carry. Its consumer
is `pipeline-retro`: when a shipped defect traces back to a refinement-stage
decision, this comment is the evidence of where and how that decision entered.

It is a **record, not state**: no skill reads it to decide a next action, and
it never substitutes for the PBI body (the body must stand alone —
`refine-workitem` Design Principle 3).

```html
<blockquote>📋 <b>refinement-summary</b></blockquote>
<h2>Refinement Summary</h2>
<p>Interrogation record for this refinement — &lt;n&gt; question(s) asked,
&lt;m&gt; default(s) accepted without a question.
Input: &lt;stub #id (spike #id) | no-spike PBI | plain-language description&gt;.</p>

<h3>Questions asked</h3>
<ol>
  <li><b>Q:</b> &lt;the question, with the source it cited&gt;<br>
      <b>Options:</b> &lt;options offered, recommended default marked&gt;<br>
      <b>Answer:</b> &lt;what the human chose (or "accepted the default")&gt;<br>
      <b>Became:</b> &lt;AC-n [edge|error] | non-goal | defined term | constraint&gt;</li>
</ol>

<h3>Defaults accepted without a question</h3>
<ul>
  <li>&lt;the default and its one-line rationale&gt; —
      <i>&lt;why it wasn't asked: lost a question slot | critique finding below
      the cap | …&gt;</i> → &lt;AC-n | non-goal | term | constraint&gt;</li>
</ul>
<!-- "None." is valid — keep the section so its absence is never ambiguous. -->

<h3>Shared preamble</h3>
<ul>
  <li>&lt;shared question&gt; → &lt;answer&gt; (applies to units &lt;#id, #id&gt;)</li>
</ul>
<!-- Only in multi-unit sessions where a preamble ran; omit otherwise. -->
```

Every entry's **Became** target must name an element that actually exists in
the PBI body — the summary records how the body got its content, so an entry
pointing at nothing is a drafting error. Follow-up questions (contradiction
resolution) are listed as questions in their own right, noting which answer
they overrode.
