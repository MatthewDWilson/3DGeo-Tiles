# ADR 0032: Road markings

- **Status:** accepted (no §5.4–5.6 change: markings are extra triangles of the road's own feature, with the road's feature ID).
- **Date:** 2026-12-12
- **Context:** dev issue 31, item 4. The human wrote: "the roads look good; they need some lines (road markings) to make them look more realistic."

## Decisions

1. **Geometry.** Markings are thin polygons built from each road's centreline (offset curves) and its width (`width_m`, else the style's width by class).
   - **Clipping:** they are clipped to the road's own surface pieces, so they stop where the surface stops. At a junction, the road of lower priority has no surface (`non_overlapping`), so its lines end at the crossing road's edge.
   - **Height:** they are set `lift_m` (0.04 m) above the draped surface, like the rail sleepers (ADR 0024). They add triangles to the road's own feature, with the road's feature ID, so picking and the property table are unchanged.
2. **Schemes by class** (`style.road.markings.by_class`):

   | Scheme | Classes in the default style | Lines |
   |---|---|---|
   | `divided` | motorway (one carriageway per segment in Overture) | solid edge lines, dashed lane lines |
   | `arterial` | trunk, primary, secondary | dashed centre line, solid edge lines, dashed lane lines when there is room for two lanes each way |
   | `collector` | tertiary | dashed centre line; edge lines from 9 m wide |
   | `local` | residential, unclassified | dashed centre line from 5.5 m wide |

   - **Links** (`subclass` link) get edge lines only.
   - **No markings:** service roads, tracks, paths, rail and unpaved roads.
3. **Sizes** (default style, generic rather than one country's standard): lines 0.15 m wide, edge lines 0.35 m in from the edge, lanes 3.5 m. Centre dashes are 3 m long with 7 m gaps, lane dashes 3 m with 9 m gaps. The dash pattern is centred on each segment, so both ends look alike.
4. **Colour:** one off-white material (`#e6e4dc`) per tile.
5. **QA:** `transport_qa.markings` records features, area in m² and triangles.
6. **Algorithm:** transport algorithm 7. The style versions move to `default@1.8.0` and `canterbury@0.3.0` (copied, not measured).

## Evidence

Kaiapoi product `9c391bea84423a8a`:
- **Markings:** 395 roads marked, 7,088 m² of markings, 56,641 triangles.
- **Checks:** validator 0 errors; viewer suite 13 of 13.
- **Screenshots** (`~/3dgeo-data/screens/m10-mark`, the street-level and commercial views): dashed centre lines and solid edge lines on residential and collector roads, and lane lines on a wider arterial. No z-fighting is visible in those views. Junctions were not inspected close up.

Top of the dev PR 33–dev PR 36 stack (same marking code):

| AOI | Roads marked | Markings area | Triangles | Transport layer |
|---|---|---|---|---|
| Kaiapoi | 395 | 7,088 m² | 56,641 | 5 → 5 MB |
| Christchurch | 1,965 | 34,378 m² | 278,356 | 26 → 28 MB |
| Auckland | 4,814 | 83,265 m² | 679,015 | 58 → 64 MB |

Validator 0 errors and viewer suite 13 of 13 on all three. At street level in Christchurch and Auckland, the dashed centre lines and edge lines sit on the road surface without z-fighting.

## Limitations

- **Not modelled:** pedestrian crossings, stop and give-way lines, arrows, parking bays and cycle lanes. OSM tags for them are not in Overture's segment schema in a usable form.
- **Lane counts:** these come from the width, not from `lanes` tags. One-way roads that are not motorways get a centre line.

> **Note (2026-12-14):** later work extends this record (transport algorithm 8, dev issue 31; see `transport/markings.py`). Local roads get edge lines from `local_edges_min_m` (5.5 m in the default style); edge lines are cut at junction mouths, over the joining road's half width plus `mouth_clearance_m`; and a minor road that ends at a junction gets a broken give-way line across its approach lane, `setback_m` before the crossing road. The give-way side follows the region's `traffic_side` (`config/regions/*.yml`: left in NZ, right in CH and LU; transport algorithm 10). So "stop and give-way lines" in the limitations are now partly modelled (give-way lines only). Also, `min_width_m` (5.5 m) applies to every scheme, not only `local`: any road narrower than it gets no markings (`marking_lines`).
