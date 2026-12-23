# ADR 0080: Franz Josef 10 × 10 km scale test

- **Status:** accepted. A measurement for national planning. The owner asked for it on 19 December 2026 (hub #6): "a 10 x 10 km area centred on Franz Joseph, West Coast … rural/mountainous, so a good test".

## Context
- **Earlier sites** were 5–35 km² and mostly urban.
- **Planning a national build** needs the cost per km² of a large rural, mountainous AOI, and a list of what breaks there.
- **The test site:** a 10 × 10 km square (100.0 km²) in NZTM2000, centred on the NZ Gazetteer point *Franz Josef/Waiau* (name_id 7321, Official, Village: E 1371778.4, N 5192217.3). Terrain runs from 62 m to 1,534 m: the township, the braided Waiho River, farmland and rainforest ranges. The Franz Josef glacier is about 10 km south, outside the square.

## Decisions
1. **New site:**
   - `aois/franz-josef.geojson`, with the square densified to 100 m edges;
   - profile `nz-franz-josef`;
   - viewpoints in `viewer/viewpoints/franz-josef.json`.
2. **Sources:** all written by hand, and each covers 100% of the AOI.

   | Source | Collection |
   |---|---|
   | LiDAR | OpenTopography `NZ20_Westport`, which despite its name is the whole West Coast 2020–2025 survey (DOI 10.5069/G9Z31WV0). 330 tiles, 2.28 billion points |
   | DEM, DSM | LINZ `west-coast_2020-2022` (2020–2024) |
   | Imagery | LINZ West Coast 0.3 m rural (2016–17). The newer 2024–26 0.2 m set covers only 93.4% of the square, below `min_coverage` |
   | Global | Overture, ESA WorldCover, LCZ, CGLS forest type |

   LINZ parcels are skipped because no LINZ key is set.
3. **`http_bulk_tiles` gains `url_field`.** In this collection, 196 of the 330 tiles sit in an `Addendum3/` sub-folder, so `base_url + file_name` does not reach them. With `url_field`, the index's URL column is used. Each URL must lie under `base_url` and end in the tile's name.
4. **The QA report counted the forest twice.** `canopy_surface` features repeat the canopy at each coarser tile level (L1, L2), and "Canopy patch area" summed them all: 130.6 km² in a 100 km² AOI. It now reports:
   - the leaf-level patch area;
   - the canopy-surface area per level.

   Here that is 65.4 km² at L1 and 65.2 km² at L2: about 65% of the AOI is under canopy. Only the report text changes, not any tiles.

## Results
- **Build:** 19 December 2026, 0.16.0, default style, 8 workers, on the development workstation.
- **Product** `00fbadab9a2341eb`: QA **pass**, validator 0 errors, 0 warnings, 6 infos.

**Time, memory and disk**

| | Value | Per km² |
|---|---|---|
| `acquire` | 616 s; peak RSS 2.3 GB | 6.2 s |
| Sources downloaded | 12.0 GB (LiDAR about 11 GB) | 120 MB |
| `build`, wall time | 4,551 s (1 h 16 min; stages 4,394 s) | 45.5 s |
| Peak RSS (one process) | 14.0 GB, in `water`; the budget is 16 GB | — |
| Peak memory, whole machine | 20.7 GB (the baseline was about 2 GB) | — |
| Work folder | 34.3 GB: `prepare` 17.0 GB, `vegetation` 16.5 GB, `terrain` 1.9 GB, `tiles` 1.6 GB | 343 MB |
| Product | 3.18 GB: terrain 1.50 GB, vegetation 1.59 GB | **31.8 MB** |
| Tiles | 4,697 GLBs in 7 tilesets, depth 0–3 (36 / 271 / 1,084 / 3,306) | 47 |
| Features | 1,016,735 (1,013,840 trees, 671 buildings, 271 roads, 28 water) | 10,200 |

**Stage times (s):**

| prepare | features | terrain | transport | water | context | buildings | vegetation | barriers | tiles |
|---|---|---|---|---|---|---|---|---|---|
| 804 | 1 | 1,433 | 24 | 1,121 | 138 | 54 | 808 | 4 | 7 |

**Comparison with earlier sites:**
- Christchurch: 20 km², 561 MB (28 MB/km²), 2,407 s (120 s/km²).
- Northland rural: 35 km², 813 MB (23 MB/km²).

A rural, forested km² costs less time than an urban one, because there are few buildings for roofer. It gives a larger product, because of the trees and the steep terrain.

**Terrain QA:**
- Overall: RMSE within 1 m is 0.098 m; P95 0.171 m; 0.29% of points more than 1 m off the mesh. All pass.
- Worst cells: a few level-3 cells in a steep gully in the south-west have an RMSE of 6–10 m. These are cliffs, where the simplified mesh cuts corners.

**What broke, or nearly broke:**
1. **Finding the data took longer than writing it down.**
   - The gazetteer's search page returned HTTP 500, but its CSV download (`gaz.csv`) worked.
   - The West Coast point cloud is named after Westport.
   - The newest imagery doesn't cover the whole square.
   - Writing the four descriptors took about 20 minutes once the collections were found.
2. **Tiles in sub-folders:** fixed with `url_field` (item 3).
3. **QA double counting:** fixed (item 4).
4. **Memory:** the peak RSS of 14.0 GB in `water` is 86% of the budget. A larger AOI would exceed it. **For a national build, partition into blocks of about 100 km², or tile the water stage's whole-AOI step first.**
   - **Amendment (0.85.0 and 0.90.0, 23 December 2026):** the peak had two causes.
     - `TerrainSampler` kept every leaf mesh it had read, about 20 MB each. It now keeps at most 64 (#121).
     - `interior_samples` made one shapely Point per node of the polygon's whole bounding box. It now tests coordinates in bands (#127).
     - Rebuilt on 0.89.0 code with both fixes, `water` peaks at **4.08 GB** (it was 11.77 GB with only the first) in 1,034 s. Its output is unchanged apart from the version string.
     - A 100 km² block now fits in `water` with room to spare. The other stages were not re-measured.
5. **Steep terrain:** passes overall. The gully cells are the only weak spot.
6. **Not seen here:**
   - LiDAR gaps: the tiles cover 99.997% of the square.
   - Glacier or no-data areas: none inside the square.
   - An OSM area limit: the pipeline uses Overture, not OSM queries.

**Screenshots** (`docs/evidence/franz-josef/`):
- `overview`: from the north-west, the forested ranges, farmland and the grey braided Waiho bed;
- `township`: buildings, streets and trees;
- `river`: the State Highway 6 bridge over the Waiho;
- `ranges`: up to 1,534 m.

**Limitation seen:** the braided channels are drawn as narrow ribbons of even width, following Overture's river lines, across the bare gravel bed. They don't follow the shape of the real channels.

## Consequences
- **A national run at the measured rate:** NZ is about 268,000 km², of which the LiDAR covers most.

  | | Measured here | Urban rate (Christchurch) |
  |---|---|---|
  | Time on one workstation | about 140 days (45 s/km²) | about 1 year (120 s/km²) |
  | Products | about 8.5 TB | |
  | Sources | about 32 TB, unless deleted after each block | |
  | Work space | transient: about 34 GB per 100 km² block | |

  So a national build needs either many machines or a lighter rural profile, for example canopy surfaces instead of individual trees outside settlements.
- **Partitioning** is open3d-geo's country scan. These numbers are its input, sent to the hub.
