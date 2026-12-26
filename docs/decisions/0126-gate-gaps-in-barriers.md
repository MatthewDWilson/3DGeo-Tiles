# ADR 0126: An opening in a mapped barrier at a mapped gate

- **Status:** accepted (the owner on hub #41, 26 December 2026, answering P2-45: "all look good and are approved"). It changes the barriers layer when the key is on. The barrier layer is the Phase 2 agent's; the design below was agreed with it on 26 December 2026.
- **Date:** 2026-12-26
- **Related:** ADR 0038 (barriers), ADR 0125 (gates across the way, PR #196)

## Context

The barriers stage draws a mapped fence, wall or hedge along its whole line. The map marks a gate as a point on that line, and the stage skips points. So a fence runs straight through its gate.

With the gates of ADR 0125 drawn, this shows: in 9 of 13 close views of gates at Porirua and Kaiapoi the gate stood in a solid fence, and only a few rails or the posts showed. In all 9 the fence was a mapped one. Of the placed gates, 36 of 44 at Porirua, 5 of 13 at Kaiapoi and 1 of 5 in the Christchurch sub-area lie within 1 m of a mapped barrier.

## Decision

### A style option, off by default

```json
"barrier": {
  "gate_gap_m": {"gate": 3.8, "swing_gate": 3.8, "lift_gate": 4.0, "foot": 1.2}
}
```

- **One number** opens every gate by that width.
- **A map by class** (`gate`, `swing_gate`, `lift_gate`) opens each class by its width; a class left out opens nothing. `foot`, when given, is the width for any gate within 1 m of a way for people on foot or on bicycles (footway, path, steps, pedestrian, cycleway, bridleway).
- **Blocks, bollards and cycle barriers open nothing:** they stand on a way, not in a fence.

No shipped style sets the key; a test checks it.

### The rule

- **Which barriers:** mapped ones only, and only where the gate point is within 1 m of the line.
- **The cut:** half the width each way along the line from the foot of the point.
- **Slivers:** a piece shorter than 0.3 m left by a cut is dropped. A barrier with nothing left is dropped. The stage's existing rule then drops any piece under 1.5 m, as it does for every barrier.
- **Rule barriers are unchanged.** They keep clear of the whole mapped line, as before, so a gap does not let a generated fence move in.
- **Independent of the furniture layer:** the gap is cut whether or not `furniture.gates` draws a gate there. A mapped gate is an opening either way.

### Unchanged without the key

- The stage takes the same path and writes the same bytes.
- The fingerprint gains `gate_gap` only with the key (`rules.GATE_GAP_VERSION`); a test checks both cases.
- The QA summary gains `gate_gaps` only with the key.
- Plan §5.4 is unchanged: the same features and columns; a cut barrier is a multi-part line, as a barrier clipped by the area already can be.

## Results (2026-12-26)

Three sites built with the gates of ADR 0125, without and with the example above (validator: 0 errors, 0 warnings).

| | Porirua | Christchurch 500 m | Kaiapoi |
|---|---|---|---|
| Openings cut (margin included) | 59 | 2 | 7 |
| Mapped barriers | 534 → 531 | 14 → 14 | 313 → 311 |
| Barrier length | 78.74 → 78.53 km | 0.64 → 0.63 km | 153.93 → 153.92 km |
| Barriers layer | −7.1 KB | +0.1 KB | −1.5 KB |
| Mean frame time, 8 fixed views | 775 → 796 ms | 323 → 342 ms | 1,433 → 1,404 ms |

- **Frame times** are software rendering; the differences are within the run-to-run spread.
- **Seen** (`docs/evidence/street-realism/gate-gaps/pairs.jpg`): all 9 views that had a fence through the gate now show the gate in an opening, with the way running on behind it. The opening is a little wider than the gate at its posts, as intended.
- **One wide opening, checked:** at one Porirua pedestrian gate the opening is about 5.8 m. The 12.4 m fence there has two mapped gates, one on the footway (1.2 m) and one for vehicles (3.8 m), and the 0.8 m piece left between them is dropped by the stage's existing rule for pieces under 1.5 m.

## Limits

- **Parcel-inferred barriers are not opened.** They already leave a gap at a driveway; a mapped gate in an inferred fence is left for a later step.
- **The opening does not know the gate model.** Its width is the style's, not the furniture model's, so the two must be kept in step by hand (3.8 m and 1.2 m here).
- **A gate more than 1 m from its barrier** opens nothing.
- **The pictures need ADR 0125** (PR #196) to show a gate in the opening. Alone, this change leaves a plain gap.

## Alternatives considered

- **Cutting in the furniture stage:** the barrier layer would then depend on the furniture layer, and a fence would stay closed when gates are not drawn.
- **One width for all gates:** a 3.8 m hole around a footpath gate.
- **Reading the width from the furniture library:** couples the two layers for little gain while there is one model for each kind.
