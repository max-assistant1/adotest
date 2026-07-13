# Refine Work Item — Step 2a: the Split Procedure

Opened from [SKILL.md](../SKILL.md) Step 2a when a split heuristic fires (the
heuristics live there; the size caps live in DoR-13). This file owns what to
do **on split**.

## On split

1. **Propose the partition to the human first** — each partition gets its own
   story, ACs, non-goals, and slices, cut along capability lines. Do not
   create anything until the human accepts the split. If the human **rejects**
   the split, continue as a single PBI: skip the rest of this file, return to
   Step 3, and record the oversize honestly — DoR-13 is Soft, so its Record
   Block row reads `fail — split proposed and declined`.
2. **Create the container** — the container type from `detect-process`
   (Feature in Scrum/Agile, Epic in Basic), carrying the spike's problem
   statement and the partition list. Link it `related` to the spike
   (provenance: spike ──produces──▶ Feature).
3. **Fully refine the first partition now** — Steps 3–6 run as normal for it,
   with the PBI parented under the container.
4. **Create each remaining partition as a stub PBI** under the container,
   following the stub contract owned by `workitem-templating`
   ([spike-resolution.md](../../workitem-templating/references/spike-resolution.md)),
   with a note in the body that it awaits its own `refine-workitem` run.
   (Alternative, if the human prefers: skip the stubs and record the
   partitions as a follow-up list on the container.)

`build-from-workitem` stays **one PBI at a time** — a split never produces a
multi-PBI build; each sibling goes through its own refine → plan → build
cycle.
