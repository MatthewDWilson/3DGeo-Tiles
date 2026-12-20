# Tonga (TON)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-20

**Route C.** No open LiDAR point cloud, DEM or orthophoto found. A 1 m LiDAR DEM exists (SPC/PCRAFI derivatives cite it for Tongatapu, 'Eua, Ha'apai, Vava'u, Niuatoputapu) but only 5 m resampled DEMs are public, under CC BY-NC-SA 4.0 (non-commercial). Use global layers.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | 1 m DEM (point density unknown) | unknown | request | no | unknown | unknown | manual | check |
| DEM | partial | 5 m (resampled from 1 m LiDAR DEM; FABDEM 30 m where no LiDAR) | published 2024-09 | request | no | [CC BY-NC-SA 4.0](https://geonode.pacificdata.org/api/v2/resources/1470) | no | new: GeoNode asset download |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  |  | no |  | unknown |  | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national |  | unknown (PCRAFI exposure data) | bulk | no | [not specified](https://geonode.pacificdata.org/api/v2/resources?page_size=100) | unknown | new: GeoNode asset download | check |
| Cadastre | none |  |  | request | no |  | unknown | manual | check |
| Geoid / height system | national |  |  |  | no |  | unknown |  | check |
| Land cover | national |  | 2010 | bulk | no | [CC BY-NC-SA 4.0](https://geonode.pacificdata.org/api/v2/resources?page_size=100) | no | new: GeoNode asset download |  |

### Layer details

- **LiDAR point clouds:** CRS EPSG:32701 (as used by the SPC 5 m derivatives); [source](https://www.lands.gov.to/programs/land-gis); **to check:** 2026-12-19 leads, not settled: a web search snippet cites a Geoscience Australia eCat record (e25fda76-131c-5e2f-e044-00144fdd4fa6) for 2011 Tongatapu topo-bathy LiDAR under a 'Restrictive GA Licence', but the record returns HTTP 403 to anonymous users; trade press (GIM International, 2026-05-07) reports a Fugro/SPC LiDAR survey of Tongatapu and Ha'apai (21 Mar - 18 Apr 2026) under the UNDP/GCF Tonga Coastal Resilience Project aiming at national coverage in 2026, with no access/licence stated; UNDP page 403; lands.gov.to search for 'lidar' returns nothing. LiDAR existence inferred only from SPC GeoNode titles '5m DEM ... based on 1m LiDAR DEM' (Tongatapu, 'Eua, Ha'apai, Vava'u, Niuatoputapu). No survey year, owner, point cloud or licence found. MLNR pages (lands.gov.to Land GIS / Survey) list contacts only (gis@lands.gov.to, mapping@lands.gov.to); no data catalogue. No post-2022 (Hunga Tonga-Hunga Ha'apai eruption) LiDAR survey found in any reachable catalogue; the SPC Hunga DEM is FABDEM-based..
- **DEM:** formats GeoTIFF; CRS EPSG:32701; [source](https://geonode.pacificdata.org/api/v2/resources/1469); attribution: Pacific Community (SPC), PCRAFI; **to check:** Re-checked 2026-12-19 on resource 1470 (date 2024-09-24, owner SPC Earth and Oceans 'geodatarequest@spc.int'): anonymous perms view_resourcebase only, and an anonymous GET of its download_url (/api/v2/assets/647/download, headers only) returns HTTP 403, so not bulk-downloadable without an SPC account/request. Licence identifier cc_by-nc-sa_4.0 read from the GeoNode resource record; non-commercial, so not usable for publicly redistributed derived tiles. Also 5 m is coarse for route B..
- **Orthophoto:** **to check:** No open orthophoto found in LINZ, SPC GeoNode, OpenTopography or MLNR pages. MLNR has an ArcGIS Online org, not publicly catalogued..
- **Building footprints:** formats Shapefile; [source](https://geonode.pacificdata.org/); attribution: Pacific Community (SPC), PCRAFI; **to check:** SPC GeoNode lists TO_Building_Footprints, TO_Buildings, 'Building Footprints in Tonga' and to_building_footprints_osm with licence 'not_specified'; origin (OSM-derived?) unclear. Overture/OSM is the safe route..
- **Cadastre:** [source](https://www.lands.gov.to/programs/land-gis); **to check:** MLNR GIS section manages cadastre; no public download found..
- **Geoid / height system:** [source](https://www.lands.gov.to/programs/land-survey); **to check:** MLNR Geodetic Survey Section mentions modernising the Tonga National Geospatial Reference System; no geoid grid or vertical datum details published. Use EGM2008 with global layers..
- **Land cover:** formats Shapefile; [source](https://geonode.pacificdata.org/); attribution: Pacific Community (SPC); **to check:** 'Land use / Land cover for Tonga 2010' (pk 296); old and non-commercial; ESA WorldCover is better for us..

## Notes

Sources reached: LINZ nz-imagery, nz-elevation, nz-coastal STAC catalog.json (no Pacific collections; top level is NZ regions and Chatham Islands only); OpenTopography otCatalog API (no point clouds or rasters for Tonga, only global DEMs); SPC/PCRAFI GeoNode geonode.pacificdata.org API (5 m DEMs CC BY-NC-SA 4.0, buildings licence not specified); MLNR lands.gov.to (contacts only; ArcGIS Experience links not public). Not reachable: pacificdata.org CKAN (Cloudflare 403), tonga-data.sprep.org API (non-CKAN; note SPREP portal licence is CC BY-NC-SA 4.0 per coordinator), World Bank data catalogue API (429). No web search available, so a World Bank/ADB post-eruption LiDAR (2022+) may exist unseen.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
