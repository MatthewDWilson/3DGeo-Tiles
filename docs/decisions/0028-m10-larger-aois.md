# ADR 0028: Larger AOIs: Christchurch central and Auckland central, and partitioning

- **Status:** accepted. Partitioning step 3 is proposed, not needed yet.
- **Date:** 2026-12-11
- **Context:** M10 item 9, "a second and a larger AOI". Kaiapoi (5.2 km²) is the POC. Christchurch central is the first step up: 20 km², 3.8 times the POC, with a dense CBD. Auckland central is the larger step: 48 km², 9.1 times the POC, with hills, volcanic cones and motorways in cuttings.

## Decisions

1. **AOI.** `aois/christchurch-central.geojson` is a 5 km × 4 km NZTM box (x 1,568,100–1,573,100, y 5,178,100–5,182,100) over the central city, Hagley Park and the inner suburbs. Its `aoi_id` is `christchurch-central`.

2. **Sources: one epoch, no keys.** The profile `config/sources/profiles/nz-christchurch.yml` takes:
   - **LiDAR:** OpenTopography `NZ20_Canterbury` (2020–21, CC BY 4.0, DOI 10.5069/G9KD1W3T);
   - **DEM and DSM:** LINZ `christchurch_2020-2021`, 1 m;
   - **Imagery:** LINZ `christchurch_2020-2021_0.075m`, from the same summer;
   - **Features and geoid:** Overture buildings, transportation and water, and NZGeoid2016, as for the POC.

   The sources check reports 100% coverage: 83 LiDAR tiles and 299 imagery sheets.

3. **The lock follows the profile's AOI.** `build` used to take its default lock from `pipeline.yml`'s `aoi_id`, which is the POC's. It now takes it from the source profile.

4. **Each LiDAR tile gets only its own footprints.** PDAL's `filters.overlay` tests every point against every polygon.
   - **Problem:** with Christchurch's 24,661 footprints against Kaiapoi's 5,036, the first 37 prepare steps took about 8 h.
   - **Fix:** `prepare/lidar.py` now reads, for each tile, the footprints that meet the tile's bounds (a bbox read of the FlatGeobuf), writes them next to the tile and points the overlay at that subset.
   - **Check:** on a tile the old code had finished, the classes and HAG are identical on all 3,897,380 shared points.
   - **Result:** the remaining 47 steps took 157 s.

5. **The roofer batch timeout grows with the largest footprint.** The old limit was 300 s plus 2 s per building.
   - **Problem:** a CBD batch of 164 buildings timed out after 628 s. Its largest footprint, 33,738 m², took 574 s alone; the other 163 took 28 s together.
   - **Fix:** the limit gains 0.03 s per m² of the batch's largest footprint. A batch of ordinary houses gets the same limit as before.

6. **LiDAR runs in PDAL streaming mode** (step 1 of the plan below; prepare algorithm 2).
   - **How:** the pipeline is streamable, so `reclassify_tile` iterates over 1-million-point chunks and adds up the statistics as it goes, instead of holding the whole tile.
   - **Check, on the largest Christchurch tile (23.3 M points):**
     - the peak falls from 3,560 MB to 405 MB in about the same time;
     - the statistics are identical (2,158,815 points reclassified in both);
     - the points are identical, but in source order: the non-streaming overlay reordered them. The output bytes therefore change, hence the version bump.

7. **Drape interpolation survives an invalid triangulation.** matplotlib's TriFinder rejected one Christchurch road's draped triangulation with "Triangulation is invalid": it had overlapping or degenerate triangles.
   - **Fix:** in that case only, each point takes the lowest-numbered non-degenerate triangle that contains it, found with an STRtree, and is interpolated barycentrically.
   - **Effect elsewhere:** valid triangulations take the old path, so their output is unchanged.

