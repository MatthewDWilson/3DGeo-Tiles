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
2. **No window above the eaves** (the owner's direction, hub #65, 28 December 2026).
   The cut goes on a storey line of the facade fit, because a cut through a window
   row leaves slits (the first try did). It is the line at or below the gable's eaves,
   so a row whose windows would reach above the eaves is plain as well. Only where
   the eaves are above that row's windows does the row stay, and the cut goes on the
   next line up. How far up a storey the windows reach comes from the facade texture
   in use (0.83 of the storey for the default window).
   - The first rule moved the cut up whenever the eaves were more than a quarter of a
     storey above a line. That kept a row whose windows reached above the eaves on
     1,752 of Kaiapoi's buildings (the review agent's count).
   - **A fairly large plain area is intended:** the owner's words are "this would
     leave a fairly large area without windows, and that is realistic".
   - **Steep, tall gables keep their windows.** Where the roof is more than half of
     the face's height (`gable_keep_roof_share`) at a pitch of at least 35 degrees
     (`gable_keep_min_pitch_deg`), the gable holds real storeys and is left as it
     was. The owner set the exception and agreed the pitch (hub #65, 12:17 UTC). The
     pitch keeps wide, low sheds out: their roof can be most of the height too.
   - **On a kept gable, only whole windows stay** (the review agent's finding from
     its Basel pictures: the roof line cut most attic windows into triangles, with a
     dark tip at some peaks; at Kaiapoi 495 window boxes were cut on the 189 kept
     gables). A window above the eaves stays only if the whole of it, frame
     included, is under the roof line. One that the roof would cut is made plain, a
     bay wide and a storey high. At Kaiapoi none is cut afterwards, 237 stay whole,
     and the rule adds about 4,500 wall triangles (2.5% of the walls).
   - **No cracks at the cuts** (the review agent's finding in its Basel and Kaiapoi
     tiles: light hairlines in the walls). A cut leaves a new corner on the edge of
     the triangle beside it, which is not cut; written to a tile, the two sides
     round differently and the wall opens. Every wall triangle's edge is now split
     at any such corner on it (a fan from the opposite corner), with one shared copy
     of the corner. On the Kaiapoi walls this adds about 16,000 triangles and leaves
     119 such corners where there were thousands.
   - **No window is cut at the side of a gable** (the review agent's finding on the
     pull request: 570 walls at Kaiapoi had a window sliced where a gable covers only
     part of a wall). The plain area ends upright: at the gable's edge where that
     falls in the wall between two windows, and otherwise on the next bay line
     outwards. Which part of a bay a window takes comes from the facade texture.
3. **Wall triangles that cross the cut are split there** when the near tile is
   written. Only triangles that would show a window in the plain area are cut: a
   triangle wholly inside it is plain as it is, and one whose part there holds under
   0.001 m² of window stays whole with its texture, since it shows wall either way.
   Hairline triangles along roof edges are always cut. Cutting every triangle that
   reaches a plain area would add 42% to Kaiapoi's wall triangles instead of 18% (the
   review agent's count and suggestion). The pieces above it, inside the gable's stretch of wall, take the facade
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
the development workstation on 29 December 2026 (branch head 52f37f01) with the rule off (a config copy) and
on. Validator: 0 errors, 0 warnings in both.

| | |
|---|---|
| Buildings with a gable end made plain | 2,937 of 4,642 |
| Wall made plain | 49,228 m² |
| Wall triangles added by the cuts | 75,672 |
| Buildings layer | 22.8 MB to 24.8 MB (+9%) |
| Whole product | 172.5 MB to 175.5 MB (+1.7%) |
| Building triangles, all detail levels | 565,787 to 641,618 (+13%) |
| Heaviest tile | 42,460 triangles, unchanged |

- **Picture:** `docs/evidence/street-realism/gables/pairs.jpg`, through the real
  viewer. Rows 1 and 2 are large buildings, row 3 a two-storey gable end, rows 4 and 5
  houses. No window is left above the eaves: on the two-storey gable end the whole
  upper part is plain, and on houses the piece of window in the apex is gone.
- **The review agent's checks** (its own scripts, on these two products and on the
  stage's walls):
  - On an earlier build of the rule: 5,009 m² of window above a gable's eaves with
    the walls uncut, none with the rule; the exception keeps 189 of 16,024 gables,
    almost all of them steep.
  - In a kept gable no window is cut by the roof line (495 before the attic rule).
  - No new crack: of 195 corners that sit on a neighbour's edge in the tiles, 120 are
    overlaps or real edges and 75 are open with the rule off too. The build before
    the junction split had 1,781 new holes on 1,216 buildings.
- **Cost:** the figures in the table. In the textured near tiles alone the walls go
  from 199,205 to 274,994 triangles (+38%): the cuts, and the split of the edges
  beside them. Drawing the plain part of each gable with fewer triangles is left as a
  follow-up.
- **Sizes are approximate.** The two builds ran the building reconstruction
  separately, and roofer is not bit-reproducible (ADR 0016).

## Limits

- **A gable kept by the exception** still shows its rows cut by the roof slope at
  their ends, as before this decision.
- **A wall under a single slope** (a lean-to, a mono-pitch) is plain above its low end,
  so the high end can lose a storey of windows.
- **A triangle that spans a gable and a neighbouring part of the same face** is judged
  by its middle.
- **No pack, no change:** default products keep the old gable ends until the owner
  decides otherwise at the H review.
- **No site with large template gables was built here.** The Basel building that
  prompted this is in the Phase 2 agent's data; the rule is the same for templates.

## Amendment (30 December 2026): whole windows at the top of a wall
From the review of the merged facade work (#327), behind the same switch (`gable_plain`, so only with a style pack).

The storeys come from the building's lowest eaves. On a taller wall of the same building, or beside a step in a wall, the top edge cut through a row of windows. Now, one bay wide and one storey high:

- **Fitted:** where at least 0.65 of a storey (`top_fit_share`) is there and its top is nearly level (within a fifth of that height), the storey is drawn to the height that is there, so its window is whole and a little lower. A first version left these windows out too, and the pictures showed two-storey walls that lost their upper windows.
- **Plain:** with less than that, or under a slope or a step, there is no window.

Gables keep their own rules above, and shared walls theirs (ADR 0078). A window cut only from below, by rising ground, stays.

**Results at Kaiapoi** with a style pack, main (0.260.5) against this change:

| | Before | After |
|---|---|---|
| Buildings with a plain wall top | none | 2,647 of 4,642 |
| Wall made plain at the top | none | 37,850 m² (the gable rule: 49,901 m²) |
| Buildings with a fitted top storey | none | 378 (7,417 m²) |
| Building tiles | 25.45 MB | 26.48 MB |
| Validator errors | 0 | 0 |

`GABLE_VERSION` is 7.
