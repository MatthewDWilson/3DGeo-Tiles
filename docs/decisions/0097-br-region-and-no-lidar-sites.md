# ADR 0097: The br-utm21 region and sites without LiDAR (Tapajós)

- **Status:** proposed (the region is in use; the no-LiDAR design waits on P2-22 for the M14 exit criteria)
- **Date:** 2026-12-21
- **Context:** the owner's work plan (hub #24): Tapajós TAP_A03 and Mamirauá várzea through
  the no-LiDAR workflow, compared with the LiDAR epochs. This is plan M14 (the international
  fallback) and Phase 2 D4 (vegetation without LiDAR).

## Decision

### 1. Region `br-utm21`
- **Horizontal:** SIRGAS 2000 / UTM zone 21S (EPSG:31981), the datum of IBGE and of the
  ORNL DAAC Sustainable Landscapes LiDAR.
- **Vertical:** EGM2008 height (EPSG:3855), the height system of Copernicus GLO-30. It uses
  the PROJ-data grid `us_nga_egm08_25.tif` (as `lu`), composed onto the horizontal operation.
- **Check point:** TAP_A03 (727381, 9654424). h − H = −17.81 m; range [−19.0, −16.5].
- **Grid:** `br-utm21s-q`, as the other UTM grids.
- **Mamirauá:** in zone 20S. It gets its own region (`br-utm20`) when it is built.

### 2. Sources without a login (spike, 2026-12-21)
- **Copernicus GLO-30:** one 1° COG per tile on the public AWS bucket
  (`copernicus-dem-30m`; TAP_A03 is `S04_00_W055_00`, 50 MB). It is a surface model, not
  bare ground.
- **GLO-30 licence (checked 2026-12-22, from the licence PDF, "Licence for the use of the Copernicus WorldDEM-30", instance COP-DEM-GLO-30-F):**
  - **Article 4** grants reproduction, distribution, communication to the public, and adaptation, modification and combination with other data, worldwide and free of charge (Article 5). There are no non-commercial, share-alike or no-derivatives terms, so the licence gate (ADR 0105) doesn't refuse it.
  - **Article 6** requires, for adapted data, the notice "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" (6(b)) and the sentence "The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30" (6(c)). It also forbids implying endorsement (6(d)), and these obligations bind later users (6(e)).
  - **Applied:** both notices are in the modelled sources' attribution, so they reach ATTRIBUTION.md.
- **Meta/WRI canopy height (CC BY 4.0):** EPSG:3857 tiles of 65,536² px (about 1.2 m),
  Byte metres, about 870 MB each, by zoom-9 quadkey (TAP_A03 is `210110201`). The files
  are striped, not tiled, but a window read through `/vsicurl/` fetches only the AOI's
  rows: 26 s for 5 km².
- **What TAP_A03 shows:**
  - **Canopy heights:** median 8 m (clearings and regrowth); 60% of the AOI at 5 m or
    more; p99 only 26 m, where Tapajós canopy reaches 30–40 m. That fits the known
    underestimate of this product in tall forest.
  - **Terrain:** GLO-30 minus canopy height is 9 m higher under forest than in the open.
    Only the LiDAR terrain (P2-21) can say whether that is relief or bias.

### 3. Design: a modelled point cloud (proposed)
The pipeline is built around classified LiDAR (prepare, vegetation segmentation,
buildings). Rather than a parallel raster-only path through four stages, a source adapter
writes a **modelled point cloud** from the rasters:

- **Ground (class 2):** a terrain model from GLO-30. It is taken as ground where the
  canopy is under 2 m, and interpolated under the forest.
- **Vegetation (class 5):** points at ground plus canopy height.
- **Provenance:** the cloud is flagged as modelled. Every feature derived from it records
  `height_source: model` with a lower confidence, and the QA report says which layers are
  inferred.

Downstream stages then run unchanged, and the comparison with the LiDAR epochs (P2-21)
measures the result.

## Alternatives
- **A raster-only path** (DEM, CHM rasters) through prepare, vegetation and buildings:
  more code in four stages for the same result.
- **FABDEM** (forest and buildings removed from GLO-30): CC BY-NC-SA, so not usable.

## Amendment: algorithm 4 (2026-12-21)

The modelled point cloud gives each vegetated 1 m cell 2 × 2 returns, one per 0.5 m
sub-cell, jittered within ±0.4 of it (clear of the LAZ 0.01 m scale). With one return per
cell, most cells of the vegetation stage's 0.5 m CHM were empty and every lone return was
a tree top: 151,563 trees (~300/ha) where the canopy raster has ~20 peaks/ha. With
algorithm 4 the build has 19,578 trees with merged, flat crowns, so tree detection on the
1 m modelled canopy is not good enough for closed forest; the canopy REPLACE spike (hub
#24) follows.
