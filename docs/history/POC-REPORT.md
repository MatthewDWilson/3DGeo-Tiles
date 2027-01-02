# 3DGeo-Tiles proof of concept: Kaiapoi

> **History.** The proof of concept as delivered on 10 December 2026. For today's products, see [PRODUCTS.md](../PRODUCTS.md).

- **Status:** ready for the human visual sign-off (review checkpoint **R4**).
- **Date:** 2026-12-10
- **Product:** `2dc5db84fc596a27` (`build/kaiapoi-poc/latest.json`).

This report covers plan §7 M9: the POC acceptance and design §16.5. The full QA report for the product is `docs/evidence/m9/qa-report.md`. The product directory holds the JSON version, `qa/qa-report.json`.

## What was built
- **Area:** a 3D Tiles 1.1 product for the exact `aoi.geojson` boundary (Kaiapoi, Waimakariri District, 5.28 km²).
- **Sources:** built only from open sources:
  - OpenTopography / LINZ Canterbury 2020–2025 LiDAR;
  - LINZ 1 m DEM and DSM;
  - Waimakariri 2025 0.04 m aerial photos;
  - Overture Maps 2026-11-18.0.

| Layer | Content | Features | Tiles | GLB total |
|---|---|---|---|---|
| terrain | L0–L3 quadtree, orthophoto-textured, measured geometricError, skirts, exact AOI clip | – | 148 | 99.3 MB |
| buildings | LoD2.2 from roofer (LiDAR), LoD1 fallback; observed roof colours | 4,647 | 94 | 45.4 MB |
| transport | flat-capped road surfaces draped on the terrain, by class | 1,087 roads | 29 | 16.7 MB |
| water | level surfaces from LiDAR class 9 or DEM P5, translucent | 10 polygons | 14 | 3.2 MB |
| vegetation | trees from the canopy height model (3 archetypes) plus canopy patches | 16,956 trees, 300 patches | 98 | 36.0 MB |

- **Companion layer:** `metadata/features.parquet` (GeoParquet, EPSG:2193) holds 23,000 rows, one per feature ID. `metadata/FIELDS.md` documents its 47 columns.
- **Viewer:** a CesiumJS viewer (`3dgeo-tiles serve build/kaiapoi-poc`) with picking, layer toggles, viewpoints and attribution.

## How to reproduce
```bash
pixi run 3dgeo-tiles acquire --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml
pixi run 3dgeo-tiles build --aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml \
    --style styles/default.json --output build/
pixi run 3dgeo-tiles serve build/kaiapoi-poc        # http://127.0.0.1:8080/
```
To repeat a build exactly, pass `--lock <source_lock.json>` to both commands. Every product ships a copy of its lock as `source_lock.json`. No API keys are needed.

## Acceptance (plan §7 M9)

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | `acquire` and `build` succeed from a clean machine state and are repeatable from `--lock` | **Met.** Two fresh data dirs: run 1 resolved with no lock (acquire 95 s, build 347 s). Run 2 used `acquire --lock` (80 s) and `build --lock` (342 s). Both published product `2dc5db84fc596a27` with identical stage fingerprints. | ADR 0019 item 6; STATUS M9 |
| 2 | Validator: 0 errors; every URI resolves; every GLB parses | **Met.** 0 errors, 0 warnings, 5 infos. 6 tilesets and 383 GLBs: 0 missing URIs, 0 unreadable. | `qa/validator-report.json`, QA "Integrity" |
| 3 | Playwright: load, no console errors, picks on buildings, roads, trees and water; screenshots reviewed | **Met.** 12/12 on the full product (15 min 53 s). 37 screenshots reviewed (see below). | `docs/evidence/m9/poc-views.jpg` |
| 4 | Exact AOI boundary; vertical chain; terrain and building thresholds | **Met.** Details below the table. | QA "Thresholds" |
| 5 | Companion GeoParquet joins 1:1 with tile metadata and keeps source properties and provenance | **Met.** 23,000 IDs in tiles = 23,000 in the companion, both ways; 0 `tile_ids` mismatches. `source_properties` (original Overture record), `source_release`, `licence_refs`, `reconstruction_params`, `algorithm_version`, `style_profile`, `style_seed` and `style_choices` are present. | QA "Join", `metadata/FIELDS.md` |
| 6 | Attribution complete for every source in the lock | **Met.** All 8 sources in `ATTRIBUTION.md` and `attribution.json`; the viewer shows them. | QA "Attribution" |
| 7 | Budgets (§5.8) met, or exceptions documented | **Met.** Details below the table. | QA "Thresholds" |
| 8 | `docs/POC-REPORT.md` | This file. **The visual sign-off is the human's (R4).** | – |

**Criterion 4 in detail:**
- **AOI area:** the terrain plan area of every level matches the AOI within 0.079% (limit 0.5%). The 0.079% is the NZTM scale factor at Kaiapoi.
- **Vertical chain:** the geoid guard passes. At the anchor, |(h − H_dem) − N| = 0.064 m.
- **Terrain against LiDAR ground** (15.2 M points): RMSE 0.060 m (limit 0.15) and P95 0.123 m (limit 0.35).
- **Buildings:** LoD2.2 share 98.1% (limit 80%); median |roof − DSM| 0.048 m (limit 0.5).

**Criterion 7 in detail:**

