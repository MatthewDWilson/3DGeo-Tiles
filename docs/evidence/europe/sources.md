# European open-data sources for the 3D Tiles pipeline (research notes, 2026-12-11)

Scope: what each country offers for the five inputs the New Zealand pipeline uses: (1) classified LiDAR LAZ with a tile index, (2) a 1 m DTM and DSM, (3) orthophotos at 0.1 m or better, (4) building footprints, (5) a geoid grid to ellipsoidal heights.

Conventions:
- **"unverified"** means I found no official page confirming the claim. It comes from memory or a secondary source and must be spiked (CLAUDE.md §8.3) before we rely on it.
- "Keyless" means bulk files can be fetched with plain HTTP(S), with no account, token or API key.
- Every PROJ grid named below was checked against the PROJ CDN index `https://cdn.proj.org/files.geojson`, downloaded on 2026-12-11. These are referred to as "PROJ CDN" below.

---

## 1. Summary matrix

| Country / region | LiDAR LAZ open + bulk | DTM/DSM ≤1 m open | Ortho ≤0.10 m open download | Keyless | Licence (main) | Geoid in PROJ CDN | Overall |
|---|---|---|---|---|---|---|---|
| Netherlands | Yes (AHN4; AHN5 partial) | Yes, 0.5 m | Yes, 8 cm (5 cm in parts) | Yes | CC0 (AHN), CC BY 4.0 (ortho) | Yes | **Excellent** |
| Switzerland | Yes (swissSURFACE3D, COPC) | Yes, 0.5 m | Yes, 10 cm COG + **STAC** | Yes | swisstopo OGD terms (attribution) | Yes | **Excellent** |
| France | Yes (LiDAR HD) | Yes, 0.5 m | 20 cm only | Yes (unverified for every product) | Licence Ouverte 2.0 | Yes | **Very good** |
| DE – NRW | Yes | Yes, 1 m DTM; DSM | 10 cm (DOP10, unverified) | Yes | dl-de (zero or by, see §3.2) | Yes (GCG2016) | **Very good** |
| DE – Berlin | Yes (2021, ~9.8 pts/m²) | Yes (DOM/DGM 1 m) | 20 cm | Yes (ATOM) | dl-de/zero-2-0 | Yes | Good |
| DE – Bavaria | Yes (since 2024) | Yes, 1 m DTM | 20 cm | Yes (Metalink bulk) | CC BY 4.0 / **some CC BY-ND 4.0** | Yes | Good, but check ND per product |
| DE – Baden-Württemberg | **No** (points are paid) | DTM 1 m / DOM 1 m open | 20 cm | Partly | dl-de/by-2-0 | Yes | Partial |
| DE – Hamburg | **No** (privacy) | DGM1 (fee status unclear) | 20 cm (terms unverified) | ? | unverified | Yes | Poor for us |
| Poland | Yes (4–20 pts/m²) | Yes (NMT/NMPT; 1 m unverified) | **5 cm urban**, 10 cm rural | Yes (WFS tile index + direct links) | "free for any purpose" (no named licence) | Yes | Good |
| Spain | Yes (PNOA-LiDAR 3rd coverage, ~5 pts/m², rolling) | 2 m standard; 0.5 m planned | 25 cm (15 cm in places, unverified) | Mostly (unverified) | CC BY 4.0-equivalent | Yes | Moderate |
| Austria – BEV | Points not open (unverified) | Yes, ALS DTM/DSM 1 m | 20 cm | Yes | CC BY 4.0 | Yes | Moderate |
| Austria – Vienna | Not as city open data (unverified) | DOM yes | 15 cm (2014 found) | Yes | CC BY 4.0 | Yes | Moderate |
| Denmark | Yes (DHM point cloud) | Yes, 0.4 m | 12.5 cm (unverified) | **No: free account + token** | Free data terms (≈CC BY) | Yes | Good, but needs an account |
| Finland – national | Only 0.5 pts/m² open; 5 pts/m² is **paid** | 2 m open (unverified) | 0.5 m (finer unverified) | **API key** for APIs | CC BY 4.0 | Yes | Poor |
| Finland – Helsinki | Yes (2021, city) | unverified | 5 cm HSY 2023 (licence unverified) | Yes | CC BY 4.0 (city LiDAR) | Yes | Moderate |
| Estonia | Yes (LAZ 1.4, nationwide) | Yes, 1 m DEM | 10–16 cm urban | Yes (terms click-through) | Land Board Open Data Licence | **No** | Good, apart from the geoid |
| England | Yes (EA National LIDAR Programme) | Yes, 1 m (some 0.5 m) | **No open national ≤10 cm**; EA vertical photography partial (ECW) | Yes | OGL v3 | Yes | Moderate (ortho is the gap) |
| Ireland | Patchy (OPW / GSI / TII) | Patchy rasters | **No open national ortho** | Yes | CC BY 4.0 | Yes (Malin Head) | Poor |
| Norway | Mostly yes (per project) | Yes (DTM1/DOM1) | Restricted or uncertain | Partly (some projects need a login) | Mixed: CC BY 4.0 / Norge digitalt | Yes | Moderate |
| Sweden | Forest laser CC0; NH laser **licensed** | 1 m DEM CC0 (unverified) | Uncertain | **No: account required** | CC0 | Yes | Moderate |

---

## 2. Netherlands

