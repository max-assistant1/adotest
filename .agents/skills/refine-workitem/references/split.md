# Refine Work Item — Step 2a: the Split Procedure

> Opened from [SKILL.md](../SKILL.md) Step 2a when a split heuristic fires on
> an input unit (the heuristics live there; the size caps live in DoR-13).
> This file **owns** what to do on split — turning one oversized unit into
> related sibling PBIs. It applies to any input unit: a spike-produced stub or
> a no-spike unit (including the plain-language fallback's draft).

## On split

1. **Propose the partition to the human first** — each partition gets its own
   story, ACs, non-goals, and slices, cut along capability lines. Do not
   create or update anything until the human accepts the split. If the human
   **rejects** the split, continue as a single PBI: skip the rest of this
   file, return to Step 3, and record the oversize honestly — DoR-13 is Soft,
   so its Record Block row reads `fail — split proposed and declined`.
2. **Narrow the original item in place to the first partition** — fill
   semantics ([create.md](create.md) item 2): body *and title* updated to the
   first partition's scope. Nothing is closed or orphaned; the item keeps its
   history, links, and watchers. Steps 3–6 then run as normal for the
   narrowed unit.
3. **Create each remaining partition as a sibling stub**, following the stub
   contract owned by `workitem-templating`
   ([spike-resolution.md](../../workitem-templating/references/spike-resolution.md))
   with its split-provenance footer variant, linked `related` to the origin
   item.
4. **Container (optional)** — if the human wants the sibling set under one
   parent, create a container (type from `detect-process`: Feature in
   Scrum/Agile, Epic in Basic) carrying the **origin item's** problem
   statement and the partition list, linked `related` to the origin item;
   parent the narrowed unit and the sibling stubs under it. Otherwise the
   siblings stand alone — each stub's non-goals already name its siblings'
   scopes.

## Cap interaction (multi-unit sessions)

A split mid-session may push the unit count past the recommended 3. Finish
the **current** unit's round and creation; the new sibling stubs join the
session's remaining queue only if the human says so — otherwise they await a
later session (they are stubs; the DoR gate protects them either way).

`build-from-workitem` stays **one PBI at a time** — a split never produces a
multi-PBI build; each sibling is refined (related siblings may share one
`refine-workitem` session), then goes through its own plan → build cycle.
