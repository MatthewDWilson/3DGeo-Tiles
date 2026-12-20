# Panama (PAN)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, DEM or orthophoto found. The Instituto Geográfico Nacional "Tommy Guardia" (IGNTG, part of ANATI) has 30 cm orthophotos of about 30 towns (7,000 km2) and an airborne-SAR DTM/DSM at 1:25,000 from the 2011-2013 Cartografía Digital project. Its public ArcGIS server (sigigntg.anati.gob.pa) serves only vector layers openly; the imagery folders ('imágenes', 'servicios_img') return 'Token Required'. The Panama Canal Authority (ACP) holds project LiDAR (e.g. Río Bayano 2017, >12 pts/m2) as study deliverables, not open data. ANATI put out a $14.5 M tender in October 2026 for new national imagery and LiDAR (9 cm / 20 pulses/m2 urban, 22 cm / 5 pulses/m2 rural, 75,325 km2, 2027-2029), with no statement on open access. Use the global layers: Copernicus DEM, Sentinel-2, WorldCover, Overture.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | ACP project surveys, e.g. Río Bayano basin 2017: required mean density 12 pts/m2, 1 km x 1 km classified LAS tiles | 2017 (Bayano); national programme tendered 2026 for 2027-2029 | request | no | Not published as open data; the ACP report describes deliverables to ACP only | unknown | manual | check |
| DEM | national | Airborne SAR DTM/DSM for 1:25,000 mapping (grid spacing not stated) | 2011-2013 (Cartografía Digital project, SIRGAS epoch 2011.597) | request | yes | Not open: IGNTG sells cartographic products (catalogue with prices); imagery services on the IGNTG ArcGIS server need a token | unknown | manual (fall back to existing:grid_tiles with Copernicus DEM GLO-30) | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | 30 cm optical orthophotos, about 30 urban centres (7,000 km2), 1:5,000 mapping | 2011-2013 | request | yes | Not open (imagery folders on https://sigigntg.anati.gob.pa/arcgisserver/rest/services return 'Token Required') | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | none |  |  |  | no |  | unknown | existing:overture | check |
| Cadastre | national | ANATI titled parcels (Fincas_tituladas_v1, PREDIOS_TITULADOS_MIGRADOS, FINCAS_MADRES) as ArcGIS FeatureServers |  | API | no | No licence stated on the services | unknown | new: ArcGIS FeatureServer query | check |
| Geoid / height system | none |  |  |  | no |  | unknown | existing:local_file (EGM2008 fallback) | check |
| Land cover | national | Asner et al. GAO forest canopy height and carbon (LiDAR-calibrated, 1 ha) - not a land-cover map | 2012 data, published 2021 | bulk | no | [CC BY 4.0 (Zenodo record); citation of dataset and Asner et al. 2013 required](https://zenodo.org/records/4624240) | yes | existing:http_file |  |

### Layer details

- **LiDAR point clouds:** formats LAS; [source](https://pancanal.com/wp-content/uploads/2021/09/Estudios-Topograficos_Bayano.pdf); **to check:** No open point cloud found (OpenTopography catalogue API for the Panama bbox: 0 datasets). The new ANATI programme (tender published 2026-10-13, bids due 2026-12-15, per La Estrella de Panamá 2026-12-09: https://www.laestrella.com.pa/home/la-nueva-cartografia-de-panama-costara-145-millones-AM27905511) would give national LiDAR, but its data policy is not stated. The Smithsonian (STRI) holds LiDAR and drone DSMs for Barro Colorado Island (forest research only); not checked further. Re-check in 2028..
- **DEM:** CRS SIRGAS (SIR11P01 = ITRF2008), UTM 17N; [source](https://www.sirgas.org/fileadmin/docs/Boletines/Bol18/03_Agrazal_2013_Proyecto_Cartografia_Digital_Panama.pdf); **to check:** Product facts are from the 2013 IGNTG presentation (SIRGAS bulletin 18). The IGNTG site (ignpanama.anati.gob.pa) and ANATI (www.anati.gob.pa) returned HTTP 520 on 2026-12-19, so the product catalogue and terms could not be read..
- **Orthophoto:** formats ArcGIS ImageServer/MapServer (token); CRS SIRGAS / UTM 17N; [source](https://sigigntg.anati.gob.pa/arcgisserver/rest/services?f=json); **to check:** Whether the imagery can be licensed or requested, and on what terms, was not established (IGNTG site down). Use Sentinel-2..
- **Building footprints:** [source](https://sigigntg.anati.gob.pa/arcgisserver/rest/services/Hosted?f=json); **to check:** No building layer among the open IGNTG/ANATI ArcGIS services (31 Hosted services: cadastre, comarcas, rivers, towns, grids, CORS). The 1:5,000 cartography from the 2011-2013 project may include buildings, but it is not served openly..
- **Cadastre:** formats ArcGIS FeatureServer; [source](https://sigigntg.anati.gob.pa/arcgisserver/rest/services/Hosted?f=json); **to check:** Listed without a token; layer contents and terms not checked. Not needed for 3D Tiles..
- **Geoid / height system:** CRS SIRGAS-based national frame; heights from the national levelling network; [source](https://sigigntg.anati.gob.pa/arcgisserver/rest/services?f=json); **to check:** No national geoid grid found; the IGNTG services list only CORS and geodetic network layers..
- **Land cover:** formats GeoTIFF; [source](https://zenodo.org/records/4624240); attribution: Asner, G.P. et al. 2021. Global Airborne Observatory: Forest canopy height and carbon stocks of Panama (v1.0). Zenodo. doi:10.5281/zenodo.4624240; **to check:** At 1 ha it adds little over ESA WorldCover; MiAmbiente's national forest cover map was not checked..

## Notes

Reached: sigigntg.anati.gob.pa (ArcGIS REST 11.5: 13 root services, 31 Hosted; imagery folders need a token), pancanal.com (ACP Bayano LiDAR report, September 2017), sirgas.org (IGNTG 2013 project slides), cepal.org (IPDE slides: IPDE created by Decreto Ejecutivo 51 of 2013; '10 WFS de 7 instituciones y 3 WMS de 2 instituciones'), zenodo.org, OpenTopography API, La Estrella de Panamá. Not reached: ignpanama.anati.gob.pa and www.anati.gob.pa (HTTP 520), www.datosabiertos.gob.pa (no connection), ipde.gob.pa (redirect only). The national open-data licence was therefore not read. Expect a re-check once the 2027-2029 ANATI LiDAR is delivered: it could make Panama route A if published openly.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