8. **Auckland.** `aois/auckland-central.geojson` is an 8 km × 6 km NZTM box (x 1,753,000–1,761,000, y 5,915,000–5,921,000): the CBD, the Domain, Newmarket, Ponsonby and Maungawhau / Mt Eden. Its profile is `nz-auckland`:
   - **LiDAR:** OpenTopography `NZ24_Auckland` (Part 1, April to June 2024, CC BY 4.0, DOI 10.5069/G9HH6H8T), 180 tiles, 1.06 G points;
   - **DEM and DSM:** LINZ `auckland-part-1_2024`, 1 m;
   - **Imagery:** LINZ `auckland_2024_0.075m`;
   - **Coverage:** 100% for each source, with no keys. The citation was taken from the OpenTopography catalogue API.

9. **Two more fixes that only Auckland exposed.**
   - **GEOS triangulation:** GEOS's constrained Delaunay raised "Unable to find a convex corner" on one road piece. The vectorised call is kept; when it fails, the pieces are triangulated one by one, and a piece that still fails is snapped to 1 mm and repaired.
   - **Clearance (transport algorithm 5):** motorways in cuttings at the Central Motorway Junction left 139 of 27.9 M clearance samples under 0.05 m (down to −0.24 m), and the QA blocked publishing. The terrain rises steeply inside road triangles, between the centroid and edge-midpoint probes of the lift pass. The lift pass now also probes the 0.5 m clearance grid, so the stage and the QA measure the same points. Transport time rose from 124 to 133 s.

10. **The §5.8 budgets scale with the AOI's area.** The plan set them "for the full AOI", which was the 5.28 km² POC.
    - **Scaled by the area ratio:** wall time, working disk and product size grow with the area.
    - **Fixed:** peak RSS (per process) and the per-GLB limits do not.
    - **Result:** without this, Auckland's 1.66 GB product would "fail" a 1.5 GB budget set for an area a ninth of its size.

11. **Viewpoints per AOI** (viewer only). `viewer/viewpoints/<aoi_id>.json` is used when the product manifest's `aoi_id` is listed in `viewer/viewpoints/index.json`; otherwise the POC's `viewer/viewpoints.json` is used. The screenshot test makes the same choice and centres its context views on the AOI.
    - **Christchurch:** 6 viewpoints.
    - **Auckland:** 7 viewpoints.
    - **Status:** both sets are proposed by the agent and wait for the human's review, as Kaiapoi's did at R2.

## Evidence

Final products on the merged code (facades dev PR 28, coarse terrain lowered under roads dev PR 29, transport algorithm 5): Christchurch `9ab8935e1492bb36`, Auckland `fb1b0860ab173974`.

| | Kaiapoi POC | Christchurch central | Auckland central |
|---|---|---|---|
| Area | 5.28 km² | 20 km² (3.8×) | 48 km² (9.1×) |
| LiDAR assets in the lock | 25 | 85 | 180 tiles (1.06 G points) |
| Features | – | 104,139 | 296,331 |
| Buildings (LoD2.2 / LoD1.2 / LoD1) | 4,647 | 22,209 (21,053 / 38 / 1,118) | 52,510 (48,921 / 652 / 2,937) |
| Roads; bridge decks | 1,120; 26 | 9,409; 162 | 20,066; 604 |
| Trees; canopy patches | – | 70,946; 1,295 | 219,708; 2,132 |
| Facade groups | other 4,639, residential 6, commercial 2 | other 18,446, residential 2,963, commercial 779, industrial 21 | – |
| Product | 165 MB | 657 MB, 1,338 GLBs | 1,659 MB, 2,981 GLBs |
| Largest GLB (terrain leaf) | – | 1.35 MB (1.21 MB) | 1.46 MB (1.20 MB) |
| Validator / QA | 0 errors / pass | 0 errors / pass | 0 errors / pass |

**Stage times (s)**, full builds from cached sources. Whole-machine peak RAM, sampled every 30 s, is in brackets.

