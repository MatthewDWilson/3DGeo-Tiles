# ADR 0040: Zurich PoC from swisstopo (Europe plan E2 and E3)

- **Status:** accepted. The human approved the tile names on dev PR 48 and chose terrain QA option B on dev issue 49 (review dev issue 50, 2026-12-12). The human asked for it on dev issue 31 (2026-12-12): "Zurich: go ahead with the first PoC for Zurich. Mostly that should just be changing where the data come from, plus a JSON style profile for Switzerland."
- **Date:** 2026-12-13
- **Builds on:** ADR 0039 (region profiles, E0 spikes), `docs/history/EUROPE-PLAN.md`.

## Decisions

1. **AOI:** `aois/zurich-central.geojson`, 8.530–8.560 E, 47.362–47.382 N, 5.04 km² (the POC size): the Altstadt on both banks of the Limmat, the lake edge at Bellevue, and ETH and the university on the hill.
2. **Region `ch`** (`config/regions/ch.yml`): EPSG:2056 (LV95) with LN02 heights (EPSG:5728) and `ch_swisstopo_chgeo2004_ETRS89_LN02.tif`; separation range 46.8–47.8 m (47.218 m at the check point).
3. **Grid `ch-lv95-q`** (`config/tiling/ch-lv95-quadtree.yml`): the NZ levels (2048–256 m) in LV95 metres, origin (0, 0). Tile IDs `ch-lv95-q/<level>/<ix>/<iy>` (plan §5.2 amended; prefix rule approved in principle on dev PR 30).
4. **`stac_api` adapter:** `GET /search` with the collection and the AOI-plus-halo box, following `next` links; one item per 1 km tile (the latest year, or the latest up to `max_year`); one asset per item by `asset_regex`; checksums from `checksum:multihash`; coverage from the kept items' geometries.
5. **Sources (one epoch, all nine tiles):**

   | Role | Product | Year | Notes |
   |---|---|---|---|
   | LiDAR | swissSURFACE3D | 2024 | COPC LAZ, LAS 1.4, 25.5 pts/m² (spike: tile 2683-1247); no vertical CRS in the header, so `assign_crs` sets EPSG:2056+5728 |
   | DEM | swissALTI3D 0.5 m | 2026 | resampled to the 1 m processing grid |
   | DSM | swissSURFACE3D Raster 0.5 m | 2024 | QA and evidence |
   | Imagery | SWISSIMAGE 10 cm | 2025 | COGs, window-read; leaf-off |
   | Buildings, roads, water, land, infrastructure | Overture 2026-11-18.0 | | as in NZ |

   The plan expected only the 2018 LAS product (12.9 pts/m², zipped LAS 1.2) in Zurich. The 2024 COPC product now covers the AOI, so it is used; zipped LAS still works (unzipped per tile in `prepare`).
