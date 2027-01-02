# ADR 0065: the us-utm12 region and the Tucson sources

- **Status:** accepted (Phase 2 plan, step 3, F1; the sites were approved in Decisions batch 1, P2-3, and the step started after P2-R1 and P2-R2 were approved). The agent's design choices; no change to the output contract.
- **Date:** 17 December 2026.

## Context
The plan's F1 asks for "one `us` region profile" with "NAD83(2011) / UTM zone per site", USGS 3DEP LiDAR, NAIP imagery and the GEOID18 geoid, and a Tucson AOI built first with today's styles as a baseline. Every source item was marked [verify]; the spikes below were run on 2026-12-17.

## Spikes
- **LiDAR: USGS 3DEP *AZ PimaCounty 2021 B21* (work unit `AZ_PimaCo_2_2021`), QL2.** Public domain. Three copies were tried:
  - **The original LAZ tiles** (1 km UTM tiles, listed by the National Map API; 16 meet the AOI, 746 MB) are served from `rockyweb.usgs.gov` at about 70 KB/s (21.6 MB in 300 s), so a build would wait hours. The `prd-tnm` S3 mirror does not have them (404).
  - **The OpenTopography copy** (`pc-bulk/AZ_PimaCo_2`, an EPT) answered shallow nodes in 1.5 s but hung on a deep node (`11-1078-1075-1011.laz`) for 180 s, even for a HEAD request.
  - **The USGS EPT on AWS** (`usgs-lidar-public/AZ_PimaCo_2_2021`, 200.9 billion points, the same count as OpenTopography's) read a 100 m box in 3.3 s. **Chosen.**
  - **Facts from the AWS EPT:** 9.1 points/m² near downtown; classes 1, 2, 6 (buildings already classified), 7 and 18; horizontal CRS EPSG:3857, with no vertical CRS recorded. The ground median in that box is **726.8 m**, which matches downtown Tucson's published elevation (about 728 m) and not the ellipsoidal height (about 697 m). So the heights are **NAVD88 metres** as delivered, which the USGS project report confirms (NAVD88, GEOID18, metres).
  - **Reproducibility:** two extracts of the same box were byte-identical after a full sort of the points and a fixed LAS header date. Without these, they differed (PDAL writes today's date, and its sort by GPS time is not stable on ties).
- **DEM: USGS 3DEP 1 m DEM**, same project, one 10 km tile (`USGS_1M_12_x50y357_AZ_PimaCounty_2021_B21.tif`, 269 MB) on `prd-tnm` S3, listed by the National Map API (no key). An older 2018 project and a 2015 survey also cover the tile; the title filter picks 2021, the LiDAR's own survey.
- **Imagery: USDA NAIP** on the Microsoft Planetary Computer STAC (`naip`). Search needs no key, and the blobs are publicly readable (HEAD 200 without a SAS token). The quarter quad `3211049_nw` covers the AOI in every year from 2010.
  - **The two newest** are 2025 (0.6 m, 4 August) and 2023 (**0.3 m**, October 2023 to January 2024). **2023 is chosen** for the resolution: roof and ground textures matter more here than leaf-on season, because desert vegetation is mostly evergreen. The 2023 imagery is also closer to the 2021 LiDAR.
  - **Tile IDs change case between years** (`nw` in 2023, `NW` in 2025), so `stac_api` now compares tile keys in lower case. The swisstopo tile keys are numbers, so nothing else changes.
- **Geoid: GEOID18** (`us_noaa_g2018u0.tif`, PROJ-data, 16.7 MB). PROJ's own GEOID18 operation gives h − H = −29.288 m at downtown Tucson.
  - **PROJ cannot use it to reach WGS 84:** its best operation from NAD83(2011) + NAVD88 to WGS 84 needs NADCON5 and HPGN grids, so `best_available` is false.
  - **So the region uses `compose`, as Luxembourg does** (ADR 0042): PROJ's best horizontal operation, then the GEOID18 separation. Across the AOI that is −29.24 to −29.33 m. The horizontal step is a plain inverse UTM projection (PROJ treats NAD83(2011) to WGS 84 as a null transformation). The compose guard therefore now also accepts a pipeline with no Cartesian step, because such a step cannot touch the heights.
  - **Effect:** the products place Tucson in WGS 84 as NAD83(2011). The difference is about 1–1.5 m horizontally in Arizona, below what the viewer or the basemap shows.

## Decisions
1. **One region per UTM zone.** A region has one horizontal CRS (ADR 0039), and the tiling grid is in that CRS.
   - **`us-utm12` now:** NAD83(2011) / UTM zone 12N (EPSG:6341), NAVD88 (EPSG:5703), GEOID18. Utqiaġvik will add its own zone.
   - **Shared:** everything but the CRS, the check point and the grid.
   - **Tiling grid:** `us-utm12n-q`, using the prefix rule approved on #48.
2. **A new `ept` adapter** reads 1 km tiles of the region's CRS from an EPT. For each tile it reads the tile's Web Mercator bounds plus 2 m, reprojects to the region's CRS, keeps the points in the half-open tile, sorts them, and writes LAZ with the region's compound CRS and a fixed date.
   - **The lock records:** the `ept.json` sha256 (which identifies the version) and each extract's sha256.
   - **Downstream:** the prepare stage reads these tiles as it reads any other tile.
3. **A new `tnm` adapter** lists products from the National Map API by dataset and a title pattern, and downloads them. It is used for the 1 m DEM.
4. **NAIP 2023 (0.3 m)** goes through the existing `stac_api` adapter (`max_year: 2023`).
5. **The AOI `tucson-central`**, 7.0 km² (110.992–110.964° W, 32.206–32.230° N):
   - downtown (flat roofs and parapets, a few mid-rise blocks);
   - Barrio Viejo (adobe row houses with courtyards);
   - Menlo Park (low-rise housing);
   - the dry Santa Cruz River (a wash);
   - Sentinel Peak (Sonoran desert with saguaros).

   **Not inside:** golf courses, and the area has few pools. If the review wants them, a second AOI in the Catalina Foothills would add both.
6. **Baseline styles:** `styles/default.json`, the global profile, unchanged (plan F1: "built with today's styles first").

7. **The vegetation fallback of plan §6.8 step 1** (left unbuilt in ADR 0018 "until a region needs it") is now built. Tucson has no LiDAR vegetation classes: 129.8 M points in the AOI, all in classes 1, 2, 6, 7, 17 and 18. So the fallback takes class 1 points more than 2 m above ground and at least 1.5 m from the footprints.
   - **Problem without NDVI:** class 1 above 2 m here also holds shade sails, carports, poles and wires. A quarter of the first build's trees (24%) stood on pixels with NAIP NDVI < 0.1, and the 99th-percentile tree was 29.9 m. In the screenshots this showed as rows of thin trees along the railway and at building walls.
   - **The fix:** where a profile names the imagery's near-infrared band (`prepare.ortho.nir_band`; NAIP: 4), prepare writes a 0.5 m NDVI raster, and the fallback keeps only points on cells with NDVI ≥ 0.1. It is not inferred from a fourth band, because LINZ's fourth band is alpha.
   - **Where the fallback applies:** only when the AOI has no points in classes 3–5. Every other site keeps its output.
8. **A DSM from the LiDAR when the lock has none.** 3DEP publishes no DSM. The barrier evidence and the context layer read one, so prepare derives it on the DEM's grid: the highest non-noise return per cell, with the DEM where a cell has no return.
9. **Attribution QA counts only the roles the product credits.** It used to require every lock entry, so the context layer's global grids (WorldCover, LCZ, CGLS; ADRs 0057, 0058), which are not part of the product, blocked Tucson's publish. The same would have happened on the next rebuild of the five sites whose locks gained them in PR 20.

## Results (Tucson baseline, 2026-12-17)
- **Build:** QA **pass**; the 3D Tiles validator reports 0 errors and 0 warnings. 34,728 features; 638 GLBs; product 135.6 MB.
- **Time and memory:** 753 s from a clean prepare (4 workers); peak RSS 4.65 GB. The acquire took about an hour, mostly the 12 EPT tiles, at 17–19 M points each.
- **Terrain:** L3 mesh against the LiDAR ground: RMSE 0.071 m, P95 0.135 m, and 0.07% of points beyond 1 m. At the anchor, |(h − H) − N| = 0.044 m.
- **Buildings:** 3,976. LoD2.2 covers 98.2% of those over 30 m², and 99.3% of heights are observed.
- **Vegetation (fallback with NDVI):**
  - 21,747 trees (28,186 without NDVI) and 121 canopy-patch features covering 1.14 km².
  - Trees with NDVI < 0.1: 1.4% (24% without NDVI). Median tree NDVI 0.34; tree height P50 7.0 m and P99 27.6 m.
  - For comparison, WorldCover puts 3.4% of the AOI in trees and 11.3% in shrubland.
- **Known baseline gaps (for the review and workstreams C and D):**
  - The dry Santa Cruz River renders as blue water, bank to bank (OSM maps it as a river).
  - Desert trees use the temperate archetypes (round broadleaf, conifer, columnar); saguaros and desert shrubs need D2.
  - Facades come from the default profile.
- **Context layer:** 754 cells and 878 blocks; median confidence 0.75.
  - **Desert as farmland:** 10% of cells (the desert slopes and vacant land) are labelled `agricultural` with confidence 1.0, because WorldCover calls them grassland or shrubland and the 12 labels have no desert or scrub class.
  - **LCZ agreement** (label or runner-up): 53% of cells, against 65–85% on the five other sites (ADR 0058).

## Second AOI: the Catalina Foothills (2026-12-18)
The human asked for it on the Tucson review (#29): "a second AOI with a golf course and pools".
- **AOI:** `catalina-foothills`, −110.930 to −110.898 by 32.304 to 32.326 (7.3 km²). It holds La Paloma Golf Club (27 holes), the resort, hillside houses (most with a pool) and several desert washes.
- **Sources and settings:** the same as Tucson (profile `us-catalina-foothills`): 12 EPT tiles, one 1 m DEM tile, two NAIP 2023 quarter quads (4.4 GB) and Overture `2026-12-16.0`. No new code.
- **Build:** QA **pass**; validator 0 errors, 0 warnings.
  - **Size and cost:** 54,495 features; 689 GLBs; product 153 MB; 716 s; peak RSS 4.24 GB.
  - **Terrain:** RMSE 0.081 m against the LiDAR ground; |(h − H) − N| = 0.087 m at the anchor.
  - **Buildings:** 1,966, of which 1,488 are houses; LoD2.2 share 98.6%.
  - **Vegetation (class-1 fallback with NDVI):** 47,612 trees (height P50 5.3 m, P99 12.6 m) and 305 canopy patches covering 2.19 km². Desert scrub here is denser than in central Tucson.
  - **Water:** 75 streams (washes), 28 swimming pools and 4 drains.
- **What the screenshots show:**
  - **Correct:** the golf turf is green with sand bunkers, and the resort pools read as water.
  - **Gaps:**
    - The washes are drawn as blue water.
    - Overture maps only 28 pools, against many more visible in NAIP.
    - The desert trees use the temperate archetypes.

  The first gap is the dry-channel work (ADR 0066); the others are for step 4.

## Amendment, 1 January 2027: tops of tall buildings in the noise class
**What was wrong** (register row 68, found in the full-detail build of Tucson). The survey puts nearly every point above about 75 m into class 18 (high noise), and `prepare` gives only classes 1 and 6 to the buildings. So the tallest towers lost their tops: Bank of America Plaza was drawn 19.9 m high (its roof was measured at about 82 m), One South Church 73.4 m (97 m) and the Pima County Legal Services Building 74.4 m (79 m).

**Why not simply use class 18.** Real noise is in it too: 100 points at 1,625 m over a house, and a few at 160 m over the centre.

**Rule** (`prepare.reclass.noise_tops`, `three_dgeo_tiles/prepare/tall.py`). After the class-6 overlay, the class 7 and 18 points inside a building's outline (with the 0.5 m buffer), more than `hag_min_m` above the ground, become building points when they are the building's top:
- **Joined:** they are joined to the building's ordinary points. The points are put into cubes of `cell_m` = 1.5 m; cubes that touch are joined, so a gap of 3 m or more always separates them.
- **Enough of them:** those more than `over_m` = 3 m above the ordinary points (their 99th percentile) number at least `min_points` = 50 and `min_share` = 15% of the ordinary points.
- **Over enough of the building:** they lie over at least `min_cover` = 10% of the outline. A wall that a low building shares with a tower does not.

**The margin of 0.5 m stays out of other buildings.** A point there that is over another building's own footprint stays noise. The first real build of Tucson showed why: 251f6444, a building 10 m high beside the Legal Services Building, got the points of the tower's wall along its edge, and roofer made a fin of 79 m on it.

The decision is made once per building over all its tiles: One South Church lies in two. The buildings stage reads the tiles after this, so its surface check (ADR 0016) applies to these points too: where a site has its own DSM, a top that stands far above it is looked at again like a crane. Where the DSM is made from the LiDAR, as at Tucson, it is made after this step, or that check would cut the tops off again.

**Why joined is not enough.** A first version asked only for the join and 50 points. It also took crane jibs at Auckland and Luxembourg, overhead lines, and reflections from glass roofs at Christchurch and Luxembourg:

| Outlines | Noise points above, as a share of the ordinary points | Cover |
|---|---|---|
| Three towers and a roof piece, Tucson | 0.22 to 1.31 | 0.33 to 0.80 |
| Low buildings that share a wall with a tower, Tucson | 0.03 to 0.50 | 0.01 to 0.06 |
| Cranes, lines and reflections (8 outlines, 3 sites) | 0.001 to 0.036 | 0.02 to 0.24 |

**Checked on the prepared tiles of 13 sites:**

| Site | Outlines with at least 50 noise points above the building, over at least 10% of it | Outlines changed |
|---|---|---|
| Tucson | 4 | 4: the three towers and a roof piece (107,629 points) |
| Auckland | 23 | 0 |
| Christchurch, Luxembourg | 4 each | 0 |
| Burlington, Catalina, Franz Josef, Kaiapoi, Northland, Ottawa | 0 | 0 |
| Basel, Emmendingen, Zurich | no point in class 7 or 18 | 0 |
