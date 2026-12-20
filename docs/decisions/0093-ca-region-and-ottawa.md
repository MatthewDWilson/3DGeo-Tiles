# ADR 0093: the ca-utm18 region and the Ottawa sources

- **Status:** proposed (autumn spike, main site; the owner's decision on hub #24, 2026-12-20: "Ottawa Rockcliffe (main)"). The agent's design choices; no change to the output contract.
- **Date:** 21 December 2026.

## Context
The autumn spike (ADR 0092) needs a northern site with strong autumn colour. The M12 season scan ranked Ottawa first: 18% of the City's inventoried trees are red or orange maples, and Rockcliffe Park and New Edinburgh reach 21.9% (Acer 35.8% of 3,702 trees). Ottawa is the project's first Canadian site, so it needs a region, and the sources need adapters for a national tile index, very large COGs and an image service. Every item was marked [verify]; the spikes below ran on 2026-12-21.

## Spikes
- **LiDAR: City of Ottawa *Ottawa_Gatineau_2020*, on NRCan CanElevation.**
  - 1 km COPC tiles in the bucket `canelevation-lidar-point-clouds`, listed without keys.
  - The file's WKT says NAD83(CSRS) / UTM zone 18N (EPSG:2959) and has no vertical CRS.
  - The CanElevation product specification (edition 1.1, 28 May 2025) says, in §6.1, NAD83(CSRS) epoch 2010, UTM. In §6.2 it says "Elevations are orthometric … CGVD2013 (EPSG:6647)". In §11.3 it gives the licence: Open Government Licence – Canada.
  - **Check:** water points (class 9) in tile 3695035 have a median of 42.26 m, the Ottawa River above the Carillon dam (about 41–42 m), so the heights are orthometric. Ellipsoidal heights would be about 32 m lower.
  - **Tile keys:** the MTM zone 9 1 km grid. The first four digits are the tile centre's easting in hundreds of metres; the last three are the northing in km less 5,000. The tiles are delivered in UTM, so their UTM bounds look rotated.
  - **The national tile index** (`Index_LiDARtiles_tuileslidar.zip`, 110 MB, 768,332 tiles) is in EPSG:4617, with `Provider`, `Project`, `Tile_name` and `URL`. Over the AOI it has 9 tiles of the 2020 project (1.42 GB, about 20 M points each).
  - PDAL in our environment could not open the https URL directly, so the tiles are downloaded. COPC is LAZ 1.4, which prepare already reads.
- **DEM and DSM: NRCan HRDEM, per project** (`hrdem-lidar` on the Datacube STAC, OGL-Canada).
  - Item `VILLE_OTTAWA-Ottawa_Gatineau_2020-1m` has a 1 m DTM and DSM, each one COG for the whole project: 17.6 GB and 18.8 GB, in EPSG:3979, with CGVD2013 heights.
  - These come from the same survey as the LiDAR, so there is no epoch mismatch.
- **Imagery: Ontario DRAPE 2024** (OGL-Ontario).
  - The province's ImageServer `GEO_Imagery_Data_Service_2023to2027` serves it at 16 cm, 4 bands (RGB and near-infrared), U8, with `Pixels` export allowed (up to 30,000 px).
  - Its catalogue lists the 1 km tiles of project `DRAPE2024` under the AOI.
  - **Flown on 20 May 2024 over the whole AOI** (frame index `DRAPE2024_`, UltraCam Eagle). That is just after Ottawa's leaf-out (the Model T spring base is 11 May), so the trees are in early leaf, not leaf-off as the scan said. Roofs and streets are unaffected.
- **Geoid: CGG2013** (`ca_nrc_CGG2013n83.tif`, PROJ-data, 11.0 MB).
  - EPSG:6647 is CGVD2013 realised with CGG2013. The later CGG2013a grid (`ca_nrc_CGG2013an83.tif`) belongs to EPSG:9245, and PROJ does not use it for 6647.
  - With CGG2013, PROJ's best operation from EPSG:2959+6647 to WGS 84 is available and grid-based (`vgridshift`).
  - h − H is −32.51 to −32.56 m over the AOI.
  - NAD83(CSRS) to WGS 84 is a ballpark (null) step in that operation, as NAD83(2011) is for us-utm12: about 1–2 m horizontally.
- **Tree inventory:** the City's Forestry MapServer layer 0 (OGL – City of Ottawa v2.0) answers queries without a key.
  - It has 3,702 trees in the AOI.
  - Species are common names in reverse order ("Maple Sugar", "Pine White"), with DBH, and points in MTM 9.

## Decisions
1. **Region `ca-utm18`:** NAD83(CSRS) / UTM zone 18N (EPSG:2959), CGVD2013 (EPSG:6647), the CGG2013 grid, through PROJ (`geoid_operation: proj`).
   - **Tiling grid:** `ca-utm18n-q`, under the prefix rule approved on #48.
   - **Traffic side:** right.
   - **Later:** other Canadian zones get their own regions (ADR 0065: one region per UTM zone).
2. **`http_bulk_tiles` reads national indexes.** New optional params:
   - `index_crs`: the bbox is transformed for the read, and the tiles back to the region's CRS;
   - `filter`: field → value, here one project;
   - `suffix`: a tile's file name is its index name plus `.copc.laz`.

   Existing profiles are unchanged.
3. **A new `cog_window` adapter:** the AOI window of a COG named by a STAC item asset, as `zenodo_cog` does for global grids (ADR 0058).
   - `extract_window` now takes the bounds' CRS and transforms them to the raster's.
   - The lock records the item, its datetime, the asset's URL and size, and the extract's sha256.
4. **A new `arcgis_image` adapter:** orthophoto chunks exported from an ArcGIS ImageServer.
   - **Chunks:** 4,000 px (640 m at 16 cm) on a fixed grid in the region's CRS, restricted to one project by a mosaic rule.
   - **Georeferencing:** from the request.
   - **Coverage:** the catalogue's rasters must cover at least 99% of the AOI.
   - **Lock:** each chunk's sha256.
5. **AOI `ottawa-rockcliffe`:** 3.9 km² (−75.690 to −75.665, 45.440 to 45.458). It takes in:
   - Rockcliffe Park and New Edinburgh;
   - the Rockcliffe escarpment woods;
   - the Rideau Hall grounds;
   - the Ottawa River shore.
6. **Source profile `ca-ottawa-rockcliffe`:**
   - the LiDAR, HRDEM, DRAPE, Overture, CGG2013 and the context grids, with no keys;
   - the ERA5 normals in `pipeline.vegetation.phenology` (ADR 0092);
   - NIR band 4 for NDVI, as for NAIP.
7. **Trees:** the inventory gives species weights for the new style `eastern-ontario`, as the Christchurch counts did (ADR 0091 step 2).
   - **Names:** the inventory's common names are mapped to scientific names in `scripts/evaluate/aliases/ottawa.json` (82 names, 96.5% of the trees). The counts are the City's 303,049 active trees, fetched with a statistics query; they are not committed.
   - **Weights:** 23 keys cover 95.4% of the resolved trees. `species_weights.py` now keeps a species as its own key when its autumn profile differs from its genus's. So Norway, silver and Manitoba maples (yellow) are drawn apart from sugar, red and Freeman maples (`Acer`, red-orange).
   - **Later:** the step-3 point adapter (trees at their surveyed positions) stays separate.

## Consequences
- The autumn time slider can be shown on a northern site with real maples.
- The imagery is early leaf-on, so canopy colour from the orthophoto is spring green. The style's leaf-on colours are unaffected.
- Like Tucson, the product sits about 1–2 m off WGS 84 horizontally, below what the viewer shows.