| Item | Programme | Details | Licence | Access | CRS / vertical datum | Source |
|---|---|---|---|---|---|---|
| LiDAR | AHN4 (2020–2022); AHN5 (2023–2025, partly released) | Raster products are built from "minimaal 10 hoogtemetingen per m²". AHN4 is generally quoted as ~10–14 pts/m² (unverified). Classes: ground (2), building (6), water (9), bridge/civil structure (26) (unverified). | AHN: **CC0 1.0**. AHN5 tiles are credited "Het Waterschapshuis, CC-BY" on GeoTiles: **check the official AHN5 licence**. | Bulk LAZ via PDOK ATOM/kaartbladen; AHN is moving to COPC (unverified). TU Delft **GeoTiles** mirror, keyless. | EPSG:28992 RD New + NAP (EPSG:7415) | https://data.overheid.nl/dataset/47567-actueel-hoogtebestand-nederland--ahn--dtm ; https://data.overheid.nl/en/dataset/36461-actueel-hoogtebestand-nederland-dsm--ahn4- ; https://geotiles.citg.tudelft.nl/ ; https://www.ahn.nl/_flysystem/media/handleiding_ahn_downloaden_van_pdok.pdf |
| DTM/DSM | AHN DTM / DSM 0.5 m | GeoTIFF, 0.5 m (5 m also available) | CC0 1.0 | PDOK ATOM, GeoTiles | RD New + NAP | same as above |
| Ortho | Luchtfoto Beeldmateriaal (Kadaster) | 2026: **8 cm RGB** nationally; **5 cm** where AHN capture requires it. 25 cm also open. CIR variants. | **CC BY 4.0** | PDOK WMS/WMTS for viewing. Bulk download at https://opendata.beeldmateriaal.nl/, which comes from a third-party catalogue (unverified). STAC: an unofficial source.coop catalogue exists. | RD New | https://data.overheid.nl/dataset/77581-luchtfoto-beeldmateriaal-2026-5cm---8cm-rgb-open-data ; https://source.coop/cholmes/portolan-nl/beeldmateriaal/llms.txt |
| Buildings | BAG (Kadaster) + 3DBAG (TU Delft, LoD1.2/1.3/2.2) | Official footprints for all ~10 M buildings, much better than OSM/Overture. 3DBAG adds heights and roofs. | BAG: CC0 (unverified, believed CC0). 3DBAG: **CC BY 4.0** | 3dbag.nl/en/download, PDOK | RD New + NAP | https://3d.bk.tudelft.nl/projects/3dbag/ ; https://data.4tu.nl/datasets/94a8f656-f7c9-4cf6-a2e7-c4c823b3db92/1 |
| Bonus | 3D Basisvoorziening: 8 cm image-matched DSM point cloud (LAZ) and building 3D Tiles | | CC BY 4.0 | | | https://data.overheid.nl/dataset/81048-3d-basisvoorziening--digitaal-oppervlakte-model-8-cm |
| Vertical | NAP | `nl_nsgi_nlgeo2018.tif`: ETRF2000 → NAP (RDNAPTRANS2018) | | PROJ CDN | | cdn.proj.org/files.geojson |

## 3. Germany (by state)

Federal geoid: **`de_bkg_gcg2016.tif`** (ETRS89/DREF91/2016 → DHHN2016, EPSG:7837) is on the PROJ CDN. All states use ETRS89/UTM32 (EPSG:25832) or, in Berlin and Brandenburg, UTM33 (EPSG:25833), with DHHN2016 heights (Berlin per gist below; others unverified).

Licence names: **dl-de/zero-2-0** ("Datenlizenz Deutschland – Zero – 2.0") has no conditions. **dl-de/by-2-0** requires attribution. Both allow commercial use and derivatives.

Overview source for the whole of Germany: a third-party table, last modified 2026-11-26. https://wiesehahn.github.io/posts/lidar_availability and https://gist.github.com/wiesehahn/b26e2ddbf0b8c3e7b2b0d450b52c8a7b

### 3.1 North Rhine-Westphalia (NRW)
| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR "3D-Messdaten" | ALS, all returns, classified. 4–10 pts/m² on average (higher in forests). LAS 1.2 PDRF 1, served as LAZ. Classes vary between campaigns. | Official NRW geobasis data is dl-de/zero-2-0 (unverified). The third-party table says dl-de/by-2-0. Either way it is redistributable. | **Keyless HTTP directory listing**: https://www.opengeodata.nrw.de/produkte/geobasis/hm/3dm_l_las/3dm_l_las/ | https://ckan.open.nrw.de/dataset/ef0b51eb-31ea-49dd-a1c3-42e565c2b1a1 |
| DTM/DSM | DGM1 (1 m), bDOM (image-matched DSM) (unverified) | as above | opengeodata.nrw.de/produkte/geobasis/hm/ (unverified) | same |
| Ortho | DOP10, 10 cm (unverified: widely reported, not confirmed in this pass) | as above | opengeodata.nrw.de (unverified) | — |
| Buildings | ALKIS Hausumringe / LoD2 open (unverified) | as above | | — |