| Stage | Christchurch | Auckland |
|---|---|---|
| prepare (streaming) | 754 (9.8 GB) | 945 (10.0 GB) |
| features | 3 | 8 |
| terrain | 78 | 136 (15.9 GB) |
| buildings (roofer) | 1,012 (97 batches; 19.5 GB) | 1,236 (210 batches; 15.2 GB) |
| transport | 52 | 133 (11.1 GB) |
| water | 45 | 143 (10.5 GB) |
| vegetation | 73 | 156 (17.9 GB) |
| **Total** | **about 2,020 s (34 min)** | **about 2,760 s (46 min)** |

**Budgets (§5.8, scaled by area; decision 10):** all pass for both.
- **Peak RSS of the build process:** 6.6 GB (Christchurch) and 9.3 GB (Auckland), against 16 GB, which is not scaled.
- **Working disk:** 9.9 and 19.2 GB. Both are under the POC's unscaled 30 GB.
- **Product:** 657 MB and 1,659 MB, against scaled limits of 5.7 and 13.6 GB.

So at 9 times the POC's area, nothing comes near a limit. The machine never went above 20 of its 35 GB. **Partitioning step 3 is not needed at this size** (see below).

**Quality:**

| | Christchurch | Auckland |
|---|---|---|
| Terrain against LiDAR ground (RMSE) | 0.056 m | 0.082 m |
| Roofs against DSM (median \|Δ\|) | 0.158 m | 0.034 m |
| LoD2.2 share | 0.969 | 0.965 |
| Road clearance (min; share low) | 0.150 m; 0 | 0.141 m; 0 |

**Coarse terrain (ADR 0030) at these AOIs:**

| Median measured error | Christchurch | Auckland |
|---|---|---|
| L2 | 0.92 → 1.34 m | 1.18 → 1.67 m |
| L1 | 2.25 → 3.31 m | 2.84 → 4.25 m |

The largest lowering per level equals the coarse mesh's largest existing deviation: 6.2 m at L2 in Auckland, by a cutting.

**Determinism:** Christchurch's transport, water and vegetation were rebuilt, and 982 non-building GLBs were byte-identical. Auckland's three stages were rebuilt the same way: 1,133 GLBs (212 transport, 187 water, 734 vegetation) were byte-identical, and the product ID `fb1b0860ab173974` was reproduced.

**Viewer suite:** 13 of 13 tests pass on each final product.
- **Auckland, first run:** two tests failed because of assumptions that only held at Kaiapoi.
  - **Anchor test:** it expected a geoid separation of 11.9–12.5 m. Auckland's is 34.4 m. The test now compares the value with an independent PROJ lookup.
  - **Crack views:** they put the camera at heights measured from the anchor. The anchor is at H = 0, so the camera was underground where the land is high: 94 m against 111 m of ground. The views are now measured from the ground at the anchor.
  - **Result:** both pass on Auckland and on Kaiapoi.

**Screenshots** (inspected):
- **`docs/evidence/m10/christchurch/views.jpg`** (the 6 new viewpoints):
  - the whole AOI with the Avon's loops;
  - the CBD with Te Pae and the towers;
  - Hagley Park with the oval and playing fields;
  - the Avon east of the CBD;
  - Merivale houses among trees;
  - Sydenham's industrial sheds.
- **`docs/evidence/m10/christchurch/facades-before-after.jpg`:** commercial buildings show ribbon glazing. A long industrial shed shows ribbed cladding instead of rows of windows.
- **`docs/evidence/m10/auckland/views.jpg`:**
  - the whole AOI with the harbour edge and Eden Park;
  - the CBD around the Sky Tower;
  - the Domain with the museum and playing fields;
  - Maungawhau / Mt Eden, with its cone and crater clearly modelled;
  - Newmarket with the rail corridor;
  - Ponsonby villas;
  - the Central Motorway Junction with its viaducts and ramps;
  - a context view;
  - a crack view in which magenta appears only above the horizon.

## Plan for larger AOIs (Auckland): partitioning

