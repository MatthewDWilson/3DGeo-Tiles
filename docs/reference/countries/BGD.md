# Bangladesh (BGD)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, no open national DEM or orthophoto. SoB describes a whole-country DEM and a 50 cm national orthophoto (25 cm for divisional cities), sold through its price-and-order system, not under an open licence. Use global layers (Copernicus DEM; FABDEM or other bare-earth global DEMs are relevant in this flat delta; Overture/OSM; Google Open Buildings; Sentinel-2; WorldCover).

**Legal limits:** Survey of Bangladesh (SoB) is the national mapping agency under the Ministry of Defence; its map catalogue classifies products as restricted or non-restricted. The Official Secrets Act 1923, s. 3A (inserted 1956), bans making any photograph, sketch, plan, model or representation of a prohibited place or a notified area without a written government permit, lets the government require approval before publication, and carries up to 3 years' imprisonment. The Survey Act 1875 is still in force; a new Survey Act and an NSDI policy were in preparation as of 2020 (status unknown).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  |  | No national or city airborne LiDAR found. SoB lists LiDAR and UAV surveys as future plans (2018 presentation, via search) and tendered for a UAV LiDAR system in 2020; NGO drone LiDAR (Uttaran SURF-IT, coastal embankments, 2024) is project data, not published. | unknown |  | check |
| DEM | national | national DEM/DTM (resolution not confirmed) | production under way 2012 (UN-GGIM country report); later JICA-assisted NSDI/DEM work (2020 progress report) | request | yes | SoB product, sold through its price-and-order system; no open licence found. Restricted/non-restricted classification applies. | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national | 50 cm national; 25 cm divisional cities |  | request | yes | SoB product; no open licence found. | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons; Open Buildings 2.5D Temporal heights (South Asia covered); OSM; via Overture | 2023 | bulk | no | [Global layers (Open Buildings CC BY 4.0 / ODbL; OSM ODbL). See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://cptu.gov.bd/advertisement-goods/details-69891.html); **to check:** Absence based on web search; SoB's own sites could not be opened (sob.portal.gov.bd does not resolve; sob.gov.bd and www.sob.gov.bd fail TLS verification: self-signed / incomplete chain), so no current product list was checked..
- **DEM:** CRS BTM (Bangladesh Transverse Mercator) / Gulshan 303 datum; heights above PWD or SoB MSL datum (unconfirmed); [source](https://sob.portal.gov.bd/site/page/7ce70d3e-1e84-49c5-9ad4-6b596a0270ae/nolink/-); **to check:** Product facts come from search-result excerpts of SoB portal pages that could not be opened (DNS failure). Resolution, licence terms and price unknown. Treat as not usable for open publication..
- **Orthophoto:** [source](https://sob.portal.gov.bd/site/page/7ce70d3e-1e84-49c5-9ad4-6b596a0270ae/nolink/-); **to check:** As DEM: from search excerpts of an undated SoB page that could not be opened..
- **Building footprints:** formats GeoParquet, CSV, GeoTIFF; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings; OpenStreetMap contributors; Overture Maps Foundation.

## Notes

Reached: bdlaws.minlaw.gov.bd (Official Secrets Act 1923 s. 3A), cptu.gov.bd tender notice (via search). Unreachable: sob.portal.gov.bd (DNS), sob.gov.bd / www.sob.gov.bd (TLS chain fails; not bypassed), geospatialworld.net SoB 2018 presentation (HTTP 403). A 2021 SoB map catalogue (PDF on the portal, via search snippet) prices paper topographic sheets in taka per sheet and marks items 'Non-Restricted'; only small-scale maps (e.g. 1:1,000,000) are described as open for all. Bangladesh is very flat (most of the country below 10 m), so Copernicus GLO-30 (a DSM) is a weak terrain source; FABDEM (CC BY-NC-SA, non-commercial) is better but its licence limits redistribution.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
