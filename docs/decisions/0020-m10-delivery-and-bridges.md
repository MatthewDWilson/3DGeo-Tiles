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

## Amendment, 1 January 2027: decks that the survey marks are measured on their own points

**Problem** (register row 69, issue #361). A deck's height came from the surface model (DSM), which holds the highest thing the survey saw. Over a bridge that can be a tree, a wire or a sun sail. At Tucson, two footways of the Cushing Street bridge were drawn on the sails 6 m above them. The grade limit (step 5 of the profile) doesn't help where trees or sails cover the whole deck.

**Decision.** `prepare` writes one more raster, `deck_surface_1m.tif`, on the ground model's grid (`three_dgeo_tiles/prepare/deck_surface.py`), with two bands:
1. **marked:** the median height of the bridge points in each 1 m cell. The highest one is often a railing. A cell more than 0.5 m below the median of the bridge cells within 2 cells of it is the side of the bridge or its arch, and is left empty;
2. **surface:** the first band; nothing in the cells beside it, where a railing, a sail or the ground below stands; elsewhere the highest point that is no vegetation, wire, pylon or noise, and never more than the DSM.

**A deck uses the second band only where the first covers at least half of its stations** (`transport/bridges.py:deck_source`). Every other deck is measured on the DSM exactly as before. The transport, buildings, barriers and furniture stages all choose the same way.

**Such a deck may be 12% steep** (`transport.bridges.max_grade_marked`); every other deck and road keeps 8%, and stairs on a bridge keep their own limit. The 8% is there to remove trees, and there are none among the bridge points, so on these decks it only flattened real ramps.

**The bridge class is set per survey** (`prepare.deck_classes`, by source id). It is 17 in the ASPRS list, but Luxembourg's survey uses 13, which is wires in that list. A wrong or missing class leaves a deck as it was.

**Evidence.** Every road and path deck at 13 sites, measured from the cached points as before and with this rule:

| Site | Decks | Moved by more than 0.3 m | Ends more than 1.5 m above the ground, before | After |
|---|---|---|---|---|
| Auckland | 632 | 107 | 440 | 423 |
| Zurich | 274 | 47 | 150 | 142 |
| Christchurch | 174 | 36 | 82 | 78 |
| Luxembourg | 153 | 28 | 52 | 52 |
| Tucson | 58 | 7 | 23 | 22 |
| Emmendingen | 25 | 0 | 8 | 8 |
| Basel | 33 | 8 | 16 | 16 |
| Ottawa | 10 | 0 | 5 | 5 |
| Kaiapoi | 32 | 0 | 8 | 8 |
| Northland | 4 | 1 | 1 | 2 |
| Burlington | 1 | 0 | 0 | 0 |
| Catalina Foothills | 4 | 0 | 0 | 0 |
| Franz Josef | 27 | 0 | 6 | 6 |

**The slope limit.** 618 marked decks at six sites that are not stairs, against the survey's bridge points along their centre line:

| Rule | Mean error, m | More than 0.5 m worse than before | Decks with a stretch steeper than 15% |
|---|---|---|---|
| Before | 0.48 | – | – |
| Marked surface, 8% | 0.16 | 5 | 28 |
| **Marked surface, 12%** | **0.11** | **2** | **18** |
| Marked surface, 20% | 0.09 | 2 | 205 |

Of the 234 decks that move at all sites, 232 have bridge points on their centre line: 156 are now closer to them, 65 the same within 0.1 m and 11 further away, 3 of these by more than 0.5 m (the third is stairs, see the limits).

**These errors are measured against the same points that the rule uses.** They show that the profile follows the points, not that the points are the deck. So the ends of some decks were also compared with the ground model beyond them, which holds only ground points:

| Deck | Before, m | Bridge points at the two ends, m | Ground beyond the ends, m |
|---|---|---|---|
| Harakeke Street, Christchurch (`f67afe82`) | 19.4 | 9.5 and 9.5 | 9.3 to 9.5 and 9.5 |
| Helmore's Lane Bridge, Christchurch (`363dce15`) | 22.4 to 22.6 | 8.1 and 7.8 | 7.4 to 7.7 (from 10 m) and 7.8 to 7.9 |
| Footway, Auckland (`aa43e19a`) | 50.8 | 47.1 and 47.4 | 46.6 to 46.9 and 47.3 to 47.5 |
| Footway, Zurich (`6f16cbac`) | 420.8 | 408.5 and 408.5 | 408.6 to 408.7 and 408.3 to 408.5 |
| Cushing Street, two footways, Tucson (`3cd47436`, `9cdf25ea`) | 724.6 to 726.7 | 719.9 and 719.7; 720.0 and 719.6 | 719.3 and 719.3; 719.5 and 719.2 (at 20 m, past the bank) |

Heights here are above the vertical datum. Over all moved decks, 131 ends moved by more than 0.3 m and have level ground within 10 m beyond them: their median distance from it falls from 1.72 to 0.47 m, 105 come closer and 24 move away. Many of the rest end in mid-span, over a river or a street, where that ground says nothing.

**Tried and dropped: decks that the survey does not mark.** Three rules were tried to find a deck among points of other classes: flat patches of vegetation points, a smooth line of the DSM along the deck, and flat cells on one straight line. In random samples with those rules, decks with marked points along half of their length came out 17 right and 1 worse; the others 18 right and 4 worse. So unmarked decks stay as they were (register row 71; the next amendment covers the short ones).

**Left as they were.** Where the survey does not mark the deck, nothing changes. **That includes the first report of this fault, at Emmendingen**: Bismarckstraße (`c559a9bf`) is still drawn 7.3 m up in the trees, because the survey has only ground and vegetation points there. The tried rules would have moved this many more decks, not all of them rightly: Auckland 115, Zurich 27, Christchurch 26, Luxembourg 11, Tucson 6, Emmendingen 8, Ottawa 2, Franz Josef 1. They are register row 71.

**Limits.** Three decks end up more than 0.5 m further from their points: `cf5cd9a6` (Jacobs Ladder Bridge, 4 m long, from 1.4 to 2.7 m) and `dbebfc4f` (7 m long, from 1.7 to 2.4 m), both at Auckland with points at two levels, and the stairs `803cc9fc` (Auckland), which have no bridge flag and so keep the 8% limit. The deck surface follows a mapped line, so where that line runs beside its bridge the height is that of the nearest bridge points.

## Amendment, 1 January 2027: stairs that the survey marks are not smoothed

**Problem** (register row 79, issue #361). Step 3 of the profile is a rolling median over five stations (10 m). It removes lamp posts and vehicles, and it also takes off the top and the bottom of a climb. Nine stairs at Auckland that climb 4.2 to 7.2 m got 67 to 87% of it. The stairs `a958c01d` at Basel, 5 m long, climb 3.5 m to a footbridge and were drawn with 0.8 m.

**Decision.** Stairs whose height comes from the survey's own bridge points (`deck_source`) have no rolling median: there is nothing but the stairs in that surface. A station without marks counts only if it lies no steeper than `max_grade_stairs` from every marked station (`reachable`). The others are interpolated, or take the height of the nearest station that counts. Other decks, and stairs that the survey doesn't mark, stay as they were.

**Why not only leave out the median.** At `5acc6e54` (Auckland) one station beside the marks has the ground 7 m below. Without the median, the slope limit then pulled the whole stairway down to the ground.

**Evidence.** 25 stairs at Auckland, Zurich and Basel are marked at half of their stations or more. Against the marks, 22 come closer, one stays, and two long ones at Zurich get worse by 0.02 and 0.08 m on average (`62f6830a`, `5c2d1f07`: a second deck crosses or joins them). The median of their mean errors falls from 0.34 to 0.00 m. The marks are also what the new rule reads, so this shows that the profile keeps what was measured, not that the survey is right.

## Amendment, 1 January 2027: short bridges from ground to ground stay out of the trees

**Problem** (register row 71, issue #361). Where the survey does not mark a bridge, its height comes from the surface model (DSM), and under trees that is the treetops. The grade limit does not help when trees cover the whole deck, because there is no lower station to start from. Five footbridges at Emmendingen, the first ones reported, were drawn 2 to 7 m up, and a footbridge in Christchurch 31 m up.

**Decision.** The mapped roads say what the survey does not: a short bridge whose two ends both meet a road on the ground has to start and end there. `mark_crossings` (`transport/bridges.py`) picks a bridge part when all of these hold:
1. it is at most `max_length_m` (20 m) long, and is no stairway and no railway;
2. each end is within 0.5 m of the ground part of a road, and at least 1 m from every other bridge part;
3. neither end is within `building_clear_m` (2 m) of a building, unless at least half of the bridge lies inside a building. Then it is the passage under it.

Such a deck, if the survey does not mark it, may be no higher than the ground at each end plus `end_clearance_m` (0.5 m), rising from there by `max_grade` (8%). The ground at an end is the highest within `end_reach_m` (8 m) past it, because a mapped end often lies on the slope of the bank. The limit comes after all other steps, so it can only lower a deck. An end within `end_pin_m` of the ground is then joined to it, like any other. The settings are `transport.bridges.crossing`; the roads, buildings, barriers and furniture stages share them and the function.

**How the 20 m were chosen.** They were chosen after seeing test 1 below, on the same decks, so test 1 is not independent evidence for them. Without a limit the rule made decks worse about as often as better. The clearest case is the Blenheim Road overpass at Christchurch (`7cbfd5f7`, `2de1605c`, `b4cb5f2d`, 27 to 28 m long): it is mapped as a bridge only over the railway, its approaches are embankments mapped as ground roads, and the rule pressed the decks about 6 m down. Test 2 was drawn afterwards, with the 20 m fixed.

**Test 1: marked decks with their marks hidden.** At the 13 sites, 99 of the short bridges found by the rule are marked by the survey. Their marks were hidden, the heights measured with and without the rule, and compared with the marks:

| | Without the rule | With it |
|---|---|---|
| Mean error, m | 0.81 | 0.40 |
| Decks more than 1 m wrong | 12 | 7 |

28 of them change by more than 0.3 m: 8 get better by more than that and 4 worse. The worst is `0d721beb` (Luxembourg), a real high footbridge that would come down from 7.9 m. **In a build none of these 99 changes**, because their marks are used.

**Test 2: a random sample of the decks that do change.** 28 of the 81 unmarked decks that a first version changed were drawn at random and checked against the survey's points and the aerial photo: 23 were right, 2 wrong and 3 unclear.

**The buildings condition** came from the two wrong ones, both at Auckland, which lead into a building (`fcf71245` ends at its wall, `1be3e506` 1.2 m from it). With it, both stay as they were, and so does one unclear one (`d41fe99b`). None of the 23 right ones is lost. The exception for a bridge inside a building keeps one of them, `64844bf2` (Zurich), a passage that was drawn at the roof, 19.7 m up. Because the condition was made to fit these cases, the sample does not test it.

**The ends.** Leaving them 0.5 m above the road instead of joining them gave the same mean error (0.40 m) and 2 decks worse instead of 4, but a step at each end of the bridge.

**Effect.**

| Site | Decks | Short bridges from ground to ground | Marked by the survey | Lowered by more than 0.3 m | By more than 2 m |
|---|---|---|---|---|---|
| Auckland | 632 | 106 | 42 | 39 | 30 |
| Christchurch | 174 | 59 | 24 | 23 | 18 |
| Zurich | 274 | 22 | 6 | 8 | 6 |
| Emmendingen | 25 | 14 | 0 | 7 | 5 |
| Luxembourg | 153 | 27 | 20 | 2 | 1 |
| Tucson | 58 | 9 | 2 | 2 | 1 |
| Basel | 33 | 4 | 3 | 1 | 0 |
| Kaiapoi | 32 | 10 | 0 | 1 | 0 |
| Ottawa | 10 | 2 | 0 | 1 | 0 |
| Franz Josef | 27 | 12 | 0 | 0 | 0 |
| Northland | 4 | 2 | 2 | 0 | 0 |
| Catalina Foothills | 4 | 3 | 0 | 0 | 0 |
| Burlington | 1 | 0 | 0 | 0 | 0 |

The 84 decks come down by 5.0 m in the median and 29.7 m at most. No deck goes up, and no deck that the rule does not pick changes. The transport stage's QA lists every deck that the rule lowered, and by how much (`bridges.crossings`).

**Limits.** Longer bridges under trees stay as they were, such as `abc6bcd8` at Auckland (20.7 m long, 4.7 m up). A real high footbridge shorter than 20 m between two banks with a mapped path at each end is safe only if the ground within 8 m of its ends is as high as the deck, or the survey marks it.

## Amendment, 2 January 2027: steps on stairs
**The request** (register row 82, issue #361). Paths mapped as stairs (`highway=steps`) were smooth ramps, on the ground and on bridges. The owner asked for steps.

**What is drawn** (`transport/stairs.py`, config `transport.stairs`). The ramp stays. Level treads stand on it, each with a face down to the ramp on every side.
1. The height of the ramp is read every 0.1 m along the centreline: the highest of five points across the path, as a tread is level from side to side.
2. Where the path turns from up to down, or back, by more than two risers, it is cut into flights.
3. A flight gets its climb divided by `riser_m` (0.17 m) as its number of steps, all equally high. A new step starts where the ramp has risen by one riser. So a landing stays level and a gentle slope gets long treads.
4. Treads are at least `min_going_m` (0.25 m) long. Steeper flights get higher steps, up to `max_riser_m` (0.25 m), and only then shorter treads.
5. Three kinds of flight stay a smooth ramp: one that climbs less than `min_climb_m` (0.12 m); one whose surface tilts sideways by more than `max_tilt_m` (0.5 m, the median along the flight), because the map puts it on a wall or a bank; and one without room for treads of 5 cm, which is a jump in the ground model.

A tread is never lower than the ramp under it, so neither the ramp nor the ground comes through. Where a tile edge cuts a stairway, both sides take their steps from the whole ramp, so they meet.

**Why not evenly spaced steps:** 1,010 stairways were measured at 12 sites, 787 of them in Auckland. There the median length is 6.2 m and the median slope 0.23, less than half that of a normal flight (0.17 m up, 0.30 m along). The mapped line often takes in landings and level ends, and the survey shows where they are.

**Why a limit on the height of a step:** a stairway cut into the quay wall at Basel (`73a18c92`) climbs its 3 m within less than 2 m of path in the ground model. Without the limit it got 3 steps, each 1.05 m high; now it has 13 of 0.24 m.

**Measured on the ground model alone** (`transport/stairs.py` on every mapped stairway):

| Site | Stairways | With steps | Steps | Triangles |
|---|---|---|---|---|
| Auckland | 787 | 664 | 10,055 | 133,937 |
| Christchurch | 64 | 45 | 236 | 3,129 |
| Basel | 61 | 56 | 575 | 7,252 |
| Ottawa | 24 | 22 | 251 | 3,410 |

**The limits:**
- At a few stairways in Auckland the ramp still shows through a step by up to 0.2 m, where the path turns sharply or the ground tilts sideways in one spot.
- Where a flight between two others stays a ramp, the steps above and below it don't join up.
- The number of steps is a guess from the climb. The mapped number (`step_count`) isn't used.
- The ramp follows a surface with a vertex every 2 to 3 m, so short landings are smoothed away.
- There are no handrails.
