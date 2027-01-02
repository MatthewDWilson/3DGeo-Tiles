# ADR 0016: M6 buildings: roofer pin, verified CLI, fallbacks and deviations

- **Status:** Accepted (2026-12-10, M6)
- **Plan:** D6, D7, §5.4, §5.6, §6.5, §6.6, §7 M6

## Decisions

1. **roofer 1.0.0 is pinned as a release binary.** *(Since 30 December 2026 the pin is 1.1.0-beta.2; see "Amendment: roofer 1.1.0-beta.2 and the surface check" at the end.)*
   - **Release:** `v1.0.0` (2026-04-20), the latest non-beta release on 2026-12-10. Newer releases are betas (`v1.1.0-beta.1`, `v1.1.0-beta.2`).
   - **Asset:** `roofer-linux-x86_64-v1.0.0.tar.gz`, sha256 `85834b289467b0e583e2b9c59a725c97ef39dc03c0c0a12417a8a0666e1aa0a1`. This equals GitHub's published asset digest and is checked by `scripts/install_roofer.sh` (`pixi run install-roofer`).
   - **Layout:** the tarball holds `bin/roofer` (a dynamically linked x86-64 ELF) and `share/{gdal,proj}` data. It extracts to `tools/roofer-v1.0.0/`, linked as `tools/bin/roofer`. Both paths are git-ignored, so nothing is redistributed.
   - **Licence:** GPL-3.0. roofer runs as a separate program via subprocess (plan D2).
   - **Quirk:** the tarball ships `bin/roofer` **without the execute bit**, so the installer sets mode 0755.
   - **Docker fallback is not used.** Docker Hub `3dgi/roofer` has tags only for `develop` and `v1.1.0-beta.*`, with no `v1.0.0` tag, so it cannot provide the pinned version. The binary download works in CI: GitHub Actions caches `tools/roofer-v1.0.0`.
   - **Checks:** `doctor` now requires roofer and fails on any version other than 1.0.0. The buildings stage also refuses any other version.

2. **Verified CLI (`roofer --help-all`, 1.0.0).** This settles the plan's **[verify]** items.
   - **Usage:** `roofer [options] <pointcloud-path>... <polygon-source> <output-directory>`, matching the plan's sketch.
   - **We pass:**
     - `--lod12 --lod22 --no-lod13` (default: LoD2.2 only);
     - `--id-attribute feature_id`;
     - `--bld-class 6 --grnd-class 2` (the defaults; stated explicitly);
     - `-j 1` (see 7);
     - the batch's LAZ tiles, `footprints.gpkg` and the output directory.
   - **Other relevant options:**
     - `--h-terrain-strategy` (default `buffer_tile`: P5 of points in a 4 m buffer);
     - `--clip-terrain` (default on: clips footprint parts where ground points are found);
     - `--lod11-fallback-area` (69 000 m²);
     - `--lod11-fallback-time`;
     - `--cj-scale` (default 0.001);
     - `--attribute-rename`;
     - `--srs`, `--box`, `--filter`.
   - **No seed option.** No option controls randomness.
   - **Output:** one `<tile>.city.jsonl` (CityJSONSeq 2.0) per output tile.
     - Line 1 is the header with `transform`. Its `metadata.referenceDate` is the run date, so the header is never copied anywhere.
     - Each feature is a `Building` with id = `feature_id`. It carries an LoD 0 footprint `MultiSurface` and one child `BuildingPart` with `Solid`s at LoD 1.2 and 2.2. Each Solid has semantics `GroundSurface`, `WallSurface` and `RoofSurface`.
   - **roofer writes `roofer.log.json` into its working directory,** even for `--version`. It therefore runs with `cwd` set to the batch directory, and `doctor` uses a temp directory.
3. **Attribute names (verified from real output; §6.6 step 4.5).**
   - **All carry the prefix `rf_`:**
     - status: `success`, `extrusion_mode` (`standard` | `lod11_fallback` | `skip`), `pointcloud_unusable`, `force_lod11`;
     - roof: `roof_type`, `roof_planes`, `ridgelines`, `is_glass_roof`;
     - heights: `h_ground`, `h_roof_{min,50p,70p,max,ridge}`, `h_pc_98p`;
     - point cloud: `pt_density`, `nodata_frac`, `nodata_r`, `pc_select`, `pc_source`, `pc_year`;
     - quality: `rmse_lod{12,13,22}`, `volume_lod{12,13,22}`, `val3dity_lod{12,13,22}`;
     - timing: `t_run`.
   - **Companion layer:** all of these except `rf_t_run` (a timing; see 7) go into the column `reconstruction_params` as JSON.
4. **Spike timing (§6.6 step 1).**
   - **Fixture:** 56 fixture buildings at about 8.4 pts/m² median density. With `-j 4` the run took 0.63 s wall time, with `rf_t_run` median 15 ms and max 71 ms.
     - 52 got LoD2.2.
     - 4 were skipped with `pointcloud_unusable`.
   - **Full AOI:** 4 785 buildings in 27 batches took 59–61 s for the stage at 8 workers. roofer time summed over batches was 194 s.
5. **Batches and inputs.**
   - **Batches:** one batch per L2 cell (27 in the AOI) holds the buildings owned by its L3 descendants. Ownership follows §5.2: the footprint's `representative_point()` must be inside the AOI. Overture `is_underground` buildings are skipped.
   - **Inputs:** the batch's LAZ tiles are the reclassified tiles from `prepare` whose bounds overlap the batch extent grown by 20 m. The footprints GeoPackage is in EPSG:2193, so every input shares one CRS.
