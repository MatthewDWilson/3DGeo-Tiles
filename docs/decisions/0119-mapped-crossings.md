# ADR 0119: Mapped pedestrian crossings as road markings, as a style option (H3)

- **Status:** accepted. The option is off in every shipped style. Reviewed by the Phase 2 agent, which owns the transport stage and the style schema.
- **Date:** 2026-12-25
- **Related:** ADR 0032 (road markings), issue #31 (junction marks), ADR 0109 (workstream H), ADR 0112 (street furniture, which reads the same source), ADR 0118 (roof relief, not adopted)

## Context

Roads carry centre, lane and edge lines and give-way lines at junctions, all placed by rule (ADR 0032, issue #31). Pedestrian crossings are missing, and at street level that is one of the first things a viewer notices at a town centre.

The owner's backlog (hub #41, 23 December 2026) lists "signs, signals and bike stands" for workstream H. Crossings are the part of that list that needs no new model: they are paint.

**What the data holds.** Overture `base/infrastructure` carries OpenStreetMap's crossing nodes with their tags. Inside the three evidence areas:

| Area | Crossing nodes | Tagged as a zebra | Tagged as two lines |
|---|---|---|---|
| Porirua | 165 | 57 | 1 |
| Christchurch, 500 m | 37 | 3 | 15 |
| Kaiapoi | 294 | 20 | 0 |

The rest are unmarked, or marked without saying how (`crossing:markings=yes`), or carry no marking tag. They are left out: a crossing drawn where there is none is worse than a missing one.

## Decision

### 1. A style key, `road.markings.crossings`

| Key | Meaning | Limits |
|---|---|---|
| `kinds` | Which markings to draw: `zebra`, `lines` | required; at least one; no repeats |
| `depth_m` | Length of the crossing along the road | required; 1 to 10 |
| `bar_m` | Width of one zebra bar | required; 0.2 to 1.5 |
| `gap_m` | Gap between zebra bars | required; 0.2 to 1.5 |
| `line_m` | Width of each of the two lines of a `lines` crossing | default 0.3 |
| `edge_m` | Margin kept clear at each side of the carriageway | default 0.3 |
| `snap_m` | A crossing further than this from a marked road's centreline is left out | default 2.5 |
| `min_gap_m` | Minimum spacing along one road between two crossings; of two closer than this, the later one by id is left out | default `depth_m` |

- **Off by default:** no shipped style sets the key. Styles stay opt-in through `--style`.
- **Needs road markings:** crossings are drawn only on roads whose class is in `road.markings.by_class`.

### 2. Which crossings are drawn

The kind comes from the tags, the newer tag first:

1. `crossing:markings`: `zebra` and `ladder` give a zebra; `lines`, `dashes` and `dots` give two lines; any other value (`yes`, `surface`, `no`) gives nothing.
2. Without that tag: `crossing=zebra` or `crossing_ref=zebra` gives a zebra.
3. Otherwise nothing.

### 3. What is drawn

- **Where:** at the point on the nearest marked road's centreline, on at-grade parts only (not on bridge decks or in tunnels).
- **Zebra:** whole bars, `bar_m` wide and `gap_m` apart, each `depth_m` long along the road, centred on the carriageway.
- **Lines:** two lines across the carriageway, `depth_m` apart outside to outside.
- **Other lines stop:** centre, lane and edge lines of every road are cut out of a crossing's rectangle, so no line runs through the bars.
- **How it is written:** the polygons join the road's other marking polygons, in the same mesh, material and feature. No new layer, primitive, material, texture or metadata field. Plan §5.4 does not change.

### 4. Source and fingerprint

- **Source:** the lock's `infrastructure` entry, as the furniture stage uses. A product whose profile has no such source gets no crossings, and the build does not fail.
- **Fingerprint:** with the key set, the transport stage's fingerprint gains the crossings code version and the infrastructure lock entry. With the key off, every fingerprint is as before.
- **QA:** `transport_qa.json` gains `crossings` (`mapped`, `by_kind`, `drawn`, `roads`, `polygons`) only when the key is set.

## Results (2026-12-25)

Builds of the three evidence sites at 0.121.0 with the street style, without and with `"crossings": {"kinds": ["zebra", "lines"], "depth_m": 3.0, "bar_m": 0.5, "gap_m": 0.6}`. All six builds pass the validator with 0 errors and 0 warnings.

| Site | Mapped (zebra / lines) | Drawn | Roads | Transport layer, MB | Largest transport tile, KB | Product, MB | Mean frame, ms |
|---|---|---|---|---|---|---|---|
| Porirua | 58 (57 / 1) | 22 | 19 | 8.114 → 8.122 | 1,128 → 1,130 | 120.85 → 120.88 | 748 → 729 |
| Christchurch, 500 m | 38 (3 / 35) | 37 | 29 | 0.794 → 0.796 | 659 → 662 | 6.97 → 6.97 | 315 → 319 |
| Kaiapoi | 23 (20 / 3) | 10 | 9 | 8.449 → 8.452 | 670 → 671 | 166.07 → 166.07 | 1,385 → 1,398 |

- **Counts include the build's halo,** so they are a little above the table in Context, which counts inside the AOI only.
- **Mapped against drawn:** a crossing is not drawn when it is not on a paved road of the product, when it is on a bridge or in a tunnel, or when it is within `min_gap_m` of another on the same road. Porirua maps most zebras as two or three nodes across one road (one per kerb and one per island), which is why 58 mapped give 22 drawn.
- **Cost (ADR 0120):** the transport layer grows by 0.1% to 0.3% and the product by less than 0.1%. The frame times differ by less than the spread between two runs of the same product (about 3%).
- **What it looks like:** `docs/evidence/street-realism/crossings/pairs.jpg`. Zebra bars span the road between its edge lines. A signal crossing is two lines across the road. Centre, lane and edge lines stop at the crossing.

## Limits

- **A crossing tagged only "marked" is not drawn.** Mappers who have not yet moved to `crossing:markings` leave many real zebras out. A later option could draw these by rule; that needs the owner's view on drawing what the data does not state.
- **Lines are cut in plan view.** A bridge or deck that passes over a crossing on the ground loses its own lines above the crossing's rectangle. None of the three evidence sites has such a case; cutting only at-grade roads is the fix if one appears (review note by the Phase 2 agent).
- **Width is the road's modelled width.** Where the mapped road is one line for two carriageways, the bars span both and the median.
- **Direction is the road's direction at the point.** A crossing set at an angle to the road is drawn square to it.
- **Signalised crossings get their two lines but no stop line and no signal.** Signals are models, and wait with the signs and bike stands for the owner's decision on the parked cars (P2-38), which touches the same furniture library.
- **Raised footpaths and kerbs (ADR 0112) are not lowered at a crossing.**

## Alternatives considered

- **LiDAR intensity.** A spike on 23 December 2026 looked for paint in the LiDAR return intensity. At Christchurch's density (about 21 ground points a square metre) zebra bars and lane lines are clear at 0.25 m; at Porirua's (about 6) only partly; at Kaiapoi's (about 3) not at all. It cannot be a general source, and it could later confirm or correct mapped crossings where the survey is dense.
- **The orthophoto.** Paint is visible in it, but under trees, shadows and cars it is not, and the photo and the map differ in date.
- **A separate layer or decal texture.** More draw calls and a contract change for the same picture.