The human suggested on dev PR 26 partitioning large AOIs more strategically: by L1 cell or by blocks of LiDAR tiles, with bounded memory per worker and output that can be resumed per partition. This is the assessment, for the next large AOI. The Christchurch build was left as it was; Auckland was built with step 1 and measured.

**Today.** The pipeline runs stage by stage over the whole AOI.
- **Already parallel, and resumable per unit:**
  - prepare: one step per LiDAR tile;
  - buildings: one roofer batch per L2 cell;
  - transport and water: one step per L2 cell;
  - terrain: per cell.
- **Still single-process over the whole AOI:**
  - the DEM, DSM and ortho mosaics (the Christchurch ortho is 31,900 × 25,650 px);
  - the footprints file;
  - the assembly of tiles and the companion;
  - QA.
- **Memory:** it follows the size of a LiDAR tile, not of the AOI. A worker reads a whole tile into memory, 3.4 GB for the 22-million-point tiles here, and the 8 workers are fixed in config whatever RAM is free.

**Steps, in order:**
1. **Bounded memory per worker.**
   - **Done here (decision 6):** the LiDAR pipeline runs in PDAL streaming mode, with a peak of about 0.4 GB per worker.
   - **Still to do:** take the worker count from a RAM budget per worker instead of a fixed 8. With streaming, roofer (about 1–2 GB per batch) is the larger consumer.
2. **Rasters per L1 cell: not needed for memory.**
   - **Checked:** the DEM, DSM and ortho mosaics are `gdal.Warp` calls. They write in blocks, with memory bounded by the warp limit and GDAL's block cache, so the peak does not grow with the area.
   - **What it would still give:** resumability. A failed ortho warp restarts from the beginning; for Christchurch that is a few minutes.
   - **Decision:** only worth doing as part of step 3.
3. **The whole pipeline per L1 partition, then one assembly step (the full proposal).**
   - **How it fits:** the tile grid is a quadtree, so the L2 and L3 content of different L1 cells never mixes, and an L1 cell is a natural unit.
   - **What each partition does:** it runs prepare, terrain, buildings, transport, water and vegetation for its cell plus a halo, and writes its tiles and companion rows.
   - **The assembly step:** it writes the L0 and L1 nodes and the root tileset, and merges the companions.
   - **What it needs:**
     - every feature that crosses a partition edge must have one owner. Buildings belong to the partition of their representative point; roads and water are already cut on L2 cells;
     - terrain must meet exactly at partition edges. The cells already align with the grid; a test would check it;
     - the output must not depend on the partitioning. Test: build a small AOI as 1 and as 4 partitions, and compare the bytes.
   - **Benefits:** work and memory are bounded per partition, and a failure costs one partition. Partitions can be resumed or rebuilt alone, and an AOI too large for RAM or disk at once can be built in sequence.

**Result and recommendation.**
- **Auckland measured:** with step 1, Auckland (48 km²) built in about 46 min, with a process peak of 9.3 GB and 19 GB of working disk. Memory and disk do not bind at this size, so **step 3 is deferred**.
- **Revisit when:**
  - an AOI's working disk nears the free disk;
  - a single build is expected to exceed a few hours, so that resuming per partition pays off;
  - the RAM-budget worker count (the rest of step 1) is not enough.
- **Size:** by Auckland's rates, about 0.4 GB of working disk and 1 min of build time per km². A 500 km² city would need about 200 GB and 8 h.

## Limitations

- **Building classes:** Overture classifies few buildings, so the facade groups (ADR 0029) are mostly "other".
- **Viewpoints:** the Christchurch and Auckland viewpoints are the agent's proposal and have not been reviewed by the human.
- **Thin spires:** the Sky Tower is modelled as its shaft. The spire and the pod are too thin, or too far out of the footprint, for LoD2.2 from a footprint.
- **Roofer on large footprints:** the time grows fast with the area. A footprint far larger than 34,000 m², for example a mall or a port shed, may need splitting or an LoD1.2 fallback.
