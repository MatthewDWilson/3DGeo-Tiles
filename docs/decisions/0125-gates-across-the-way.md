# ADR 0125: Gates, barrier arms, blocks and cycle barriers across the way (H3)

- **Status:** accepted (the owner on hub #41, 26 December 2026, answering P2-45: "all look good and are approved").
- **Date:** 2026-12-26
- **Related:** ADR 0112 (street furniture), ADR 0121 (signs, the other rule for points mapped on a way), ADR 0124 (small street objects, which left these out)

## Context

ADR 0124 left gates out, because the furniture rule moves a point off the carriageway and turns it to face the street. A gate is the opposite case: it is mapped on the way it closes and lies across it.

A check of the mapped points in the areas cached on the workstation:

| Class | Points | On a way's centreline (within 0.5 m) | Mostly on |
|---|---|---|---|
| `gate` | 1,689 | 1,530 (91%) | service roads 933, footways 361, tracks 76 |
| `lift_gate` | 213 | 209 | service roads 189 |
| `cycle_barrier` | 64 | 54 | footways 29, cycleways 9, paths 8 |
| `block` | 59 | 41 | tracks 10, service roads 9, footways 7 |
| `swing_gate` | 22 | 21 | service roads 9, tracks 5 |

So the way under the point gives both the place and the kind of gate.

## Decision

### A style option, off by default

```json
"furniture": {
  "gates": {
    "classes": {
      "gate": {"default": "gate", "wide": "gate_wide"},
      "swing_gate": "gate_wide",
      "lift_gate": "lift_gate",
      "block": "barrier_block",
      "cycle_barrier": "cycle_barrier"
    }
  }
}
```

No shipped style sets the key; a test checks it. Without it the furniture layer and its fingerprint are unchanged.

### The rule

- **Which way:** the nearest at-grade way of any class, the minor ones included (service roads, footways, paths, tracks). A point more than `snap_m` (default 1 m) from every way is left out.
- **Where:** on the way's centreline, at the foot of the point. It is not moved to the edge.
- **Which way round:** the object's front faces along the way, so it lies across it.
- **Which model:** the class's entry. With variants, `wide` is used on a way for vehicles and `default` on a footway, path, steps, pedestrian way, cycleway or bridleway.

### Five models (furniture library 0.6.0)

| Model | What it is | Width | Triangles |
|---|---|---|---|
| `gate` | a closed pedestrian gate: two timber posts, a steel leaf with bars | 1.2 m | 96 |
| `gate_wide` | a closed vehicle gate: two timber posts, a steel leaf of five rails | 3.8 m | 120 |
| `lift_gate` | a lowered barrier arm with red bands, a cabinet and a rest post | 3.95 m | 72 |
| `barrier_block` | a concrete block | 1.0 m | 10 |
| `cycle_barrier` | two staggered steel hoops | 1.86 m | 112 |

All are generated, untextured, CC BY 4.0. The 59 earlier models are byte-identical.

## Results (2026-12-26)

Three sites built without and with the key above, every other H option of ADR 0124 on in both (validator: 0 errors, 0 warnings).

| | Porirua | Christchurch 500 m | Kaiapoi |
|---|---|---|---|
| Placed | 40 vehicle gates, 2 pedestrian gates, 2 barrier arms | 4 vehicle gates, 1 pedestrian gate | 10 vehicle gates, 3 pedestrian gates, 3 cycle barriers |
| Furniture layer | +97 KB | +43 KB | +60 KB |
| Mean frame time, 8 fixed views | 808 → 775 ms | 329 → 323 ms | 1,421 → 1,433 ms |

- **Size against the product:** under 0.1% at Porirua and Kaiapoi, 0.6% at the Christchurch sub-area. Whole-product sizes are not compared here, because the buildings layer differs by more than this from run to run (ADR 0016).
- **Frame times** are software rendering; the differences are within the run-to-run spread.
- **Seen** (`docs/evidence/street-realism/gates/pairs.jpg`, camera on the way, 7 m before the object; 22 views inspected):
  - **Good:** on an open way the gate lies square across it, on the centreline, at a believable size (Kaiapoi and Christchurch drives and service roads). The cycle barriers stand staggered across their paths. The barrier arm reaches across its lane.
  - **Poor, 9 of the 13 gate views at Porirua and Kaiapoi:** the gate stands in a solid fence that is drawn through it. The fence is taller, so the gate shows as a few rails against boards, or only its posts show.
  - **Too wide in a narrow lane:** in one Christchurch lane the 3.8 m gate runs into the wall beside it.
  - **Two views show nothing useful:** the camera stood side on or behind a fence.
- **No blocks or swing gates** are mapped in the three areas; those are checked by the unit tests and the model sheet (`gates/models.jpg`).

## Limits

- **One width for each model.** A model is not stretched to its way: a 3.8 m gate stands on a 3 m drive and on a 6 m road alike. An instance has one scale for all three axes.
- **Every gate is drawn closed.** The map rarely says, and a closed gate is what a still picture shows best.
- **A gate in a fence does not open the fence.** The barrier layer draws the fence through; the gate stands in it. This is the main weakness seen in the results. The fix is an opening in the fence at a mapped gate: ADR 0126 (`barrier.gate_gap_m`, PR #199), which opened the fence in all 9 of those views.
- **One look for all gates:** no wrought iron, no timber leaf, no automatic sliding gate.
- **Gates off every way** (about 1 in 10) are left out: there is nothing to say which way they face.
- **Not drawn:** kissing gates, stiles, cattle grids (34 points in the cached areas together).

## Alternatives considered

- **Through `furniture.classes` with a flag per class:** the two rules differ in place, facing and model choice; a section of its own keeps both readable, as for the signs.
- **Width from the way:** needs a model per width or a non-uniform scale in the instanced writer (a shared-code change). Not worth it before the look is agreed.
