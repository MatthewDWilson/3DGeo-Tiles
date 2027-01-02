# Peru (PER)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-19

**Route C.** No open LiDAR found: IGN's national metadata catalogue has no LiDAR records, and ANA's sites (LiDAR along rivers) could not be reached. IGN publishes a national 12.5 m DEM (ALOS PALSAR mosaic, 2025) as a map service only, and drone orthophotos of small areas (1:1000) as view services. No national orthophoto, buildings or cadastre download was found. So: global route C. The GEOIDEP/GeoPerú terms (2026) do allow reuse and value-added services with attribution.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  | request | no | [None found as open data](https://www.geoidep.gob.pe/static/docs/terminos_condiciones.pdf) | unknown | manual | check |
| DEM | national | 12.5 m | produced July 2025 (record 2025-08-18) | WMS | no | [No licence in the record. IGN sells its products (Oficina de Comercialización). If published on GEOIDEP/GeoPerú, the platform terms allow reuse with attribution](https://www.geoidep.gob.pe/static/docs/terminos_condiciones.pdf) | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | 1:1000 drone orthophotos (small areas: Lima districts such as Breña and Pueblo Libre, Ica, Tacna, Ilo, Huaraz, Carhuaz, etc.; 55 records) | about 2017-2019 | WMS | no | [Metadata says 'No restrictions'; no licence named](https://www.geoidep.gob.pe/static/docs/terminos_condiciones.pdf) | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | none |  |  |  | no | [No official open building footprints found](https://www.geoidep.gob.pe/catalogo-nacional-de-servicios-web/descargas) | unknown | existing:overture (global footprints) | check |
| Cadastre | partial | IGN urban cadastral cartography 1:1000 (Huancayo, Puno) |  | WMS | no | [No licence found. COFOPRI and the national cadastre (SNCP) could not be reached](https://www.geoidep.gob.pe/static/docs/terminos_condiciones.pdf) | unknown | manual | check |
| Geoid / height system | national |  |  |  | no | [No national geoid grid found in IGN's catalogue ('geoide'/'geoidal': 0 records)](https://www.idep.gob.pe/) | unknown | existing:local_file (EGM2008 from PROJ-data) | check |
| Land cover | national |  |  | bulk | no | [MINAM Geoservidor 'intercambio de datos' (shapefiles) is listed on GEOIDEP; page returned 403, terms not read](https://www.geoidep.gob.pe/static/docs/terminos_condiciones.pdf) | unknown | manual | check |

### Layer details

- **LiDAR point clouds:** **to check:** IGN's GeoNetwork catalogue (CSW, portalgeo.idep.gob.pe:8443) has 0 records for 'lidar' and 'nube'. The GEOIDEP download list (22 entries) has no elevation data. ANA (ana.gob.pe, snirh.ana.gob.pe) timed out and geo.ana.gob.pe does not resolve, so ANA's river LiDAR (if public) could not be checked. OpenTopography has only research surveys of faults in southern Peru. No Lima city LiDAR/3D portal was checked (web search ran out). The licence_url is the GEOIDEP platform terms, shown because no LiDAR-specific page was found..
- **DEM:** formats map service (GetCapabilities); output GeoTIFF per metadata, not offered for download; CRS WGS 84; [source](https://portalgeo.idep.gob.pe:8443/geonetwork/srv/spa/catalog.search#/metadata/7a67a23c-8474-4b85-a22d-05acda5a395a); attribution: Instituto Geográfico Nacional (IGN), DEM del Perú - 12.5 m; **to check:** Only a service link (GetCapabilities) in the metadata, no download. It is an ALOS PALSAR mosaic (GAMMA), so probably not better than Copernicus GLO-30. Use Copernicus..
- **Orthophoto:** formats ArcGIS MapServer / WMS (view); [source](https://www.idep.gob.pe/geovisor/Imagenes); attribution: Instituto Geográfico Nacional (IGN); **to check:** No national orthophoto and no download. Use Sentinel-2..
- **Building footprints:** **to check:** Use Overture/OSM. Google Open Buildings v3 (CC BY 4.0 / ODbL) and 2.5D heights probably cover Peru; not checked (no web search). COFOPRI (cofopri.gob.pe) timed out..
- **Cadastre:** [source](https://portalgeo.idep.gob.pe:8443/geonetwork/srv/spa/catalog.search#/home); **to check:** COFOPRI site timed out. Not usable for building footprints..
- **Geoid / height system:** CRS SIRGAS/WGS 84; orthometric heights, probably via EGM2008; **to check:** From memory, IGN Perú adopted EGM2008 as its geoid model; not confirmed on an IGN page. Use EGM2008..
- **Land cover:** formats SHP; [source](https://geoservidor.minam.gob.pe/recursos/intercambio-de-datos/); **to check:** Probably holds the Mapa Nacional de Cobertura Vegetal (MINAM 2015) but not confirmed (403). Use ESA WorldCover..

## Notes

GEOIDEP/GeoPerú terms ("Aviso legal y descargo de responsabilidad", PDF dated 2026-05-28 in its file metadata): copyright stays with the providing entity and a download grants a right of use; users must cite the provider's licence and GeoPerú in any derived product; "se permite la reutilización de datos para diseñar y crear servicios de valor añadido, siempre que se mantenga la transparencia sobre la fuente". So derived redistribution is allowed at platform level, but each provider's own licence governs, and none of the relevant layers has one. Sources reached: geoidep.gob.pe (download list, geoportal list, terms PDF), idep.gob.pe (IGN IDE) and IGN's GeoNetwork CSW (searched: lidar, nube, ortofoto, modelo, geoide, catastro, edificaci, cobertura vegetal), the OpenTopography catalogue API. Not reachable: gob.pe/ign (418), ana.gob.pe and snirh.ana.gob.pe (timeout), geo.ana.gob.pe (no DNS), cofopri.gob.pe (timeout), geoservidor.minam.gob.pe (403). datosabiertos.gob.pe has no CKAN API and no relevant geodata on its front page. Web search ran out after one query, so ANA LiDAR, Lima municipal data and the national cadastre (SNCP) remain unchecked. IGN sells its cartography through its Oficina de Comercialización.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
