# Nepal (NPL)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, orthophoto or national DEM. The Survey Department flew airborne LiDAR (1 m DTM, 0.15 m orthophoto) over about 20,000 km2 of the western Terai (Chitwan to Kanchanpur), with acquisition finished and processing ongoing by Oct 2022, but its products fall under the 2069 directive (paid, purpose-bound, no redistribution). Use global layers (Copernicus DEM, Overture/OSM, Google Open Buildings, Sentinel-2, WorldCover).

**Legal limits:** Survey Department digital data is released only under the 'Directive on Distribution, Use and Regulation of Digital Data, 2069' (approved by the Government of Nepal 2069-05-05 BS, i.e. Aug 2012; issued under rule 36 of the Land Survey and Measurement Rules 2058). Users apply stating their purpose, sign an agreement and pay the scheduled fee (cl. 6(1)-(2)); data may be used only for that purpose and may not be passed on to any other party in any form (cl. 7(1)-(2)); value-added products made within the stated purpose may be distributed 'according to law' (cl. 7(3) proviso). Supply to foreign persons or bodies may require prior approval of the Survey/Mapping Committee (napnaksa samiti) (cl. 6(6)). Annex 2 lists data that may not be distributed at all. Only 1:1,000,000 vector data is free to download (cl. 6(3)).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | 1 m DTM, 0.25 m stated accuracy; point density not published | acquired about 2019-2022 (processing ongoing Oct 2022) | request | yes | [Survey Department copyright; distribution only under the Directive on Distribution, Use and Regulation of Digital Data, 2069: application stating purpose, signed agreement, fee; use limited to the stated purpose; no onward distribution (cl. 7(2)).](https://dos.gov.np/content/120/guidelines-for-the-distribution--use-and-regulation/) | no | manual | check |
| DEM | national | DTM from 1:25,000/1:50,000 topographic base data (contours/spot heights); 1 m LiDAR DTM in the western Terai | topographic base 1990s, updated from ZY-3 imagery from FY 2075/76 BS (2018/19) | request | yes | [As LiDAR: Directive 2069, purpose-bound, fee, no redistribution.](https://dos.gov.np/content/120/guidelines-for-the-distribution--use-and-regulation/) | no | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | 0.15 m (LiDAR project, western Terai); 1:5,000 and 1:10,000 orthophoto of urban areas (Annex 1 of the directive) | various | request | yes | [Directive 2069: purpose-bound, fee, no redistribution.](https://dos.gov.np/content/120/guidelines-for-the-distribution--use-and-regulation/) | no | manual |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons; OSM (dense in Kathmandu Valley after 2015 earthquake mapping); via Overture | 2023 (Open Buildings v3) | bulk | no | [Global layers only (Open Buildings CC BY 4.0 / ODbL; OSM ODbL; Overture per-theme). See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | national | parcel maps (digital cadastre, Survey offices) |  | portal | yes | [Parcel data and x,y,z coordinate data held by the Cadastral Survey Branch and survey offices; distribution governed by the 2069 directive; owner details are not released (cl. 7(6)).](https://dos.gov.np/content/120/guidelines-for-the-distribution--use-and-regulation/) | no | manual | check |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://nepjol.info/index.php/NJG/article/view/39481); **to check:** Programme facts are from a Survey Department paper in the Journal on Geoinformatics, Nepal (Vol. 20, 2021) and an Oct 2022 Survey Department slide deck (via web search; the PDF itself was image-only). Completion, current coverage and whether the LiDAR products are now on the National Geoportal could not be checked: nationalgeoportal.gov.np timed out on every attempt. The directive's cl. 7(3) proviso (value-added products may be distributed 'according to law') might allow derived products in a negotiated agreement; read as 'no' for open publication..
- **DEM:** CRS Nepal 1981 / Everest 1830, Modified UTM (MUTM) zones; heights above mean sea level; [source](https://dos.gov.np); **to check:** Product list and prices are in Annex 1/3 of the directive (scanned PDF, read in part); current geoportal offer not reachable. CRS from general knowledge of Nepal's MUTM system, not from an agency page opened today..
- **Orthophoto:** [source](https://dos.gov.np).
- **Building footprints:** formats GeoParquet, CSV; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings; OpenStreetMap contributors; Overture Maps Foundation.
- **Cadastre:** [source](https://merokitta.dos.gov.np/); **to check:** merokitta.dos.gov.np (parcel lookup) linked from dos.gov.np, not opened..

## Notes

Reached: dos.gov.np (home page and directive page), the directive PDF on giwmscdnone.gov.np (scanned Nepali; pages 1-4 and part of Annex 1 read from the page images), nepjol.info article page. Unreachable: nationalgeoportal.gov.np (timeout, WebFetch and curl). A 2017 Survey Department presentation (via search) says only 1:1M map data and administrative boundaries are free online; the directive confirms this. Other LiDAR in Nepal is research-only: OpenTopography TLS of 2015 Gorkha landslides (CC BY 4.0) and 2019 Khumbu Glacier helicopter LiDAR (Dryad), not useful for a general AOI. Kathmandu Metropolitan City has only announced plans for LiDAR 3D city mapping. A Nepal geoid model is reported (e.g. for the 2020 Everest re-measurement; not checked on an agency page) but no open grid was found; use EGM2008 with Copernicus DEM.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