| Budget | Limit | Measured |
|---|---|---|
| Wall time | 2 h | 5 min 37 s |
| Peak RSS | 16 GB | 3.3 GB |
| Working disk | 30 GB | 0.97 GB |
| Product | 1.5 GB | 206 MB |
| Largest GLB | 8 MB | 4.9 MB |
| Largest terrain leaf | 12 MB | 1.3 MB |

### Other numbers
- **Buildings:**
  - Height is observed for 100% of buildings: 4,408 from the roofer LiDAR fit, 112 from LiDAR percentiles and 127 from the DSM.
  - Roofs: 94.8% LoD2.2 (4,407); fallbacks are 239 LoD1 and 1 LoD1.2.
  - Roof colour comes from the orthophoto for 99.8% of buildings.
  - 138 footprints with no building in the LiDAR are dropped, as decided at R3 (dev issue 11).
- **Roads:**
  - 1,087 roads (408 named) covering 577,248 m², with no overlap.
  - Every clearance sample sits at least 0.048 m above the rendered terrain; P01 is 0.15 m.
  - Skipped: 33 segments at non-ground levels (30 at level 1, 3 at level −1) and 1 rail segment.
- **Water:**
  - 10 polygons covering 191,252 m².
  - Level from LiDAR class 9 for 3 of them, from DEM P5 for 7.
  - 14 Overture water lines (1,058 m, mostly drains) have no polygon to cover them.
- **Vegetation:**
  - 16,956 trees: median height 7.5 m, P95 18.4 m.
  - Archetypes: 10,550 broadleaf, 3,721 conifer and 2,685 columnar.
  - 300 canopy patches covering 4,234 m².
- **Fallbacks:** 248 features in total; the top reasons are listed in the QA report.
- **Determinism:**
  - Terrain, transport, water and vegetation GLBs are byte-identical across two clean builds.
  - Buildings keep the same IDs. 1 building changed LoD, and 8 roof heights differ by up to 0.215 m, because roofer 1.0.0 is not bit-reproducible (ADR 0016 item 7, accepted at R3).

## Screenshots
`docs/evidence/m9/poc-views.jpg` holds 12 of the 37 frames from the final viewer run. The full set is under `~/3dgeo-data/screens/m9` on the development workstation.
- **Overview and district views:** the whole AOI is textured, with LOD2 roofs, road network, river and trees aligned to the orthophoto.
- **Town centre (Williams St):**
  - commercial blocks with observed roof colours;
  - roads draped on the terrain;
  - riverbank trees;
  - the translucent Kaiapoi River.
- **Street level:**
  - roads lie flat on the terrain with no z-fighting;
  - trees have trunks;
  - facades use the default profile's light, neutral palette.
- **Water close-up:** a matte surface (roughness 0.35) that meets the bank.
- **Building base close-ups:** the four most-lowered buildings, on sloping sites. Their walls meet the ground with no visible gap.

## Known limitations
1. **Bridges and tunnels:** non-ground road levels (bridges, tunnels) are skipped, so there are no bridge decks (ADR 0017).
   - **Correction (M10, ADR 0020):** this understated the gap. Overture puts `level` and `is_bridge` on a *range* of a segment, and M7 skipped the whole segment. So 33 road segments were missing in full, not only their bridge spans; Revells Road, for example, is 2.7 km with a 14 m bridge. M10 builds them again, with bridge decks.
2. **Water against the terrain:** where the terrain rises above the water level (35% of the area, mostly DEM-P5 polygons), the water surface follows the terrain 0.05 m above it (ADR 0017).
3. **Unlevelled water:** 7 of 10 water levels come from DEM P5 because the polygons hold fewer than 20 LiDAR class-9 points.
4. **Generated appearance:** facades, tree crowns and fallback roofs come from the style profile and are flagged `synthetic_appearance = 1`. The default profile is generic; a Canterbury profile would need the evidence sample from design §16.5.
5. **Capture dates:** tree positions and heights reflect the LiDAR capture (2020–2025), while the imagery is from 2025. Felled or planted trees will mismatch.
6. **Building tiles:** empty intermediate nodes are collapsed, so there is no geometricError refinement between L1 and L3. This is a CesiumJS workaround (ADR 0016 item 13, accepted at R3). *M10 update:* Giro3D renders both the collapsed and the strict tree correctly, so the collapse is kept (ADR 0025).
7. **Building reproducibility:** buildings are not bit-reproducible (roofer 1.0.0); compare them within tolerance.
8. **Water lines:** water lines (drains and ditches) are not meshed; only polygons are.

## Recommended next steps (M10 candidates, to prioritise with the human)
1. **Bridges:** decks from Overture `level = 1` segments, using the LiDAR deck surface.
2. **Water lines:** narrow channel surfaces from water lines plus the class-9 points outside polygons (1.4%).
3. **Regional style:** a Canterbury style profile with an evidence sample and a held-out visual comparison (design §16.5).
4. **Building LOD:** ~~check the empty-node behaviour in Giro3D~~ done in M10 (ADR 0025): the collapse stays.
5. **Scale test:** a second, larger AOI to check the budgets at scale.
6. **Geometry size:** meshopt or Draco compression in our own GLB writer (not gltfpack, plan C13–C16), with a validator and viewer check, to shrink the product (206 MB).
