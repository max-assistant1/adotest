> **Global context (from [SKILL.md](../SKILL.md)).** This is **Branch B** of the
> `build-from-workitem` orchestrator; the state machine and Steps 1–3 live in
> SKILL.md. Work-item comments are HTML with entities encoded — quote with `>`
> blockquote syntax, and edit the existing plan comment in place (by its recorded
> `id`) rather than reposting. Agent comments carry the conversation marker
> (`markers.conversation` — format owned by `workitem-templating`).

## Branch B: Respond to Feedback

If a plan exists and there are human comments newer than the last agent
response, address them.

### B1: Process Each Unanswered Human Comment

For each human comment newer than the last agent activity (plan
`modifiedDate` or the newest conversation comment's `createdDate`):

1. Read the comment.
2. Quote the relevant portion using `>` blockquote syntax.
3. Formulate a response based on the codebase and the current plan.
4. Post a response using the `workitem-templating` **Feedback Response**
   template via the `azure-devops` skill's `add-comment` op.

### B2: Update the Plan if Needed

If any feedback requires plan changes, **edit the existing plan comment** rather
than posting a new one — use the `azure-devops` skill's `edit-comment` op with
the recorded plan comment `id`. Bump the revision footer per the
`workitem-templating` Build-Plan template so readers can track how the plan
evolved.

If the revision changes the implementation steps, re-check the step↔Task
mapping (plan.md A1 step 2a) and update the **Proposed Task Changes** section in
the same edit — it is part of the plan, and the build applies it verbatim at
Step 7a after `agent-ready`.

In the same edit, refresh the Provenance section's **planned-against rev** to
the live `System.Rev` — the revised plan reflects the description as it stands
now, and the build's staleness gate (build.md Step 3a) anchors on this line.

Report to the user what feedback was addressed and whether the plan changed.
Stop.
