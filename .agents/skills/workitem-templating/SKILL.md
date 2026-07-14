---
name: workitem-templating
description: The content templates for the ADO agentic build workflow — comment markers, the Spike stub and PBI work-item bodies, the spike findings and resolution comments, the Definition of Ready checklist, the build-plan comment, feedback responses, the completion comment, the E2E attestation, the PR review verdict, PR title and body, branch naming, the per-Task implementer task packet, and the planner's spike-context block — plus the cross-skill content contracts (AC format, DoR checklist, marker formats and detection, stub contract, verdict semantics). No tracker calls; no workflow procedures — those live in the orchestrators. Trigger keywords - build plan template, work item comment template, spike work item body, PBI template, acceptance criteria format, definition of ready, DoR checklist, PR body template, agent comment marker, build plan format, review verdict template.
---

# Work Item Templating

This skill owns **all content** the ADO build workflow produces — posted to
the tracker or handed inline to a sub-agent; the full list is the Template
Routing table below — plus the **cross-skill content contracts**: the AC format, the DoR checklist and its Hard/Soft semantics, the
marker formats and their detection rules, the stub contract, and the verdict
semantics. It contains **no tracker calls** (the `azure-devops` skill posts
whatever this skill produces) and **no workflow procedures** — when and how
the flow behaves is owned by the orchestrators.

**Boundary rule for additions:** a rule belongs here only if it defines what
content *is* — a format, a template body, or a contract with two or more
consumer skills. A rule about what an agent *does* (gates, ordering,
idempotency, tag or state actions) belongs to the orchestrator that executes
it, even when it reads this skill's content.

The orchestrator skills decide *when* to use each template;
this skill decides *what the content looks like*. The full template bodies live
in `references/` — this file holds the rules that apply to all of them plus a
map of which reference to open when.

## Format: HTML vs Markdown

Azure DevOps work items store and render **HTML** — Markdown is escaped and
shown literally. So every template that becomes a **work-item comment or
description** is authored in HTML. Templates that land on an Azure Repos **PR**
stay Markdown, because PRs render Markdown.

| Destination | Format |
| --- | --- |
| Work-item comments and descriptions (all of them) | HTML |
| PR title/body and PR comments | Markdown |
| Inline sub-agent prompts (task packet, spike-context block — never posted) | Markdown |

## Comment Markers

This section owns the marker **formats**; the token **values** live in
`ado.config.yml` under `markers.*` / `tokens.*`. The template bodies below are
rendered with the default values — if config changes a value, substitute it.

**Plan marker** (`markers.plan`) — the implementation plan lives in a **single
comment**, edited in place as it evolves (via the `azure-devops` skill's
`edit-comment` op). First element:

```html
<blockquote>🏗️ <b>build-plan</b></blockquote>
```

**Conversation marker** (`markers.conversation`) — all other work-item comments
(feedback responses, status updates, completion notices, refinement-needed
notices):

```html
<blockquote>🏗️ <b>build-from-workitem-agent</b></blockquote>
```

**PR-review marker** (`markers.pr_review`) — the `review-workitem-pr` verdict
lives in a **PR** comment (Markdown, since PRs render Markdown):

```markdown
> 🔎 **pr-review-agent**
```

**Findings marker** (`markers.findings`) — the spike's investigation findings
live in a **single comment**, edited in place as the investigation deepens
(via the `azure-devops` `edit-comment` op) — the spike's analogue of the plan
comment. First element:

```html
<blockquote>🔍 <b>spike-findings</b></blockquote>
```

**Spike-conversation marker** (`markers.spike_conversation`) — every other
`create-spike` work-item comment (feedback responses, resolution notices):

```html
<blockquote>🔍 <b>create-spike-agent</b></blockquote>
```

