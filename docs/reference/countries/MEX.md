# Mexico (MEX)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-20

**Route B.** Open LiDAR-derived DEMs from INEGI (5 m terrain and surface on 1:10,000 sheets, 1.5 m listed in the download portal) plus open 1:10,000/1:20,000 orthophotos, all under the INEGI Términos de Libre Uso (commercial use and derived works allowed, with attribution). No LiDAR point clouds in INEGI's current download catalogue (checked 2026-12-19; only DEMs), although INEGI distributed point clouds per 1:10,000 sheet in 2013-2019; route B.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | unknown (point clouds per 1:10,000 sheet; 9,126 sheets in the database at 31 May 2013 per a 2013 INEGI report to the UN) | unknown (mostly 2008-2013 campaigns?) |  | no | [INEGI Términos de Libre Uso de la Información (if distributed by INEGI)](https://www.inegi.org.mx/inegi/terminos.html) | unknown | manual |  |
| DEM | partial | 5 m LiDAR terrain (1:10,000 sheets); 1.5 m also listed; national CEM 3.0 at 15 m (also 30-120 m) | CEM 3.0 (portal build Aug 2025); LiDAR acquisition years not stated on the pages read | portal | no | [INEGI Términos de Libre Uso de la Información](https://www.inegi.org.mx/inegi/terminos.html) | yes | new: INEGI elevacionesmex download (DownloadFile.do?file=..., selection by sheet key, state or bbox, plus a coverage index shapefile) | check |
| DSM | partial | 5 m LiDAR surface (tipo superficie, first-to-last returns) | unknown | portal | no | [INEGI Términos de Libre Uso de la Información](https://www.inegi.org.mx/inegi/terminos.html) | yes | new: INEGI elevacionesmex download | check |
| Orthophoto | national | 1:10,000 and 1:20,000 orthophotos (GSD not stated on the pages read; typically 1-2 m) | unknown | portal | no | [INEGI Términos de Libre Uso de la Información](https://www.inegi.org.mx/inegi/terminos.html) | yes | new: WMS (http://gaiamapas2.inegi.org.mx/mdmCache/service/wms, layer MapaBaseOrtofoto) or manual sheet downloads | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | none |  |  |  | no | [No national official building footprints found (INEGI Marco Geoestadístico has blocks/manzanas, not buildings). Use Overture/Google Open Buildings/Microsoft footprints.](https://www.inegi.org.mx/inegi/terminos.html) | unknown | existing:overture | check |
| Cadastre | partial |  |  |  | no | Cadastre is municipal/state in Mexico; no national open cadastre found. | unknown | manual | check |
| Geoid / height system |  |  |  | bulk |  | [INEGI Términos de Libre Uso de la Información](https://www.inegi.org.mx/inegi/terminos.html) |  | local_file | check |
| Land cover |  |  |  |  |  | [INEGI Términos de Libre Uso de la Información](https://www.inegi.org.mx/inegi/terminos.html) |  |  | check |

### Layer details

- **LiDAR point clouds:** CRS unknown; [source](https://www.inegi.org.mx/temas/relieve/continental/); attribution: Fuente: INEGI, <nombre del producto>, <fecha de actualización>; **to check:** Checked 2026-12-19 in INEGI's own product catalogue API (/app/api/productos/interna_v2, map products search): the query 'nube' returns 3,401 products, all terrain/surface DEMs (5 m LiDAR-derived and 1.5 m, editions to 2026) in BIL/TIF/ASCII/GRID; no LAS/LAZ point-cloud product is listed. The Términos de Libre Uso page was confirmed (commercial use, derived works and redistribution allowed with credit to INEGI; no date on the page). Point clouds may still be supplied on request, not confirmed. Route stays B..
- **DEM:** formats ASCII grid, GRID, GeoTIFF (unconfirmed); CRS unknown (INEGI products are normally ITRF2008 geographic/LCC; not stated on the pages read); [source](https://www.inegi.org.mx/app/geo2/elevacionesmex/); attribution: Fuente: INEGI, Continuo de Elevaciones Mexicano 3.0 / Modelo Digital de Elevación de Alta Resolución LiDAR; **to check:** The portal offers terrain/surface DEMs from LiDAR, photogrammetry or both, at 1.5/5 m on 1:10,000 sheets and 15-120 m continuous (87,919 files listed). The share of the country with LiDAR 5 m and the CRS/vertical datum are not stated on the pages I could read. The LiDAR fact sheet (lidar_alta_resolucion.pdf) confirms 5 m terrain and surface models in ASCII and GRID..
- **DSM:** formats ASCII grid, GRID; CRS unknown; [source](https://www.inegi.org.mx/contenidos/temas/mapas/relieve/continental/metadatos/lidar_alta_resolucion.pdf); attribution: Fuente: INEGI, Modelo Digital de Elevación de Alta Resolución LiDAR, tipo superficie; **to check:** Coverage and years not stated. 5 m is too coarse for LoD2 roofs; at most LoD1 heights..
- **Orthophoto:** formats unknown; CRS unknown; [source](https://www.inegi.org.mx/temas/imagenes/ortoimagenes/); attribution: Fuente: INEGI, Ortofotos; **to check:** The topic page script confirms 1:10,000 and 1:20,000 ortho products and a WMS base layer. GSD, years, formats and download mechanism not visible (JavaScript-only page)..
- **Building footprints:** **to check:** Not checked whether Mexico City (SIG CDMX cadastre) publishes open building footprints. Google Open Buildings v3 coverage of Mexico not checked this session (web search exhausted)..
- **Cadastre:** **to check:** Not researched per municipality (e.g. CDMX open cadastral data)..
- **Geoid / height system:** [source](https://www.inegi.org.mx/temas/geoide/ (SIAG10 desktop software: /temas/mapas/geoide/doc/SIAG10v1.2.zip)); **to check:** The topic page script links SIAG10 v1.2, the geoid-height tool for GGM10. The grid file name and format, the vertical datum (NAVD88?) and whether a newer model exists were not confirmed..
- **Land cover:** **to check:** Series number and date not checked..

## Sub-national entries

| Unit | Route | LiDAR | Other open data | Licence | Access | Verify |
|---|---|---|---|---|---|---|
| [Ciudad de México](https://www.inegi.org.mx/app/geo2/elevacionesmex/) |  | INEGI LiDAR DEM/DSM covers the city (fact-sheet examples show the Distrito Federal) |  | INEGI Términos de Libre Uso | portal | check |

## Notes

INEGI licence (Términos de Libre Uso, read on inegi.org.mx/inegi/terminos.html, undated, 'vigentes indefinidamente') allows copying, redistribution, adaptation and commercial use, including as input to other products. Conditions: credit INEGI ('Fuente: INEGI, <producto>, <fecha>'), keep the metadata, say what transformation you applied, and don't imply INEGI endorsement. That is compatible with publishing derived 3D Tiles. Data: the INEGI elevacionesmex portal (CEM 3.0; DEMs at 1.5/5/15-120 m; terrain/surface; LiDAR/photogrammetry; by state, sheet or bbox; uses DownloadFile.do) is the main machine-reachable source. The INEGI topic pages are JavaScript-rendered and were mostly unreadable. Web search ran out mid-task, so the point-cloud question (route A vs B) is open. No known legal restriction on geospatial data. Sources reached: inegi.org.mx terms page, app/geo2/elevacionesmex (HTML and JS), INEGI LiDAR fact-sheet PDFs, topic-page contenido.js scripts.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
