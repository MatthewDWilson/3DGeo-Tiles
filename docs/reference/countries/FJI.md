# Fiji (FJI)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-20

**Route C.** No open national LiDAR, DEM or orthophoto found. LiDAR exists only for small areas (Nadi 2012, about 135 km2; Suva/Nadi and Rakiraki captures by Kahuto Pacific 2024-25) and is held by government or sold through the private Moana Data Service, with no published open licence. Use global layers (Copernicus DEM, Overture/OSM, Sentinel-2, WorldCover).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial |  | 2012 (Nadi, about 135 km2); 2024-2026 (Suva, Rewa and Nadi, roughly 700-1000 km2, Kahuto Pacific); Penang catchment, Rakiraki (Kahuto/SPC) | portal | yes | No licence published. The Kahuto data is hosted on the commercial Moana Data Service; the Nadi 2012 data is held by government (SPC Disaster Risks Programme). | unknown | manual | check |
| DEM | none |  |  |  |  | No open national DEM found. The Climate Change Division GIS platform (unosat-geodrr.cern.ch/apps/FJI/CCD) uses NASADEM (global). | unknown | existing:grid_tiles | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  |  |  | No open orthophoto found. The Ministry of Lands (FLIS, Vanua GIS portal) holds imagery, but no public download or licence was found. | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | none |  |  |  |  | No official open footprints found. Use Overture/OSM. | unknown | existing:overture | check |
| Cadastre | national |  |  | portal |  | Fiji Land Information System (FLIS), Ministry of Lands and Mineral Resources. No public open licence found. | unknown | manual | check |
| Geoid / height system | national |  |  |  |  |  | unknown |  | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** CRS EPSG:3460 (Fiji 1986 / Fiji Map Grid) assumed; not confirmed for these surveys; [source](https://pina.com.fj/2026/04/01/hidden-archaeological-landscapes-discovered-in-fiji-through-moana-data-services-lidar-technology/); **to check:** Re-checked 2026-12-19: lands.gov.fj and the Moana Data Services sites still do not connect; a web search found only news (e.g. April 2026: Suva and Nadi LiDAR 'available through the Moana Data Service' web platform) and no licence, price or terms page; SPC GeoNode has no Fiji elevation or imagery layers; fiji-data.sprep.org and the Pacific Data Hub CKAN API are blocked (403). Sources are news items and a UN-GGIM 2024 Kahuto presentation (ggim.un.org/meetings/2024/Suva_Fiji/documents/Day2_Kahuto.pdf), which says 'Open Platform to the Government and stakeholders' for 700 km2 of LiDAR and imagery. No access terms, prices or licence page could be found. The Moana and lands.gov.fj sites did not respond. The coverage figures disagree between sources (700, 800 and about 1000 km2)..
- **DEM:** **to check:** Use Copernicus GLO-30 (OpenTopography lists only global rasters for Fiji: COP30 and GEDTM30)..
- **Orthophoto:** [source](https://ggim.un.org/meetings/2024/Suva_Fiji/documents/Day4_UNGGIM_Vanua_GIS2.pdf); **to check:** lands.gov.fj could not be reached, and web search was used up before this could be checked..
- **Building footprints:** **to check:** Not checked on the Ministry of Lands site, which could not be reached..
- **Cadastre:** CRS EPSG:3460; [source](https://un-spider.org/fiji-land-information-system-department-land-and-survey-flis); **to check:** Exists as a government system; public access terms unknown..
- **Geoid / height system:** CRS Fiji 1986 (EPSG:4720, WGS72 ellipsoid); projected Fiji Map Grid EPSG:3460 (checked in the PROJ database and epsg.io); [source](https://epsg.io/3460); **to check:** No national geoid grid found in PROJ. The vertical datum is presumably Suva MSL (not confirmed). Use EGM2008 with the global layers..

## Notes

Reached: OpenTopography catalogue API (only global COP30/GEDTM30 over Fiji, no point clouds), LINZ nz-elevation/nz-imagery/nz-coastal STAC catalogues (NZ regions only, no Pacific), web search (news, UN-GGIM 2022/2024 presentations), epsg.io and the local PROJ database. Not reached: Pacific Data Hub CKAN (Cloudflare 403), fiji-data.sprep.org (403), lands.gov.fj (timeout). Web search ran out mid-task. If any Fiji data turns up on SPREP portals, note that the SPREP Public Licence is CC BY-NC-SA 4.0 (non-commercial; coordinator's note), so it is not open for our purposes. The Kahuto/Moana LiDAR is the only modern dataset; ask Kahuto Pacific about access.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
