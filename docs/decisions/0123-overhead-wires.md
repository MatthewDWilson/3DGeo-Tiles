# ADR 0123: Overhead wires between mapped poles (H3)

- **Status:** accepted (the owner on hub #41, 26 December 2026, answering P2-44: "all look good and are approved"). It changes products when the key is on and adds a writer capability.
- **Date:** 2026-12-26
- **Related:** ADR 0112 (street furniture), ADR 0120 (opt-in budget), ADR 0124 (small street objects)

## Context

Power poles are drawn where they are mapped (ADR 0112), but they stand alone: no wires. The owner set the order of work on hub #41 (26 December 2026, 03:56 UTC): "do the small objects like fire hydrants then power lines".

A data check on the areas cached on the workstation shows where wires can be drawn honestly:

- **One city has street-level lines mapped well:** 3,190 poles and 397 minor lines; 89% of line vertices lie on a mapped pole; the median span is 32 m.
- **Elsewhere the mapped lines are mostly transmission lines:** spans of 200 to 750 m, with few of their towers mapped.

## Decision

### A style option, off by default

```json
"furniture": {
  "wires": {}
}
```

| Key | Default | Meaning |
|---|---|---|
| `classes` | `["minor_line"]` | line classes that get wires (`minor_line`, `power_line`) |
| `max_span_m` | 120 | a longer span is not drawn |
| `sag` | 0.025 | sag at mid-span, as a share of the span's length |
| `width_m` | 0.04 | width of a wire |
| `segments` | 8 | straight pieces along a span |

No shipped style sets the key; a test checks it. Without it the furniture layer is byte-identical and the stage fingerprint is unchanged.

### Wires only between two poles that are drawn

- **A span** is two consecutive vertices of a mapped line that each lie within 1.5 m of a placed, mapped power pole. Nothing is invented: no pole, no wire.
- **A span is skipped** when it is longer than `max_span_m`, when its middle is outside the area, or when the same two poles already have one.
- **Three wires a span,** 1 m apart on the pole's cross-arm, 8.56 m above the ground at the pole, hanging in a parabola.
- **The pole turns to the line:** a mapped pole that carries wires faces along the line, so its cross-arm lies across it. Other poles face as before.

### Written as a plain mesh in the furniture tile

- **Why not instances:** every span has its own length, slope and sag, and an instance carries only a position, a turn and a scale.
- **Writer addition, agreed with the Phase 2 agent:** `instancing.PlainMesh` and the `plain=` argument of `instanced_glb`. Each mesh is one node after the instanced ones, with positions, normals and a feature ID attribute (`EXT_mesh_features`) into the tile's property table. A tile without plain meshes is byte-identical to before.
- **Shape:** each wire is a three-sided tube with shared ring vertices: 54 triangles a wire at the default `segments`, 162 a span.
- **A span belongs to the tile of its first pole.**

### One feature a span

A span is a feature in the furniture layer (plan §5.4 is unchanged: same columns, same layer).

- `feature_id`: `furniture:overture:<line id>:<k>`.
- `reconstruction_method`: "mapped: OSM minor_line between two mapped poles; generated wires (ADR 0123)".
- Geometry in `metadata/features.parquet`: the line between the two poles.

## Results (2026-12-26)

Porirua built without and with `"wires": {"sag": 0.025, "segments": 8}`, the other H options on in both. It is the only one of the three test sites with mapped poles and minor lines.

| | Without | With |
|---|---|---|
| Spans drawn | 0 | 153 |
| Furniture layer | 3.864 MB | 4.542 MB |
| Product | 126.29 MB | 126.97 MB (+0.5%) |
| Mean frame time, 8 fixed views | 810 ms | 785 ms |

- **Validator:** 0 errors, 0 warnings. The span rows are in `metadata/features.parquet`.
- **Frame times** are software rendering; the difference is within the run-to-run spread.
- **Seen** (`docs/evidence/street-realism/wires/pairs.jpg`): three sagging wires run from pole to pole; each cross-arm lies across its line; the wires meet the ends of the arm.
- **Mesh size:** the first version, with flat-shaded quads, cost 1.56 MB for the same spans. Shared ring vertices brought it to 0.68 MB.

## Limits

- **Wires thin out with distance.** At 0.04 m a wire is under a pixel beyond about 80 m and breaks into dashes. A wider wire far away, or a cut-off distance, is a possible follow-up.
- **Only where both poles are mapped.** A line with unmapped poles gets no wires, and a street with poles but no mapped line stays as it was.
- **No transmission lines in practice:** `power_line` can be switched on, but its towers are not drawn, and its spans are longer than the default `max_span_m`.
- **No service lines to houses, no transformers, no insulators beyond the pole model's.**
- **Three wires on every span,** whatever the real line carries.
- **Measured on one site.** The Christchurch sub-area and Kaiapoi have no mapped pole lines.

## Alternatives considered

- **Poles invented along a mapped line:** it would draw wires in more places, but the poles would be guesses. Left for a later step with its own evidence.
- **Flat ribbons:** half the triangles, but a ribbon vanishes when seen edge on, which is the usual view from the street below.
- **Lines (`GL_LINES`):** one pixel at every distance, but viewers differ in how they draw them and the validator profile of the project has triangles only.
