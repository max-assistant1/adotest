---
name: workitem-templating
description: The content templates for the ADO agentic build workflow — comment markers, the Spike work-item body, the build-plan comment, feedback responses, the completion comment, the E2E attestation, PR title and body, and branch naming. Pure content; contains no Azure DevOps calls. Trigger keywords - build plan template, work item comment template, spike work item body, PR body template, agent comment marker, build plan format.
---

# Work Item Templating

This skill owns **all content** the ADO build workflow posts: comment markers,
the Spike work-item body, the build-plan body, feedback/completion comments, the
E2E attestation, and the PR title/body. It contains **no tracker calls** — the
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

Two distinct HTML markers identify agent comments:

**Plan marker** — the implementation plan lives in a **single comment**, edited
in place as it evolves (via the `azure-devops` skill's `edit-comment` op). First
element:

```html
<blockquote>🏗️ <b>build-plan</b></blockquote>
```

**Conversation marker** — all other comments (feedback responses, status
updates, completion notices):

```html
<blockquote>🏗️ <b>build-from-workitem-agent</b></blockquote>
```

### Detecting markers when reading comments

ADO returns comment `text` as HTML with entities encoded (`>` → `&gt;`, the
emoji → `&#127959;️`). **Do not match the raw marker string.** Classify a comment
by testing whether its `text` contains the literal substring `build-plan` or
`build-from-workitem-agent` — those ASCII tokens survive HTML encoding. Anything
matching neither is a human comment.

## Template Routing

Open the reference for the template you need — don't load them all:

| When you're… | Use | Reference |
| --- | --- | --- |
| Creating a Spike work item from an investigation | Spike work-item body (HTML, description — no marker) | [spike-work-item.md](references/spike-work-item.md) |
| Posting or revising the implementation plan | Build-plan comment (HTML, plan marker) | [build-plan.md](references/build-plan.md) |
| Responding to human feedback, or posting the completion notice | Feedback / completion comments (HTML, conversation marker) | [feedback-and-completion.md](references/feedback-and-completion.md) |
| Recording that local E2E tests passed | E2E attestation (Markdown, on the PR) | [e2e-attestation.md](references/e2e-attestation.md) |
| Opening the PR | PR title & body (Markdown) | [pr-title-and-body.md](references/pr-title-and-body.md) |
| Naming the working branch | Branch naming rules | [branch-naming.md](references/branch-naming.md) |
