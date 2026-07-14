---
name: refine-workitem
description: Turn PBI stub(s) produced by create-spike's resolve branch — or no-spike units (PBIs authored by a human, no spike provenance) — into buildable PBIs with testable acceptance criteria and child Tasks. Accepts one or more related units per session; shared context is read once, then one structured interrogation round per unit pins down edge cases, error behavior, scope boundaries, and terms. Each unit is created only when it passes the Definition of Ready. Prequel to build-from-workitem; sequel to create-spike. Trigger keywords - refine work item, refine stub, backlog refinement, groom work item, create PBI, acceptance criteria, definition of ready, make buildable, refine backlog item.
---

# Refine Work Item

Turn **PBI stub(s)** — from `create-spike`'s resolve branch or a Step 2a
split — or **no-spike unit(s)** (defined in Step 1) into **buildable units**
(`Product Backlog Item` / `User Story` / `Issue`) with testable acceptance
criteria and child Tasks, ready for `build-from-workitem`. One session
handles **one or more related units**, each with its own interrogation
round. It is an **orchestrator** (the "when"): every ADO call goes through
`azure-devops`, every posted content piece through `workitem-templating`
(`AGENTS.md`, "Skills").

## Configuration

Read `ado.config.yml` at the example root — every tag, marker, or token name
in this skill means the value configured there (`tags.*` / `markers.*` /
`tokens.*`). The only tag this skill applies is `review-ready`
(`tags.review_ready`). Any code spot-check (Design Principle 4 — also the
Step 2b critique's allowance) reads the **code repo**, a separate directory
whose local path is `code_repo` in `ado.config.local.yml` (machine-local,
gitignored); all `az` still runs from the example dir.

## Prerequisites

- The `az` CLI with the `azure-devops` extension, authenticated via `az login`
  (Entra ID). See the `azure-devops` skill's setup section.
- One or more **PBI stubs** or **no-spike units** — never a raw Spike (Step 1
  routes those back). Running against a stub **is** the human's acceptance
  signal for the spike's findings — do not ask again.

## Core principle: this skill interrogates the human

`create-spike` maps a vague idea to the *codebase*; this skill maps it to
*decided behavior*. Refinement is decision extraction: draft acceptance
criteria from the unit (and the spike findings its provenance link leads to),
find the blanks (edge cases, error behavior, scope boundaries, ambiguous
terms), and ask the human to fill exactly those — **one structured round per
unit**. The output must pass the **Definition of Ready** (`workitem-templating`
[definition-of-ready.md](../workitem-templating/references/definition-of-ready.md));
a PBI that fails a Hard item is never created.

## Workflow Overview

```
User provides related stub/PBI ID(s) (or, fallback, a plain-language description)
  ├─ 1: Fetch the unit(s); relatedness gate; route back raw Spikes;
  │      already-refined guard (re-refine only on an explicit signal)
  ├─ 2: Draft per unit — candidate ACs, non-goals, constraints, Task slices
  ├─ 2a: Right-size check per unit — split an oversized unit
  ├─ 2b: Adversarial draft critique per no-spike unit (spike provenance → skip)
  ├─ 3: Optional shared preamble, then ONE round per unit … then, per unit:
  ├─ 4:   Author + self-check against the DoR (Hard failure → do NOT create)
  ├─ 5:   Create/fill the unit + child Tasks; post the refinement
  │        summary; tag review-ready
  └─ 6: Report the whole set — URLs and next steps
```

| Step | Owns | Reference (open when the step says so) |
| --- | --- | --- |
| 2a (heuristic fired) | The split procedure | [references/split.md](references/split.md) |
| 2b (no spike provenance) + 3 | The critique procedure; the round's rules | [references/interrogation.md](references/interrogation.md) |
| 5 | The create/fill op sequence | [references/create.md](references/create.md) |

## Step 1: Fetch the Input Unit(s)

Strip any leading `#` from the provided ID(s); fetch each via the
`azure-devops` `fetch-work-item` op (tags included), plus its comments
(`fetch-comments`) and children (`list-child-work-items`) for the
already-refined guard below; confirm it is not closed/removed — otherwise
report and stop. Two accepted inputs:

- **A PBI stub** (from `create-spike`'s resolve branch or a Step 2a split):
  story + non-goals only, linked `related` to its originating item. Follow
  that link and read the spike's **findings comment** (`markers.findings` —
  in the comments, not the description) — the raw material for ACs and Task
  slices. A closed *spike* is expected; only the stub must be open. The
  stub's story bounds the scope; its non-goals (including sibling stubs'
  scopes) carry into the PBI unchanged.
