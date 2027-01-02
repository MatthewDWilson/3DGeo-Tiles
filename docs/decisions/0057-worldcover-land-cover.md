# ADR 0057: global land cover for the context layer (ESA WorldCover)

- **Status:** accepted. The human approved the source in Decisions batch 1 (#16, P2-5, 17 December 2026). This ADR records the implementation choices (Phase 2 plan, workstream B2).

## Context
- **The gap:** the context layer (ADR 0055) labels open land from OSM/Overture land use. Unmapped pasture has no land-use polygon, so 43% of Northland rural's cells were `unknown`.
- **The source:** ESA WorldCover 10 m 2021 v200 covers the world.
  - **Licence:** CC BY 4.0, checked at the source on 2026-12-17.
  - **Publication:** public 3°×3° cloud-optimised GeoTIFFs on AWS, named by their south-west corner (`…_S45E171_Map.tif` covers 171–174°E, 45–42°S; checked by reading the tile bounds).
  - **Ocean:** cells holding only ocean are not published, and HTTP gives 404.

## Decisions
1. **A new adapter, `grid_tiles`,** for rasters on a regular lon/lat grid.
   - **Resolve:** lists the grid cells that the AOI plus halo touches and HEADs each one. A 404 is recorded as `version.missing` (open ocean), not as an error.
   - **Acquire:** downloads whole tiles (9–48 MB each here) with size and sha256 checks, like `http_bulk_tiles`.
2. **The descriptor:** `esa.worldcover_2021`, role **`land_cover_grid`**, `required: false`, listed in every profile.
   - It is a new role: the existing `land_cover` role is vector data read by the features stage.
   - No product layer credits the role (`credited_roles`), so products, their fingerprints and their attribution are unchanged.
3. **Adding a source without re-resolving the rest: `acquire --only <source id>`.**
   - It resolves and acquires the named sources and merges them into the AOI's existing lock. Every other entry stays byte-identical.
   - A full re-resolve could move Overture to a newer release and rebuild every stage.
4. **Metrics:** per analysis unit, the share of each WorldCover class (`wc_<class>_share`: tree, shrub, grass, crop, built, bare, snow, water, wetland, mangrove, moss) and `wc_nodata_share`.
   - **Method:** the tiles are merged in CRS84, resampled (nearest) onto a 10 m grid in the region's CRS, and counted against the rasterised units.
5. **Labels:**
   - **`agricultural`** also takes cropland plus grassland (ramp 0.4–0.7), discounted by the unit's mapped park share, so a mapped park on grass stays `green_open`.
   - **Natural open land:** shrub, bare, moss and wetland count as well.
   - **`water`** also takes WorldCover water (ramp 0.5–0.8).
   - `ContextStage.algorithm_version` is 4.
6. **Attribution:** the context report and `context_qa.json` carry the WorldCover licence and attribution text from the lock.

## Results (17 December 2026)
- **Northland rural:** unknown cells fell from **42.9% to 2.6%**, and the median cell confidence rose from 0.50 to 1.00. The unmapped pasture is now `agricultural`; woodland and water are unchanged.
- **Kaiapoi:** unknown cells fell from 6.4% to 0.3%; the rural edges are now `agricultural` or `green_open`.
- **Christchurch:** 0.9% to 0.7%.
- **Zurich and Luxembourg:** no change in the unknown share; their open land is already mapped.
- **Tiles used:** S45E171 (Kaiapoi, Christchurch), S36E171 (Northland), N45E006 (Zurich), N48E006 (Luxembourg).
- The full table is in ADR 0055.

## Consequences
- **Downloads:** one to four WorldCover tiles per site, cached under the raw cache.
- **Next sources:** CGLS-LC100 (forest type) and LCZ v3.0.0 (P2-5, P2-6) can use the same adapter or a sibling.
- **Köppen–Geiger:** waits for the licence (P2-12).
