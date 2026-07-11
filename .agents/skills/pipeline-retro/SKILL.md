---
name: pipeline-retro
description: Fold lessons from a finished build back into the pipeline itself. Takes a merged or reviewed PR, an escaped defect, or human feedback, identifies which skill file, template, checklist, or config let the gap through, and proposes a precise edit to it. The pipeline is config-as-code, so it improves through the same review mechanism it runs. Trigger keywords - retro, retrospective, pipeline retro, lessons learned, escaped defect, improve workflow, feed back, post-merge review.
---

# Pipeline Retro

Convert a concrete failure or friction signal into a **precise edit** to the
pipeline's own files, so the same gap cannot recur silently. The skills,
templates, and config in this repo are the pipeline; improving them is a
normal change with a normal review.

This skill is the pipeline's learning loop. It runs **after** delivery — on a
merged PR, a `review-workitem-pr` verdict, an escaped defect, or direct human
feedback — and it changes **process files, never product code**.

## Inputs (any of)

- A PR ID whose human review comments or `pr-review-agent` verdict contain
  correction signals (fetch via `azure-devops` `fetch-pr` + `list-pr-threads`).
- A work-item ID whose discussion shows the plan was revised for a reason the
  pipeline should have caught earlier (`fetch-comments`).
- A plain-language defect report ("X shipped but the PBI meant Y").
- Direct feedback ("the plans keep missing rollback concerns").

## Workflow

### Step 1: Establish the lesson

State, in one sentence each:

1. **What happened** — the observable gap (quote the comment, the defect, the
   deviation).
2. **Where it entered** — which pipeline stage *should* have caught it. Walk
   the chain backwards: PR review → build/verify → plan (critique,
   traceability) → DoR gate → refinement interrogation → spike. The owner is
   the **earliest** stage that could have caught it — fixing it there is
   cheaper than everywhere downstream.

If the evidence doesn't clearly identify a stage, stop and say so — do not
invent a lesson. One-off human preference with no recurrence risk is not a
lesson; report "no pipeline change warranted" and stop. Not every retro
produces an edit.

### Step 2: Map the lesson to its owning file

| Gap class | Owning file |
| --- | --- |
| A *class* of missing decision (edge/error/scope) that refinement should extract | `refine-workitem/references/interrogation.md` (question-derivation table) |
| A readiness gap the DoR should have blocked | `workitem-templating/references/definition-of-ready.md` (checklist — see growth rule below) |
| An AC format weakness (untestable phrasing slipped through) | `workitem-templating/references/pbi-work-item.md` |
| A plan blind spot the critique should probe | `build-from-workitem/references/plan.md` (A1 instructions or A1a attack list) |
| A build/verify procedure gap | `build-from-workitem/references/build.md` |
| A review blind spot | `review-workitem-pr/SKILL.md` (Step 3 passes) |
| A wrong/missing `az` mechanic | `azure-devops/references/*` |
| A verify/docs-path config gap | `ado.config.yml` |
| Wrong tag/marker semantics or template content | `workitem-templating/*` |

### Step 3: Propose the edit

Draft the **minimal** edit: the exact file, the exact lines, before/after.
The edit must generalize the instance ("ask about pagination limits" →
"ask about resource limits on collection-returning APIs"), but no further —
speculative rules that no failure motivated are scope creep here too.

Present the proposal to the human with: the lesson (Step 1), the owning-file
rationale (Step 2), and the diff. **Do not apply it without approval** — this
skill edits the pipeline everyone's future builds run through.

### Step 4: Apply and record

On approval: apply the edit in this repo on a branch, one Conventional Commit
(`chore(pipeline): <lesson>` — or `docs`/`fix` as fits), commit body citing the
source (`AB#<id>` / PR ID / the quoted feedback), and open a PR per the normal
flow so the change itself gets human review. If the org runs this example repo
without PRs, commit to a branch and report — never straight to `main`.

## Growth rules (keep the pipeline lean)

- **DoR stays ≤ 12 items.** A new Hard item must displace or merge with an
  existing one, or start as Soft and earn Hard status with a second occurrence.
  (Rule stated in `definition-of-ready.md` — this skill enforces it.)
- **One lesson, one edit.** Don't batch unrelated lessons into one change; each
  needs its own review trail back to its evidence.
- **Prefer sharpening over adding.** Rewording an existing question/checklist
  line to cover the gap beats appending a new one.
- **Templates are contracts.** When editing a template that downstream skills
  parse (markers, `AC-n`, table shapes), check every consumer listed in the
  `workitem-templating` routing table and update them in the same commit.
