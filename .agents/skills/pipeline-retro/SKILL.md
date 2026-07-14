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

- A PR ID whose human review comments or review verdict (`markers.pr_review`) contain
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
   cheaper than everywhere downstream. For refinement-stage decisions, the
   evidence is the PBI's **refinement-summary comment(s)**
   (`markers.refinement_summary`, via `fetch-comments`): they record which
   questions were asked, what the human answered, and which defaults were
   accepted silently — so you can tell a wrong question, a wrong answer, and
   an unasked question apart.

If the evidence doesn't clearly identify a stage, stop and say so — do not
invent a lesson. One-off human preference with no recurrence risk is not a
lesson; report "no pipeline change warranted" and stop. Not every retro
produces an edit.

### Step 2: Map the lesson to its owning file

| Gap class | Owning file |
| --- | --- |
| A *class* of missing decision (edge/error/scope) that refinement should extract | `refine-workitem/references/interrogation.md` (question-derivation table) |
| ↳ subcase: a contract defect on a no-spike unit that the draft critique missed | same file — the adversarial-draft-critique section (attack questions / trigger) |
| A wrong split decision on an oversized unit | `refine-workitem/SKILL.md` Step 2a (heuristics) or `refine-workitem/references/split.md` (procedure); size caps live in DoR-13 |
| A marker/token value or state-tag name | `ado.config.yml` (`markers.*` / `tokens.*` / `tags.*`) — formats live in `workitem-templating/SKILL.md` |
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

Before committing, run `scripts/lint-pipeline.sh` — it verifies that relative
links resolve, that token/threshold literals appear only in their owning
files, and that every deliberate restatement is marked. A retro edit that
fails the lint has usually duplicated a parameter instead of pointing at its
owner.

## Growth rules (keep the pipeline lean)

- **The DoR stays lean.** The item cap is owned by `definition-of-ready.md`
  (Design notes) — this skill enforces it. A new Hard item must displace or
  merge with an existing one, or start as Soft and earn Hard status with a
  second occurrence.
- **One lesson, one edit.** Don't batch unrelated lessons into one change; each
  needs its own review trail back to its evidence.
- **Prefer sharpening over adding.** Rewording an existing question/checklist
  line to cover the gap beats appending a new one.
- **Templates are contracts.** When editing a template that downstream skills
  parse (markers, `AC-n`, table shapes), check every consumer listed in the
  `workitem-templating` routing table and update them in the same commit.
- **Point, don't restate.** A cross-file mention may *name* a rule and link
  its owner; it must never re-specify the rule's **parameters** — numbers,
  token strings, enums, step semantics. Parameters live in exactly one file
  (or in `ado.config.yml`). The only exception is safety rules (`agent-ready`
  and the DoR waiver are human-only; the reviewer never merges), which may be
  restated wherever they protect something — each copy marked
  `(restated deliberately; owner: <skill>)` so cleanup passes keep them.
