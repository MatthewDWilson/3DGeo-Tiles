# Kenya (KEN)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-19

**Route C.** No open LiDAR, no open national orthophoto or DEM found. Global layers (Copernicus DEM, Sentinel-2, WorldCover, Overture/OSM) plus Google Open Buildings (CC BY 4.0 / ODbL, with 2.5D Temporal heights). Patchy CC BY 4.0 drone imagery on OpenAerialMap (e.g. Nairobi river corridors, 4-10 cm, 2024-2026).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  | no |  | unknown |  | check |
| DEM | national | 30 m (Copernicus GLO-30; global) | 2011-2015 | bulk | no | Copernicus DEM licence (global fallback); no national open DEM found | yes | existing:grid_tiles | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | 4-10 cm drone mosaics (Nairobi river corridors, Dandora, Nijiru, etc.) | 2024-2026 | API | no | [Mostly CC BY 4.0 (Help.NGO, KRCS, HOT); some CC BY-SA 4.0 (HOTOSM ESA Hub) per image metadata](https://api.openaerialmap.org/meta?bbox=36.65,-1.45,37.10,-1.15&limit=50) | conditional | new: OpenAerialMap catalogue API (per-image COG) |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons (May 2023); 2.5D Temporal 2016-2023 with heights (~4 m effective; height accuracy unvalidated in Global South) | 2023 (v3); 2016-2023 (temporal) | bulk | no | [CC BY 4.0 or ODbL v1.0, user's choice (HDX copy listed as ODbL)](https://sites.research.google/gr/open-buildings/) | yes | new: Google Open Buildings S2 shards (or existing:overture) |  |
| Cadastre | national |  |  | portal | yes | Ardhisasa (Ministry of Lands) e-services; account required, not open data | no | manual | check |
| Geoid / height system | none |  |  |  | no |  | unknown | existing:local_file (EGM2008 fallback) | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** **to check:** No open LiDAR found: OpenTopography catalogue has no point clouds in Kenya; HDX search 'kenya lidar' returns only a biomass product. Any Nairobi LiDAR/3D city model (e.g. donor-funded projects) could not be checked because web search was unavailable..
- **DEM:** formats COG; CRS EPSG:4326 + EGM2008; attribution: Copernicus DEM, (c) DLR e.V. / Airbus, provided under COPERNICUS by the European Union and ESA; **to check:** Global layer only; licence URL not re-opened in this check. Survey of Kenya site (surveyofkenya.go.ke) did not answer; no national DEM offer found..
- **Orthophoto:** formats COG/GeoTIFF; CRS EPSG:4326 / UTM as uploaded; [source](https://map.openaerialmap.org/); attribution: Per image provider on OpenAerialMap (e.g. Help.NGO, Kenya Red Cross Society, HOT); **to check:** 23 images over Nairobi bbox; CC BY-SA ones need share-alike on derived tiles. No national open orthophoto found (Survey of Kenya imagery not offered openly as far as could be checked)..
- **Building footprints:** formats CSV (WKT), GeoTIFF (temporal); CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/temporal/); attribution: Google Open Buildings (cite Sirko et al. 2021, arXiv:2107.12283).
- **Cadastre:** CRS Arc 1960 / UTM (historic); [source](https://ardhisasa.lands.go.ke/); **to check:** Ardhisasa is a transactional land-registry platform; no open cadastral layer found..
- **Geoid / height system:** CRS Heights on Mombasa MSL datum; no national geoid grid published (none in PROJ-data); use EGM2008; [source](https://cdn.proj.org/files.geojson); **to check:** PROJ CDN index has no ke_* grids. Vertical datum name from general knowledge, not confirmed on a Survey of Kenya page..

## Notes

Sources reached: HDX CKAN API, OpenAerialMap API, OpenTopography catalogue, PROJ CDN index, Google Open Buildings pages, Ardhisasa (front page only). Kenya Open Data portal (opendata.go.ke, ArcGIS Hub) returns 'SB_0006: Subscription is canceled, the item is not accessible' for all items, so it is effectively offline. Survey of Kenya and RCMRD open-data hub did not answer usefully. Web search was unavailable, so KeNHA, KenGen and any Nairobi LiDAR/3D projects were not checked. Legal: the Survey Act (Cap 299) and Kenya Civil Aviation drone rules govern new surveys and aerial photography; the Act's text could not be loaded to confirm restrictions on reuse of existing mapping. National land cover: RCMRD/SERVIR and ESA CCI Africa 20 m 2016 exist but licence not checked; ESA WorldCover is the fallback.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
