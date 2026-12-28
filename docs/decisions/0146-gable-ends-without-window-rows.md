# ADR 0146: gable ends without window rows above the eaves

- **Status:** proposed (workstream H, facade detail; asked for by the Phase 2 agent after the Basel test of `--style auto`, hub #65, 28 December 2026; the merge waits for the owner's look, because it changes the walls of builds with a style pack)
- **Date:** 28 December 2026
- **Workstream:** H (street-level realism)
- **Related:** ADR 0078 (facades fitted to the walls), ADR 0115 (style packs and templates)

## Context

The facade fit of ADR 0078 gives a building whole storeys up to its eaves, and "the
same scale continues above the eaves (gables)". So the triangle of a gable end carries
more rows of windows, cut by the roof line. On a large gable the rows shrink towards
the ridge and the wall reads as a stepped pyramid. The Phase 2 agent saw it at Weil am
Rhein on a 1,666 m² template building; measured roofs show it too, on every house
with a gable end, as a piece of window in the apex.

## Decision

With a style pack, the wall above the eaves of a gable end is plain.

1. **A gable is found per wall face,** not per building. On the outline of a face, a
   run of sloping top edges (10 to 80 degrees, rising at least 0.5 m) is a gable, and
   its eaves are the run's lowest end. A level top, a vertical step and a sloping
   base are not gables. So a tall part beside a low wing in one wall plane keeps its
   upper storeys.
2. **The cut goes on a storey line of the facade fit.** Where the gable's eaves are
   within a quarter of a storey above a line, the cut is that line; otherwise the next
   line up. A cut through a window row would leave slits (the first try did).
3. **Wall triangles that cross the cut are split there** when the near tile is
   written. The pieces above it, inside the gable's stretch of wall, take the facade
   texture's plain spot, as party walls do.
4. **Drawing only.** The building's mesh, its table row and the city model are
   unchanged. Far tiles are unchanged.
5. **On with a style pack** (`--style` naming a pack, or `--style auto`), where the
   templates that show it worst are built. `buildings.walls.gable_plain` in the
   pipeline config forces it on or off. No shipped style names a pack, so default
   products are unchanged, bit for bit; `fitted_wall_uv` without the new argument
   returns what it did.
6. **Fingerprint:** builds with a pack gain `gable` (the rule's version), so they
   rebuild the buildings stage once.
7. **QA:** the stage's QA file gains `gables`: buildings, plain triangles and area,
   triangles added, and a row per building.

## Alternatives considered

- **One building-wide eaves height.** Rejected at the Phase 2 agent's review: a
  building with a tall part beside a low wing would lose real storeys.
- **Blank whole triangles above the eaves, without cutting.** A gable wall is usually
  triangles that cross the eaves, so most gables would be missed.
- **Cut exactly at the eaves.** Tried first: where a face's eaves fall inside a window
  row, the row is cut to slits.
- **One attic window in the gable.** Left for later; the owner has not asked for it.

## Results

Kaiapoi (`aoi.geojson`, 4,642 buildings, measured roofs), the Canterbury pack, built on
the development workstation on 28 December 2026 with the rule off (a config copy) and
on. Validator: 0 errors, 0 warnings in both.

| | |
|---|---|
| Buildings with a gable end made plain | 3,154 of 4,642 |
| Wall made plain | 31,324 m² |
| Wall triangles added by the cuts | 55,335 |
| Buildings layer | 21.0 MB to 23.1 MB (approximate: see below) |

- **Picture:** `docs/evidence/street-realism/gables/pairs.jpg`, through the real
  viewer. Rows 1 and 2 are large buildings, row 3 a two-storey gable end, rows 4 and 5
  houses. On houses the piece of window in the apex is gone. On the large buildings
  the shrinking rows are gone and the top full row stays.
- **Sizes are approximate.** The two builds ran the building reconstruction
  separately, and roofer is not bit-reproducible (ADR 0016).

## Limits

- **The top row can still be clipped by the roof at its ends** (row 3): the cut is one
  level line, and a row that fits in the middle of a gable end runs into the slope at
  the sides.
- **A wall under a single slope** (a lean-to, a mono-pitch) is plain above its low end,
  so the high end can lose a storey of windows.
- **A triangle that spans a gable and a neighbouring part of the same face** is judged
  by its middle.
- **No pack, no change:** default products keep the old gable ends until the owner
  decides otherwise at the H review.
- **No site with large template gables was built here.** The Basel building that
  prompted this is in the Phase 2 agent's data; the rule is the same for templates.