- **A no-spike unit** — a human-authored PBI or (via the fallback below) a
  plain-language description: anything without spike provenance. Its body is
  the raw material; the round carries more weight — expect more blanks.

**Route-back guard.** A fetched Spike is routed back — report and stop for
that item: resolve it via `create-spike` first (a human applies `spike-pbi`;
resolve creates the stubs; a spike closed unresolved is reopened first).

**Already-refined guard.** A unit that carries the `review-ready`,
`plan-ready`, or `agent-ready` tag, a Definition-of-Ready **Record Block** in
its body, or
existing child Tasks has been refined before (or hand-decomposed — same
risk). Never silently refine it again — report why and stop for that item —
unless an explicit re-refinement signal is present, either of:

- **Routed back by the build gate:** a comment on the unit contains
  `tokens.refinement_needed` (posted by `build-from-workitem`'s DoR gate;
  detection per `workitem-templating` "Detecting markers"). Proceed, seeding
  the Step 2 blank audit with the newest such comment's failing DoR IDs and
  quoted gaps. If the current body already closes every cited gap and the
  audit surfaces no new blanks, the comment is stale — report that and stop
  rather than run an empty round. The seeding applies to **any** input unit
  carrying the comment — including a never-refined human PBI the guard did
  not stop.
- **The human explicitly asks** to re-refine this unit.

