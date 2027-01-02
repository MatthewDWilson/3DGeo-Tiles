# United Republic of Tanzania (TZA)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, no open national DEM or orthophoto from the Ministry of Lands (Surveys and Mapping Division). Dar es Salaam has many small open drone orthomosaics on OpenAerialMap (Ramani Huria / Tanzania Open Data Initiative, OMDTZ, 2015-2024, 2-7 cm) and a World Bank UAV LiDAR survey of the Msimbazi basin that was not found as open data. Zanzibar (Unguja and Pemba) has near-complete 7 cm drone orthophoto (Zanzibar Mapping Initiative, 2016-18) on OpenAerialMap under CC BY 4.0. Terrain everywhere from global DEMs.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial |  | c. 2018-2019 (UAV LiDAR, Msimbazi river basin, Dar es Salaam; World Bank Tanzania Urban Resilience Programme) | request |  | No open release found. The World Bank report comparing UAV photogrammetry and UAV LiDAR for the Msimbazi DTMs is listed but marked as not available. | unknown | manual | check |
| DEM | none found |  |  |  |  |  |  |  |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | 2-7 cm drone orthomosaics (Dar es Salaam wards; Zanzibar ~7 cm) | Dar es Salaam 2015-2024; Zanzibar 2016-2018 | API | no | [Per-scene licence in OpenAerialMap metadata. Zanzibar (provider: Commission for Lands (COLA), Revolutionary Government of Zanzibar; 483 scenes): CC BY 4.0. Dar es Salaam: OMDTZ, WeRobotics, 2020 TODI scenes CC BY 4.0; 15 Tanzania Open Data Initiative scenes from 2015 have no licence in the metadata; Maxar 2018 Dar mosaic CC BY-NC 4.0 (not usable).](https://api.openaerialmap.org/meta?bbox=39.1,-7.0,39.4,-6.6&limit=25) | conditional | new: OpenAerialMap catalogue API (/meta?bbox) with per-scene licence filter, then COG window reads | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 (TZA listed); Open Buildings 2.5D Temporal heights 2016-2023; Microsoft Global ML footprints (Tanzania release; CDLA Permissive 2.0; some heights); OSM (Dar es Salaam mapped in detail by Ramani Huria; Zanzibar buildings imported from ZMI, CC BY 4.0) | 2023 | bulk | no | [Open Buildings: CC BY 4.0 or ODbL 1.0 (user's choice); Microsoft: CDLA Permissive 2.0; OSM: ODbL. See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | partial |  |  | request |  | Held in ILMIS / the planned National Land Data Infrastructure (Ministry of Lands); no open access found. | unknown |  | check |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://documents.worldbank.org/curated/en/310991567574404522/Bathymetric-and-Topographic-Surveying-of-Flood-Prone-Rivers-in-Dar-Es-Salaam-Comparative-Case-of-UAV-Photogrammetry-and-UAV-LiDAR-for-Generation-of-Digital-Terrain-Models-for-Flood-Modelling-Purposes-Msimbazi-River-Dar-es-Salaam); **to check:** Known from World Bank document listing and a 2019 World Bank video page via search; the data's location and licence are unknown. Not on OpenTopography, HDX or OpenAerialMap. World Bank data catalogue API was rate-limited, so not searched..
- **Orthophoto:** formats COG; CRS EPSG:4326 metadata; GeoTIFF per scene; [source](https://api.openaerialmap.org/meta?bbox=38.9,-6.6,40.0,-4.8&limit=600); attribution: Per scene; for Zanzibar: Zanzibar Mapping Initiative / Commission for Lands, Revolutionary Government of Zanzibar; **to check:** Licences are those declared by uploaders in OAM metadata; no COLA or Ministry page confirming them was found (the OSM wiki 'Zanzibar Building Import' page, via search, says COLA released building data under CC BY 4.0 'adopted from the UAV imagery'). Drone orthophotos are not true orthos of a national programme and coverage of mainland Tanzania is patchy..
- **Building footprints:** formats GeoParquet, CSV, GeoTIFF; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings; Microsoft; OpenStreetMap contributors; Overture Maps Foundation.
- **Cadastre:** [source](https://www.tanzaniainvest.com/economy/national-land-database-digital-land-services); **to check:** From a press article via search; Ministry pages not opened..

## Sub-national entries

| Unit | Route | LiDAR | Other open data | Licence | Access | Verify |
|---|---|---|---|---|---|---|
| [Zanzibar (Unguja and Pemba)](https://api.openaerialmap.org/meta?bbox=38.9,-6.6,40.0,-4.8&limit=600) | C | none |  | CC BY 4.0 (OAM metadata) | OpenAerialMap API | check |
| [Dar es Salaam](https://api.openaerialmap.org/meta?bbox=39.1,-7.0,39.4,-6.6&limit=25) | C | UAV LiDAR, Msimbazi basin only, c. 2018-19, not open |  | per scene (OAM) | OpenAerialMap API | check |

## Notes

Reached: OpenAerialMap API (593 scenes in the national bbox: 483 COLA/RGoZ Zanzibar, 21 in Dar es Salaam), OpenTopography catalogue (no Tanzanian datasets), HDX CKAN (no elevation/imagery; only CTrees biomass), World Bank documents (via search). World Bank data catalogue API rate-limited (HTTP 429). No Ministry of Lands geoportal or data-sharing policy found; a 2021 paper (Ngereja, African J. Land Policy and Geospatial Sciences) describes the NSDI as not yet established. Drone flights need TCAA permits (and Ministry of Defence approval for foreigners) - this governs new capture, not the use of existing data, so no legal_limits entry.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
