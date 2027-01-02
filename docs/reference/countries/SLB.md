# Solomon Islands (SLB)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-19

**Route C.** No open LiDAR, DEM or orthophoto found. A Honiara LiDAR + imagery survey (AAM, May-June 2017, commissioned by the Ministry of Health and Medical Services) is mentioned in a UN-Habitat profile but is not published. A 2025 Ministry of Lands drone-LiDAR tender (Koehoto, Central Guadalcanal, about 6,000 ha) says all outputs remain the exclusive property of the Government. Use the global layers.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial |  | 2017 (Honiara, AAM for MHMS); 2025-26 drone LiDAR tender for Koehoto, Guadalcanal | request | no | [Not published. 2025 tender ToR: all geospatial data 'shall remain the exclusive property of the Government of Solomon Islands'.](https://solomons.gov.sb/portal_tender/wp-content/uploads/2025/11/TERMS-OF-REFERENC-v-4-1.docx) | unknown | manual | check |
| DEM | none |  |  |  | no |  | unknown | existing:grid_tiles |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  |  | no |  | unknown | existing:stac_api |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national |  | PCRAFI II exposure 2024 | portal | no | PCRAFI II 'Residential Buildings, Solomon Islands, 2024' on pacificdata.org: licence 'not specified' (search snippet). Earlier PCRAFI building exposure (e.g. Kiribati on risk.spc.int) is ODbL/OpenDRI/OSM. | unknown | existing:overture | check |
| Cadastre | none |  |  |  | no |  | unknown | manual |  |
| Geoid / height system | none |  |  |  | no |  | unknown | existing:local_file | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** **to check:** Both surveys known only from search snippets (the UN-Habitat Wind Valley profile PDF could not be text-extracted here; the tender docx was not opened). Extent, density, custodian and any release of the 2017 Honiara LiDAR unknown; the World Bank Honiara Flood Risk Study (2021) may have used it. No OpenTopography or LINZ STAC collection for the Solomon Islands..
- **DEM:** **to check:** No open national DEM found; use Copernicus GLO-30..
- **Orthophoto:** **to check:** No open orthophoto found (2017 Honiara imagery unpublished); use Sentinel-2..
- **Building footprints:** formats GeoJSON; CRS EPSG:4326; [source](https://uatweb.pacificdata.org/data/dataset/residential-buildings-solomon-islands-2024-918); attribution: PCRAFI Programme (SPC/World Bank) if used; **to check:** PCRAFI page returned 403 and risk.spc.int API was unreachable, so the licence and whether the data are footprints or points could not be confirmed. Recommended: Overture/OSM footprints (overture adapter)..
- **Cadastre:** [source](https://solomons.gov.sb/?p=597); **to check:** Ministry of Lands, Housing and Survey (Geographic Operations Group; Survey and Cadastral Information Division) holds it; no open portal. UN-SALB lists no available geospatial datasets for the country..
- **Geoid / height system:** CRS Solomon 1968 (EPSG:4718, datum 6718, International 1924; transformations to WGS 84 EPSG:15807 Guadalcanal +/-25 m, EPSG:15805 New Georgia/Gizo); heights provisional, referred to High Water Mark; [source](https://epsg.io/6718-datum); **to check:** No national geoid grid or modern gravity-related height datum found; Honiara tide-gauge benchmarks (Geoscience Australia levelling reports, PSMSL) only. Use EGM2008 orthometric heights. Datum facts from search snippets of epsg.io and an FIG 2013 Solomon Islands presentation, not opened directly..

## Notes

Sources reached: web search (until the session budget ran out), solomons.gov.sb (via search), epsg.io (via search). Not reachable: pacificdata.org CKAN API and uatweb.pacificdata.org (403), risk.spc.int GeoNode API (non-JSON/blocked), terranova.org.au (timeout). LINZ nz-imagery/nz-elevation STAC: no Solomon collections. The SPREP Solomon Islands environment portal (solomonislands-data.sprep.org) uses the 'SPREP Public Licence', which is CC BY-NC-SA 4.0 (read from https://pacific-data.sprep.org/resource/public-data-license-agreement-0 and its .docx) - non-commercial, so its datasets would not suit derived public 3D Tiles.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
