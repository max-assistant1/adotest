# Definition of Ready (DoR)

A buildable unit (PBI / User Story / Issue) is ready to plan against only when
it passes this checklist. The checklist is the single source of truth for two
consumers:

- **Authoring-time** — `refine-workitem` self-checks *before creating* the PBI
  and records the result in the PBI body (see Record Block below). It must not
  create a PBI that fails a Hard item — it keeps refining with the human instead.
- **Gate-time** — `build-from-workitem` Branch A, **Step A0**: re-check the PBI
  before generating any plan. On a Hard failure, post the Refinement-Needed
  comment (below) and stop. Never plan against a PBI that fails a Hard item.

**Verifiability rule.** Every item must be checkable from the PBI body (plus its
linked child Tasks) alone. If checking an item requires asking the human, the
answer belongs *in the PBI*, not in the conversation. This is what makes the
checklist enforceable by an agent rather than aspirational.

## The Checklist

| ID     | Check | Severity |
| ------ | ----- | -------- |
| DoR-1  | Problem and value stated: what outcome, for whom, why — one short paragraph. | Hard |
| DoR-2  | Scope boundary explicit: a **Non-goals** section exists and is non-empty ("none" is a valid entry; absence is not). | Hard |
| DoR-3  | Acceptance criteria present in the standard format ([pbi-work-item.md](pbi-work-item.md)), each with a unique `AC-n` ID. | Hard |
| DoR-4  | Every AC is observable: names a concrete input/trigger and a verifiable outcome. No "works correctly", "handles properly", "as expected". | Hard |
| DoR-5  | One behavior per AC: no compound criteria. An "and" joining two behaviors means two ACs. | Hard |
| DoR-6  | Coverage: at least one `[edge]` AC and one `[error]` AC — or an explicit sentence in the AC section stating why none apply. | Hard |
| DoR-7  | No open questions: an **Open questions** section, if present, is empty. | Hard |
| DoR-8  | Vocabulary unambiguous: any domain term with two plausible readings is defined in the PBI. | Hard |
| DoR-9  | Tasks sliced: child Tasks exist and each is independently implementable and testable — or the PBI is explicitly marked single-slice. | Hard |
| DoR-10 | Implementation-free ACs: they say *what*, not *how* — no file names, function signatures, or library choices. (The plan owns the how; a spike may legitimately have fixed the how, hence Soft.) | Soft |
| DoR-11 | Constraints recorded: compatibility, performance, security — or "none". | Soft |
| DoR-12 | Provenance linked: parent Feature and originating Spike are linked or referenced. | Soft |
| DoR-13 | Right-sized: one independent decision-set per PBI — no "and" joining two capabilities in the story, ≤ 12 ACs, ≤ 5 Task slices (see `refine-workitem` Step 2a split heuristics). | Soft |

**Semantics:** all **Hard** items must pass for the PBI to be ready. **Soft**
failures never block — the gate carries them into the plan's *Reviewed Risks*
section instead.

## Gate behavior (build-from-workitem Step A0)

1. Evaluate every item against the current PBI description + child Tasks.
2. **All Hard items pass** → proceed to plan generation. Note any Soft failures
   for the plan's Reviewed Risks section.
3. **Any Hard item fails** → post the Refinement-Needed comment (below) listing
   each failing ID with the *specific* gap (quote the missing/vague text, don't
   just cite the rule), then **stop**. Do not add or change any tag.
4. **Idempotency on re-runs:** before posting, check whether the newest agent
   comment is already a refinement-needed comment (contains the
   `tokens.refinement_needed` value from config) citing the **same failing DoR
   IDs as this evaluation**.
   If so, report to the user without posting a duplicate. Do **not** condition
   on `System.ChangedDate`: posting the gate comment itself revs the work item
   (`ChangedDate` equals the comment's `createdDate` exactly), and tag/state
   edits also rev it without touching the description — a date check posts a
   duplicate on every re-run. The gate re-evaluates the DoR from the *current*
   description anyway, so same-failing-IDs is the sufficient test.

### Waiver (human-only)

A human may deliberately build a below-standard item (e.g. a trivial chore) by
posting a work-item comment containing the **`tokens.dor_waiver`** value. The
gate then proceeds, but must record in the plan's Reviewed Risks section:
`DoR waived by human comment — failing items: <IDs>`. Like `agent-ready`, the
waiver is **human-only**: an agent must never post it, request it, or suggest
it. (This section owns the waiver's semantics; `build-from-workitem`'s Step A0
enforces it, and the human-only rule class is defined in that skill's
"Critical" section.)

## Record Block (HTML — appended to the PBI description at authoring time)

```html
<h2>Definition of Ready</h2>
<p>Checked by <code>refine-workitem</code> on <i>&lt;YYYY-MM-DD&gt;</i>:
Hard items DoR-1…9 <b>pass</b>.
Soft items: DoR-10 &lt;pass|fail — note&gt;, DoR-11 &lt;pass|fail — note&gt;,
DoR-12 &lt;pass|fail — note&gt;, DoR-13 &lt;pass|fail — note&gt;.</p>
```

(On any Hard failure at authoring time there is nothing to record — the PBI must
not be created yet; resolve the gap with the human first.)

## Refinement-Needed Comment (HTML — work-item comment, conversation marker)

Posted by `build-from-workitem` Step A0 on a Hard failure. Uses the standard
conversation marker plus the detectable `tokens.refinement_needed` value
(rendered below with the defaults):

```html
<blockquote>🏗️ <b>build-from-workitem-agent</b></blockquote>
<h3>Refinement needed — not planning yet</h3>
<p>This work item fails the Definition of Ready (<i>refinement-needed</i>).
Failing items:</p>
<ul>
  <li><b>DoR-&lt;n&gt;</b> — &lt;the specific gap, quoting the vague or missing text&gt;</li>
  <li><b>DoR-&lt;n&gt;</b> — &lt;…&gt;</li>
</ul>
<p>Fix: edit the description to close each gap (see the AC format in the PBI
template), or run <code>refine-workitem</code> against this item. A human may
override by commenting <code>dor-waiver</code> — the waiver is recorded in the
plan's Reviewed Risks.</p>
```

## Design notes (why the items are what they are)

- **DoR-6 is the highest-value line.** Vague PBIs almost never state error and
  edge behavior — precisely where an agent silently invents a behavior the human
  never decided. Requiring one `[edge]` and one `[error]` AC turns refinement
  into a fill-these-blanks exercise.
- **Keep it lean — ≤ 12 items (this line owns the cap).** Long checklists get
  rubber-stamped; short ones get enforced. Add a new item only when a real
  escaped defect or pipeline finding proves a class of gap (that is
  `pipeline-retro`'s job, and it enforces this cap).