### 3.2 Bavaria
| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR "Laserdaten" | LAZ. ≥4 pts/m² since 2012, ~1 pt/m² before (per the third-party table) | CC BY 4.0 per the third-party table (open since 2024). **The portal also uses CC BY-ND 4.0 for some products; check this one.** | https://geodaten.bayern.de/opengeodata/ : single download, Metalink bulk, polygon selection. No account mentioned. | https://geodaten.bayern.de/odd/m/3/pdf/newsletter_archiv/2024_07.pdf ; https://bayernlabs.bayern.de/mam/ldbv/dateien/faltblatt_opendata.pdf |
| DTM | DGM1, 1 m GeoTIFF, statewide | per product | same | https://www.geodaten.bayern.de/download/uebersicht_DGM/gd_verfuegbarkeit_popupt.pdf |
| DSM | DOM20 GeoTIFF (image-matched, 20 cm) | per product | same | newsletter 2024_07 above |
| Ortho | DOP20 RGB/CIR GeoTIFF, 20 cm. DOP40 also open. | **CC BY 4.0** (DOP20 service metadata) | same | https://catalog.savenow.gis.lrg.tum.de/dataset/digitales-orthophoto-dop20-wms/resource/1cd3947b-54c9-42a2-bfd2-acf3f297b98a |

### 3.3 Berlin
| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | ALS flown 24–25 Feb and 2 Mar 2021. Classified, LAS 1.4, **~9.8 pts/m²**. EPSG:25833. | **dl-de/zero-2-0** | ATOM feed https://gdi.berlin.de/data/a_als/atom/ (keyless) | https://gdi.berlin.de/geonetwork/srv/api/records/85a97801-36bb-4627-8790-f5e53b1e38b3 |
| DSM/DTM | DOM from ALS (1 m, unverified), DGM1 | dl-de/zero-2-0 (unverified for DGM) | Geoportal Berlin | https://www.berlin.de/sen/sbw/stadtdaten/geoportal/landesvermessung/geotopographie-atkis/dom-digitales-oberflaechenmodell/ |
| Ortho | DOP20 RGBI (20 cm). Older years confirmed dl-de/zero. | dl-de/zero-2-0 | ATOM / WMS | https://gdi.berlin.de/geonetwork/srv/api/records/0b48cfb3-8785-3f3d-9825-a770d82781ce |

### 3.4 Hamburg
- **No public point cloud** "due to privacy concerns", according to the third-party table: https://wiesehahn.github.io/posts/lidar_availability.
- LGV says much of its laser-derived data is open data in the Geoportal or as downloads, and raster data is free in the Transparenzportal. The licence for DGM1 and DOP20 is unverified; dl-de/by-2-0 is believed: https://www.hamburg.de/politik-und-verwaltung/behoerden/behoerde-fuer-stadtentwicklung-und-wohnen/aemter-und-landesbetrieb/landesbetrieb-geoinformation-und-vermessung/wir-ueber-uns/laserscanning-und-vermessungsbefliegungen-1136924
- Not suitable for our LiDAR-first pipeline.

### 3.5 Baden-Württemberg
- Open GeoData since 2024-06-09 at opengeodata.lgl-bw.de: https://www.baden-wuerttemberg.de/de/service/presse/pressemitteilung/pid/land-stellt-geobasisdaten-kostenlos-zu-verfuegung-1
- Licence: dl-de/by-2-0 (draft OSM page, unverified): https://wiki.openstreetmap.org/wiki/Import/Germany-BW-LGL
- Open: DGM1 GeoTIFF, DOM1, DOP20 (unverified).
- **Laser point clouds are not open.** They are a paid product, ordered by e-mail: https://www.lgl-bw.de/Produkte/3D-Produkte/Laserscandaten/ ; https://lgl-bw.de/Ueber-Uns/Newsletter/Galerien/Dokumente/2024-04_ALS.pdf

