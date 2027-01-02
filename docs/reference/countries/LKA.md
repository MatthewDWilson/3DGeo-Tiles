# Sri Lanka (LKA)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR. The Survey Department holds JICA-assisted LiDAR (about 7,800 km2 raw, DEM prioritised for 3,200 km2; Colombo, Gampaha, Nuwara Eliya, Kegalle, parts of Kandy and Badulla, about 2015-2018) and more is being procured (2025 World Bank-funded LiDAR DEM tender for landslide-prone districts), but none is published openly; reproduction needs Surveyor-General authorisation and a fee. The only open DEM found is a World Bank/ESA EO4SD product (CC BY 4.0): 20 m DEM for the Kelani Ganga and Attanagalu Oya catchments (RMSE 7.45 m, no better than Copernicus GLO-30) and a 0.5 m Pléiades tri-stereo 'precise DEM' over about 380 km2. Use global layers elsewhere.

**Legal limits:** Survey Act No. 17 of 2002: all aerial photography for surveying and mapping must be carried out under the direction and supervision of the Surveyor-General (s. 6), all national topographic mapping likewise (s. 7(1)); the Surveyor-General authorises use or reproduction of the Department's survey and land information and may levy a fee for it (s. 2(l)). No national-security or export clause found in the Act.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | point density not confirmed; DEM products of 0.5-1 m class | about 2015-2018 (JICA Capacity Development Project for Creating DEM Enabling Disaster Resilience); new acquisition tendered 2025 | request | yes | [Survey Department data; use or reproduction only with Surveyor-General authorisation and a fee (Survey Act 2002 s. 2(l)). No open licence found.](https://www.srilankalaw.lk/survey-act/) | no | manual | check |
| DEM | partial | 20 m (Kelani Ganga and Attanagalu Oya catchments); 0.5 m precise DEM (about 380 km2) | 2012 temporal coverage per catalogue; published June 2016; files updated 2019-04-24 | bulk | no | [Creative Commons Attribution 4.0; classified Public under the World Bank Access to Information Classification Policy.](https://datacatalog.worldbank.org/search/dataset/0039990/sri-lanka-digital-elevation-model) | yes | existing:http_file | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none found |  |  |  |  |  |  |  |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons and 2.5D Temporal heights (South Asia covered); OSM; via Overture. Survey Department 1:10,000 digital topographic vector (buildings layer) is sold, not open. | 2023 | bulk | no | [Global layers (Open Buildings CC BY 4.0 / ODbL; OSM ODbL). See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** CRS SLD99 / Sri Lanka Grid 1999 (EPSG:5235), heights above MSL (unconfirmed); [source](https://www2.jica.go.jp/en/evaluation/pdf/2019_201400516_4_f.pdf); **to check:** Area figures (7,800 km2 / 3,200 km2) and districts come from a web-search excerpt of JICA reports; the JICA PDF opened but its text could not be extracted. survey.gov.lk returned only an empty shell (WebFetch) and HTTP 406 from its WAF (curl), so no Survey Department product list or price schedule was opened. 'no' for derived redistribution is a reading of s. 2(l) (reproduction needs authorisation), not an explicit licence term..
- **DEM:** formats GeoTIFF in ZIP; CRS SLD99 (file names say sld99); [source](https://datacatalogfiles.worldbank.org/ddh-published/0039990/1/DR0049799/c4_vaessa_precise_dem_0.5m_sld99.zip); attribution: World Bank Group / ESA EO4SD (VaeSSA) 'Sri Lanka - Digital Elevation Model'; contains Pléiades imagery-derived heights; **to check:** Licence confirmed on the World Bank Data Catalog page and the energydata.info CKAN API (license_id CC-BY-4.0). Product sheets (opened): 20 m DEM is from SPOT DEM + SRTM X-SAR, validated against 140 Survey Department points (mean error -4.7 m, SD 5.81 m, RMSE 7.45 m); 0.5 m DEM is from Pléiades tri-stereo, mean absolute vertical accuracy up to ±2 m, '380 km2 area in Eastern Sri Lanka', whereas the catalogue text places both DEMs in the Kelani/Attanagalu catchments (western). Footprint must be checked from the raster header before use. Whether the CC BY grant fully clears Airbus Pléiades licence terms for a derived DEM is not stated..
- **Building footprints:** formats GeoParquet, CSV, GeoTIFF; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings; OpenStreetMap contributors; Overture Maps Foundation.

## Sub-national entries

| Unit | Route | LiDAR | Other open data | Licence | Access | Verify |
|---|---|---|---|---|---|---|
| [EO4SD/VaeSSA precise DEM area (about 380 km2; location given inconsistently, see verify_note)](https://datacatalog.worldbank.org/search/dataset/0039990/sri-lanka-digital-elevation-model) | B | none |  | CC BY 4.0 | http_file (World Bank Data Catalog zip) | check |

## Notes

Reached: srilankalaw.lk Survey Act text, World Bank Data Catalog page, energydata.info CKAN API (the HTML page returned 403), two VaeSSA product sheets (text extracted). Unreachable/empty: survey.gov.lk (shell page via WebFetch; HTTP 406 via curl). The Survey Department sells maps and digital data online (e-SAMA service, 2016 performance report, via search); East View resells 1:10,000 topographic sheets (1981-2004). The 2025 Ministry of Agriculture, Livestock, Land and Irrigation tender (World Bank Climate Resilience MPA) will add LiDAR DEMs for Kandy/Matale, Nuwara Eliya/Badulla and Ratnapura/Kalutara/Galle/Matara clusters; licence of those outputs unknown - worth re-checking in 2027.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
