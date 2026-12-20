# Saudi Arabia (SAU)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, orthophoto or national DEM found. GEOSA's national base-map project (11,503 sheets, apparently 1:25,000, from SPOT 6/7 with DSM, DTM, roads, hydrography and a building layer) publishes through the National Geospatial Platform (geoportal.sa) under a 'defined publication policy'; the platform rejected automated requests, and GEOSA's own 2025 UN-GGIM presentation names the lack of easily accessible free open data as a challenge. GEOSA's open-data page offers only samples (geographic names, seabed classification, standards, topographic map samples) under the national open data licence. Use global layers (Copernicus DEM, Overture/OSM, Google Open Buildings, Sentinel-2, WorldCover).

**Legal limits:** GEOSA (General Authority for Survey and Geospatial Information) regulates the whole surveying, geospatial-information and imaging sector except Ministry of Defence work, under its Regulation approved by Council of Ministers Resolution No. 90 of 5/2/1442 AH (22 Sep 2020). The Regulation makes GEOSA responsible for licensing all sector activities, for the security and confidentiality of the geospatial data it provides and markets, and for a pricing policy for its products (Arts. 4, 6, 10). Aerial imaging and surveying, panoramic imaging and hydrographic surveying each need a GEOSA geospatial work permit (applicants submit data-collection/deletion and disclosure policies and an outputs-sharing acknowledgement). GACA Part 48 requires registration of any drone carrying a survey/geospatial sensor, registrable only by Saudi citizens or lawfully resident foreigners.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  |  | [No open LiDAR found. Any airborne survey needs a GEOSA aerial imaging and surveying permit.](https://www.geosa.gov.sa/en/products/Permits) | unknown |  | check |
| DEM | national | DSM/DTM from SPOT 6/7 stereo for the 11,503-sheet base map; GEOSA aerial survey lists elevation products at 3, 5 and 10 m | project page last modified 2023-12-26; dates not stated | portal | yes | [GEOSA product; provided and marketed by GEOSA under its pricing policy and confidentiality duty (Regulation Arts. 4, 6, 10). No open licence found for elevation data.](https://www.geosa.gov.sa/en/Pages/organization.aspx) | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national | SPOT 6/7 pan-sharpened (1.5 m class) for the base map; aerial imagery for some areas |  | portal | yes | [GEOSA product; 'defined publication policy' on the National Geospatial Platform; terms not seen.](https://www.geosa.gov.sa/en/Pages/nationalgeospatialplatform.aspx) | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Overture (Microsoft ML footprints and OSM; Google Open Buildings v3 does not cover the Arabian Peninsula, to be confirmed); GEOSA base-map building layer not open |  | bulk | no | [Global layers (Overture buildings ODbL). See _global.yml.](https://docs.overturemaps.org/attribution/) | yes | existing:overture | check |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://www.geosa.gov.sa/en/Pages/nationalgeospatialplatform.aspx); **to check:** Absence based on GEOSA pages and web search; geoportal.sa returned 'The requested URL was rejected' (WAF) so its catalogue was not seen. A Riyadh digital twin exists on GEOSA's platform (2024 GWF presentation, via search), source data and access unknown..
- **DEM:** CRS KSA-GRF17 (Saudi geodetic reference frame) (unconfirmed); [source](https://geosa.gov.sa/en/About/NationalProject/ProductionProjects/FirstProject/Pages/ProjectPhasesTargets.aspx); **to check:** Resolutions 3/5/10 m come from a search excerpt of GEOSA's aerial survey page (now HTTP 404). The project page gives the scale as '1:000,25' (likely 1:25,000). Whether any of this is downloadable on geoportal.sa, and under what terms, could not be checked. CRS from general knowledge, not an opened page..
- **Orthophoto:** [source](https://www.geoportal.sa/); **to check:** geoportal.sa blocked automated access; terms of use not read. SPOT 6/7 resolution from general knowledge (1.5 m pan-sharpened); Airbus licence terms would also constrain any redistribution..
- **Building footprints:** formats GeoParquet; CRS EPSG:4326; [source](https://docs.overturemaps.org/); attribution: Overture Maps Foundation; OpenStreetMap contributors; Microsoft; **to check:** Google Open Buildings v3 coverage of Saudi Arabia not checked (its coverage is Africa, South/Southeast Asia, Latin America and the Caribbean); Overture coverage there was not checked in this pass..

## Notes

Reached: geosa.gov.sa pages (Regulation/statute, Permits, National Geospatial Platform, national project, control and compliance list, open data page shell; last modified 2024-08-27). Unreachable: geoportal.sa (WAF rejection), open.data.gov.sa (timeout; national open data licence text therefore not read; secondary sources say it permits reuse and redistribution with licence and notices kept, and it is a custom licence, not CC), GEOSA aerial survey page (404). GEOSA's open-data page links to the DGA 'Raqmi' platform-licence page and lists only samples, nothing usable for terrain or buildings. GEOSA also runs a licensing portal (geo-licensing.geosa.gov.sa) with a GEOSandbox (guideline May 2025) for geospatial solutions.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