Other states with open LAZ (third-party table): Brandenburg (https://data.geobasis-bb.de/geobasis/daten/als/laz/), Hesse, Rhineland-Palatinate, Saxony, Thuringia, Saarland.

## 4. France

| Item | Details | Licence | Access | CRS | Source |
|---|---|---|---|---|---|
| LiDAR HD (IGN) | National programme. ≥10 pulses/m² (5 above 3200 m). LAZ 1.4 in **1 km × 1 km tiles** (0.5–2 GB each). 11 classes incl. ground, low/med/high vegetation, **building**, water, bridge deck. ZICAD restricted zones are withheld. | **Licence Ouverte / Etalab 2.0** (commercial use OK, cite IGN) | cartes.gouv.fr / data.geopf.fr download services. Keyless (unverified; data.gouv.fr lists direct resources). | Lambert-93 EPSG:2154 + NGF-IGN69 | https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd |
| MNT/MNS LiDAR HD | **0.5 m** GeoTIFF in 1 km tiles. The MNT step is unconfirmed (0.5 m believed). | Etalab 2.0 | data.geopf.fr | 2154 + IGN69 | https://www.data.gouv.fr/datasets/mns-lidar-hd/ ; https://www.data.gouv.fr/datasets/mnt-lidar-hd |
| Ortho | BD ORTHO **20 cm** RGB + IRC, per-département 7z archives (up to ~24 GB each). Finer than 20 cm is not nationally open. | Licence Ouverte (cite "BD ORTHO®, IGN") | Direct links on data.geopf.fr. No STAC (unverified). | 2154 | https://geoservices.ign.fr/bdortho |
| Buildings | **BD TOPO** V3 buildings with heights | Licence Ouverte 2.0 (unverified for current edition) | data.geopf.fr/telechargement/resource/BDTOPO | 2154 + IGN69 | https://www.data.gouv.fr/datasets/bd-topo-r |
| Vertical | NGF-IGN69 | `fr_ign_RAF20.tif` (RGF93 v2b → NGF-IGN69). RAF18/18b/09 also available. | | | PROJ CDN |

## 5. Denmark

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | DHM point cloud, classified. Older survey ~4–6 pts/m²; newer campaigns are denser (unverified). | "Free data" (frie data). The exact licence text is unverified (believed CC BY 4.0-like). | **Dataforsyningen requires a free user account and a token** for its tools and services. Download needs a login (secondary sources). | https://cloud.csiss.gmu.edu/uddi/dataset/dhm-danmarks-hojdemodel ; https://plugins.qgis.org/plugins/Dataforsyningen/ ; https://groups.google.com/g/lastools/c/m2OKr241LOo |
| DTM/DSM | **0.4 m** grids, nationwide | same | same | https://help.emd.dk/mediawiki/index.php/Danish_Elevation_Model |
| Ortho | GeoDanmark spring ortho, 12.5 cm (unverified) | unverified | token | — |
| CRS / vertical | ETRS89/UTM32 (EPSG:25832) + DVR90. PROJ: `dk_sdfi_dvr90_2023.tif` (also `dk_sdfe_dvr90.tif`). | | | PROJ CDN |

**Concern:** it is not keyless, so it conflicts with the "no keys" requirement unless the human creates an account.

## 6. Finland

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR (NLS) | "Laser scanning data 5 p" is **charged** and needs strong authentication via MapSite. Only "0.5 p" (thinned to 0.5 pts/m², partial coverage) is open. | 0.5 p: NLS open data, CC BY 4.0. 5 p: commercial licence. | MapSite download | https://www.maanmittauslaitos.fi/en/node/13295 ; https://avoindata.suomi.fi/data/en_GB/dataset/laserkeilausaineisto-05-p-2008-2019 |
| DTM / ortho (NLS) | DEM 2 m and ortho (0.5 m open; finer unverified). APIs need a free **API key**; the file service ATOM feeds are at tiedostopalvelu.maanmittauslaitos.fi. | CC BY 4.0 | API key | https://www.maanmittauslaitos.fi/en/node/10050 |
| **Helsinki (city)** | City LiDAR LAZ 2015/2017/2021, ETRS-GK25 tiles. City 3D model (CityGML/mesh). | **CC BY 4.0** | kartta.hel.fi, keyless | https://hri.fi/data/en/dataset/helsingin-laserkeilausaineistot ; https://hel.fi/en/decision-making/information-on-helsinki/maps-and-geospatial-data/helsinki-3d |
| Helsinki ortho | HSY metropolitan ortho, June 2023, **5 cm** | licence unverified (HSY open data, CC BY 4.0 believed) | HSY | https://www.hsy.fi/en/environmental-information/open-data/avoin-data---sivut/orthophotos-of-the-helsinki-metropolitan-area-/ |
| Vertical | N2000: `fi_nls_fin2023n2000.tif` (also fin2005n00) | | | PROJ CDN |

## 7. Estonia

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | Nationwide ALS. Raw LAZ 1.4. Spring flights at 2400–2600 m, forestry flights at ~3000 m (so densities are modest; numbers unverified). | **Land Board (Maa- ja Ruumiamet) Open Data Licence** (2025-01-01) | Geoportaal download, with click-through acceptance of terms (keyless) | https://geoportaal.maaamet.ee/eng/spatial-data/elevation-data-p308.html ; https://geoportaal.maaamet.ee/opendata-licence |
| DEM | 1 m / 5 m / 10 m / 25 m GeoTIFF and XYZ. DSM availability unverified. | same | same | same |
| Ortho | Nationwide 20–40 cm. **Densely populated areas 10–16 cm.** GeoTIFF/ECW map sheets. | same | https://geoportaal.maaamet.ee/eng/spatial-data/orthophotos/download-orthophotos-p662.html | https://geoportaal.maaamet.ee/eng/Spatial-Data/Orthophotos-p309.html |
| Vertical | EH2000 (unverified). **No Estonian grid on the PROJ CDN.** The EST-GEOID2017 grid would have to be fetched from Maa-amet (unverified). | | | PROJ CDN (absence) |

## 8. Spain

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | PNOA-LiDAR. 1st coverage 0.5 pts/m², 2nd 0.5–4 (unverified). **3rd coverage (2022–2025) ~5 pts/m²**, classified LAZ, being rolled out region by region. | IGN data: **CC BY 4.0-compatible** (Orden FOM/2807/2015). IGN has explicitly granted CC BY 4.0 to OSM. | CNIG Centro de Descargas. Some bulk requests may need registration (unverified). | https://datos.gob.es/es/catalogo/e00125901-spaign-mapa-lidar ; https://www.miteco.gob.es/content/dam/miteco/es/ceneam/grupos-de-trabajo-y-seminarios/patrimonio-natural/20220426_fernandez_guillermo_proyecto_pnoa_lidar_miteco_ign_tcm30-540463.pdf ; https://wiki.openstreetmap.org/wiki/PNOA |
| DTM/DSM | MDT02/MDS02 (2 m) standard. 0.5 m DTM planned for the 3rd coverage (unverified). | same | same | same |
| Ortho | PNOA Máxima Actualidad, 25 cm (15 cm in some regions, unverified) | same | CNIG download + WMS/WMTS | https://datos.gob.es/en/catalogo/e0dat0002-ortofotos-pnoa-anual-de-2024-maxima-actualidad |
| Buildings | Catastro INSPIRE buildings (believed open; unverified) | | | — |
| CRS / vertical | ETRS89/UTM 30N (EPSG:25830) + Alicante (REDNAP). PROJ: `es_ign_egm08-rednap.tif`. | | | PROJ CDN |

## 9. Poland

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | Nationwide ALS (ISOK and later). **4 to 20 pts/m²** (the high end in cities). LAS/LAZ, per-year services 2018–2025. Available in two height systems: PL-KRON86-NH and **PL-EVRF2007-NH**. | "Free of charge and may be used for any purpose" (Geodetic Law; no named CC licence) | Geoportal "Pobierz dane". Tile index via WFS. QGIS plugin "Pobieracz danych GUGiK". Keyless. | https://www.geoportal.gov.pl/en/dane/dane-pomiarowe-lidar ; https://plugins.qgis.org/plugins/pobieracz_danych_gugik/ |
| DTM/DSM | NMT/NMPT from ALS. Grid of 1 m (and 0.5 m) unverified. ASCII GRID/GeoTIFF. | same | same | https://www.gov.pl/web/gugik-en/data |
| Ortho | **0.05 m in urban areas** (2-year cycle), 0.10 m rural (5-year cycle) | same | WMS/WCS + downloads | https://www.geoportal.gov.pl/en/dane/ortofotomapa |
| CRS / vertical | PL-1992 (EPSG:2180) + PL-EVRF2007-NH. PROJ: `pl_gugik_geoid2021-PL-EVRF2007-NH.tif`. | | | PROJ CDN |

## 10. Switzerland

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | **swissSURFACE3D**. From 2024 (eastern Switzerland): ≥15 pts/m², mean 25–40, **COPC LAZ 1.4**. Before 2024: ≥5 pts/m², mean 15–20, LAS 1.2. Classified. 1 km tiles. Six update stages run from 2024 to 2029. | **swisstopo free-geodata (OGD) terms**: free, including commercial use, redistribution and processing. Attribution "© swisstopo" required. Sample data is test-only. | **STAC API** `https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swisssurface3d`. Keyless. (STAC metadata says `license: proprietary`; the terms page governs.) | https://www.swisstopo.admin.ch/en/height-model-swisssurface3d ; https://www.swisstopo.admin.ch/ogd-conditions |
| DTM / DSM | swissALTI3D DTM **0.5 m** (and 2 m) COG. swissSURFACE3D Raster DSM 0.5 m (unverified). | same | STAC `ch.swisstopo.swissalti3d` | https://data.geo.admin.ch/api/stac/v0.9/collections/ch.swisstopo.swissalti3d |
| Ortho | **SWISSIMAGE 10 cm**: 10 cm in plains, 20–25 cm in the Alps. **COG**, 1 km tiles. RGBN from 2026, RGB 2017–2025. Lakes include Planet material and need an extra credit. | same | STAC `ch.swisstopo.swissimage-dop10` | https://www.swisstopo.admin.ch/en/orthoimage-swissimage-10 |
| Buildings | swissBUILDINGS3D 2.0/3.0 (LoD2-ish roofs) | same | STAC | https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissbuildings3d_2 |
| CRS / vertical | LV95 EPSG:2056 + LN02 (EPSG:5728). PROJ: `ch_swisstopo_chgeo2004_ETRS89_LN02.tif` (also `…_LHN95.tif`). | | | PROJ CDN |

This is the closest analogue to the NZ LINZ/STAC pipeline.

## 11. Austria

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| BEV national DTM/DSM | ALS DTM and DSM **1 m**, as of 2022-09-15, EPSG:3035 tiles | **CC BY 4.0** (DSM record; DTM assumed the same) | data.bev.gv.at/download/ALS/DTM/ (keyless) | https://inspire-geoportal.ec.europa.eu/srv/api/records/7beed39a-cd40-4ebc-92c6-4571aa7f1be2 ; https://data.bev.gv.at/geonetwork/srv/api/records/9281f8f3-758c-45b8-8d70-0ee048158833 |
| BEV ortho | DOP RGBI, ~20 cm average GSD | CC BY 4.0 | data.bev.gv.at | https://inspire-geoportal.ec.europa.eu/srv/api/records/cfa3bb32-3ec7-465b-ae35-914b1cbb57ff |
| Point clouds | Not open nationally; held by the states (unverified) | | | — |
| Vienna | City ALS → DOM, CC BY 4.0. Orthophoto 15 cm (2014 edition found; newer unverified). Raw points only via a TU Wien research sample. | CC BY 4.0 | wien.gv.at / data.gv.at | https://www.wien.gv.at/stadtentwicklung/stadtvermessung/geodaten/als/ ; https://cloud.csiss.gmu.edu/uddi/dataset/stadt-wien_orthofotowien2014 ; https://zenodo.org/records/4777087 |
| Tyrol | "Freie Laserscandaten und Orthofotos" (DTM/DSM 0.5–1 m, ortho) | CC BY 4.0 (unverified) | tirol.gv.at | https://tirol.gv.at/sicherheit/geoinformationen-karten/freie-laserscandaten-und-orthofotos |
| Burgenland | Elevation models and orthos | CC BY 4.0 AT | | https://geodaten.bgld.gv.at/de/downloads/hoehenmodelle-orthofotos.html |
| Vertical | GHA (Gebrauchshöhen Adria). PROJ: `at_bev_GV_Hoehengrid_plus_Geoid_V2.tif` (ETRS89 → GHA). | | | PROJ CDN |

## 12. England (UK)

| Item | Details | Licence | Access | Source |
|---|---|---|---|---|
| LiDAR | **Environment Agency National LIDAR Programme**, winter surveys. ~1 m nominal (≈2+ pts/m², unverified). Point clouds in LAZ (unverified). | **Open Government Licence v3** (attribution "© Environment Agency copyright and/or database right") | Defra Data Services Platform "Survey Data Download". Keyless (5 km tiles). | https://data.gov.uk/dataset/f0db0249-f17b-4036-9e65-309148c97ce4/national-lidar-programme |
| DTM/DSM | LIDAR Composite DTM / DSM / first-return DSM, **1 m** GeoTIFF, 5 km OS-grid tiles, ~99% of England | OGL v3 | same, plus ESRI image services | https://www.data.gov.uk/dataset/cf3f1137-c12b-44a1-a835-e80fe4a60b92/lidar-composite-digital-surface-model-dsm-1m |
| Ortho | **No open national ≤10 cm ortho.** APGB/Getmapping 12.5 cm is licensed (public sector or Digimap only). EA Vertical Aerial Photography is OGL, 10–50 cm, ECW, **partial coverage**. | OGL (EA photos) | Defra DSP | https://www.data.gov.uk/collections/environment/aerial-photography ; https://digimap.edina.ac.uk/help/our-maps-and-data/aerial_products/ |
| Buildings | OS OpenMap Local buildings (OGL, generalised, unverified). OS MasterMap / NGD is not open. Overture is likely as good. | | | — |
| CRS / vertical | OSGB36 / British National Grid (EPSG:27700) + ODN. PROJ: `uk_os_OSGM15_GB.tif` (ETRS89 → ODN). The horizontal OSTN15 grid is also in PROJ (unverified filename `uk_os_OSTN15_NTv2_OSGBtoETRS.tif`). | | | PROJ CDN |

## 13. Ireland

- LiDAR and elevation are patchy. The OPW flood-risk LiDAR, GSI, TII and Discovery Programme data go through the GSI Open Topographic Data Viewer, licensed **CC BY 4.0** (some GSI products are NC-ND, so check each one). Rasters are DTM/DSM; LAS files are ~0.5 GB each: https://data.gov.ie/en_GB/dataset/open-topographic-lidar-data ; https://www.gov.ie/en/office-of-public-works/press-releases/opw-releases-lidar-captured-as-part-of-flood-risk-management-projects-as-open-data
- Dublin 2015 (NYU) dense ALS covers ~2 km². Its licence and download location are unverified: https://libguides.ucd.ie/gisguide/LiDAR
- Orthophoto: **no open national high-resolution ortho.** Tailte Éireann imagery is commercial (unverified).
- Vertical: Malin Head. PROJ: `uk_os_OSGM15_Malin.tif`.
- Not recommended.

## 14. Norway

- Point clouds and DTM1/DOM1 are on **hoydedata.no** (LaserInnsyn). **Licence varies by project.** Most are open (CC BY 4.0 per Kartverket practice; DTM10 is explicitly CC BY 4.0). Some are restricted to Norge digitalt users who log in: https://geonorge.no/geonetworktest/srv/api/records/f297e948-8a34-4e6c-9740-54b3a657f8d5 ; https://geonorge.no/geonetworktest/srv/api/records/7cd4839a-67ad-4963-aff3-742cc27e115e
- Dense city projects exist, e.g. "Trondheim 30pkt 2020" at 30 pts/m²: https://geonorge.no/geonetworktest/srv/api/records/0983de2d-d41f-488f-99a4-9bd8b70feb28
- Orthophoto "Norge i bilder" carries the **Norge digitalt-lisens**. The WMS is RESTRICTED. Some regional 2025 ortho datasets are public, but "access may require registration and API key": https://data.norge.no/en/data-services/12bd8b27-ec3a-3f2a-8b80-572539773205
- CRS / vertical: EUREF89 UTM32/33 + NN2000. PROJ: `no_kv_HREF2018B_NN2000_EUREF89.tif` (also HREF2025A).

## 15. Sweden

- Open data is under **CC0** and is free. **Downloading requires a Lantmäteriet user account (Geotorget)**: https://lantmateriet.se/en/geodata/geodata-products/open-data
- **Laser data Download, forest**: CC0: https://lantmateriet.se/en/geodata/geodata-products/product-list/laser-data-download-forest
- **Laser data Download, NH** (the national elevation scan) is **not open**. Commercial use or redistribution needs a licence agreement: https://lantmateriet.se/en/geodata/geodata-products/product-list/laser-data-download-nh
- Markhöjdmodell 1 m: CC0 according to an OSM forum post (unverified). Orthophoto openness and resolution: unverified. Buildings: open since Feb 2025 (CC0 or CC BY 4.0 disputed).
- CRS / vertical: SWEREF 99 TM (EPSG:3006) + RH2000. PROJ: `se_lantmateriet_SWEN17_RH2000.tif`.

---

## 16. Pan-European sources

| Source | What | Limits for us | Source |
|---|---|---|---|
| EU High-Value Datasets Regulation (EU) 2023/138 | Since June 2024, member states must publish geospatial HVDs (incl. elevation and orthoimagery) free, machine-readable, with bulk download/API, under CC BY 4.0 or more permissive (my reading of the Regulation; licence text not re-checked here). | Covers **datasets that already exist**. It does not mandate LiDAR or ≤10 cm imagery, and Member State compliance varies. It is driving the 2024–25 openings in BW, Bavaria and Sweden. | https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj ; https://data.europa.eu/en/news-events/news/high-value-datasets-what-has-changed-and-what-will-come-next |
| Copernicus DEM GLO-30 / GLO-90 | Global DSM (X-band radar), 30 m | Far too coarse for a 1 m DSM. Useful only as a context or fallback terrain beyond the AOI. Licence: free with attribution (unverified exact terms). | unverified |
| EU-DEM v1.1 (Copernicus Land) | 25 m pan-European DEM | Coarse; superseded by Copernicus DEM | unverified |
| EuroGeographics Open Maps for Europe (EuroDEM, EuroBoundaries) | ~60 m DEM, boundaries | Coarse. CC BY 4.0 for OME (unverified). | unverified |
| INSPIRE Geoportal | Metadata, download services and view services for national data | A discovery tool only. Licences remain national; many layers are view-only WMS. | https://inspire-geoportal.ec.europa.eu/ |
| Overture Maps | Buildings, roads, water (ODbL / CDLA) | Same as NZ. Where an official cadastre exists (NL BAG, FR BD TOPO, CH swissBUILDINGS3D, PL BDOT10k) it is usually better. | — |

---

## 17. Licence compatibility notes for redistributing derived 3D Tiles

- **CC0 / dl-de/zero-2-0** (AHN, Berlin, Swedish open data): no conditions.
- **CC BY 4.0, dl-de/by-2-0, Licence Ouverte 2.0, OGL v3, swisstopo OGD, Estonian open licence, the Polish "any purpose" terms**: attribution only. These are compatible with AGPL code and with a published tileset that carries an attribution list. The tileset or viewer should carry per-source credits, e.g. "© swisstopo", "IGN – LiDAR HD", "© Environment Agency copyright and/or database right", "Datenquelle: Bayerische Vermessungsverwaltung".
- **CC BY-ND 4.0** (some Bavarian products): **no-derivatives**. Meshing or texturing into 3D Tiles is an adaptation, so we must not publish tiles derived from an ND product. Check each Bavarian product before use.
- **Share-alike: ODbL (Overture/OSM buildings)**: derived databases must stay ODbL. A "produced work" (rendered tiles) is OK with attribution. This is unchanged from NZ.
- **Registration-only or key access** (Denmark Dataforsyningen token; Sweden Geotorget account; Finland NLS API key; Norway restricted projects): this breaks "builds succeed with no keys". It also raises the question of whether the terms let us redistribute. Treat these as "needs-human" (credentials).
- **Licensed / not open** (Finland 5 p LiDAR, Sweden NH laser, BW point clouds, UK APGB imagery, Norway restricted ortho, Ireland ortho): do not use.
- **Third-party attribution inside "open" products**: SWISSIMAGE lakes include Planet RapidEye material. Its credit line is "Includes material © (2016-2018) Planet. All rights reserved" and must be passed through.
- **Mirrors** (GeoTiles, source.coop): the licence of the original source governs. The GeoTiles AHN5 page labels the data CC-BY, not CC0, so record the stricter label until checked.

---

## 18. Ranked shortlist of first European pilot cities

**1. Zurich (or Winterthur), Switzerland.**
This is the closest match to the NZ pipeline:
- One national agency, and a **STAC API** (data.geo.admin.ch) serving keyless COGs: SWISSIMAGE 10 cm and swissALTI3D 0.5 m.
- Post-2024 swissSURFACE3D is **COPC LAZ at 25–40 pts/m²**, classified, in 1 km tiles. Eastern Switzerland was covered first; Zurich's 2024+ coverage is unverified.
- swissBUILDINGS3D gives official buildings.
- The OGD terms allow commercial redistribution with "© swisstopo".
- The LN02 geoid grid is on the PROJ CDN.

Risks: the STAC metadata says "proprietary" (the terms page governs); the Planet credit for lakes; and Swiss horizontal LV95 needs care (EPSG:2056 is fine in PROJ).

**2. Rotterdam, Delft or Amsterdam, Netherlands.**
- AHN4 LAZ (CC0, ~10+ pts/m², ground and building classes) and 0.5 m DTM/DSM come as keyless bulk tiles (PDOK, GeoTiles).
- 8 cm (5 cm in parts) CC BY 4.0 orthophotos.
- **BAG/3DBAG**, the best open building dataset in Europe, gives a ground-truth comparison for our roof reconstruction.
- `nl_nsgi_nlgeo2018.tif` (NAP) is on the PROJ CDN.

Risks: confirm the bulk ortho download route (opendata.beeldmateriaal.nl) and the AHN5 CC-BY vs CC0 label. Flat terrain means the terrain path is less tested.

**3. Strasbourg, Nantes or Lyon, France.**
- LiDAR HD gives classified LAZ (≥10 pulses/m², building class) in 1 km tiles and 0.5 m MNT/MNS.
- All under Licence Ouverte 2.0, with direct downloads from data.geopf.fr.
- BD TOPO buildings, and RAF20 on the PROJ CDN.

The weak point is the ortho: BD ORTHO is 20 cm, coarser than our ≤0.1 m target, so it is a texture-quality compromise. This pilot is still valuable because LiDAR HD covers all of France with one format. Check the LiDAR HD flight date for the chosen city.

**4. Cologne, Düsseldorf or Bonn (NRW, Germany).**
- 3D-Messdaten LAZ (4–10 pts/m², classified), DGM1 and DOP10 (10 cm, to verify) sit on a **plain keyless HTTP directory** (opengeodata.nrw.de) under Datenlizenz Deutschland.
- GCG2016 (DHHN2016) is on the PROJ CDN.
- It is a good test of the German state model, and of the ALKIS/LoD2 building sources if we want them.

Risks: verify the exact dl-de variant and the DOP10 availability. LAS 1.2 PDRF 1 has fewer classes in older campaigns.

**5. Warsaw or Kraków, Poland (alternative: Berlin).**
- Poland combines **5 cm urban orthophotos** with dense urban ALS (up to ~20 pts/m²) and NMT/NMPT, all keyless and "free for any purpose".
- The PL-EVRF2007-NH geoid is on the PROJ CDN.

Caveats: there is no named standard licence (attribution wording should be confirmed), and tile discovery goes through WFS/WMS indexes rather than a STAC.

Berlin is the conservative alternative: 2021 LAS 1.4 at ~9.8 pts/m², dl-de/zero, ATOM feeds, DOP20 and the GCG2016 geoid. Its orthophoto is 20 cm.

**Not recommended for the first pilot:**
- Denmark (token), Sweden (account; national laser not open), Finland national (5 p paid).
- England (no open ≤10 cm ortho), Ireland (patchy, no ortho), Hamburg and BW (no open points).
- Estonia (no PROJ geoid grid), Spain (2 m DEM standard, 25 cm ortho).

Helsinki (city CC BY 4.0 LiDAR plus HSY 5 cm ortho) is a reasonable later Nordic candidate once the HSY licence is confirmed.

## 19. Belgium and Luxembourg (research notes, 2026-12-12; asked for by the human on dev PR 30)

Spot-checked on 2026-12-12:
- the data.public.lu API reports the Luxembourg LiDAR 2024 dataset as `cc-zero`, with 1,299 keyless resources;
- the Brussels point-cloud ATOM feed answers 200 (text/xml).

Everything else below is from the providers' pages; items marked [unverified] still need a spike (E6/E0).

### 19.1 Luxembourg (ACT): best of the four
- **LiDAR 2024:** more than 30 pts/m² emitted, about 10 ASPRS-like classes including ground and building. COPC LAZ in ZIPs of 3×3 tiles of 500 m (0.1–0.7 GB) with a GPKG index, CC0, keyless from data.public.lu. The 2019 survey also exists.
- **DEM/DSM:** 0.5 m COG, but each is a single file of about 40 GB (range reads).
- **Orthophoto:** 2023, ≤ 10 cm, JP2, EPSG:2169, CC0. The direct file path behind the WMS/INSPIRE listing is [unverified].
- **Buildings:** national LoD2.2 (2020, without Luxembourg City), and Luxembourg City's own LoD2.2 (2019). LoD1 is in CityGML. The LoD2 format and licence are [unverified]; ACT releases are generally CC0.
- **CRS:** LUREF / Luxembourg TM (EPSG:2169), heights NG95 (EPSG:5774, compound 9897).
  - PROJ has no NG95 geoid grid (a ballpark transformation only), and ACT publishes no official geoid.
  - EPSG:9895 approximates NG95 to 5–15 cm.
  - We need a measured offset at a check point, or to accept the ballpark with a QA note.
- **Pilot AOI:** Luxembourg City (Ville-Haute and Kirchberg, about 5 km²).

### 19.2 Brussels (urban.brussels / UrbIS): strong
- **LiDAR 2021:** 67 pts/m², LAS (uncompressed), EPSG:31370, CC BY 4.0. Keyless ATOM feed of about 216 tiles of 1 km (`…/PointCloud2021/LAS/PointCloud_31370_LAS_{EEENNN}_20210910.zip`). Classes are [unverified].
- **DEM:** DTM under CC0; DSM resolution [unverified].
- **Orthophoto:** 2024, 5 cm, ECW/TIFF, CC0, ATOM.
- **Buildings:** UrbIS 2D buildings (CC0) and UrbIS 3D Constructions at 1:500 (CC0), as SHP, SketchUp, DWG or GPKG, with no CityGML or CityJSON. They need conversion; LoD [unverified].
- **CRS:** EPSG:31370, heights Ostend/TAW (EPSG:5710). The open IGN grid `be_ign_hBG18.tif` is in PROJ.
- **Pilot AOI:** the Pentagon and the European Quarter (about 5 km²).

### 19.3 Wallonia (SPW): usable but awkward
- **LiDAR 2021–22:** 6.8 pts/m², CC BY 4.0, LAZ in 500 m tiles, EPSG:3812 with DNG heights.
  - The classes are not ASPRS-standard: buildings are merged into class 1.
  - Downloads are province ZIPs of 45–253 GB, or an emailed extract.
- **DEM/DSM:** 0.5 m.
- **Orthophoto:** 25 cm (CC BY for 2019).
- **Buildings:** footprints via OGC API Features. A LoD2 CityGML model exists but is not published yet.
- **Pilot AOI:** Liège, if at all.

### 19.4 Flanders (Digitaal Vlaanderen): wait
- **LiDAR:** DHMV II (2013–15) has only classes 1, 2 and 9 (no building class). Its licence is ambiguous: the metadata limits use to "tasks of general interest" with registration, so it is **not cleared for redistribution**. DHMV III is due in 2028.
- **Orthophoto:** the winter mosaic is 15 cm from 2022, under the Vlaamse Open Data licentie v1.2, keyless.
- **Buildings:** 3D GRB is LoD1 only.

### 19.5 Ranking
1. Luxembourg City: all CC0 and modern; the only gap is NG95.
2. Brussels centre.
3. Liège.
4. Flanders, after DHMV III.
