# Definition of Ready (DoR)

A buildable unit (PBI / User Story / Issue) is ready to plan against only when
it passes this checklist. The checklist is the single source of truth for two
consumers:

- **Authoring-time** — `refine-workitem` self-checks *before creating* the PBI
  and records the result in the PBI body (see Record Block below). It must not
  create a PBI that fails a Hard item — it keeps refining with the human instead.
- **Gate-time** — `build-from-workitem` Branch A, **Step A0**: re-checks the
  PBI before generating any plan (gate procedure owned by `build-from-workitem`
  plan.md A0). Never plan against a PBI that fails a Hard item.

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

## Waiver token (human-only)

A human may deliberately build a below-standard item (e.g. a trivial chore) by
posting a work-item comment containing the **`tokens.dor_waiver`** value. Like
`agent-ready`, the waiver is **human-only**: an agent must never post it,
request it, or suggest it. (This section owns the waiver's *definition*; the
gate mechanics that honor it are owned by `build-from-workitem` plan.md A0, and
the human-only rule class is defined in the `ado.config.yml` tokens comment.)

## Record Block (HTML — appended to the PBI description at authoring time)

```html
<h2>Definition of Ready</h2>
<p>Checked by <code>refine-workitem</code> on <i>&lt;YYYY-MM-DD&gt;</i>:
all Hard items <b>pass</b>.
Soft items: &lt;one <code>DoR-n pass|fail — note</code> entry per Soft row&gt;.
Adversarial draft critique: &lt;exactly one of the three variants below&gt;.</p>
```

The critique-line variants (`refine-workitem` Step 2b fills it; never omit the
line, so a reader can distinguish "skipped" from "never considered"):

- `ran (no spike provenance) — <k> finding(s) asked, <n−k> recorded as defaults`
- `skipped (spike provenance)`
- `ran (spike provenance; human request) — <n> finding(s)`

The line is **informational** — the A0 gate does not pass or fail an item
over it.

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
- **Keep it lean — ≤ 15 items (this line owns the cap).** Long checklists get
  rubber-stamped; short ones get enforced. Add a new item only when a real
  escaped defect or pipeline finding proves a class of gap.
