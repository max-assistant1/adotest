# Spike Resolution — PBI Stub Body & Resolution Comments

Used by `create-spike` Branch C after a **human** applies a spike outcome tag
(`spike-pbi` / `spike-drop` — values from config `tags.*`; human-only, same
rule class as `agent-ready`). All templates are **HTML**. The resolution
comments use the **spike-conversation marker** (`markers.spike_conversation`);
the PBI stub body is a work-item **description** — no marker. See SKILL.md for
the HTML-vs-Markdown rule and marker formats.

## PBI Stub Body (outcome: PBI)

One stub per buildable unit the findings support. This section **owns the stub
contract** — it applies to spike-resolution stubs and to `refine-workitem`'s
split-sibling stubs alike: story + non-goals only, **no acceptance criteria, no
child Tasks, no DoR Record Block**, and created without the `review-ready` tag
(tag application is the orchestrators' concern). Stubs deliberately
fail the Definition of Ready, so `build-from-workitem`'s gate blocks them until
each is refined via its own `refine-workitem` run.

The title follows conventional commit format: `<type>: <concise description>`,
`<type>` ∈ config `commit_types` — taken from the findings comment's Scope
Assessment.

```html
<h2>Story</h2>
<p>&lt;One-sentence story for this buildable unit, distilled from the spike
findings. No "and" joining two capabilities — that's two stubs.&gt;</p>

<h2>Context from the Spike</h2>
<p>&lt;2-4 sentences: the findings that motivate this unit — what is happening
today and the direction of the change. Name the key components/files so the
stub reads on its own; link nothing that only exists in conversation.&gt;</p>

<h2>Non-Goals</h2>
<ul>
  <li>&lt;adjacent work the findings flagged as out of scope for this unit —
  including any sibling stub's scope&gt;</li>
</ul>

<hr>
<p><i>Stub created from Spike #&lt;spike-id&gt; findings. It awaits its own
<code>refine-workitem</code> run (acceptance criteria, child Tasks, Definition
of Ready) before it can build. See <code>AGENTS.md</code>, "Workflow
Chain".</i></p>
```

## Resolution Comment — outcome: PBI

Posted on the **spike** after the stubs are created and linked, immediately
before the spike is closed.

```html
<blockquote>🔍 <b>create-spike-agent</b></blockquote>
<h2>Spike Resolved — PBI stub(s) created</h2>
<ul>
  <li>#&lt;id&gt; — &lt;title&gt;</li>
</ul>
<p>Each stub is linked <code>related</code> to this spike and awaits its own
<code>refine-workitem</code> run. This spike is closed; its findings remain in
the findings comment above.</p>
```

## Resolution Comment — outcome: Drop

Posted on the spike immediately before it is closed. It must record *why*, so
the closed spike stays useful the next time someone has the same idea.

```html
<blockquote>🔍 <b>create-spike-agent</b></blockquote>
<h2>Spike Resolved — no action</h2>
<p>&lt;1-3 sentences: the human's reason if given (quote it), otherwise the
findings' recommendation — why not doing this is the right call.&gt;</p>
<p>This spike is closed. The investigation remains in the findings comment
above for future reference.</p>
```
