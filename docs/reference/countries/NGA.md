# Nigeria (NGA)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, DEM or orthophoto from OSGoF, NASRDA or Lagos State. Lagos State reports a completed LiDAR and orthophoto mapping project (news, October 2026) but no public access. Global layers only (Copernicus DEM, Sentinel-2, WorldCover, Overture/OSM), plus Google Open Buildings v3 and the 2.5D Temporal heights (both cover Nigeria; CC BY 4.0 or ODbL) and GRID3 Nigeria settlement extents (CC BY-SA, share-alike).

**Legal limits:** Survey Co-ordination Act (Laws of the Federation 2004 compilation): survey work, including aerial photography for survey purposes (s. 1(7)(f)), needs at least three months' notice to the Director of Federal Surveys (s. 1(1)); the Director may require all aerial films to be processed in Nigeria and submitted for examination before prints are made (s. 1(3)(b)), and copies of negatives and maps to be handed over (s. 1(3)(c)). It is a notice regime for new surveys, not a ban on publishing maps or on reusing global data. Source opened: https://placng.org/lawsofnigeria/view2.php?sn=501

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  | no |  | unknown |  | check |
| DEM | national | 30 m (Copernicus GLO-30, global fallback) | 2011-2015 | bulk | no | Copernicus DEM licence (global fallback); no open national DEM found | yes | existing:grid_tiles | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  | request | no | No open national orthophoto. NASRDA NigeriaSat-2 imagery (2.5 m pan / 5 m MS, launched 2009) is captured and supplied on request; no licence published. | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons (inference May 2023); 2.5D Temporal 2016-2023 with building-height raster (~4 m effective; 1.5 m MAE validated only in North America, Europe, Japan) | 2023 (v3); 2016-2023 (temporal) | bulk | no | [CC BY 4.0 or ODbL v1.0, user's choice (HDX copy 'buildings-google-nga' listed as ODbL)](https://sites.research.google/gr/open-buildings/) | yes | new: Google Open Buildings S2 shards (or existing:overture) |  |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | none |  |  |  | no |  | unknown | existing:local_file (EGM2008 fallback) | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** **to check:** No open LiDAR found. OpenTopography catalogue (point clouds, Nigeria bbox, federated) returned nothing; HDX has none. Lagos State says it holds LiDAR and orthophotos from a completed digital mapping project (Lagos e-GIS / LAGIS; Nairametrics 8 Oct 2026, https://nairametrics.com/2026/10/08/lagos-turns-to-digital-mapping-to-take-control-of-its-growing-city/), but year, density, coverage and access terms are not published; treat as not open. The only other Nigerian point cloud seen is a CyArk heritage scan (Osogbo sacred grove, Open Heritage 3D), not terrain mapping..
- **DEM:** formats COG; CRS EPSG:4326 + EGM2008; attribution: Copernicus DEM, (c) DLR e.V. / Airbus, provided under COPERNICUS by the European Union and ESA; **to check:** Global layer; licence page not re-opened in this check. OSGoF lists a 20 m national DEM among its holdings (2014 OSGoF presentation, via search result only), with no published access or licence terms. HDX 'nigeria-elevation-model-cod' (OCHA) is a 90 m SRTM-class DEM, licence 'Other', no better than GLO-30..
- **Orthophoto:** [source](https://central.nasrda.gov.ng/space-missions/nigeriasat-2/); **to check:** The NASRDA mission page states no data licence. A NASRDA notice (seen only in a search result; the page returned 404) says some imagery is free on request to geodata@nasrda.gov.ng with an AOI shapefile; terms for redistribution of derived products are unknown. Sentinel-2 is the open fallback..
- **Building footprints:** formats CSV (WKT), GeoTIFF (temporal); CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/temporal/); attribution: Google Open Buildings (cite Sirko et al. 2021, arXiv:2107.12283); **to check:** Nigeria is in the v3 and Temporal country lists (pages opened 2026-12-19). GRID3 Nigeria's own footprints are Ecopia/Maxar (Digitize Africa) and were not found as an open download: the GRID3 data hub (data.grid3.org, ArcGIS Hub search API) lists settlement extents, POIs and wards but no footprint layer. GRID3 NGA Settlement Extents v4.1 (CIESIN, 2026; blocks with building metrics) is CC BY-SA (HDX grid3-nga-settlement-extents-v4-1; hub terms: 'further distribution of this work or derived work must maintain the same terms'), so it is share-alike if used..
- **Geoid / height system:** CRS Minna datum (horizontal); NGD2014 geocentric datum from NIGNET CORS in progress; no public national geoid grid; [source](https://cdn.proj.org/files.geojson); **to check:** PROJ CDN index has no Nigerian grids. NGD2014/NIGNET from OSGoF items seen only in search results; Minna datum from general knowledge, not confirmed on an OSGoF page..

## Notes

Sources reached: HDX CKAN API (package_search/show), GRID3 data hub (ArcGIS Hub search API), OpenTopography catalogue API, Google Open Buildings pages, PROJ CDN index, placng.org (Survey Co-ordination Act), NASRDA mission page, Nairametrics (Lagos). grid3.gov.ng did not answer (no connection). World Bank data catalogue API was rate-limited (HTTP 429) throughout and its web search page is script-rendered, so WB-funded projects (e.g. NEWMAP erosion LiDAR, if any) could not be checked. osgof.gov.ng has no data-access or licence page found in search; OSGoF data are sold/issued on request. HDX also has OSM/HOT building exports (ODbL) and GRID3 roads (CC BY-SA).

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