Two tag states block re-refinement even then: `in-progress` / `pr-opened`
(the unit is in `build-from-workitem`'s hands) → report and stop; and
`agent-ready` — a human approved building the *current* body, so re-refining
would invalidate that approval → stop and ask the human to remove the tag
first (`agent-ready` is human-only; never remove it yourself — restated
deliberately; owner: `build-from-workitem`). On a re-refinement, Step 5
fills the body in place as usual and **reconciles** existing child Tasks
instead of duplicating them ([references/create.md](references/create.md)).

**Relatedness gate (multi-unit).** All units in one session must share the
same originating spike (via `related` links) *or* the same parent Feature —
*or* the human explicitly asserts relatedness; record that assertion in each
unit's Context section. Unrelated → separate sessions. Recommend ≤ 3 units
(hygiene, not a hard cap). Read the shared context **once**.

**Fallback — no work item.** A plain-language description is accepted:
proceed, but say explicitly that skipping the spike loses the codebase
investigation (recommend `create-spike` first for anything non-trivial); the
PBI is created only at Step 5, after the DoR self-check.

## Step 2: Draft

Per unit, before asking the human anything, draft privately: **candidate ACs**
in the standard format with `[edge]`/`[error]` tags (`workitem-templating`
[pbi-work-item.md](../workitem-templating/references/pbi-work-item.md));
**candidate non-goals** (everything adjacent-but-out-of-scope or deliberately
not handled); **constraints** (compatibility/perf/security); and **Task
slices** (independently implementable and testable, each covering ≥ 1 AC —
slice invariant in `pbi-work-item.md`). Then audit the draft against the
**DoR** and mark every blank: an invented `[edge]`/`[error]` AC, a term with
two readings, an open scope boundary — plus, on a route-back, each DoR gap
cited in the Refinement-Needed comment (Step 1 guard). Those blanks — not open-ended questions
— are what Step 3 asks about.

## Step 2a: Right-Size Check (split an oversized unit)

An input unit is not guaranteed to fit one PBI. The size caps are owned by
**DoR-13** (`definition-of-ready.md`); this step applies them before the
unit's round. Any **split heuristic** firing means more than one buildable
unit:

- The one-sentence story needs an **"and" joining two capabilities**.
- The draft exceeds a **DoR-13 cap** (AC count or Task-slice count — the
  numbers live only there).
- The blanks form **more than one independent decision-set** (answers to one
  set don't constrain the other) — one round cannot honestly cover two sets.

No heuristic fires → proceed to Step 2b as one PBI (the normal path). Any
fires → follow **[references/split.md](references/split.md)** (propose the
partition, narrow this unit in place to the first partition, stub the
siblings), then continue with Steps 2b–6 for the narrowed unit.

## Step 2b: Adversarial Draft Critique (no-spike units)

Runs per unit, after its right-size check (never on a draft about to be
split) and before Step 3 — every unit finishes Steps 2–2b before Step 3
starts, so a shared-type finding can still feed the preamble. The trigger is
mechanical: no spike provenance → run; spike provenance → skip (a human may
still request one — allow it). The provenance walk, the sub-agent call, the
four attack questions, the finding disposition, and the route-to-spike arm
are owned by **[references/interrogation.md](references/interrogation.md)**;
open it.

## Step 3: Interrogation Rounds

Blanks shared by the whole unit set (e.g. one error policy for all siblings)
may be asked **once**, in an optional preamble batch; every shared answer
folds into **every** unit's body. Then run **one** structured, batched round
**per unit, sequentially** — every rule of the round is owned by
**[references/interrogation.md](references/interrogation.md)**; open it now
and follow it. No cap arithmetic across units. On a split (Step 2a),
the round covers **only the narrowed unit's** decision-set — sibling stubs get
their own round when they are refined.

## Step 4: Author and Self-Check (authoring-time DoR)

Per unit, immediately after its round: fill the **PBI work-item body** and
**child Task bodies** from `workitem-templating` with the decided content,
then run the **Definition of Ready** checklist:

- **All Hard items pass** → append the **Record Block** (from
  `definition-of-ready.md`, including its critique line) to the PBI body and
  proceed to Step 5.
- **Any Hard item still fails** → do **not** create the PBI. Tell the human
  which DoR items fail and exactly what decision is missing; resolve and
  re-check. (Blocking on the human is correct here — refinement *is* the
  conversation.)

## Step 5: Create the Work Items

Runs per unit, immediately after its Step 4 — never batched. The op sequence
— type detection, fill-or-create, child Tasks, links, tagging, the
refinement-summary record, ado-ops delegation, and the death/resume rule this
timing buys — is owned by
**[references/create.md](references/create.md)**; open it.

## Step 6: Report

Report via the `azure-devops` `report-urls` op, once for the whole set: each
buildable unit's web URL (clickable) with its child Task IDs; on a split, the
sibling stub IDs (and the container's URL, if created) with a reminder that
each stub needs refinement via `refine-workitem` before it can build; and a
2–3 sentence summary per unit — the decisions made, not a findings
restatement. Next step:

> Review the PBI(s). When you're satisfied, run `build-from-workitem` — one
> PBI at a time; building still requires a human to apply the `agent-ready`
> tag. (The full chain is in `AGENTS.md`, "Workflow Chain".)

## Design Principles

1. **Decisions in, ambiguity out.** Every question asked must convert directly
   into an AC, a non-goal, or a defined term in the PBI body. If an answer
   doesn't change the artifact, the question was noise.
2. **Never create below the bar.** A PBI failing a Hard DoR item is not
   created — "create now, refine later" recreates the unowned hop this skill
   exists to close.
3. **The PBI must stand alone.** `build-from-workitem`'s DoR gate re-checks it
   from the body text only; anything not written into the description —
   including shared-preamble answers — does not exist.
4. **Don't re-investigate.** The spike owns the codebase mapping; this skill
   reads it — at most, spot-check a file to phrase an AC precisely.
