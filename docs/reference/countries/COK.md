# Cook Islands (COK)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-20

**Route C.** National 2022 topo-bathymetric LiDAR (14 of 15 islands) with 1 m DEM/DSM and 10 cm RGBN ortho, licensed under a permissive GDLA (commercial use and redistribution allowed with attribution). But CookGeo serves rasters as WMS only to anonymous users (WCS lists no coverages, no download links); point clouds not published. Automated route is C; becomes route A/B if ICI grants download access (request).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | national | 1 m DEM/DSM products; point density not published | 2022 (Rarotonga 2022-07-06 to 2022-08-01; outer islands July-Aug 2022) | request | no | [Geospatial Dataset Licence Agreement (GDLA) - permissive (per product metadata)](https://cookgeo.gov.ck/showmetadata/xsl/4) | conditional | manual | check |
| DEM | national | 1 m (topo-bathymetric DEM) | 2022 | WMS | no | [GDLA (permissive, attribution)](https://cookgeo.gov.ck/showmetadata/xsl/4) | conditional | new: WCS (if ICI enables anonymous WCS); manual meanwhile |  |
| DSM | national | 1 m (topo-bathymetric DSM) | 2022 | WMS | no | [GDLA (permissive, attribution)](https://cookgeo.gov.ck/showmetadata/xsl/4) | conditional | new: WCS (if enabled); manual meanwhile |  |
| Orthophoto | national | 0.1 m RGBN | 2022 | WMS | no | [GDLA (permissive, attribution); some islands 'not specified'](https://cookgeo.gov.ck/showmetadata/xsl/3) | conditional | new: WCS (if enabled); manual meanwhile |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national |  | 2022 | request | no | [GDLA for most islands; 'not specified' for Aitutaki](https://cookgeo.gov.ck/api/v2/resources/74) | conditional | new: GeoNode asset download | check |
| Cadastre | none |  |  | request | no |  | unknown | manual | check |
| Geoid / height system | none |  |  |  | no |  | unknown |  | check |
| Land cover | national |  | 2010 | bulk | no | [CC BY-NC-SA 4.0](https://geonode.pacificdata.org/api/v2/resources?page_size=100) | no | new: GeoNode asset download |  |

### Layer details

- **LiDAR point clouds:** CRS EPSG:32704 (UTM 4S); vertical datum not stated; [source](https://ici.gov.ck/lidar/); attribution: Infrastructure Cook Islands, LiDAR Cook Islands Project (GCF and NZ MFAT funded); **to check:** Re-checked 2026-12-19: none of the 75 CookGeo resources (api/v2/resources) is a point cloud; the ICI LiDAR page still offers no download or licence text. Leica HawkEye4X topo-bathy LiDAR, 14 of 15 islands. No LAS/LAZ listed on CookGeo. ICI says downloadable products are 'primarily intended for government agencies, researchers, technical personnel and partner organisations'; contact ici.gis@cookislands.gov.ck. Full GDLA text not found; metadata summary says it allows free use, modification, distribution and commercial exploitation with attribution..
- **DEM:** formats GeoTIFF; CRS EPSG:32704; [source](https://cookgeo.gov.ck/api/v2/resources/4); attribution: Infrastructure Cook Islands; **to check:** Confirmed on CookGeo 2026-12-19 (resource date 2026-06-24): anonymous perms view_resourcebase only, download_urls empty, WCS DescribeCoverage for geonode__rarotonga_1m_dem_2022 returns NoSuchCoverage, so no anonymous download (view-only WMS). Licence id 'gdla', described in the agency metadata (showmetadata/xsl/4) as permissive with attribution; full GDLA text not published. Resource perms for anonymous users are view_resourcebase only; download_urls empty; WCS GetCapabilities lists 0 coverages. Records link a WCS GeoTIFF GetCoverage URL, so access may open with a login. Some islands' DEMs are licence 'not_specified' (e.g. Pukapuka). SPC GeoNode also has '5m_dem_rarotonga_lidar_only' and '5m_dem_mangaia_lidar_only' (licence not specified)..
- **DSM:** formats GeoTIFF; CRS EPSG:32704; [source](https://cookgeo.gov.ck/); attribution: Infrastructure Cook Islands; **to check:** Confirmed 2026-12-19 from the CookGeo resources API: no raster resource has download_urls and anonymous perms are view-only, so same access limits as the DEM (WMS layers e.g. geonode:rarotonga_1m_dsm_2022)..
- **Orthophoto:** formats GeoTIFF; CRS EPSG:32704; [source](https://cookgeo.gov.ck/api/v2/resources/3); attribution: Infrastructure Cook Islands; **to check:** Confirmed 2026-12-19 from the CookGeo resources API: imagery rasters have no download_urls and anonymous perms are view-only. Rarotonga 2022 Imagery: 10 cm 4-band, 500 m tiles, Leica RCD30. Anonymous access WMS only. Not in LINZ nz-imagery..
- **Building footprints:** formats Shapefile; CRS EPSG:32704; [source](https://cookgeo.gov.ck/api/v2/resources/74); attribution: Infrastructure Cook Islands; **to check:** Inferred, not tested on this layer: Checked 2026-12-19: an anonymous GET of an advertised asset URL (/api/v2/assets/4/download, Rarotonga contours, same GDLA layer family; headers only, body not fetched) returns HTTP 403 and all resources grant anonymous users view_resourcebase only, so the advertised download_urls need a login; access is by request to ICI. '2022 Lidar Product Building Layer' per island: 2D polygons with attribute BuldingHt (max roof height above ground, m) - useful for LoD1. Resource records expose asset download_urls (e.g. /api/v2/assets/20/download), but anonymous WFS GetCapabilities lists no feature types; not tested (no data download). No Rarotonga building layer is listed. SPC GeoNode also has CK_Buildings / CK_Building_Footprints (licence not specified)..
- **Cadastre:** **to check:** No public cadastre layer found on CookGeo..
- **Geoid / height system:** **to check:** No geoid grid found; LiDAR metadata gives EPSG:32704 with no vertical datum. Use EGM2008..
- **Land cover:** formats Shapefile; [source](https://geonode.pacificdata.org/); attribution: Pacific Community (SPC); **to check:** 'Land use / Land cover for Cook Islands 2010' (pk 238); non-commercial; WorldCover preferred..

## Notes

Main source: CookGeo (cookgeo.gov.ck), a GeoNode built by SPC for Infrastructure Cook Islands, launched 2026; API /api/v2/resources lists 75 resources (2022 LiDAR DEM/DSM/imagery/building layers for 14 islands, older bathymetry). Licence id 'gdla' described in metadata as permissive (free use, modification, distribution, commercial use, attribution required, as-is). Not in LINZ nz-imagery / nz-elevation / nz-coastal STAC (checked catalog.json: NZ regions and Chatham Islands only) and not on OpenTopography. Not reachable: pacificdata.org CKAN (Cloudflare 403), cookislands-data.sprep.org API (SPREP portals are CC BY-NC-SA 4.0). A GeoNode adapter (resources API + WCS GetCoverage or asset download) would cover CookGeo and SPC GeoNode if access opens.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