6. **The fallback chain (§6.6 step 5), exactly as implemented.**
   - **Our LOD1 baseline (§6.5)** is used when:
     - the building is missing from the output;
     - `rf_success` is false;
     - `rf_extrusion_mode` is not `standard` (this covers roofer's own `lod11_fallback` and `skip`).
   - **roofer LoD2.2** is used if it converts and passes the checks:
     - it has at least one roof surface;
     - all vertices are finite;
     - the top is at most 150 m above the base;
     - nothing reaches more than 5 m below the base.
   - **Otherwise roofer LoD1.2,** and failing that **our LOD1.**
   - **Records:** `fallback_reason` holds the first failure; `lod` is `LoD2.2`, `LoD1.2` or `LoD1`; `reconstruction_method` is `roofer 1.0.0 LoD2.2`, `roofer 1.0.0 LoD1.2` or `lod1 extrusion (P70)`. `height_source` is `lidar_roofer` for roofer geometry, else the §6.5 source.
   - **L1 tiles** carry roofer's LoD1.2 block where there is one, else our LOD1 block.
   - **Zero-area surfaces are skipped, not fatal.** A collapsed roofer surface adds nothing to the mesh. Before this change, 33 buildings in the AOI lost LoD2.2 to one such surface.
   - **The converter's own check:** each surface's earcut triangles must reproduce the surface's Newell area within 1%. Otherwise the LoD is rejected (non-planar or self-intersecting rings).
     - **Amended 30 December 2026 (rounding).** The Newell area was summed about the map origin. At coordinates of millions of metres that rounds to a few cm², so a sliver of about that size failed the 1% test although its triangles were right, and the building fell to one block at one height (LoD1.2). The area is now taken about the ring's first vertex. The 1% limit is unchanged.
     - **Effect,** by converting roofer's cached output again: of the models this check rejected, those that now pass are Auckland 573 of 665, Zurich 56 of 100 (without the official models), Christchurch 26 of 44, Tucson 18 of 38, Basel tripoint 3 of 7 and Luxembourg 0 of 13. The other 191 have a real mismatch and are still rejected.
     - **Measured at Zurich** (built without the official models, scored against them): on the same roofer output the fix recovers 55 or 56 models in each of four builds. The 65 buildings that went from one block to a detailed roof between the builds before and after have a mean roof error of 1.19 m, down from 4.03 m. Another 24 official buildings went the other way (1.11 to 3.14 m) through roofer's own variation (see 7). Over all 4,805 matched buildings, weighted by area, the error falls from 1.33 to 1.17 m.
7. **roofer 1.0.0 is not bit-reproducible, and buildings are compared within tolerance (plan §7 allows this).** *(No longer true since 1.1.0-beta.2; the tests are exact again.)*
   - **What varies:**
     - with `-j 4`, two runs on the same inputs differ;
     - with `-j 1` they differ too: three runs on the fixture batch gave three different outputs;
     - vertex order differs for many buildings; for a few, the vertex count differs by 1–7.
   - **Fixture:** roof heights on a 0.5 m grid differ by at most 1 mm, and volumes by under 0.1%.
   - **Full AOI (two clean builds):**
     - ground and base heights are identical;
     - 1 of 4 785 buildings changed LOD (LoD1 ↔ LoD2.2, on the converter's area check);
     - 7 roof heights differ by more than 2 mm, at most 0.14 m;
     - the LoD2.2 share was 96.11% and 96.13%.
   - **Zurich, four builds (added 30 December 2026):** none of the 25 batch files is identical between any two builds. The area check then passes a model in one build and rejects it in the other for 20 to 31 of 4,764 buildings, so their level of detail changes. These are real mismatches, not rounding. A dense old town with large buildings is affected more than Kaiapoi.
   - **Response:**
     - **Threads:** roofer runs single-threaded per batch (`-j 1`), with batches in parallel. That does not make it reproducible, but it cannot depend on a runtime setting. Its speed is no worse: 60 s against 130 s for 2 batches × `-j 4`.
     - **Timings:** `rf_t_run` is not stored.
     - **Tests:** the fixture determinism test stays byte-exact for terrain, the root and the layer tilesets. For buildings it requires the same feature IDs, LODs, height sources and fallback reasons, and heights within 2 mm (mm-rounded storage plus 1 mm).
8. **Ground, base and the base-gap QA (deviation from §6.6 step 4.4).**
   - **Ground:** `ground_elev_m` stays as §6.5 defines it: P10 of DEM cells within the footprint buffered by 1 m, minus 0.1 m.
   - **The problem:** snapping roofer's floor to that ground alone left 10 AOI buildings on slopes floating 0.30–0.48 m above the terrain along part of their outline.
   - **The fix:** the wall base (`base_elev_m`, a new companion column) is `min(ground, lowest L3 terrain-mesh height along the outline − 0.1 m)`. The outline is sampled every 1 m. roofer's floor ring is its lowest vertices (within 1 cm), and they move to the base.
     - 416 buildings were lowered by more than 0.1 m; the largest drop is 0.58 m.
   - **The QA metric:** base minus L3 terrain, measured on the **geometry written**. It gives 0 buildings over 0.3 m and a maximum of −0.10 m.
   - **An independent integration test** reads the gap back from the GLBs alone: building floor vertices against the terrain GLB surface.
   - **Not measured at L1.** L1 blocks are not compared with L1 terrain, because that level is only seen from far away.
9. **Roof versus DSM QA (§6.6 step 7).**
   - **Samples:** DSM cell centres inside the footprint shrunk by 0.5 m, LoD2.2 buildings only, compared with the highest roof triangle above each cell.
   - **Results:** the pooled median |Δ| is 0.047 m (P90 0.235 m, 560 k samples), against the 0.5 m threshold. The per-building median is in the companion as `roof_dsm_median_abs_m`.
   - **The LoD2.2 share** counts buildings with footprints over 30 m²: 96.1% (3 953 of 4 112), against the 80% threshold.
   - **Low density did not hurt.** The plan expected the AOI's density of about 5.6 pts/m² might; inside footprints roofer measured a median of 6.2 pts/m² (`rf_pt_density`, AOI).
10. **Heights, confidence and colour.**
    - **Confidence:** plan §6.5 fixes only `default` = 0.2. We use:
      - `lidar_roofer`: 0.9 when the chosen LoD's `rf_rmse` is below 0.5 m, else 0.7;
      - `lidar_percentile`: 0.8;
      - `dsm`: 0.6;
      - `overture`: 0.4.
    - **Roof colour:** the median sRGB of ortho pixels inside the footprint shrunk by 1 m, ignoring pixels with Rec. 709 luminance below 0.12 (computed on sRGB values). With fewer than 30 pixels it falls back to the provisional style roof colour (`#787674`). 4 773 of 4 785 roofs are observed.
    - **Facades:** a provisional `#ded6c6` until the style profile (§5.10, M9). All buildings are `synthetic_appearance = 1`, because facades are inferred.
    - **GLBs:** flat-shaded, with per-triangle vertices carrying vertex colours (`COLOR_0`) and normals. Material: roughness 0.85, not double-sided.
11. **The companion layer starts here (§5.6).**
    - **How it is built:** each layer stage writes `_companion.parquet`. The `tiles` stage merges them, sorted by `feature_id`, into `metadata/features.parquet`. That file is GeoParquet 1.1, EPSG:2193, with deterministic metadata.
    - **Columns:** every property-table column and the §5.6 columns. Added are `base_elev_m`, `roof_elev_at_point_m` (the roof height at the representative point, used by the viewer pick test), `roof_colour`, `roof_colour_observed`, `roof_dsm_median_abs_m`, `base_gap_max_m` and `area_m2`.
    - **Not yet included:** terrain features, `style_seed` and `style_choices`, which come in M9.
    - **The viewer's pick test now checks the LOD.** Each pick's `lod` must equal the companion's, and most picks must be `lidar_roofer` LoD2.2. The anchor-height pick hides buildings first, because a building stands on the anchor.

12. **roofer sometimes deadlocks on exit after writing everything.**
    - **Observed once** in about 100 single-threaded runs, during the test suite with 12 parallel pytest workers. roofer had written a complete CityJSONSeq file and then sat for 10 minutes with 5 threads in `futex` waits at 0% CPU.
    - **The runner now streams roofer's output.** After roofer logs `Finished serialization: wrote N buildings`, it gets 30 s to exit. After that it is killed, and the output is accepted only if the file holds exactly N features; otherwise the batch fails.
    - **Records:** the batch result has `hung_at_exit`, and `buildings_qa.json` counts them under `roofer.hung_at_exit`.
    - **Hard limit:** a batch that runs past 300 s + 2 s per building fails with an error.

13. **Layer tilesets have no content-less nodes below the root (deviation from §5.3's explicit quadtree).**
    - **Found in the viewer:** the buildings layer has content at L1 and L3 only. At the Kaiapoi Domain viewpoint, tile `1/1535_5075` reached screen-space error 16.01, just past the threshold of 16, so CesiumJS refined it. Its empty L2 children also had geometric error 4.0 but box centres farther from the camera, so their screen-space error fell below 16. CesiumJS stopped at those empty nodes, and every building in that tile vanished.
    - **The same failure as M5,** where an empty layer root stopped refinement (ADR 0015 item 3).
    - **The fix:** the tileset builder now replaces every content-less node below the layer root by its children. So an L1 tile's children are its L3 tiles, and in a layer with content at one level only, those tiles hang directly from the root.
    - **Unchanged:** bounding volumes still nest, `extras.tile_id` stays on every content tile, and terrain (content at every level) is byte-identical. The unit test asserts that no empty node exists below the root.
    - **Accepted at R3 as a known limitation (dev issue 11).** The collapse works around how CesiumJS treats empty tiles, not a defect in the data. It can be revisited later: the human wants to check how Giro3D handles a tree with empty intermediate nodes before deciding whether the strict quadtree should come back.
14. **Footprints with no building in the LiDAR are dropped by default (decided at R3, dev issue 11).**
    - **What happens:** 121 Overture footprints in the AOI have nothing standing on them in the 2020–2025 LiDAR. roofer skips them, they have fewer than 10 class-6 points, and the DSM inside them is under 0.5 m above the ground. Some are demolished houses near the Kaiapoi Domain; others may be new builds since the LiDAR was captured. Kept as they were, they rendered as flat grey patches.
    - **Rule:** a building is *unobserved* when it is LOD1, its height comes from the DSM, and that height is under `buildings.unobserved.max_height_m` (default 1.0 m). Buildings with roofer output, class-6 points, or no DSM coverage never count.
    - **User-configurable** through `buildings.unobserved.mode` in `config/pipeline.yml`:
      - `drop` (default): left out of the tiles and the companion layer.
      - `flag`: kept as flat LOD1 blocks with `height_source=not_observed`, and `reconstruction_method` prefixed `not_observed: `.
    - **Either way,** `buildings_qa.json` → `unobserved` lists every affected `feature_id`, with the mode and the count.
    - **Output contract (pre-M9, §5.4):** `not_observed` is a new `height_source` value, so the metadata schema version goes from 1.0.0 to 1.1.0.

## Consequences

- **Rebuilding buildings can change a few buildings slightly** (decision 7). Plan §7 M10's determinism check must use the tolerance comparison for buildings.
- **Fallbacks in the AOI:**
  - 338 buildings were skipped by roofer for insufficient points (`pointcloud_unusable`), mostly sheds (median 23.5 m²);
  - 8 were `lod11_fallback`;
  - 31 were standard but had no geometry.
  - All of these use our LOD1, with heights from class-6 P70 (112) or the DSM (265).

## Amendment (30 December 2026): the height of a plain block must fit its footprint (#335)

**The fault:** a plain block took the P70 of the building points however little of the footprint they covered. Points on a small tall part, or on a taller neighbour, then gave the whole block that height.

**The rule** is in [METHODS.md](../METHODS.md), section 5.4: the points and the DSM are combined into one height per square metre, and a P70 that less than 30% of the footprint reaches is replaced by the P70 of the combined heights. The 30% follows from the P70 itself. Limits of 40% and 50% gave nearly the same scores. If the combined height is under 2 m, too low for a building, nothing changes.

**Scores** against the official 3D buildings, which the rule does not use. Plain blocks with a height from LiDAR points, where an official roof covers at least 60% of the block:

| | Zurich, before | Zurich, after | Luxembourg, before | Luxembourg, after |
|---|---|---|---|---|
| Blocks compared | 123 | 123 | 114 | 114 |
| Mean height error (m) | 3.09 | 2.06 | 2.15 | 1.37 |
| The same, weighted by footprint area (m) | 3.40 | 3.78 | 5.90 | 2.52 |
| More than 3 m too tall | 27 | 11 | 12 | 7 |
| More than 3 m too low | 7 | 8 | 2 | 2 |

**Considered and rejected:**
- **The DSM alone:** it is wrong where Luxembourg has glass canopies and dark slate roofs, and makes 7 blocks there more than 3 m too low instead of 2.
- **A least share of the footprint covered by points:** it leaves 14 blocks too tall at Zurich, and it has a limit to choose.
- **A lower floor than 2 m:** 1 m scores a little better (1.86 and 1.27 m), but it flattens real buildings that are newer than the LiDAR, such as a house at Kaiapoi from 3.4 to 1.1 m. The scores miss that harm, because the official models have no match for most of them.
- **Dropping the blocks under the floor:** 34 at Zurich, Luxembourg and Kaiapoi. In aerial photos of 31 of them, about half have no building, and the rest are newer than the LiDAR. They keep their old height, and the QA counts them.

**Limit: buildings under construction at the survey.** At the two sites the error falls by more than 0.5 m for 25 blocks and rises by more than 0.5 m for 4.
- All 4 are building sites at Zurich, with cranes and open foundations in the aerial photo; two of them cover 8,100 m² together. The official models show the finished buildings.
- Their old heights came from cranes and machinery and were nearer the finished height by chance. The new ones match the LiDAR and the photo.
- These four are why the area-weighted error rises at Zurich. Without them it falls from 2.93 to 2.05 m.
- The remedy is newer LiDAR or a planned height, not this rule.

## Amendment: roofer 1.1.0-beta.2 and the surface check (30 December 2026)
The owner approved the upgrade, a rule against cranes and tighter tests on 30 December 2026 (study: issue #363).

**The pin.** `v1.1.0-beta.2` (2026-11-27), asset `roofer-linux-x86_64-v1.1.0-beta.2.tar.gz`, sha256 `d9535d349c20ec87e2b7525e9bbe48b84a5913d67c65e77005a855eecb1b17a1`, GitHub's published digest. The licence (GPL-3.0) and the options we pass are unchanged. It is a pre-release: the plan is to move to the stable 1.1.0 when it is out.

**Why now, and not when 1.1.0 is stable:**
- **It repeats itself.** 1.0.0 draws a new random seed on every run, whatever the thread count: at Zurich 4,204 of 4,996 buildings differ between two runs. With 1.1.0-beta.2 none does.
- **It keeps roof faces flat.** 1.0.0 bends some faces, which the area check (item 6) then rejects, 38 models at Zurich. With 1.1.0-beta.2 it rejects none there.

**Repeat builds are exact again.** The fixture test compares two complete builds byte for byte in every layer, buildings and the feature table included. Item 7's tolerance is gone, and so is the one in the roof relief test.

**The surface check** (`buildings/surface_check.py`, config `buildings.surface_check`) keeps cranes off roofs. LiDAR points on a crane carry the building class, and roofer turns them into a thin tower of up to 50 m. This is not new: 1.0.0 does it on 23 buildings at Zurich.
1. A model more than `over_m` (5 m) above the highest surface model cell in or within 1 m of its footprint is looked at again.
2. If at most `max_point_share` (half) of its building points stand more than `margin_m` (1 m) above that cell, those points are left out and roofer runs again on that building.
3. If a larger share does, the building is newer than the surface model, and its model is kept.
4. If the model is still that high, or no point is, it is rejected and the fallback chain goes on. roofer's block is used only if it is not that high itself.

The surface model only says where to look; every height still comes from the LiDAR. `reconstruction_params` of a building made again has `points_left_out`, and `buildings_qa.json` lists all the buildings the rule touched.

**The evidence** (Zurich, built without the official models, the 30 buildings made again that have an official model to compare; median roof error):

| What to do with a suspect model | Median error |
|---|---|
| Leave it | 3.61 m |
| Use roofer's block | 2.29 m |
| Leave the high points out and run roofer again | 1.38 m |

The new model is better than the first at 27 of the 30, and better than the block at 28.

- **The limit of half:** the crane buildings have 0.1 to 12% of their points that high, and one building site 34%. The three buildings that really are taller than the surface model have 79 to 100%.
- **The block is not always safe:** at two building sites roofer's block was itself 54 m and 48 m tall.

**Limits:**
- A surface model made from the same LiDAR can hold the crane too, and then the rule finds nothing.
- A site without a surface model has no check.
- On an unfinished building the rule leaves what the LiDAR saw of it, which can be far below the finished building.
- Thin parts far above the rest of a roof stay (issue #375). At Zurich 36 of them stand more than 12 m above it. Against the official buildings 3 are mostly wrong, 11 are real and 22 are the edge of a taller neighbour at its true height. A rule that left such edge points out made more roofs worse than better.

## Amendment: buildings under a bridge (31 December 2026)
**The fault** (issue #381). LiDAR points on a bridge deck fall inside the outline of a building below it. roofer takes them for the roof and makes a tower up to the deck: 72 m tall under the Grande-Duchesse Charlotte bridge at Luxembourg. The surface check does not notice, because the surface model shows the deck there too.

**The rule** (`buildings/decks.py`, config `buildings.deck_check`). The bridges come from the `features` stage's transport lines, and their deck heights from the `transport` stage's own `deck_profile`. For a building within `reach_m` (6 m) of a mapped bridge's edge, the points from `below_m` (2 m) under the deck upwards are left out, and roofer runs again on that building, when all of these hold:
1. The source maps the building at a lower `level` than the bridge.
2. The deck is more than `min_height_m` (5 m) above the ground, and the model reaches it.
3. The `gap_m` (6 m) below that is empty: at most `max_gap_share` (2%) as many points as on the deck.
4. At least `min_level_share` (half) of the upper points are within `level_m` (1.5 m) of the deck's height, and at most `max_above_share` (10%) are more than `above_m` (4 m) over it, for railings and masts.
5. At most `max_away_share` (10%) of them are out of the bridge's reach.
6. At least `min_points` (20) are left below to make a roof from.

The mapped bridge only says where to look; every height still comes from the building's own LiDAR points. The surface model is not used for the fallback height or the roof comparison of these buildings, because it shows the deck. `points_left_out` counts the points, and `buildings_qa.json` lists the buildings under `under_deck`.

**The evidence.** 574 buildings at five sites stand within reach of a mapped bridge. The rule acts on three, and all three are real cases:

| Site | Near a bridge | Changed |
|---|---|---|
| Auckland | 329 | 0 |
| Zurich | 118 | 0 |
| Christchurch | 111 | 0 |
| Luxembourg | 14 | 3 |
| Tucson | 2 | 0 |

- **Why the level:** the footpaths on Grafton Bridge at Auckland have shelter roofs, 2 m wide and 283 m long, which Overture gives as buildings at level 2, above the bridge at level 1. Without this condition the rule acted on both and turned them into walls 13 and 16 m high in the gully. A roof that stands on a bridge is a separate fault: see the next amendment.
- **Why the empty gap:** the Pfaffenthal lift tower at Luxembourg stands at a footbridge and is as tall as the deck, but it has points at every height. A rule on height alone would remove it.
- **Why the deck's height:** a building at Zurich has its roof 2 to 4 m above a footbridge, with a gap below. Its official model confirms the height of about 20 m. In the three real cases 71 to 100% of the upper points are within 1.5 m of the deck, and at this building none is.
- **The limits:** a bridge that is not mapped as one is not found. A roof on a bridge that is mapped without a level is taken for a building under it. Where the deck hides much of the roof from the LiDAR, roofer extends a roof plane into the gap: one of the three buildings has a corner about 6 m above its highest point.

## Amendment: roofs that stand on a bridge (31 December 2026)
**The fault.** The stage draws every footprint as walls down to the ground. The two shelter roofs on Grafton Bridge at Auckland became walls 283 m long and about 37 m high in the gully.

**The decision** (owner, 30 December 2026, [hub #65](https://github.com/MatthewDWilson-agent/agent-hub/issues/65#issuecomment-8233196313): "Yes, leave out those roofs until we can fix properly"). Such roofs are left out (`buildings.bridge_roof`, `buildings/decks.py`). A footprint counts when all of these hold:
1. Its Overture class is `roof`, `shelter` or `carport`: a roof on posts. A building with walls may well reach the ground beside a bridge, so it stays.
2. At least `min_share` (80%) of it lies on bridges mapped at its own `level` or lower, within `margin_m` (2 m) of their edges. A roof mapped below the bridge is under it.
3. The deck there is at least `min_height_m` (3 m) above the ground.

**The evidence.** The rule was run on 120,531 footprints at the 18 sites with cached data. It leaves out 12, at two sites, and the aerial photos confirm every one:

| Site | Left out | What they are |
|---|---|---|
| Auckland | 11 | The two shelters on Grafton Bridge, six bus shelters on road bridges, a roof over a railway footbridge, and two shade sails over a raised walkway at the zoo |
| Zurich | 1 | A 14 m² canopy on a lakeside quay |

- **Built and compared:** a 500 m square around Grafton Bridge, with the rule on and off and nothing else changed. The two shelters are gone and the other 95 buildings are the same. Five trees appear in the gully, where the walls had stood; their tops are at 47 to 63 m, below the deck at 73 to 75 m.
- **Why the height:** a roof of 110 m² at Zurich's main station is mapped above a "bridge" that lies at ground level. A block to the ground is right there, and it stays.
- **The limits:** the bridge then has no shelters. A building without one of the three classes stays even if it stands on a bridge. Without a surface model the rule is off, and where the surface is modelled (sites without LiDAR) the deck is not seen, so nothing is left out.
- **Later:** drawing the roof at its real height, on posts, replaces this rule.

## Amendment: trees over a roof, in a survey without tree classes (1 January 2027)
**The fault** (register row 57, issue #361). `prepare` gives the building class to the unclassified points more than 2 m up inside an outline. Some surveys have no tree classes: at Burlington the LiDAR has only ground, water, noise and "unclassified". A tree over a house then becomes part of its roof, and houses of 4 to 8 m were drawn 19 to 25 m tall.

**The rule** (`buildings/solid.py`, config `buildings.solid_roofs`). It runs only where the survey has none of `tree_classes` (3, 4, 5) in the area. Of the building points, those on or just beside a solid surface are kept:
1. A point is flat if it and its `neighbours` (16) nearest points lie within `flat_m` (0.08 m, RMS) of a plane.
2. Flat points that touch (`link_m`, 0.8 m, along the plane) make a surface. It counts from `min_area_m2` (4 m²).
3. Points within `reach_m` (0.6 m) of a surface that counts are kept: ridges, eaves, small roof parts.
4. An outline left with fewer than 10 points is a small or rough roof and keeps all its points, unless at least `min_multi_share` (40%) of them come from pulses with several echoes, as leaves give. Then no roof can be seen. If the ground is seen under at least `min_ground_share` (half) of the outline as well, only trees stand there, and `buildings.unobserved` applies: by default there is no building. An outline larger than `only_trees_max_m2` (200 m²), or mapped as something a laser passes through (`see_through`: a greenhouse), keeps all its points instead.
5. What would be left out must look like leaves. A building keeps all its points where fewer than `min_leaf_share` (15%) of those more than 1 m over its solid roof have several echoes: a spire, a cupola. With fewer than 10 points up there, the share is taken of all the points that would go. It is asked of those too where the solid surfaces hold less than half of the building's points: a rough roof.
6. Where no roof can be seen and the outline stays, the height is the mapped one, else the default (6 m), but never more than the surface model shows over the building (if that is more than 1.5 m above the ground): it can't stand higher than the trees that hide it. A default height is no longer lent to neighbours that no survey covers.
7. The ground goes where leaves were left out. Roofer cuts an outline where it finds ground points and no building points, so a tree over a corner took that corner off the house. Inside an outline, the ground points in each 1 m cell with points left out are therefore not given to roofer, which then carries the nearest roof face on to the outline. Ground outside the outlines isn't touched, and the terrain doesn't read this file. It sometimes carries on a steep face instead, up into the air or down to the ground. So where faces that reach more than `max_beyond_m` (2 m) above the highest or below the lowest roof point (P1) cover more than `max_beyond_share` (2%) of the outline, the building is made again with its ground, and the model with less of such faces stays (`ground_kept` in the QA).

roofer, the plain blocks and the checks all work on the points that are kept. `buildings_qa.json` counts them under `solid_roofs`.

**The evidence** (real builds, the rule being the only change):

| | Burlington | Catalina Foothills | Tucson |
|---|---|---|---|
| Buildings | 1,424 → 1,407 | 1,966 → 1,965 | 3,976 → 3,940 |
| Points left out | 227,458 of 2,900,020 | 1,097,437 of 11,417,188 | 2,087,262 of 17,641,446 |
| Lower by more than 1 / 3 / 10 m | 151 / 121 / 34 | 457 / 198 / 6 | 815 / 377 / 20 |
| Higher by more than 1 m | 8 | 5 | 11 |
| Taller than 12 m, before and after | 101 → 14 | 33 → 9 | 222 → 135 |
| Left out: only trees | 17 (up to 124 m²) | 1 (up to 18 m²) | 36 (up to 164 m²) |

What step 7 changes, in the same three builds (buildings with a roof):

| | Burlington | Catalina Foothills | Tucson |
|---|---|---|---|
| More than 10% of the roof lost, without step 7 and with it | 63 → 15 | 112 → 19 | 412 → 84 |
| More than 25% lost | 10 → 3 | 18 → 5 | 80 → 12 |
| Faces more than 2 m off the roof points over more than 2% of the outline | 24 → 12 | 40 → 13 | 57 → 22 |
| Made again with the ground | 30 | 31 | 68 |

- **The buildings left out** at Burlington were each looked at on the aerial photo: trees, road or a car park. One (`08ad08ca`) has a roof in the photo, but the LiDAR saw the ground in 92% of it.
- **At Tucson** 57 outlines would have been left out at first. All were looked at on the photo. Most are bare ground, parking, a sports court or trees. Nine are greenhouses and one is the open steel frame of a hall (`a1e15876`, 7,927 m²), and a laser passes through both. That is where the exceptions in step 4 come from. The 200 m² lie above the largest outline with only trees at Burlington (170 m²).
- **No tall building was cut.** At Tucson 88 buildings fall below 12 m. All were looked at on the photo and in the LiDAR, with four taller ones: the new height is at the roof, the old one at leaves, palms or a neighbour's wall. 77 of them have a mapped height; the median difference to it falls from 8.9 to 1.9 m (73 closer, 4 further away).
- **Hidden small buildings:** 13 at Tucson have no visible roof. Ten are under taller trees and get the default of 6 m (5.8 to 10.8 m before). For a shed that is still too tall; in most of them the LiDAR shows a small flat roof at about 2 m under the leaves, which register row 65 will use. Two sheds stay as low as the surface model shows: 2.1 m (`5d5c6554`) and 2.7 m (`c7f529ff`). One open canopy, which the laser mostly passes through, goes from 4.9 to 6.0 m (`468be172`).
- **Sites with tree classes don't change:** at Zurich (5,121 buildings) and Kaiapoi every building tile is byte-identical.
- **Why 15%:** 42 raised roofs with a low share were looked at on the photo and in the LiDAR. A spire and a cupola have 0 to 6%, two rough roofs 12 and 13%. From about 17% up nearly all have a tree at the roof's edge. With 45%, trees came back on three houses at Burlington, up to 8 m too high.

**The limits:**
- A flat patch of branches of 4 m² or more counts as a roof. Three houses at Burlington stay too tall (`7d7cfbf1` 18.3 m, `438cc9d9` 17.2 m, `3638925a` 15.2 m), and one outline with only trees stays (`ec756606`, 21.6 m). A rule that dropped every patch with a surface below it was tried and rejected: at Ottawa it lost 26 to 98 real roof parts for 2 to 3 patches of branches.
- A roof part with a share above 15% can be lost: a turret at Catalina loses 1.3 m (`be9514bd`). At Tucson, four large buildings lose roof equipment of 1 to 4 m, and one a lattice mast of about 30 m (`0d8e75bd`).
- Where an outline overlaps a taller neighbour, the neighbour's wall can count as a surface: one building at Tucson rises from 9.8 to 22.8 m (`f3ffb686`), and one that was already too tall goes from 23.5 to 26.3 m (`63ddff56`).
- A face carried on under leaves can end too high. No roof ends more than 2.9 m above its highest point, but 24 buildings are more than 1 m taller than without the rule. Examples are `50d29a65` at Burlington (5.3 to 7.3 m), `7a12005b` at Catalina (4.0 to 5.5 m) and `bae3a837` at Tucson (7.3 to 8.9 m).
- Twenty buildings have more than a quarter less roof than roofer gives without the cut at the ground. All were looked at on the photo. In seven the roof is no smaller than before this change, and in four the outline lies beside the real roof. The clearest real losses are the grandstand at Catalina (`2653cdbc`) and an open shade house at Tucson (`41b2f339`).
- Surveys that do have tree classes leave some branches unclassified too (register row 66). That is a separate change.

## Amendment: trees over single roofs, in a survey with tree classes (1 January 2027)
**The fault** (register row 66, issue #361). A survey with tree classes marks most of a tree, but not every branch. `prepare` gives the unmarked ones inside an outline the building class, and roofer makes them part of the roof. At Franz Josef two roofs of about 5 and 6 m were drawn as towers of 16.9 and 16.0 m.

**The rule** (`buildings/solid.py`, `roofs_under_leaves`; config `buildings.solid_roofs`). After roofer, a building is looked at again when its model is more than `over_m` (2 m) taller than its solid roof, found as in the amendment above. The roof is made again without the points more than 1 m above the solid roof if both hold:
1. **They look like leaves:** at least `min_over_leaf_share` (45%) of them come from pulses with several echoes.
2. **They are next to a tree:** at least `min_near_tree_share` (20%) of them are within `near_tree_m` (2 m) of a point the survey itself marks as vegetation, higher than the roof.

A building under a mapped bridge is left alone here; the deck check has already dealt with it. `buildings_qa.json` lists the buildings under `under_leaves`.

**Why both.** With the first condition alone, chimneys and plant rooms went too: their edges also give several echoes, but no tree stands beside them.

**What it can't change, by design:** a building whose model is less than 2 m above its solid roof. Branches lower than that stay in the roof.

**The evidence** (real builds, the rule being the only change). It changes 15 of 671 buildings at Franz Josef, 3 of 2,628 at Ottawa, 9 of 4,643 at Kaiapoi and none of 2,013 at Basel. All become lower, one at Kaiapoi by only 0.1 m.

| Site | Building | Before, m | After, m |
|---|---|---|---|
| Franz Josef | `ad26a285` | 16.9 | 5.0 |
| Franz Josef | `ed1d9659` | 16.0 | 6.3 |
| Franz Josef | `b13f3bbd` | 11.3 | 3.6 |
| Franz Josef | `ec234e99` | 11.8 | 6.3 |
| Franz Josef | `7a8d72d6` | 10.5 | 5.4 |
| Franz Josef | `7e21bafc` | 7.4 | 2.5 |
| Franz Josef | `a5dee43d` | 7.4 | 2.7 |
| Franz Josef | `ee73f304` | 8.7 | 4.3 |
| Franz Josef | `124b89c9` | 10.3 | 6.7 |
| Franz Josef | `e775c402` | 6.1 | 3.1 |
| Franz Josef | `b2014d98` | 7.3 | 4.4 |
| Franz Josef | `8a16b3e4` | 5.8 | 2.8 |
| Franz Josef | `780232ba` | 6.0 | 3.1 |
| Franz Josef | `e44a721f` | 6.7 | 3.9 |
| Franz Josef | `8dc21e08` | 6.7 | 4.7 |
| Ottawa | `55b89337` | 15.5 | 3.7 |
| Ottawa | `fece198a` | 12.9 | 6.5 |
| Ottawa | `ce68760b` | 13.2 | 9.2 |
| Kaiapoi | `9b5694d0` | 9.4 | 3.8 |
| Kaiapoi | `e0356c11` | 8.5 | 3.0 |
| Kaiapoi | `6f24c5cf` | 8.3 | 3.0 |
| Kaiapoi | `34547a71` | 7.7 | 3.0 |
| Kaiapoi | `e305c8a2` | 8.7 | 4.6 |
| Kaiapoi | `8642e3de` | 7.2 | 3.4 |
| Kaiapoi | `ed1fea7e` | 7.3 | 4.7 |
| Kaiapoi | `4cc46624` | 5.2 | 3.0 |
| Kaiapoi | `3bfc725c` | 5.3 | 5.2 |

Each was looked at on the aerial photo and in the LiDAR.

**The limits:**
- A tree that the survey doesn't mark at all isn't recognised.

## Amendment: small buildings under trees (2 January 2027)
**The fault** (register row 65, issue #361). A shed under a tree often has no point of the building class, so roofer makes no roof and the height came from the DSM. The DSM shows the top of the tree: a shed of 11 m² at Kaiapoi was drawn 11.0 m tall. In a survey without tree classes the height was the default of 6 m.

**The rule** (`buildings/solid.py`, `under_trees`; `hidden_heights` in the stage; config `buildings.under_trees`). It looks at buildings without a roof from roofer, with too few building points, and with trees over at least `min_tree_share` (half) of the outline. Where the survey has no tree classes, it looks at those in which `solid_roofs` found no roof. Buildings under a mapped bridge are left out.
1. **The roof under the leaves.** A laser pulse that gets through the leaves ends on the roof, so the last echoes are searched for a solid surface, as in the amendments above but from `min_area_m2` (2 m²). The lowest such surface gives the height if it covers at least `min_roof_share` (20%) of the outline. `height_source` is `lidar_percentile`, and `reconstruction_method` says that the roof was seen under trees.
2. **No roof seen:** the mapped height or storeys count, and without those a default. For an outline under `small_m2` (50 m²) that is `small_height_m` (3 m), else 6 m.
3. **Never above the trees.** A height from step 2 is never more than the DSM shows over the building.

`buildings_qa.json` counts the buildings under `under_trees`, by the source of the height.

**Why 3 m for small buildings:** where the survey sees them, buildings of under 10, 10 to 20, 20 to 30 and 30 to 50 m² have median heights of 2.6 to 4.6 m at all eight sites measured (groups of at least five buildings).

**The evidence** (builds to the buildings stage, the rule being the only change):

| | Kaiapoi | Basel | Tucson | Catalina Foothills | Burlington |
|---|---|---|---|---|---|
| Buildings | 4,643 | 2,013 | 3,940 | 1,965 | 1,407 |
| Hidden under trees | 107 | 22 | 12 | 2 | 0 |
| Roof found under the leaves | 81 | 9 | 12 | 1 | – |
| Median height of those, before and after | 2.4 → 2.3 m | 5.6 → 3.1 m | 6.0 → 2.6 m | 6.0 → 3.3 m | – |
| Tallest of those, before and after | 11.0 → 4.7 m | 15.5 → 6.1 m | 6.0 → 3.5 m | 6.0 → 3.3 m | – |
| Lower by more than 1 m | 13 | 15 | 10 | 1 | 0 |

- **Nothing else changes** at Kaiapoi, Tucson, Catalina and Burlington. At Basel, 68 buildings outside the survey change by up to 1.1 m, because their height is the median of the buildings around them.
- **Two hidden sheds at Kaiapoi rise** by 0.6 and 0.8 m (`6ca648fe` and `9f68f1fe`).

**The limits:**
- A roof that no pulse reaches stays unknown: 26 buildings at Kaiapoi and 13 at Basel have a default height.
- A flat layer of branches low in a tree can count as the roof.
- Something else with a flat top, from 1.5 m up, can count as the roof too. Of the twelve lowest finds at Kaiapoi (1.7 to 2.1 m), at least eight are sheds on the aerial photo; in two outlines it shows a car or yard clutter (`454c98db`, `a44c9b75`). A limit of 2 m would lose real sheds.