6. **Licence:** swisstopo OGD terms (ADR 0039): free use, redistribution and derivatives; each source credits "© swisstopo" in `ATTRIBUTION.md` and the viewer.
7. **Style `switzerland@0.1.0`** (provisional), calibrated with `style-calibrate` over the AOI (6,471 features):
   - **measured:** roof fallback palette, road surfaces;
   - **set by hand** (listed in `evidence.not_observed`): tree crowns (the 2025 photo is leaf-off, so crowns measured brown-grey; the default's greens are kept), water (two of five held-out crops hit banks or roofs), facade palettes (Swiss plaster: off-whites, creams, ochres, pale greys), and boundary weights (more hedges and low walls, fewer paling fences).
8. **Fixes found by the first non-NZ build:**
   - `HttpClient` passed `params={}` to httpx, which replaces a URL's own query: STAC search filters were dropped. Parameters are now merged into the URL.
   - The companion check built tile IDs with a fixed `nztm-q` prefix; it now reads the grid ID from the manifest.
   - `multihash_to_sha256` lower-cases the hex (swisstopo writes upper case).
   - Terrain rows always said `source_provider: "linz"`; it now comes from the DEM source (terrain algorithm 5, so NZ terrain fingerprints change once).
   - The viewer tests used NZTM and the NZ geoid whatever the product; they now set the region from the product's lock and read the grid ID from its manifest. Zurich has its own viewpoints (`viewer/viewpoints/zurich-central.json`, proposed).

## Terrain QA (decided: option B, dev issue 49)

The terrain stage's L3 mesh against the LiDAR ground points: **RMSE 0.195 m against the 0.15 m threshold**; bias 0.0003 m, median 0.034 m, p95 0.20 m (threshold 0.35 m), p99 0.65 m. Publication is blocked, as it should be.

- **Attempt 1:** 0.5 m DEM and 513-node cells: RMSE 0.158 m, p95 0.13 m; L3 triangles 1.23 M → 2.24 M, L3 GLBs 32 → 39 MB.
- **Attempt 2:** as 1, plus a 0.08 m L3 mesh error: RMSE 0.154 m, p95 0.09 m; 3.79 M triangles, 50 MB.
- **Cause:** the worst cell stays at about 0.69 m in all three runs, so it is not mesh resolution. In it, 1.2% of the class-2 points lie more than 1 m from the DEM, clustered on built ground: a raised plaza with an oval opening (LiDAR ground 7.7 m above the DEM) and stepped Altstadt terraces. swissSURFACE3D classes these surfaces as ground, while swissALTI3D, an edited bare-earth model, puts the terrain elsewhere. The two swisstopo products disagree there; the pipeline reproduces the DEM correctly.
- Under CLAUDE.md this went to the human (dev issue 49). **Decision (option B):** measure RMSE and p95 over points within 1 m of the mesh, and add a separate limit on the share of points beyond 1 m, after re-measuring the NZ products. That change has its own ADR and PR; until then the Zurich product stays unpublished.

## Results (central Zurich, Swiss style, unpublished)

- **Build:** all stages, 1,406 s for the first build (prepare 645 s, buildings 470 s, terrain 127 s).
- **Validator:** 0 errors, 0 warnings, 6 infos. **Integrity and companion join:** pass (37,364 features).
- **Features:** 4,976 buildings (4,672 LoD2.2, 87 LoD1.2, 217 LoD1), 15,223 trees, 71 canopy areas, 6,536 roads, 437 rail, 34 water, 10,087 barriers. Size 140 MB.
- **Buildings QA:** roof against DSM p90 0.86 m (Kaiapoi about 0.24 m): Altstadt roofs are complex and steep.
- **Screenshots, inspected** (`docs/evidence/europe/zurich/zurich-views.jpg`): the Limmat and its bridges through the old town; the Grossmünster's twin towers above dense pitched roofs; the domed main building on the hill with trees on the slopes; the Bellevue lake edge with the Quaibrücke; an old-town lane with hedges. Weaknesses: roofs render grey-lilac where the old town has brown-red clay tiles (the measured spring photo is shadowed), and the manifest's anchor fields keep their NZ names (`nztm`, `H_nzvd2016`), a §5.4 naming question.

## Known limitations of the input data (the human, dev PR 48)

- **Roof colours:** the measured roof palette comes from SWISSIMAGE 2025, flown in early spring with long shadows, so old-town clay roofs render grey-lilac. Measuring each roof from the photo is the next step where feasible; the shadows remain a limitation of the source.
- **Absolute heights:** PROJ's CHGeo2004 grid and swisstopo's REFRAME differ by 0.08–0.22 m in Zurich (0.63 m at the Bern origin). Fine for visual use; a limitation for survey-grade use.

## Not done in this PoC

- **swissBUILDINGS3D** (official LoD2+): buildings come from Overture footprints and roofer, as in NZ. The human asked (dev PR 48) for building sources as a pipeline option, with official 3D buildings taking priority and OSM buildings they lack still included; that comes next, with Luxembourg (dev issue 51).