**Refinement-summary marker** (`markers.refinement_summary`) — the
`refine-workitem` decision record, one comment per refinement session, posted
after the unit is created/filled. Never edited in place: a re-refinement posts
a **new** summary, so multiple matches are expected — the newest describes the
current body; older ones are the decision history `pipeline-retro` reads.
First element:

```html
<blockquote>📋 <b>refinement-summary</b></blockquote>
```

Two secondary tokens ride on the conversation marker rather than defining new
markers: `tokens.refinement_needed` (a DoR-gate failure notice) and
`tokens.dor_waiver` (**human-only**; never posted by an agent). Both are owned
by [definition-of-ready.md](references/definition-of-ready.md).

### Detecting markers when reading comments

ADO returns comment `text` as HTML with entities encoded (`>` → `&gt;`, the
emoji → `&#127959;️`). **Do not match the raw marker string.** Classify a comment
by testing whether its `text` contains the configured token in its **bolded
form** (`<b>build-plan</b>`, `<b>spike-findings</b>`, …) — the `<b>` tags
survive as literal markup and the ASCII tokens survive HTML encoding. Do not
match the bare token: prose that merely *mentions* "build-plan" would
false-positive, and the edit-in-place ops (plan refresh, findings deepening)
would then target the wrong comment. Precedence when a comment matches more
than one token: the single-comment markers (`markers.plan`,
`markers.findings`) win over the conversation markers. If **two** comments
match the same single-comment marker, the **oldest** is canonical (these
comments are created once and edited in place) — report the duplicate rather
than editing it. Anything matching **no** configured marker is a human
comment.

## Template Routing

Open the reference for the template you need — don't load them all:

| When you're… | Use | Reference |
| --- | --- | --- |
| Creating the Spike work item stub before investigating | Spike stub body (HTML, description — no marker) | [spike-work-item.md](references/spike-work-item.md) |
| Posting or amending the spike investigation findings, or responding to spike feedback | Findings comment (HTML, findings marker) + spike feedback response (HTML, spike-conversation marker) | [spike-findings.md](references/spike-findings.md) |
| Resolving a spike (human applied an outcome tag) | Resolution comments + PBI stub body (HTML) | [spike-resolution.md](references/spike-resolution.md) |
| Creating the buildable PBI + child Tasks from a refined spike | PBI work-item body + AC format + Task body (HTML, description — no marker) | [pbi-work-item.md](references/pbi-work-item.md) |
| Recording the interrogation round on a refined PBI (questions, answers, accepted defaults) | Refinement-summary comment (HTML, refinement-summary marker) | [refinement-summary.md](references/refinement-summary.md) |
| Checking whether a PBI is ready to plan against, or reporting that it isn't | Definition of Ready checklist, Record Block, Refinement-Needed comment | [definition-of-ready.md](references/definition-of-ready.md) |
| Posting or revising the implementation plan | Build-plan comment (HTML, plan marker) | [build-plan.md](references/build-plan.md) |
| Posting the review verdict on a PR | PR review verdict (Markdown, PR-review marker) | [pr-review-verdict.md](references/pr-review-verdict.md) |
| Responding to human feedback, or posting the completion notice | Feedback / completion comments (HTML, conversation marker) | [feedback-and-completion.md](references/feedback-and-completion.md) |
| Recording that local E2E tests passed | E2E attestation (Markdown, on the PR) | [e2e-attestation.md](references/e2e-attestation.md) |
| Opening the PR | PR title & body (Markdown) | [pr-title-and-body.md](references/pr-title-and-body.md) |
| Naming the working branch | Branch naming rules | [branch-naming.md](references/branch-naming.md) |
| Composing the per-Task implementer packet (build Branch C) | Task packet (Markdown, inline sub-agent prompt — never posted) | [task-packet.md](references/task-packet.md) |
| Passing the spike's findings knowledge to the planner and plan critique (build Branch A) | Spike-context block (Markdown, inline sub-agent prompt — never posted) | [spike-context.md](references/spike-context.md) |
