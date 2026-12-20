# Ethiopia (ETH)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, national DEM, orthophoto or 3D buildings. National aerial photography and orthophoto (e.g. 15 cm for some cities) are produced by EGII/SSGI and city administrations but not published openly; SSGI's public website is a JavaScript shell and its NSDI host shows only an IIS default page. OpenTopography holds a few 0.5 m Pleiades stereo DEMs of Rift volcanoes (research, licence 'Not Provided'). HOT/ESA drone imagery on OpenAerialMap (CC BY 4.0) covers small sites, but none in Addis Ababa. Use global layers.

**Legal limits:** Ethiopian Geospatial Information Agency Re-establishment Proclamation No. 1079/2018 (Federal Negarit Gazette No. 32, 8 March 2018) makes the agency (later EGII, merged in 2021-22 into the Space Science and Geospatial Institute, SSGI) the coordinator and central archive of geospatial data and regulates the right to carry out geospatial activities and the ownership of geospatial information; military and national-security geodata are excluded from its scope. The full text could not be opened (FAOLEX 403, PolicyVault refused connection), so the exact permit and dissemination clauses are unconfirmed.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  |  | No national or Addis Ababa airborne LiDAR found. The OpenTopography Ethiopian point clouds are photogrammetric (Pleiades stereo, Lee Adoyta drone SfM), not LiDAR. | unknown |  | check |
| DEM | partial | 0.5 m (Pleiades stereo DEMs: Fentale, Gedemsa, Urji/Chabbi (Corbetti), Dabbahu volcanoes) | 2014-2017 imagery; published 2019 | bulk | no | [OpenTopography 'Use License: Not Provided'](https://portal.opentopography.org/dataspace/dataset?opentopoID=OTDS.022019.32637.1) | unknown | existing:http_file (OpenTopography dataspace files), but licence blocks use | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | drone orthomosaics, a few cm (HOT ESA Hub) | 2006-2026 scenes on OAM | API | no | [Per-scene OpenAerialMap licence; the HOT/ESA Hub uploads (about 70 of 114 scenes) are CC BY 4.0. Only 2 scenes over Addis Ababa (Maxar CC BY-NC 4.0 and a 'virtual bing image').](https://api.openaerialmap.org/meta?bbox=33.0,3.4,48.0,15.0&limit=500) | conditional | new: OpenAerialMap catalogue API with per-scene licence filter | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 (ETH listed); Open Buildings 2.5D Temporal heights 2016-2023; Microsoft Global ML footprints (Ethiopia included, 3.3M added 2024-12; CDLA Permissive 2.0); OSM | 2023-2024 | bulk | no | [Open Buildings: CC BY 4.0 or ODbL 1.0 (user's choice); Microsoft: CDLA Permissive 2.0. See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://portal.opentopography.org/API/otCatalog?productFormat=PointCloud&minx=33&miny=3.4&maxx=48&maxy=15&detail=true&outputFormat=json); **to check:** Absence based on catalogue queries and web search only; SSGI product lists could not be read..
- **DEM:** formats GeoTIFF, LAZ; CRS EPSG:32637; [source](https://portal.opentopography.org/dataspace/dataset?opentopoID=OTDS.022019.32637.1); attribution: J. Hunt, University of Oxford; COMET (NERC); OpenTopography; **to check:** Research DEMs of remote volcanoes (~180 km2 each), no stated licence; not relevant for towns. National DEM: none open..
- **Orthophoto:** formats COG; CRS EPSG:4326 metadata; [source](https://api.openaerialmap.org/meta?bbox=33.0,3.4,48.0,15.0&limit=500); attribution: Per scene (e.g. Humanitarian OpenStreetMap Team - ESA Hub); **to check:** Uploader-declared licences; small scattered sites. Whether drone capture and publication complied with Ethiopian permit rules is not known. National orthophoto (SSGI/city) not open..
- **Building footprints:** formats GeoParquet, CSV, GeoTIFF; CRS EPSG:4326; [source](https://github.com/microsoft/GlobalMLBuildingFootprints); attribution: Google Open Buildings; Microsoft; OpenStreetMap contributors; Overture Maps Foundation.

## Notes

Reached: OpenTopography catalogue API and dataspace page, OpenAerialMap API, HDX CKAN (only admin boundaries and settlements for Addis Ababa; no elevation/imagery), ecolex.org (Proclamation 1079/2018 summary), Google Open Buildings and Microsoft footprints pages. Unreachable: ssgi.gov.et (title only, JavaScript app), nsdi.ssgi.gov.et (IIS default page), egii.gov.et (no response), FAOLEX full text (HTTP 403), policyvault.africa (connection refused). World Bank data catalogue API rate-limited (HTTP 429). Addis Ababa University theses (via search) describe photogrammetric DSM/orthophoto of Addis sub-cities and a 15 cm GSD aerial survey of Dire Dawa, i.e. fine data exist but are held by government. SSGI said in 2024 it would share high-resolution satellite data free 'based on agreements' with in-country stakeholders - not an open licence.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
