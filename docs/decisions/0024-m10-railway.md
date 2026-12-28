# ADR 0024: Railway

- **Status:** proposed. It adds a row to the §5.5 feature-identity table, so it waits for the human's approval (CLAUDE.md, post-M9 contract rule; ADR 0020).
- **Date:** 2026-12-11
- **Context:** M10 item 5, "railway". Up to M10, Overture segments of subtype `rail` were skipped by the transport stage. The Kaiapoi AOI has one: the Main North Line (Overture class `standard_gauge`), which crosses the Kaiapoi River on a bridge.

## Decisions

1. **Feature identity (§5.5 amendment, for approval).** Rail segments get `feature_id = rail:overture:<GERS id>` and `feature_type = rail`; until now they would have been `road:overture:…`. The proposed new row for the §5.5 table:

   | Feature | `feature_id` | Notes |
   |---|---|---|
   | Rail segment | `rail:overture:<GERS id>` | In the transport layer, with the same rules as roads (pieces repeat the ID; the companion lists `tile_ids`). |

   Rail stays in the **transport** layer, with the same properties and companion columns as roads. No other part of §5.4–5.6 changes.

2. **Built with the road pipeline, on a rail profile** (revised after review on dev PR 22). Rail is no longer in `skip_subtypes`. It goes through the road steps (linear ranges, de-overlap, L2 cells), and roads win at level crossings. A railway cannot change level quickly, so the bed does not follow the terrain drape or a DSM deck profile. It follows one **rail profile** per segment (`transport/rail.py`, `transport.rail.profile`):
   1. stations every 2 m along the centreline, each the highest of five ground samples across the bed; the ground is max(LiDAR DEM, rendered L3 terrain), the surface the drape keeps clear of;
   2. dips under the track (the river, underpasses, drains) are spanned: where the ground is more than `dip_m` 0.25 m below a grey-scale closing `span_m` 120 m long, it is replaced by a straight line between the ground on either side;
   3. a running median over 11 stations removes isolated spikes;
   4. the upper envelope at `max_grade` 1 %: the profile never lies below the ground and never changes grade faster than 1 %.

   The bed is the profile plus the 0.15 m drape offset, on the ground and on decks alike. Rail decks take their profile from it (`deck_profile_source = rail_profile`), and their ends are not extended. Every rail piece has a skirt, so where the bed spans a dip it reads as an embankment or a deck.

3. **Ballast bed.** The bed is a transport surface with a style width and colour: `road.width_by_class` gives `standard_gauge` 3.6 m and `narrow_gauge` 3.2 m, and `road.surface_by_class` gives a light brown-grey, `#a39684`.

4. **Sleepers and rails.**
   - **Sleepers:** rectangles across the track, perpendicular to the local direction: 0.25 m wide, every 0.7 m, 2.6 m long (standard gauge) or 2.1 m (narrow gauge), 0.07 m above the bed. Their colour is `road.rail_sleeper` (`#8b877f`, concrete).
   - **Rails:** two strips, 0.15 m wide, centred half the gauge either side of the centreline, 0.14 m above the bed, so they sit over the sleepers. Their colour is `road.rail_track` (`#4a4643`).
   - Both are triangulated, clipped to each bed piece and set on its surface. They carry the rail's feature ID, so picking any part picks the railway.
   - **Gauge:** from `transport.rail.gauge_m` by class (standard 1.435 m, narrow 1.067 m). The NZ network is in fact 1.067 m; Overture classifies the Main North Line as `standard_gauge`, and we follow the source.

5. **Style.** `default@1.5.0` adds the two rail classes, `road.rail_track` and `road.rail_sleeper` (both optional in the schema). The stage algorithm versions are features 3 and transport 6.

## Evidence (Kaiapoi POC)

Before: the first version of this PR (bb4decc), whose rail decks used DSM profiles and whose ground parts were draped on the terrain. After: this revision. Both are built on current `main` (with textures).

| | Before | After |
|---|---|---|
| Rail decks | 67.1 m (river), 9.8 m (cycle path, extended) | 67.1 m (river), 6.8 m (cycle path) |
| Steepest bed grade over 5 m | 15.0 % | 1.4 % (profile ≤ 1.0 %) |
| Cycle-path deck | 0.8 m below the approaches | level with the approaches |
| River deck | about 0.1 m below the banks, with a step at the north end | straight between the banks |
| Bed lifted off the profile by the terrain clamp | – | at most 0.084 m |
| Transport GLBs | 18.92 MB (max 1.52 MB) | 20.57 MB (max 1.86 MB): sleepers and skirts |
| Validator / QA | 0 errors / pass | 0 errors / pass |

**Screenshots and long section:** `docs/evidence/m10/railway/before-after.jpg`, inspected.
- **Long section:** the bed now runs straight over both dips at the level of the ground on either side.
- **Oblique views:** before, the cycle-path deck stepped down between its approaches; now the bed runs through level. The river deck is a single straight span.
- **Close-up:** light concrete sleepers under both rails.

## Limitations

- **No ballast shoulders.** The bed is a flat strip of fixed width.
- **Multi-track lines** are drawn as single tracks unless Overture maps each track as its own segment.
- **Joins between rail segments:** each segment has its own profile. Where two meet, both end on the measured ground, so any step is the local ground noise (a few cm).
- **Picking:** from far away a click lands on the bed, which has the same ID anyway.

## Amendment (29 December 2026): joins between rail segments

The "joins" bullet above did not hold. At Basel, 5 of the 20 points where two rail segments meet had steps of over 0.5 m, the largest 4.5 m (median 0.05 m). Each profile is closed over dips, median-filtered and held to 1 % on its own, so two profiles can end metres apart over the same ground. The owner saw this as "railways still don't join up properly" (hub #65, 28 December).

After the profiles are built, `rail.join_profiles` gives every join one height:
- **A segment end on another rail line's interior** (a branch at a switch) takes the main line's height there. The main line is not moved. If the two differ by more than `branch_step_max_m` (1.5 m), the end is most likely a line crossing at another level, and is left alone (counted in QA).
- **Ends that meet only other ends** take their mean height.
- **Ramp:** each moved end is ramped back into its own profile over `blend_m` (60 m), or longer so the ramp adds at most half of `max_grade`, and at most half the part's length.

Config: `transport.rail.profile.join_m`, `blend_m` and `branch_step_max_m`. QA: `rail.joins` (`joins`, `ends_moved`, `step_max_m` before the join, `branch_ends_left_apart`). Transport `algorithm_version` 12.

**Measured at Basel** (the profile code run on the cached prepare, without a full build):
- the largest step after the join is 0.001 m, down from 4.5 m;
- 131 joined ends, 105 moved;
- 7 parts end up steeper than 2 %. Five of them are short links (21–57 m) between two joins, where a 2–3 m difference has nowhere else to go. A ramp on a short link is a better look than a 3 m wall.
