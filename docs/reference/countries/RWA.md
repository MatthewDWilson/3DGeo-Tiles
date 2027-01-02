# Rwanda (RWA)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR and no open orthophoto. The National Land Authority (NLA/RLA, formerly RLMUA) holds a 0.25 m national aerial survey (2008-09) with a DTM, and a JICA-supported LiDAR survey of Kigali (2021-25) with a 3D city model, but neither is published openly. Its NSDI hub (geodata.rw) publishes vector layers, whose licence note forbids passing them to third parties without RLA permission. One upgrade over the global layers: a national 10 m DEM (NLA/WASAC) is on UNDP GeoHub, listed as CC BY 4.0 (licence stated by UNDP, not by NLA). Otherwise use Copernicus DEM, Overture/Google Open Buildings, Sentinel-2 and WorldCover.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial |  | 2021-2025 (JICA Project for Large-Scale Mapping and Urban Mobility Improvement, Kigali) | request |  | No open licence found. The project's topographic maps are said to be on geodata.rw; no LiDAR point cloud, DSM or 3D model is listed there (ArcGIS portal search for 'lidar' and 'DSM': no raster results, 2026-12-19). | unknown | manual | check |
| DEM | national | 10 m | file dated 2023-09-21; source survey year not stated | bulk | no | [CC BY 4.0 (as listed on UNDP GeoHub; access level Public)](https://geohub.data.undp.org/data/00d5add9be37e465398b081683c3ec03) | conditional | existing:http_file (single GeoTIFF; GeoHub link carries a SAS token that expires, so the URL is not stable) | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national | 0.25 m | 2008-2009 | request |  | No open licence found. NLA geodata.rw has an 'Orthophotos' data-store item and an 'Ortho Maker' app but no public download. | unknown | manual | check |
| 3D buildings | partial |  | 2021-2025 | request |  | Kigali 3D city model from the JICA LiDAR project (press reports); not published. | unknown | manual | check |
| Building footprints | national | Google Open Buildings v3 polygons (RWA listed); Open Buildings 2.5D Temporal heights 2016-2023 (Africa, 4 m effective); OSM; via Overture | 2023 | bulk | no | [Open Buildings: CC BY 4.0 or ODbL 1.0 at the user's choice; 2.5D Temporal: same. See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | national | parcels from Land Tenure Regularisation (2009-2013) |  | request |  | No open cadastre layer on the NSDI hub (36 public items, all thematic/admin vector layers, 2026-12-19). | unknown |  | check |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://www.lands.rw/updates/news-detail/the-city-of-kigali-sets-to-improve-its-mapping-and-urban-mobility-systems); **to check:** LiDAR use and a 3D city model come from press reports (ktpress.rw 2025-03, newtimes.co.rw, via search); the NLA news page names the JICA project but not the sensor, density or access terms. Treat as not openly available..
- **DEM:** formats GeoTIFF; [source](https://geohub.data.undp.org/data/00d5add9be37e465398b081683c3ec03); attribution: National Land Authority (NLA) and WASAC, Rwanda, via UNDP GeoHub; **to check:** The CC BY 4.0 licence is asserted by the UNDP GeoHub uploader; no NLA/WASAC page confirming it was found, and NLA's own geodata.rw layers carry a 'no transfer to third parties without RLA permission' note. Vertical datum, source (probably the 2008-09 photogrammetric DTM, not confirmed) and whether it is DTM or DSM are not stated. Confirm with NLA before publishing derived tiles..
- **Orthophoto:** [source](https://geodata.rw/portal/sharing/rest/content/items/bd12f2fe6b2b49b1b54326722ee28ed1); **to check:** The 0.25 m / 2008-09 figures come from the NLA Contours item description ('DTM produced from high resolution (0.25 meters) aerial photographs acquired in 2008/09'). Access terms for the imagery itself were not found; a 2023 paper (MDPI Urban Sci.) calls the 2008 orthophoto basemap outdated..
- **3D buildings:** [source](https://www.ktpress.rw/2025/03/highly-accurate-topographic-maps-for-kigali-were-produced/); **to check:** Known only from press reports via search; no access route found..
- **Building footprints:** formats GeoParquet, CSV, GeoTIFF; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings; OpenStreetMap contributors; Overture Maps Foundation.
- **Cadastre:** [source](https://nsdi-rla.hub.arcgis.com/); **to check:** Parcel data are held in NLA's land administration system; access terms not checked..

## Notes

Reached: lands.rw (Land use and mapping page, Kigali JICA news), geodata.rw ArcGIS portal REST search (Contours item licence: 'This layer shall not be transferred to third party without RLA's permission'; contours 25 m from the 2008-09 DTM, SRTM where no aerial cover), nsdi-rla.hub.arcgis.com item API (36 public vector items, no rasters), UNDP GeoHub (10 m DEM), OpenAerialMap API (15 images over Rwanda, mostly Maxar CC BY-NC; none over Kigali), OpenTopography catalogue (none), HDX CKAN (no elevation/imagery). World Bank data catalogue API was rate-limited (HTTP 429) and not searched. The geodata.rw 'Custom_elevation' image service returned HTTP 500. NLA's CORS network data are distributed free of charge. Rwanda's projected CRS and height datum were not confirmed.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
