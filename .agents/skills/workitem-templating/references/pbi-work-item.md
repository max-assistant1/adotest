# PBI Work-Item Body (buildable unit)

Format: **HTML** (work-item **description**). See SKILL.md for the
HTML-vs-Markdown rule — work-item descriptions render HTML exactly like
discussion comments, so Markdown would be escaped and shown literally.

Used by the `refine-workitem` skill as the `--description` when creating the
**buildable unit** (Scrum *Product Backlog Item*, Agile *User Story*, Basic
*Issue* — type detection is `refine-workitem` Step 5 / the `detect-process`
op; never hardcoded). Consumed downstream by `build-from-workitem` (DoR gate + plan
traceability) and `review-workitem-pr` (AC verification). **No comment marker**
— this is the description, not a discussion comment.

The title (set separately) follows conventional commit format:
`<type>: <concise description>`, `<type>` ∈ config `commit_types`.

## Acceptance-criteria format rules

- IDs are `AC-1, AC-2, …` — sequential, **never reused or renumbered** after
  creation. The plan's AC-Traceability table and test names reference them.
- Two kinds — pick per criterion, don't force one format onto everything:
  - **scenario** (behavior): `Given <precondition> / When <action> / Then
    <observable outcome>`
  - **rule** (invariant/constraint): one testable statement in a single sentence.
- Tag edge and failure behavior: `[edge]`, `[error]`. The DoR requires at least
  one of each (or an explicit sentence why none apply).
- One behavior per AC. An "and" joining two behaviors means two ACs.
- Each AC must be satisfiable by at least one named test. Convention:
  `test_<slug>__ac<n>` (e.g. `test_slugify_folds_accents__ac1`). This is what
  makes the plan's AC → Step → Test table, and the PR review, mechanically
  checkable.
- ACs describe **externally observable behavior only** — what, not how. If the
  Then/invariant can't be phrased as something a test asserts, the criterion is
  not ready.

## Body sections (HTML), in order

```html
<h2>Story</h2>
<p>As a &lt;role&gt;, I want &lt;capability&gt;, so that &lt;value&gt;.</p>

<h2>Context</h2>
<p>&lt;2-4 sentences. Link the originating spike: <code>AB#&lt;spike-id&gt;</code>
and summarize the investigation's conclusion relevant to this unit.&gt;</p>

<h2>Non-goals</h2>
<ul>
  <li>&lt;explicit exclusion — what this unit deliberately does not do&gt;</li>
</ul>
<!-- "none" is a valid single entry; an absent section fails DoR-2. -->

<h2>Acceptance Criteria</h2>
<ol>
  <li><b>AC-1 (scenario):</b> Given &lt;precondition&gt;, when &lt;action&gt;,
      then &lt;observable outcome&gt;.</li>
  <li><b>AC-2 (rule):</b> &lt;single testable invariant&gt;.</li>
  <li><b>AC-3 (scenario) [edge]:</b> Given &lt;boundary input&gt;, when
      &lt;action&gt;, then &lt;defined outcome&gt;.</li>
  <li><b>AC-4 (rule) [error]:</b> &lt;failure input/state&gt; &lt;raises/returns&gt;
      &lt;defined error behavior&gt;.</li>
</ol>
<!-- If genuinely no [edge] or [error] applies, state why in one sentence here. -->

<h2>Constraints</h2>
<ul>
  <li>&lt;compatibility / performance / security constraint, or "none"&gt;</li>
</ul>

<h2>Definition of Ready</h2>
<!-- Record Block from definition-of-ready.md, filled at authoring time -->

<hr>
<p><i>Refined from Spike #&lt;id&gt; by <code>refine-workitem</code>. Use
<code>build-from-workitem</code> to plan and implement.</i></p>
```

Do **not** include an `Open questions` section with content — an unresolved
question means the item is not ready (DoR-7). Resolve it with the human during
refinement instead.

## Child Task body format

Each child Task is an independently implementable, independently testable slice.
Title: an imperative phrase naming the slice (e.g. `Add strip_accents helper`).
Description (HTML):

```html
<p><b>Slice:</b> &lt;what this Task delivers, 1-2 sentences&gt;</p>
<p><b>Covers:</b> AC-&lt;n&gt;, AC-&lt;m&gt;</p>
<p><b>Out of scope:</b> &lt;what adjacent slices own — boundaries this Task must
not cross; "none" if the unit has no sibling Tasks&gt;</p>
<p><b>Independently testable via:</b> &lt;the surface this slice's tests import —
per the slice invariant, a Task's tests exercise only what that Task delivers&gt;</p>
```

Every AC must be covered by at least one Task, and every Task must cover at
least one AC (or be pure enabling work explicitly labeled `enabling — no AC`).

## Worked example (real item: slugify accent folding)

> **Story** — As a content author, I want `slugify` to fold accented characters
> to ASCII, so that titles like "Crème Brûlée" produce readable URL slugs
> instead of dropping letters.
>
> **Non-goals** — No transliteration of characters NFKD cannot decompose
> (`ß`→`ss`, `æ`→`ae`); no non-Latin script support.
>
> **Acceptance criteria**
> 1. **AC-1 (scenario):** Given the string `"Crème Brûlée"`, when slugified,
>    then the result is `"creme-brulee"`.
> 2. **AC-2 (rule):** Accent folding leaves pure-ASCII input unchanged
>    (idempotent on ASCII).
> 3. **AC-3 (scenario) [edge]:** Given input containing only combining marks and
>    symbols (e.g. `"´¨→"`), when slugified, then the result is the empty string.
> 4. **AC-4 (rule) [error]:** Non-string input raises `TypeError`.

Note what AC-3 and the non-goals line did: they forced decisions (empty-string
fallback; `ß` policy) that a build would otherwise make silently. The template
is a decision-extraction device — the `refine-workitem` interrogation round
exists to fill exactly those blanks.
