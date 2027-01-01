# ADR 0020: M10 delivery, and bridge decks from Overture ranges and the LiDAR DSM

- **Status:** accepted
- **Date:** 2026-12-10
- **Context:** plan §7 M10 ("pick items in an agreed order; each item needs before/after metrics and screenshots") and the human's R4 answer on dev issue 16. Their order is:
  1. bridges;
  2. vegetation texture;
  3. building and roof facades;
  4. water lines as narrow channels;
  5. railway;
  6. Giro3D check;
  7. compression;
  8. Canterbury style;
  9. a larger second AOI (Christchurch, then Auckland).

  After that comes a plan for a European application.

## Decisions

1. **M10 is delivered as one PR per item.**
   - **Why:** M10 is a list of independent items, not one deliverable.
   - **How:** each item has its own branch (`m10-<item>`) and its own PR on the M10 milestone, with before/after numbers and screenshots. `m10-done` is tagged after the last item.
   - **Contract changes:** an item that changes the output contract (plan §5.4–5.6) waits in its PR for the human's approval while independent items continue. Railway IDs and compression are expected to; this one is not.
   - **Not a contract change:** new optional companion columns that are documented in `FIELDS`. Every layer already carries some of its own.

2. **A pre-existing M7 defect, fixed here.**
   - **The defect:** Overture puts `level` and flags such as `is_bridge` on a **range** of a segment (`between`, as fractions of its length). The features stage kept only the first rule as a scalar, and transport skipped every segment with a non-zero level. So whole segments were missing from the POC, not just their bridge spans: Revells Road (2.7 km, of which 14 m is a bridge), Ohoka Road, Smith Street, the Passchendaele Memorial Path (2.3 km), the Christchurch Northern Motorway carriageways and others. ADR 0017 item 4 said "roads therefore have gaps where they cross the rivers", which understated it.
   - **The fix:** the features stage (algorithm version 2) writes `linear_ranges`, a JSON partition of [0, 1] into ranges of constant level and flags, with equal neighbours merged. Transport cuts each segment along those ranges with `shapely.ops.substring`.

3. **Part kinds.**
   - **Deck:** level ≥ 1, or `is_bridge`.
   - **Tunnel:** `is_tunnel`. Skipped, and the skipped length is recorded (`tunnel_skipped_m`).
   - **Ground:** everything else. Level < 0 without `is_tunnel` counts as ground. In the AOI that means paths marked `is_covered` under the motorway bridges: their floor is the ground-class DEM, so draping is right.
   - **Adjacent ranges:** ranges of the same kind are merged.
   - **Unchanged:** a segment with a single ground part keeps its original geometry, so roads that are not bridges come out byte-identical in geometry.
   - **Rail:** stays skipped until the railway item.

4. **Deck height comes from the LiDAR DSM. The point cloud has no deck class.**
   - **Spike:** the prepared point cloud has no class 17 (bridge deck); its classes are 1–7, 9 and 18. The 1 m DSM from the same LiDAR survey shows each deck clearly:
     - mid-span, the DSM is 3–10 m above the DEM, which is the ground under the deck;
     - along each deck it varies by only 0.1–0.4 m.
   - **Profile:**
     - stations every 2 m along the centreline;
     - at each station, the median of 5 DSM samples (nearest pixel, no gap filling) across the middle of the deck, at ± min(width/4, 1.5 m);
     - a rolling median over 5 stations, which removes lamp posts and vehicles;
     - missing stations are interpolated;
     - the profile is held at or above the DEM.
   - **Grade limit:** the profile becomes its lower envelope with slope `max_grade` = 8%. Stations more than 0.5 m above that envelope are treated as occluded and re-interpolated from the others.
     - **Why:** the first POC run gave a shared path under the motorway a 14.4 m "deck". The DSM there sees the motorway above the path, which made the path jump from 3.1 m to 15 m within 4 m.
     - **Result:** the path's deck is 3.6 m high after the fix.
   - **Ends:** an end within `end_pin_m` = 1 m of the DEM is set to the DEM, so the deck meets the draped road.
     - **Why the limit:** pinning every end to the DEM flattened a 16 m deck whose Overture range starts and stops mid-span, from 4.8 m to 0.03 m.
   - **Extension to the abutment:** Overture's bridge range often stops a few metres short of the bank, where the DSM still sees the deck.
     - **Rule:** a higher end moves outward along its own segment, 1 m at a time, up to `max_extend_m` = 15 m, to the first point where the DEM is within `end_pin_m` of the deck end. It never runs into another deck or tunnel, and the ground parts are shortened to match.
     - **Measured:** 10 of 11 high ends were extended, by 1–10 m. The remaining end is on the Kaiapoi to Pinacres path: no abutment within 30 m, so it keeps a 4.7 m step, recorded in `end_step_m`.
   - **No DSM at all:** the deck is flat between its ends and recorded as `fallback`.
   - **Geometry:** the deck top is the usual road triangulation with the profile in place of the DEM (`profile_sampler`). The same lift passes keep it at least 0.15 m above the rendered terrain. A skirt (walls and underside) hangs `thickness_m` = 1.0 m below the top. It has its own vertices for flat shading and the style's `road.bridge_structure` colour.
   - **Tile edges:** walls are built only along the whole deck's outline, so pieces cut at tile edges get no inner walls.
   - **Piers:** not modelled (backlog).

