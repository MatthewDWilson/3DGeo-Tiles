# Niue (NIU)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-19

**Route C.** No open LiDAR, high-resolution DEM or orthophoto found for Niue. LINZ publishes the Niue Topo50 (1:50k) vector layers on the LINZ Data Service under CC BY 4.0 (building points and polygons, roads, contours, coastline), which can supplement Overture/OSM. Terrain, imagery and land cover come from the global layers (Copernicus GLO-30, Sentinel-2, WorldCover).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  | no |  | unknown |  | check |
| DEM | national | 30 m (Copernicus GLO-30, global); LINZ Topo50 contours at 1:50k (13 features) for reference only | 2011-2015 (GLO-30 acquisitions) | bulk | no | Copernicus DEM licence (global layer, as used elsewhere in 3DGeo-Tiles) | yes | existing:grid_tiles |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  |  | no |  | unknown |  | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | 1:50k topographic (Topo50): 1071 building points, 28 building polygons (large buildings only) | first published 2014-12-01; layer updated 2022-06-28 | API | yes | [Creative Commons Attribution 4.0 International](https://data.linz.govt.nz/license/attribution-4-0-international/) | yes | existing:lds_wfs |  |
| Cadastre | none |  |  |  | no |  | unknown |  | check |
| Geoid / height system | national |  |  |  | no |  | unknown | existing:local_file | check |
| Land cover | national | 1:50k vector (Topo50 native forest, scrub, orchard, tree points) | 2014-2022 | API | yes | [Creative Commons Attribution 4.0 International](https://data.linz.govt.nz/license/attribution-4-0-international/) | yes | existing:lds_wfs |  |

### Layer details

- **LiDAR point clouds:** [source](https://portal.opentopography.org/API/otCatalog?productFormat=PointCloud&minx=-170.0&miny=-19.2&maxx=-169.7&maxy=-18.9&outputFormat=json&include_federated=true); **to check:** No point clouds found in OpenTopography (including federated), the LINZ nz-elevation and nz-coastal STAC catalogues (NZ regions only), the LINZ Data Service (search 'niue'), or HDX (group niu). The Pacific Data Hub (Cloudflare challenge) and niue-data.sprep.org (HTTP 526) were not reachable, and web search ran out, so a project LiDAR survey held by the Niue Government cannot be ruled out..
- **DEM:** formats GeoTIFF; CRS EPSG:4326 + EGM2008; [source](https://portal.opentopography.org/API/otCatalog?productFormat=Raster&minx=-170.0&miny=-19.2&maxx=-169.7&maxy=-18.9&outputFormat=json&include_federated=true); attribution: Copernicus DEM GLO-30, (c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; **to check:** Global layer; licence already settled in the project's global defaults. Only global rasters (COP30, NASADEM, AW3D30, SRTM, GEDTM30) cover Niue in OpenTopography..
- **Orthophoto:** [source](https://nz-imagery.s3-ap-southeast-2.amazonaws.com/catalog.json); **to check:** No Niue collection in the LINZ nz-imagery STAC catalogue (regions are NZ mainland plus Chatham Islands) and no Niue imagery layer on the LINZ Data Service. Use Sentinel-2..
- **Building footprints:** formats WFS GeoJSON, GPKG, Shapefile; CRS EPSG:32702 (WGS 84 / UTM zone 2S); [source](https://data.linz.govt.nz/layer/52171-niue-building-polygons-topo-150k/); attribution: Sourced from the LINZ Data Service and licensed for reuse under the CC BY 4.0 licence (Toitū Te Whenua LINZ, Niue Topo50); **to check:** Licence read from the LDS API record of layers 52170 and 52171. Points are not footprints; OSM buildings (HDX hotosm_niu_buildings, ODbL) or Overture are better for LoD1 extrusion. LDS WFS needs a free LDS API key (the existing lds_wfs adapter already handles this)..
- **Cadastre:** [source](https://www.gov.nu/); **to check:** The Niue Government site names a Minister for Lands & Survey but links no lands, survey or GIS portal. No open cadastre found..
- **Geoid / height system:** CRS LINZ Topo50 heights are above Mean Sea Level; use EGM2008 globally; [source](https://data.linz.govt.nz/layer/52173-niue-contours-topo-150k/); **to check:** No published Niue geoid grid found. The LDS contour layer description says heights are above Mean Sea Level. Fall back to EGM2008..
- **Land cover:** formats WFS; CRS EPSG:32702; [source](https://data.linz.govt.nz/layer/52184-niue-native-polygons-topo-150k/); attribution: Sourced from the LINZ Data Service, CC BY 4.0; **to check:** Coarse compared with ESA WorldCover 10 m; useful only as a cross-check..

## Notes

Reached: LINZ Data Service API (search 'niue' lists 35 Niue Topo50 layers plus NU 131 charts, all CC BY 4.0), LINZ nz-imagery/nz-elevation/nz-coastal STAC catalogues (no Pacific collections), OpenTopography catalogue API (global rasters only), HDX CKAN (only OSM/HOT and derived datasets), ArcGIS Online search (nothing official), gov.nu (no lands or GIS portal). Not reachable: pacificdata.org (Cloudflare challenge, 403), niue-data.sprep.org (526). Web search budget ran out before a Niue-specific search. SPREP national portals use the SPREP Public Licence (CC BY-NC-SA 4.0, non-commercial) per the coordinator, so anything found there later would be derived_redistribution: no or conditional.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
