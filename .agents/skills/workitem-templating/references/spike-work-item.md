# Spike Work-Item Body (the stub)

Format: **HTML** (work-item **description**). See SKILL.md for the
HTML-vs-Markdown rule — work-item descriptions render HTML exactly like
discussion comments, so Markdown would be escaped and shown literally.

Used by the `create-spike` skill as the `--description` when creating the
**Spike** work item **before the investigation runs** (Branch A). The
description carries only the problem statement — it is written once at stub
creation and is not edited afterwards. The investigation findings live in the
**findings comment** ([spike-findings.md](spike-findings.md), `markers.findings`),
posted once the investigation completes and edited in place thereafter.
**No comment marker** is needed here: this is the item's description, not a
discussion comment.

The title (set separately, not part of this body) follows conventional commit
format: `<type>: <concise description>`, `<type>` ∈ config `commit_types`. At
stub time the type is the orchestrator's best guess from the problem statement;
the investigation confirms it, and `create-spike` updates the title if the
confirmed type differs.

```html
<h2>Problem Statement</h2>
<p>&lt;What and why — refined from the user's description. 2-4 sentences. Written
for stakeholders, not just engineers.&gt;</p>

<h2>Constraints</h2>
<ul>
  <li>&lt;constraint the user stated: compatibility, performance target, deadline…
  Omit the section if none were given.&gt;</li>
</ul>

<hr>
<p><i>Spike investigation in progress. Findings will be posted as a marked
comment on this work item; the outcome (further PBIs, or drop) is decided by a
human via the spike outcome tags. See <code>AGENTS.md</code>, "Workflow
Chain".</i></p>
```

Keep the problem statement faithful to the user's ask — it is the input the
investigation runs against, and what a resumed run (Branch A′) re-investigates
from.