5. **Overlap rules with decks.**
   - **Separate sets:** ground parts and deck parts are each made non-overlapping on their own, in the usual priority order. A deck over a road it crosses is intended.
   - **Deck ends:** ground roads are cut where a deck is less than `ground_cut_below_m` = 2 m above the DEM, which is near its ends. A road there would otherwise z-fight with the deck top.
   - **QA:** `overlap_rel` is measured within each set. `deck_over_ground_m2` reports the intended overlap.

6. **Records.**
   - **Property table:** unchanged columns. `reconstruction_method` gains "; bridge deck on LiDAR DSM profile".
   - **Companion:** new optional columns `structure` (`bridge` or empty), `deck_length_m`, `deck_height_max_m`, `deck_profile_source`, `tunnel_skipped_m`, and `deck_parts`. `deck_parts` is JSON per deck: built range, length, height, midpoint, bearing, profile source, `grade_clipped_share`, `end_step_m` and `extended_m`. `reconstruction_params` gains the bridge parameters.
   - **Transport QA:** a `bridges` block.
   - **Style:** the default style is now `default@1.1.0`. It adds the optional `road.bridge_structure` surface.

## Evidence

Kaiapoi POC, R4 product `2dc5db84fc596a27` → `97bb7ffa8a090ad0`:

| | R4 | M10 bridges |
|---|---|---|
| Road features | 1087 | 1119 (+32 restored) |
| Named roads | 408 | 427 |
| Road area | 577,248 m² | 614,348 m² |
| Segments skipped | 34 (30 level 1, 3 level −1, 1 rail) | 1 (rail) |
| Bridge decks placed | 0 | 24 (1,355 m) |
| Highest deck above the DEM | – | 10.6 m (motorway over the Kaiapoi River) |
| Decks with no DSM (fallback) | – | 0 placed |
| Deck ends still above the DEM by more than 1 m | – | 1 (4.7 m, recorded) |
| Overlap within ground and within decks | 0.0 | 0.0 |
| Deck over ground (intended) | – | 1,777 m² |
| Clearance min, P01, share < 0.05 m | 0.048, 0.15, 0.0 | unchanged |
| Transport GLBs (29 tiles) | 16.7 MB, max 1.21 MB | 18.1 MB, max 1.40 MB |
| Product | 206.2 MB | 207.6 MB |
| Validator | 0 errors | 0 errors, 0 warnings |

Screenshots: `docs/evidence/m10/bridges/before-after.jpg` (motorway river bridge, overpass with the motorway beneath, Williams Street and Smith Street) and `deck-ends.jpg`. Both are described in dev PR 18.

## Amendment, 31 December 2026: decks under an open roof

**Problem.** The footpaths of Grafton Bridge at Auckland were drawn as wavy ribbons up to 3 m above the road deck. Shelters cover them, so the DSM there is the shelter's roof. The grade limit does not help, because the roof covers the whole length.

**Decision.** DSM samples under an open roof on a mapped bridge take the height of a deck beside it at the same level. Without such a deck they are left out and filled in from the other stations. The test for these roofs is the one the buildings stage uses (ADR 0016, amendment of 31 December 2026), without its height test. A deck that no roof reaches is measured as before.

**Alternatives measured at Grafton:** leaving the samples out alone puts the footpaths 2.2 m too low (nothing is left to measure, so the deck is flat between its ground ends); a low percentile of the samples gives jumps of 9 to 11 m.

**Effect.** Of 1,788 decks at 18 sites, four move by more than 0.3 m, all at Auckland. Two are the Grafton footpaths. The other two are pavements at 46 to 47 m under bus-shelter canopies at 50 to 51 m, checked in the aerial photo and the LiDAR.

## Amendment, 1 January 2027: stairs on bridges

**Problem.** Stairs mapped as bridges had the slope limit made for roads (8%), so they were flattened. The two stairs of Onslow Footbridge at Auckland rise about 5.5 m over 13 to 14 m.

**Decision.** A segment of class `steps` with the bridge flag may be as steep as `max_grade_stairs` (0.8). Everything else keeps `max_grade`. Overture carries no `step_count`, so the class and the flag are all there is to go by.

**Why the bridge flag too.** Stairs that have a level but no flag are often inside a building, where the DSM is its roof: four of them, one at Auckland and three at Zurich, would have climbed onto it.

**Evidence.** At Auckland, Christchurch, Luxembourg and Zurich, 62 decks of class `steps` are at least 4 m long. On a surface without trees, 28 of them lie more than 1 m too low at some point. With the new limit 20 change. Checked against the survey points and, where these were unclear, the aerial photo: 16 are right, one is unclear (`26e73660`, Luxembourg) and three follow a building beside or above them and are still wrong (`877f1256` and `dad553e2` at Auckland, `c0f2af87` at Zurich).

**Limits.** Eight are left as they were: `6484bc79`, `5500dd1f`, `a37c8c15` and `e40b40ff` under a roof, where the old height is no better known, and `7064c61e`, `803cc9fc`, `873a7ad3` and `3b56b6d1`, which are real stairs without the flag.
