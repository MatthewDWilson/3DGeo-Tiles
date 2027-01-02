# Qatar (QAT)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** Qatar has national LiDAR and ortho coverage made for the Centre for GIS (CGIS, Ministry of Municipality): LiDAR over all urban areas and the coastline (CGIS spec: 4 pts/m2, 5 cm vertical; the 2016-2020 national mapping contract reports >6 pts/m2 and a classified point cloud), a 5 m DEM at 10 cm vertical accuracy, and 20 cm national aerial photography (2022, from the Ministry's own survey aircraft). None of it is open: CGIS shares data with more than 100 government agencies over its national GIS network (GISnet) and sells maps and data to the public against a price list. The national open data portal (data.gov.qa, CC BY) holds no geospatial layers from the Ministry. Use global layers (Copernicus DEM, Overture/OSM, Sentinel-2, WorldCover).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | 4 pts/m2, 5 cm vertical (CGIS spec, urban areas and coastline); >6 pts/m2 in phase III of the 2016-2020 national mapping contract | 2016-2020 contract; later updates by the Ministry's own aerial survey system (from 2022) | request | yes | CGIS product, sold by price list or shared with government agencies; no open licence found. | unknown | manual | check |
| DEM | partial | 5 m posting, 10 cm vertical or better (urban areas and coastline), from LiDAR | 2016-2020 | request | yes | As LiDAR: CGIS price list; no open licence found. | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national | 20 cm | 2022 (whole-country aerial photography, Ministry of Municipality) | request | yes | CGIS product; no open licence found. | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Overture (OSM, Microsoft ML footprints); CGIS topographic vector building layer and QARS building numbering are not open |  | bulk | no | [Global layers (Overture buildings ODbL). See _global.yml. Google Open Buildings does not cover the Gulf.](https://docs.overturemaps.org/attribution/) | yes | existing:overture |  |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | national |  | 2020 | request | yes | Qatar Geoid 2020 (QG2020), gravimetric, from a 400-point gravity survey; distribution terms not found. | unknown | manual | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** CRS QND95 / Qatar National Grid (EPSG:2932); heights via Qatar Geoid 2020 (unconfirmed); [source](https://geodecisions.com/projects/2020/11/23/gis-services-for-the-national-mapping-of-the-state-of-qatar-2016-2020); **to check:** Specifications come from web-search excerpts of a CGIS page (gisqatar.org.qa/en/page2/projects.php) and the contractor's project page; the CGIS site is a JavaScript app whose content did not render (WebFetch and curl got only the shell) and the contractor page failed TLS verification (not bypassed). No licence or price list was opened, so derived_redistribution is 'unknown' rather than 'no'..
- **DEM:** CRS QND95 / Qatar National Grid (unconfirmed); [source](https://gisqatar.org.qa/en/page2/projects.php); **to check:** As LiDAR: from search excerpts; CGIS page content did not render..
- **Orthophoto:** [source](https://gulf-times.com/story/716135/Ministry-of-Municipality-completes-aerial-photography-to-update-digital-maps-of-Qatar); **to check:** Resolution and year from news excerpts via search (gim-international returned 403); not confirmed on a CGIS page..
- **Building footprints:** formats GeoParquet; CRS EPSG:4326; [source](https://docs.overturemaps.org/); attribution: Overture Maps Foundation; OpenStreetMap contributors; Microsoft.
- **Geoid / height system:** [source](https://gisqatar.org.qa/en/page2/projects.php); **to check:** From a search excerpt only. For global-route builds use EGM2008 with Copernicus DEM..

## Notes

QARS is the Qatar Area Referencing System, CGIS's property-identification and addressing system (more than 290,000 'My Address' building plates), not an elevation or imagery product; its data is shared with agencies, not published. Reached: data.gov.qa Opendatasoft catalogue API (2,333 datasets, almost all CC BY statistics; the 29 Ministry of Municipality datasets are agricultural/park statistics, none geospatial), The Peninsula 2022 article (CGIS shares integrated data with >100 agencies over a national GIS network; Ministry bought its own survey aircraft). Not reached or empty: gisqatar.org.qa (React app; content loaded from an API not probed further), www.gisqatar.org.qa/gportal ('CGIS File Sharing Portal', login), geodecisions.com (TLS error), gim-international.com (403). No Qatari law restricting geodata was opened; drone and aerial photography need civil-aviation and security permits in practice, but this was not verified, so no legal_limits field is given.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
