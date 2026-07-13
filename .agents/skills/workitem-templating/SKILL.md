---
name: workitem-templating
description: The content templates for the ADO agentic build workflow — comment markers, the Spike stub and PBI work-item bodies, the spike findings and resolution comments, the Definition of Ready checklist, the build-plan comment, feedback responses, the completion comment, the E2E attestation, the PR review verdict, PR title and body, and branch naming. Pure content; contains no Azure DevOps calls. Trigger keywords - build plan template, work item comment template, spike work item body, PBI template, acceptance criteria format, definition of ready, DoR checklist, PR body template, agent comment marker, build plan format, review verdict template.
---

# Work Item Templating

This skill owns **all content** the ADO build workflow posts — the full list
is the Template Routing table below. It contains **no tracker calls** — the
`azure-devops` skill posts whatever this skill produces.

The orchestrator (`build-from-workitem`) decides *when* to use each template;
this skill decides *what the content looks like*. The full template bodies live
in `references/` — this file holds the rules that apply to all of them plus a
map of which reference to open when.

## Format: HTML vs Markdown

Azure DevOps work-item discussion comments store and render **HTML** — Markdown
is escaped and shown literally. So every template that becomes a **work-item
comment** (build-plan, feedback, completion) is authored in HTML. Templates that
become an Azure Repos **PR** (title, body) or a **PR comment** (E2E attestation)
stay Markdown, because PRs render Markdown.

| Destination | Format |
| --- | --- |
| Work-item comment (build-plan, feedback, completion) | HTML |
| PR title / body | Markdown |
| PR comment (E2E attestation) | Markdown |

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

Two secondary tokens ride on the conversation marker rather than defining new
markers: `tokens.refinement_needed` (a DoR-gate failure notice) and
`tokens.dor_waiver` (**human-only**; never posted by an agent). Both are owned
by [definition-of-ready.md](references/definition-of-ready.md).

### Detecting markers when reading comments

ADO returns comment `text` as HTML with entities encoded (`>` → `&gt;`, the
emoji → `&#127959;️`). **Do not match the raw marker string.** Classify a comment
by testing whether its `text` contains the configured token as a literal
substring (`markers.plan` for the plan comment, `markers.findings` for the
spike findings comment, `markers.conversation` / `markers.spike_conversation`
for any other agent comment) — the ASCII tokens survive HTML encoding. Anything
matching **no** configured marker is a human comment.

## Template Routing

Open the reference for the template you need — don't load them all:

| When you're… | Use | Reference |
| --- | --- | --- |
| Creating the Spike work item stub before investigating | Spike stub body (HTML, description — no marker) | [spike-work-item.md](references/spike-work-item.md) |
| Posting or amending the spike investigation findings, or responding to spike feedback | Findings comment (HTML, findings marker) + spike feedback response (HTML, spike-conversation marker) | [spike-findings.md](references/spike-findings.md) |
| Resolving a spike (human applied an outcome tag) | Resolution comments + PBI stub body (HTML) | [spike-resolution.md](references/spike-resolution.md) |
| Creating the buildable PBI + child Tasks from a refined spike | PBI work-item body + AC format + Task body (HTML, description — no marker) | [pbi-work-item.md](references/pbi-work-item.md) |
| Checking whether a PBI is ready to plan against, or reporting that it isn't | Definition of Ready checklist, Record Block, Refinement-Needed comment | [definition-of-ready.md](references/definition-of-ready.md) |
| Posting or revising the implementation plan | Build-plan comment (HTML, plan marker) | [build-plan.md](references/build-plan.md) |
| Posting the review verdict on a PR | PR review verdict (Markdown, PR-review marker) | [pr-review-verdict.md](references/pr-review-verdict.md) |
| Responding to human feedback, or posting the completion notice | Feedback / completion comments (HTML, conversation marker) | [feedback-and-completion.md](references/feedback-and-completion.md) |
| Recording that local E2E tests passed | E2E attestation (Markdown, on the PR) | [e2e-attestation.md](references/e2e-attestation.md) |
| Opening the PR | PR title & body (Markdown) | [pr-title-and-body.md](references/pr-title-and-body.md) |
| Naming the working branch | Branch naming rules | [branch-naming.md](references/branch-naming.md) |
