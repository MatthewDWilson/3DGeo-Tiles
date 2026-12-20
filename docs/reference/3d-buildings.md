# 3D building reference: open 3D building data and landmark models

This page lists existing 3D building data that 3DGeo-Tiles could use instead of, or to check, the
buildings it reconstructs from LiDAR or extrudes from footprints. It has two parts:

- **Part A:** 88 3D building datasets: global, continental, national, regional and city models, plus
  proprietary services recorded for context only.
- **Part B:** 396 models of individual landmark buildings in 79 countries
  ([landmark table](3d-buildings-landmarks.md)).

For each one it records the licence, and whether 3D Tiles derived from it may be published.

**Status: a snapshot, checked on 20 December 2026, and not yet verified by a person.** 67 of the 88
datasets and 229 of the 396 landmark rows are flagged `verify`. Treat every licence call as a
pointer to the cited page, not as a conclusion. **Nothing here is legal advice.** We publish it to
serve as a reference and to ask for corrections and additions: see [How to help](#how-to-help).

The tables hold metadata only: names, links, licences and our notes. No third-party data or models
are copied into this repository. Machine-readable versions are in
[`data/3d-buildings/`](data/3d-buildings/) (see [Files and columns](#files-and-columns)).

Related pages:
- [Buildings catalogue](../catalogue/buildings.md): what the buildings layer of a product contains.
- [Adding a location](../ADD-A-LOCATION.md): how to build for your own area.

## How the survey was made

This was desk research, assisted by software agents (Claude Code), each following a fixed written
brief.
- They read publishers' pages, licence pages and catalogue APIs (CKAN, Sketchfab, the 3D Model
  Repository at 3dmr.eu, the MediaWiki API and the Europeana API).
- No data or models were downloaded. Three terms-of-service PDFs were downloaded only to be read.
- Every licence call cites the page consulted (`licence_url`). Where that page was a third-party
  overview or a search excerpt rather than the publisher's own page, the row is flagged `verify`
  with the reason in `verify_note` or `notes`.
- Each research batch was reviewed before it was merged, and two duplicate landmark rows were
  removed.

**Derived tiles** (`derived_redistribution`) answers one question: may 3D Tiles built from this
source be published, possibly for commercial reuse?
- `yes`: an open licence that allows derived products, with attribution.
- `conditional`: share-alike, non-commercial, approval needed, or open terms that depend on
  share-alike inputs such as OpenStreetMap footprints.
- `no`: no derivatives, view-only, proprietary service terms, or a suspect upload.
- `unknown`: no licence found, or conflicting statements.

## Part A: 3D building datasets

**Table 1.** Datasets by scope and by whether derived 3D Tiles may be published.

| Scope | yes | conditional | no | unknown | Total |
|---|---|---|---|---|---|
| Global | 3 | 5 | 0 | 0 | 8 |
| Continental | 3 | 1 | 0 | 0 | 4 |
| National | 16 | 1 | 5 | 3 | 25 |
| Regional | 4 | 0 | 1 | 1 | 6 |
| City | 18 | 2 | 1 | 8 | 29 |
| Service (context only) | 0 | 0 | 16 | 0 | 16 |
| **Total** | **44** | **9** | **23** | **12** | **88** |

**Table 2.** Non-service datasets by highest level of detail (72).

| Highest LoD | yes | conditional | no | unknown |
|---|---|---|---|---|
| LoD3/LoD4 | 2 (PLATEAU, CRAIG) | 0 | 1 (Singapore) | 1 (Korea V-World) |
| LoD2 | 23 | 1 | 2 | 8 |
| LoD1 | 4 | 2 | 0 | 1 |
| Reality mesh only | 3 | 0 | 1 | 0 |
| 2.5D (footprint + height, or height raster) | 10 | 3 | 3 | 2 |
| Footprints / not stated | 2 | 3 | 0 | 0 |

**Usable now with an existing 3DGeo-Tiles reader (`existing:tiles3d`):**
- 3DBAG (Netherlands, CC BY 4.0);
- PLATEAU (Japan, 1,015 tilesets in 304 cities, PDL 1.0);
- North Rhine-Westphalia LoD2 (dl-de/zero, through an OGC API);
- CRAIG Auvergne-Rhône-Alpes textured LoD2.2/LoD3 (Etalab 2.0);
- Hong Kong LandsD buildings and photo mesh (free key by email);
- Luxembourg (CC0).

**Open, and readable through the CityJSON/CityGML reader (ADR 0053):**
- swissBUILDINGS3D 3.0;
- all 16 German Länder (58.6 million buildings);
- Estonia, Finland (partial), Poland;
- Berlin, Hamburg, Helsinki, Lyon, Montréal, Prague, Rotterdam, Zurich.

**Open, but new readers would be needed:**
- I3S scene layers (Washington DC 2024, Wellington, New South Wales);
- photo meshes (Helsinki, Melbourne);
- multipatch (Zagreb, Brussels UrbIS, Wellington);
- Spain's Catastro INSPIRE buildings (floor counts).

**Global and continental heights:**
- **Open:** Google Open Buildings 2.5D (CC BY 4.0 or ODbL; a raster, so it needs per-footprint
  statistics), Microsoft building footprints (CDLA-Permissive 2.0), CLMS building height, GHSL and
  WSF3D (the last two too coarse for single buildings).
- **ODbL share-alike:** Overture, OpenStreetMap and EUBUCCO.
- **Non-commercial:** GlobalBuildingAtlas heights and LoD1 (CC BY-NC).

**Not open:** UK OS NGD heights, Norway FKB, Germany's national LoD2-DE, Singapore, Geoscape
(Australia), Vicmap and Taiwan (fees).

**Services:** Google Photorealistic 3D Tiles, Cesium ion and the other 14 services forbid caching,
extraction or derived products. They are listed as context, not as sources.

### All datasets

**Verify** marks rows a person still needs to check. Each dataset name links to its source page and
each licence to the page consulted.

#### Global (8)

| Dataset | Countries | LoD | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|
| [3D-GloBFP (3D Global Building Footprints)](https://zenodo.org/records/15487006) | all | 2.5D | [CC-BY-4.0](https://zenodo.org/records/15487006) | conditional | existing:http_bulk_tiles | check |
| [GHS-BUILT-H R2023A (GHSL building height)](https://human-settlement.emergency.copernicus.eu/ghs_buH2023.php) | all | 2.5D | [EC-reuse-ack](https://developers.google.com/earth-engine/datasets/catalog/JRC_GHSL_P2023A_GHS_BUILT_H) | yes | existing:grid_tiles | check |
| [GlobalBuildingAtlas (GBA)](https://github.com/zhu-xlab/GlobalBuildingAtlas) | all | LoD1 | [CC-BY-NC-4.0](https://github.com/zhu-xlab/GlobalBuildingAtlas) | conditional | existing:http_bulk_tiles | check |
| [Microsoft Global ML Building Footprints](https://github.com/microsoft/GlobalMLBuildingFootprints) | all | 2.5D | [CDLA-Permissive-2.0](https://github.com/microsoft/GlobalMLBuildingFootprints) | yes | existing:http_bulk_tiles | check |
| [OpenStreetMap Simple 3D Buildings tagging](https://wiki.openstreetmap.org/wiki/Simple_3D_Buildings) | all | 2.5D, LoD1, LoD1.x, LoD2 | [ODbL-1.0](https://www.openstreetmap.org/copyright) | conditional | existing:overture |  |
| [Overture Maps buildings theme (building, building_part)](https://docs.overturemaps.org/guides/buildings/) | all | 2.5D, LoD1 | [ODbL-1.0](https://docs.overturemaps.org/attribution/) | conditional | existing:overture | check |
| [UT-GLOBUS (GLObal Building heights for Urban Studies)](https://zenodo.org/records/11156602) | all | 2.5D | [CC-BY-4.0](https://zenodo.org/records/11156602) | conditional | existing:http_file | check |
| [World Settlement Footprint 3D (WSF 3D)](https://geoservice.dlr.de/web/datasets/wsf_3d) | all | 2.5D | [CC-BY-4.0](https://geoservice.dlr.de/web/datasets/wsf_3d) | yes | existing:grid_tiles | check |

#### Continental (4)

| Dataset | Countries | LoD | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|
| [Copernicus Urban Atlas Building Block Height (2012 and 2021, 10 m)](https://land.copernicus.eu/en/products/urban-atlas/building-height-2021) | all | 2.5D | [CLMS-data-policy](https://land.copernicus.eu/en/data-policy) | yes | existing:http_file | check |
| [Google Open Buildings 2.5D Temporal Dataset](https://sites.research.google/gr/open-buildings/temporal/) | all | 2.5D | [CC-BY-4.0-OR-ODbL-1.0](https://sites.research.google/gr/open-buildings/temporal/) | yes | existing:http_bulk_tiles |  |
| [Google Open Buildings v3 (polygons)](https://sites.research.google/gr/open-buildings/) | all |  | [CC-BY-4.0-OR-ODbL-1.0](https://sites.research.google/gr/open-buildings/) | yes | existing:http_bulk_tiles |  |
| [EUBUCCO (European Building Stock Characteristics in a Common and Open database)](https://eubucco.com/) | AUT, BEL, BGR, HRV, CYP, CZE, DNK, EST, FIN, FRA, DEU, GRC, HUN, IRL, ITA, LVA, LTU, LUX, MLT, NLD, POL, PRT, ROU, SVK, SVN, ESP, SWE, GBR, NOR, CHE | 2.5D | [ODbL-1.0](https://docs.eubucco.com/latest/license/) | conditional | new: GeoParquet on S3 | check |

#### National (25)

| Dataset | Countries | LoD | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|
| [Geoscape Buildings (now 'National Buildings')](https://geoscape.com.au/data/buildings/) | AUS | 2.5D | [proprietary-terms](https://www.precisely.com/legal/licensing/geoscape-direct-licence-terms-06-2023) | no | manual |  |
| [Automatically Extracted Buildings / Optimized Buildings Layer](https://open.canada.ca/data/en/dataset/7a5cda52-c7df-427f-9ced-26f19a8a64d6) | CAN | 2.5D | [OGL-Canada-2.0](https://open.canada.ca/en/open-government-licence-canada) | yes | existing:http_file | check |
| [swissBUILDINGS3D 3.0 Beta](https://www.swisstopo.admin.ch/en/landscape-model-swissbuildings3d-3-0-beta) | CHE, LIE | LoD2 | [swisstopo-OGD](https://www.swisstopo.admin.ch/en/terms-of-use-free-geodata-and-geoservices) | yes | cityjson-spike |  |
| [CBF - China's first sub-meter building footprints (with height_mean)](https://zenodo.org/records/10475803) | CHN | 2.5D | [CC-BY-4.0](https://zenodo.org/records/10475803) | yes | existing:http_file | check |
| [CNBH-10m (Chinese building height at 10 m)](https://zenodo.org/records/7827315) | CHN | 2.5D | [CC-BY-4.0](https://zenodo.org/records/7827315) | yes | existing:http_bulk_tiles |  |
| [China 30 m annual building height 1990-2019](https://doi.org/10.6084/m9.figshare.29918978) | CHN | 2.5D | [unknown](https://essd.copernicus.org/articles/18/5329/2026/) | unknown | existing:http_bulk_tiles | check |
| [Amtliche 3D-Gebäudemodelle LoD2 der Länder (AdV)](https://www.adv-online.de/de/produkte/3d-gebaeudemodell) | DEU | LoD2 | [varies](https://www.adv-online.de/de/produkte/3d-gebaeudemodell) | yes | cityjson-spike | check |
| [LoD2-DE and LoD1-DE (national compilations)](https://gdz.bkg.bund.de/index.php/default/3d-gebaudemodelle-lod2-deutschland-lod2-de.html) | DEU | LoD1, LoD2 | [not-open](https://gdz.bkg.bund.de/index.php/default/3d-gebaudemodelle-lod2-deutschland-lod2-de.html) | no | manual | check |
| [Catastro INSPIRE Buildings (BU)](https://www.catastro.hacienda.gob.es/webinspire/) | ESP | 2.5D | [CC-BY-4.0](https://datos.gob.es/gl/catalogo/e0dat0002-buildings-of-dg-cadastre-spain1) | yes | new: INSPIRE BU GML via ATOM per municipality | check |
| [Estonian 3D buildings (LOD1, LOD2)](https://geoportaal.maaruum.ee/eng/Download-3D-data-p837.html) | EST | LoD1, LoD2 | [EE-MaRu-2025](https://geoportaal.maaruum.ee/opendata-licence) | yes | cityjson-spike | check |
| [Rakennukset 3D (Buildings 3D)](https://www.maanmittauslaitos.fi/en/node/14734) | FIN | LoD2 | [CC-BY-4.0](https://www.maanmittauslaitos.fi/en/node/14734) | yes | cityjson-spike | check |
| [BD TOPO – Bâtiment (buildings with heights)](https://cartes.gouv.fr/rechercher-une-donnee/dataset/IGNF_BD-TOPO) | FRA | 2.5D, LoD1 | [Etalab-2.0](https://www.data.gouv.fr/datasets/bd-topo-r) | yes | existing:lds_wfs |  |
| [OS NGD Building Features (heights) / OS MasterMap Building Height Attribute](https://docs.os.uk/osngd/data-structure/buildings) | GBR | 2.5D | [proprietary-terms](https://www.ordnancesurvey.co.uk/products/os-building-features) | no | manual | check |
| [LandsD 3D Spatial Data (3D-BIT00) and CSDI 3D Spatial Data API (building tileset)](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-development-hkms-digital-3d-bit00) | HKG | LoD2 | [HK-CSDI-terms](https://data.gov.hk/en/terms-and-conditions) | yes | existing:tiles3d | check |
| [LandsD 3D Visualisation Map (tile-based, individualised and non-textured models)](https://data.gov.hk/en-data/dataset/hk-landsd-openmap-3d-visualisation-map-tile-based-models) | HKG | mesh, LoD2 | [HK-CSDI-terms](https://data.gov.hk/en/terms-and-conditions) | yes | existing:tiles3d | check |
| [Project PLATEAU 3D city models](https://www.mlit.go.jp/plateau/open-data/) | JPN | LoD1, LoD2, LoD3, LoD4 | [JP-PDL-1.0](https://www.mlit.go.jp/plateau/site-policy/) | yes | existing:tiles3d |  |
| [V-World 3D building models (공간정보 오픈플랫폼)](https://www.vworld.kr/) | KOR | LoD1, LoD3, mesh | [unknown](https://www.vworld.kr/v4po_usetrm_a001.do) | unknown | manual | check |
| [INSPIRE Buildings – Building 3D (LoD2.2)](https://data.public.lu/en/datasets/inspire-annex-iii-theme-buildings-building-3d/) | LUX | LoD2.2 | [CC0-1.0](https://data.public.lu/en/datasets/inspire-annex-iii-theme-buildings-building-3d/) | yes | cityjson-spike | check |
| [3DBAG](https://3dbag.nl/) | NLD | LoD1.2, LoD1.3, LoD2.2 | [CC-BY-4.0](https://docs.3dbag.nl/en/copyright/) | yes | existing:tiles3d |  |
| [FKB-Bygning](https://data.norge.no/en/datasets/856e4466-bd65-3f09-adfd-18596e2d3a58) | NOR | 2.5D | [not-open](https://data.norge.no/en/datasets/856e4466-bd65-3f09-adfd-18596e2d3a58) | no | manual | check |
| [Modele 3D budynków (LoD1, LoD2)](https://www.geoportal.gov.pl/en/data/other-data/3d-models-of-building/) | POL | LoD1, LoD2 | [no-licence-stated](https://www.geoportal.gov.pl/pl/dane/inne-dane/modele-3d-budynkow/) | yes | cityjson-spike | check |
| [3D Singapore national 3D building models / OneMap3D](https://www.onemap.gov.sg/) | SGP | LoD1, LoD2, LoD3 | not-open | no | manual | check |
| [NLSC national 3D building models (三維建物模型)](https://www.nlsc.gov.tw/) | TWN | LoD1, LoD2 | [TW-NLSC-fee-terms](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=D0060114) | unknown | manual | check |
| [Microsoft US Building Footprints](https://github.com/microsoft/USBuildingFootprints) | USA |  | [ODbL-1.0](https://github.com/microsoft/USBuildingFootprints) | conditional | existing:http_file |  |
| [USA Structures](https://gis-fema.hub.arcgis.com/pages/usa-structures) | USA |  | [US-PD](https://catalog.data.gov/dataset/usa-structures) | yes | new: GeoParquet on S3 | check |

#### Regional (6)

| Dataset | Countries | LoD | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|
| [NSW Spatial Digital Twin 3D building layers](https://nsw.digitaltwin.terria.io/) | AUS | LoD1 | [varies](https://data.nsw.gov.au/data/dataset/1-8a70457e1ee9467c98a52ab356006121) | unknown | new: I3S scene layer | check |
| [Vicmap Buildings (3D building models, Victoria)](https://land.vic.gov.au/maps-and-spatial/spatial-data/vicmap-catalogue/vicmap-buildings) | AUS | LoD1, LoD2 | [not-open](https://metashare.maps.vic.gov.au/geonetwork/srv/api/records/5cc39d31-f6eb-5607-a5f9-fae7c26a25bb) | no | manual | check |
| [3D GRB – Gebouw LOD1](https://www.vlaanderen.be/digitaal-vlaanderen/onze-diensten-en-platformen/basiskaart-vlaanderen-grb/3d-grb) | BEL | LoD1 | [BE-VL-free-reuse](https://www.vlaanderen.be/digitaal-vlaanderen/onze-diensten-en-platformen/basiskaart-vlaanderen-grb/3d-grb) | yes | manual |  |
| [UrbIS – 3D Constructions](https://urbisdownload.datastore.brussels/atomfeed/e9ec2aa4-cffd-11ee-bccc-00090ffe0001-en.xml) | BEL | LoD2 | [CC0-1.0](https://geobru-geonetwork.irisnet.be/geonetwork/srv/api/records/e9ec2aa4-cffd-11ee-bccc-00090ffe0001) | yes | new: multipatch Shapefile / DWG reader |  |
| [3D-Gebäudemodell NW LoD2 (OGC API, 3D Tiles)](https://ogc-api.nrw.de/3dg/v1) | DEU | LoD2 | [DL-DE-ZERO-2.0](https://www.govdata.de/dl-de/zero-2-0) | yes | existing:tiles3d | check |
| [Maquettes 3D bâtiments (CRAIG, Auvergne-Rhône-Alpes)](https://www.data.gouv.fr/datasets/maquette-3d-batiments-isere-2025) | FRA | LoD2.2, LoD3 | [Etalab-2.0](https://www.data.gouv.fr/datasets/maquette-3d-batiments-isere-2025) | yes | existing:tiles3d | check |

#### City (29)

| Dataset | Countries | LoD | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|
| [Tejido Urbano (Buenos Aires building heights)](https://data.buenosaires.gob.ar/dataset/tejido-urbano) | ARG | 2.5D | [CC-BY-2.5-AR](https://data.buenosaires.gob.ar/api/3/action/package_show?id=tejido-urbano) | yes | new: GeoJSON footprints with heights |  |
| [3D Model of the City of Adelaide](https://data.sa.gov.au/data/dataset/3d-model) | AUS | LoD1, LoD2 | [CC-BY-4.0](https://data.sa.gov.au/data/api/3/action/package_show?id=3d-model) | yes | new: glTF/OBJ placement | check |
| [City of Melbourne 3D Textured Mesh (Photomesh) 2018 and 2020](https://data.melbourne.vic.gov.au/) | AUS | mesh | CC-BY-3.0-AU | yes | new: OBJ mesh tiles (photomesh) | check |
| [Baukörpermodell (LOD1.4), Stadt Wien](https://www.wien.gv.at/stadtentwicklung/stadtvermessung/geodaten/bkm/) | AUT | LoD1.4 | [CC-BY-4.0](https://digitales.wien.gv.at/ogd-nutzungsbedingungen/) | yes | new: Shapefile/DXF prisms (footprints with heights) | check |
| [Generalisiertes Dachmodell (LOD2.1), Stadt Wien](https://www.wien.gv.at/stadtentwicklung/stadtvermessung/geodaten/dachmodell/) | AUT | LoD2 | [unknown](https://www.wien.gv.at/stadtentwicklung/stadtvermessung/geodaten/dachmodell/produkt-lod2.html) | unknown | manual | check |
| [GeoSampa MDS 2017 LiDAR point cloud (São Paulo 3D)](https://geosampa.prefeitura.sp.gov.br/) | BRA |  | [CC-BY-SA-4.0](https://prefeitura.sp.gov.br/web/licenciamento/w/licen%C3%A7a-para-uso-de-dados-do-geosampa) | conditional | manual | check |
| [3D Buildings – Citywide (Calgary)](https://data.calgary.ca/Base-Maps/3D-Buildings-Citywide/cchr-krqg) | CAN | LoD2 | [unknown](https://data.calgary.ca/api/views/cchr-krqg.json) | unknown | new: Esri multipatch FileGDB | check |
| [3D Massing (Toronto)](https://open.toronto.ca/dataset/3d-massing/) | CAN | LoD1 | [OGL-Toronto-1.0](https://ckan0.cf.opendata.inter.prod-toronto.ca/api/3/action/package_show?id=3d-massing) | yes | new: Shapefile multipatch / footprints with heights | check |
| [Bâtiments 3D 2020 (maquette LOD2 avec textures), Ville de Montréal](https://donneesquebec.ca/recherche/dataset/vmtl-batiments-3d-2020-maquette-lod2-avec-textures) | CAN | LoD2 | [CC-BY-4.0](https://www.donneesquebec.ca/recherche/api/3/action/package_show?id=vmtl-batiments-3d-2020-maquette-lod2-avec-textures) | yes | cityjson-spike |  |
| [3D-Dachmodell (Bauten Dachmodell 3D), Stadt Zürich](https://www.ogd.stadt-zuerich.ch/geoportal_data_static/LoD2_CityGML.zip) | CHE | LoD2 | [CC0-1.0](https://opendata.swiss/terms-of-use#terms_open) | yes | cityjson-spike | check |
| [3D model of buildings and bridges, Prague (IPR Praha)](https://geoportalpraha.cz/en/data-and-services/articles-and-projects/3d-model/3d-model-budovy-mosty) | CZE | LoD2 | [CC-BY-4.0](https://www.geoportalpraha.cz/en/data-and-services/open-data) | yes | cityjson-spike | check |
| [3D-Gebäudemodelle im Level of Detail 2 (LoD 2), Berlin](https://gdi.berlin.de/data/a_lod2/atom/) | DEU | LoD2 | [DL-DE-ZERO-2.0](https://gdi.berlin.de/geonetwork/srv/api/records/3c7c49af-00a4-3bcd-bc00-20e7f0f1b7bf) | yes | cityjson-spike | check |
| [3D-Stadtmodell LoD2-DE Hamburg](https://suche.transparenz.hamburg.de/dataset/3d-stadtmodell-lod2-de-hamburg2) | DEU | LoD1, LoD2 | [DL-DE-BY-2.0](https://inspire-geoportal.ec.europa.eu/srv/api/records/226971C2-6677-4B79-95F3-C5311F1275C8) | yes | cityjson-spike | check |
| [Helsinki 3D reality mesh](http://3d.hel.ninja/data/mesh/) | FIN | mesh | [CC-BY-4.0](https://www.hel.fi/en/decision-making/information-on-helsinki/maps-and-geospatial-data/helsinki-3d) | yes | new: OBJ mesh tiles (photomesh) |  |
| [Helsinki 3D+ city information model (CityGML)](https://kartta.hel.fi/3d/) | FIN | LoD1, LoD2 | [CC-BY-4.0](https://www.hel.fi/en/decision-making/information-on-helsinki/maps-and-geospatial-data/helsinki-3d) | yes | cityjson-spike |  |
| [Bâtiments 3D millésimés texturés en CityJSON (Rennes Métropole)](https://data.rennesmetropole.fr/explore/dataset/batiments-3d-millesimes-textures-en-cityjson/) | FRA |  | [ODbL-1.0](https://www.data.gouv.fr/api/1/datasets/batiments-3d-millesimes-textures-en-cityjson/) | conditional | cityjson-spike | check |
| [Maquettes 3D texturées des communes de la Métropole de Lyon (2009, 2012, 2015, 2018)](https://data.grandlyon.com/jeux-de-donnees/maquettes-3d-texturees-2018-communes-metropole-lyon/donnees) | FRA | LoD2 | [Etalab-2.0](https://www.data.gouv.fr/api/1/datasets/maquettes-3d-texturees-2018-des-communes-de-la-metropole-de-lyon/) | yes | cityjson-spike | check |
| [ZG3D – 3D models of existing buildings, City of Zagreb](https://data.gov.hr/ckan/en/dataset/zg3d-2022-3d-model-gz) | HRV | LoD2.2 | [HR-NN-56-2023](https://data.gov.hr/ckan/en/dataset/zg3d-2022-3d-model-gz) | yes | new: ArcGIS FeatureServer / multipatch | check |
| [S-Map (Virtual Seoul digital twin)](https://smap.seoul.go.kr/) | KOR | LoD2, mesh | unknown | unknown | manual | check |
| [Riga 3D vector building model (LoD2) and LoD1 model](https://www.riga.lv/en/article/riga-high-resolution-3d-reality-and-3d-vector-model-developed) | LVA | LoD1, LoD2 | [unknown](https://www.riga.lv/en/article/riga-high-resolution-3d-reality-and-3d-vector-model-developed) | unknown | manual | check |
| [Rotterdam 3D](https://www.3drotterdam.nl/#/export) | NLD | LoD1, LoD2 | [PDM-1.0](https://data.overheid.nl/dataset/10230-rotterdam-3d) | yes | cityjson-spike | check |
| [Auckland CBD 3D Web Scene (photogrammetric mesh)](https://data-aucklandcouncil.opendata.arcgis.com/maps/e2b0e9864d514004ab32187bf59f730e) | NZL | mesh | [view-only](https://catalogue.data.govt.nz/dataset/auckland-cbd-3d-web-scene1) | no | manual |  |
| [Wellington 3D Buildings (2022 capture, by suburb)](https://data-wcc.opendata.arcgis.com/) | NZL | LoD2 | [CC-BY-4.0](https://catalogue.data.govt.nz/dataset/highbury-3d-buildings) | yes | new: GDB multipatch / SketchUp import (or I3S scene layer) | check |
| [Wellington 3D buildings (captured 5 May 2017)](https://catalogue.data.govt.nz/dataset/j1-cbd-south6) | NZL | mesh | CC-BY-3.0-NZ | yes | new: I3S scene layer | check |
| [3-D Building Model (NYC, DoITT/OTI)](https://data.cityofnewyork.us/d/tnru-abg2) | USA | LoD1, LoD2 | [unknown](https://catalog.data.gov/dataset/3-d-building-model) | unknown | cityjson-spike | check |
| [BPDA 3D Smart Model data download (Boston)](https://www.bostonplans.org/3d-data-maps/3d-smart-model/3d-data-download) | USA | LoD1, LoD2 | no-licence-stated | unknown | new: glTF/OBJ placement | check |
| [Building Footprints with LiDAR heights (San Francisco)](https://datasf.org/blog/new-sf-building-footprints-released-with-3d-characteristics) | USA | 2.5D | unknown | unknown | new: footprints with heights (Socrata/GeoJSON) | check |
| [Buildings 3D Scene 2024 (District of Columbia)](https://services.arcgis.com/neT9SoYxizqTHZPH/arcgis/rest/services/3D_Buildings_2024_Maximum_Height_Web_Scene_WSL1/SceneServer) | USA | LoD1, LoD2 | [CC-BY-4.0](https://catalog.data.gov/dataset/buildings-3d-scene-2024) | yes | new: I3S scene layer | check |
| [Philadelphia Building 3D Models 2015](https://www.pasda.psu.edu/download/philacity/data/3D_Models/2015/) | USA | LoD2 | [unknown](https://www.pasda.psu.edu/uci/DataSummary.aspx?dataset=7146) | unknown | new: Esri multipatch FileGDB | check |

#### Services (context only, not a source) (16)

| Dataset | Countries | LoD | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|
| [Apple Maps 3D (Flyover / 3D city buildings via MapKit, MapKit JS)](https://developer.apple.com/maps/) | all | mesh, LoD1 | [proprietary-terms](https://www.apple.com/legal/internet-services/maps/terms-en.html) | no | manual | check |
| [Bing Maps for Enterprise / Azure Maps (3D cities, Bird's Eye; extruded buildings)](https://www.microsoft.com/en-us/maps/bing-maps/licensing/bing-maps-for-enterprise) | all | mesh, 2.5D | [proprietary-terms](https://www.bingmapsportal.com/terms) | no | manual | check |
| [Cesium OSM Buildings](https://cesium.com/platform/cesium-ion/content/cesium-osm-buildings/) | all | LoD1, LoD1.x | [proprietary-terms](https://cesium.com/legal/terms-of-service/) | no | manual | check |
| [Cesium ion global content (Cesium World Terrain, Cesium OSM Buildings, Google Photorealistic 3D Tiles, Bing imagery via ion)](https://cesium.com/platform/cesium-ion/) | all | LoD1, mesh | [proprietary-terms](https://cesium.com/legal/terms-of-service/) | no | manual | check |
| [Esri ArcGIS Living Atlas 3D buildings and 3D city scene layers (incl. Google Photorealistic 3D basemap in ArcGIS)](https://livingatlas.arcgis.com/) | all | LoD1, LoD2, mesh | [varies](https://www.esri.com/content/dam/esrisites/en-us/media/legal/product-specific-terms-of-use/e300.pdf) | no | new: I3S scene layer | check |
| [F4map](https://demo.f4map.com/) | all | LoD1, LoD1.x, LoD2 | [proprietary-terms](https://www.f4map.com/) | no | manual |  |
| [Google Photorealistic 3D Tiles (Map Tiles API)](https://developers.google.com/maps/documentation/tile/policies) | all | mesh | [proprietary-terms](https://cloud.google.com/maps-platform/terms) | no | manual |  |
| [HERE Premier 3D Cities (with HERE 3D Landmarks)](https://www.here.com/about/press-releases/here-releases-3d-city-models-for-industries-to-build-reality-based) | all | LoD2, mesh | [proprietary-terms](https://www.here.com/en-gb/terms/here-platform-terms) | no | manual | check |
| [MapTiler 3D buildings (extruded OSM-based buildings in MapTiler maps)](https://www.maptiler.com/) | all | 2.5D | [proprietary-terms](https://www.maptiler.com/terms/) | no | manual | check |
| [Mapbox 3D buildings (Mapbox Streets building layer, Mapbox Standard 3D landmarks)](https://www.mapbox.com/) | all | 2.5D, LoD1, mesh | [proprietary-terms](https://www.mapbox.com/legal/product-terms) | no | manual |  |
| [Microsoft Flight Simulator world buildings / Blackshark.ai SYNTH3D](https://blackshark.ai/) | all | LoD1, LoD2 | [proprietary-terms](https://store.steampowered.com/eula/2537590_eula_1) | no | manual | check |
| [OSM Buildings (osmbuildings.org)](https://osmbuildings.org/) | all | LoD1, LoD1.x | [proprietary-terms](https://osmbuildings.org/terms/) | no | manual | check |
| [TomTom Orbis Maps 3D buildings and 3D Landmarks](https://docs.tomtom.com/maps-sdk-js/guides/plugins/landmarks-3d) | all | LoD1, mesh | [proprietary-terms](https://www.tomtom.com/en-gb/legal/terms-of-use/) | no | manual | check |
| [Vexcel 3D City (off-the-shelf textured 3D mesh)](https://vexceldata.com/) | all | mesh | [proprietary-terms](https://vexceldata.com/wp-content/uploads/2024/02/2024.01.31-3D-City-EULA.pdf) | no | manual |  |
| [Nearmap 3D (textured mesh, DSM; 3D Export)](https://www.nearmap.com/) | AUS, NZL, USA, CAN | mesh | [proprietary-terms](https://cf.nmws.nearmap.com/legal/product-specific-terms) | no | manual | check |
| [Aerometrex off-the-shelf 3D city models (photogrammetric mesh)](https://aerometrex.com.au/) | AUS, USA | mesh | [proprietary-terms](https://metromap.com.au/documents/MetroMap_Subscription_Terms_Conditions.pdf) | no | manual | check |

## Part B: landmark models

The full list is on its own page: [landmark models](3d-buildings-landmarks.md).

**Table 3.** Landmark models by licence family (396).

| Licence | Models | Derived tiles allowed? |
|---|---|---|
| CC BY 4.0 | 182 | yes, unless the upload is suspect (see below) |
| CC0 1.0 | 45 | yes (3dmr.eu models built on OSM footprints are conditional) |
| PLATEAU (PDL 1.0) | 9 | yes |
| CC BY 3.0, PDM | 3 | yes |
| CC BY-SA 4.0 / 3.0 | 17 | conditional (share-alike) |
| CC BY-NC, BY-NC-SA, BY-NC-ND, NoC-NC | 60 | no for commercial reuse |
| CC BY-ND | 1 | no |
| View-only (no licence, no download) | 50 | no |
| Proprietary (3D Warehouse, stores) | 27 | no |
| Not open | 2 | no |

Overall:
- **Derived use:** allowed for 170 models (43%) in 52 countries, conditional for 48, not allowed
  for 160 and unknown for 18.
- **Region:** Europe has 165 models, Asia 64, the Americas 59, Western Asia 48, Oceania 44 and
  Africa 16.

**Table 4.** Landmark models by source.

| Source | Models | Open (derived yes) |
|---|---|---|
| Sketchfab (all accounts) | 236 | 95 |
| 3D Model Repository (3dmr.eu) | 41 | 14 |
| Wikimedia Commons | 40 | 33 |
| Europeana (incl. 3D-ICONS, Share3D) | 28 | 13 |
| Open Heritage 3D / CyArk | 24 | 0 |
| Trimble 3D Warehouse | 11 | 0 |
| PLATEAU | 9 | 9 |
| Zenodo | 4 | 4 |
| Smithsonian Open Access | 2 | 2 |
| Zamani Project | 1 | 0 |

**Findings:**
- **Few usable models.** Few open landmark models are both georeferenced and to scale. Only
  PLATEAU's LoD3/LoD4 areas are georeferenced and allow derived use. Of the 170 open models, 16
  state real-world scale, 64 are textured and 62 are photogrammetry or LiDAR.
- **3dmr.eu** pins about 50 CC0 world landmarks to OpenStreetMap. They are built to real
  dimensions, so placement is close to automatic, but they depend on ODbL footprints.
- **Heritage agencies** mostly publish view-only models: Historic England, Historic Environment
  Scotland, English Heritage, NPS HABS, LVR, Riksantikvaren and CMN. The exceptions are the
  Finnish Heritage Agency, Erfgoed 's-Hertogenbosch and the National Trust (CC BY 4.0), and
  Romania's INP on Wikimedia Commons (CC BY 4.0).
- **Suspect uploads.** Many CC BY "landmarks" on Sketchfab are captured from Google Earth or Maps,
  or re-upload CyArk data. Those rows are set to `no` or `unknown`, whatever licence the uploader
  chose.
- **New Zealand (34 models, 9 open):**
  - open CC BY models include Auckland War Memorial Museum, Lyttelton Timeball, Dunedin Railway
    Station, St Matthew's Dunedin and the Church of the Good Shepherd at Tekapo;
  - the good Christchurch scans are view-only;
  - the 2014 LINZ/Canterbury SDI Christchurch landmark set is georeferenced but names no licence.
- **Pacific:** only Honolulu Hale is open.

## What can be combined in a published tileset

A published tileset may combine layers when every input allows derived products and the output
carries every required attribution. In practice:

1. **Permissive inputs combine freely, with attribution:**
   - CC BY 4.0, CC0, PDL 1.0, Etalab 2.0, dl-de/zero and dl-de/by, OGL-Canada and OGL-Toronto;
   - the swisstopo, Estonian and Hong Kong terms;
   - CDLA-Permissive 2.0.

   The tileset's attribution list must name each source.
2. **ODbL inputs** (Overture, OpenStreetMap, EUBUCCO, and 3dmr.eu models fitted to OSM footprints)
   make the tileset a produced work. It must carry an ODbL notice, and the derived database must be
   offered under ODbL. A tileset may mix ODbL buildings with CC BY terrain, but the building layer
   stays share-alike.
3. **CC BY-SA models** make the combined model share-alike as well. They are best kept as
   separate, separately licensed tilesets.
4. **Excluded from any public or commercial product**, even where the content is technically
   accessible:
   - non-commercial licences (CC BY-NC, BY-NC-SA, BY-NC-ND);
   - no-derivatives licences;
   - view-only models;
   - proprietary services (Google Photorealistic 3D Tiles, Cesium ion, Apple, Bing, Mapbox, Esri,
     HERE, TomTom, Vexcel, Nearmap).

## Limitations

- **Verification.** 67 of the 88 dataset records (76%) and 229 of the 396 landmark rows (58%) are
  flagged for checking. Common reasons:
  - a licence read from a third-party overview or a search excerpt rather than the publisher's
    page;
  - an unreachable site;
  - conflicting statements.
- **Uploader licences.** A licence chosen by a repository uploader is only as good as the
  uploader's rights. Many Sketchfab "landmark" models carry CC BY but appear to be captured from
  Google Earth or Google Maps, built from other people's video, or re-uploaded from CyArk. The
  ones we recognised are marked `no` or `unknown`, but others will have been missed. Some CC0
  models on 3dmr.eu came from commercial stores.
- **Architectural copyright.** A Creative Commons licence on a mesh licenses the mesh, not the
  building's design. Countries without full freedom of panorama (for example France and Italy) may
  restrict publishing models of recent buildings. The tables flag such cases but do not settle
  them.
- **Positions.** Landmark positions are often approximate (43 are marked so in `notes`). They are
  good enough for a map, not for placing models; a gazetteer pass is needed first.
- **Coverage.** The landmark sample is broad, not complete or representative.
  - Europe is over-represented: 165 of 396 models.
  - Scan the World (MyMiniFactory) refused automated access, and Wikimedia Commons search was
    rate-limited, so both are under-sampled.
  - About 25 city portals were listed but not checked.
- **Snapshot.** Several programmes are under way: Czech national LoD2 (planned for 2030), Danish
  3D buildings, Wallonia, and the end of Bing Maps for Enterprise in 2028. The records describe
  December 2026.

## Open questions

These are the places where a correction would help most:

1. **Licences that are unclear or unstated:** the 2014 LINZ/Canterbury SDI Christchurch landmark
   set, Wellington City Council's 3D models (described as jointly owned with AAM), Korea V-World,
   the NSW Spatial Digital Twin, and derived works from Hong Kong data under the DATA.GOV.HK terms.
2. **Licences read from third-party overviews or search excerpts:** 13 German Länder, Poland,
   Melbourne, Hamburg, Zurich and Wellington 2017.
3. **Freedom of panorama:** how a CC-licensed mesh of a recent building can be used in France,
   Italy and other countries without full freedom of panorama. This needs a policy, not a
   row-by-row check.
4. **Not reached:** Scan the World, a Swiss special-building set (none found), and Wikimedia
   Commons beyond a first pass.
5. **Missing datasets and models:** anything open that is not listed here, especially outside
   Europe.

## How to help

If you know of a dataset or model we missed, or a licence we have read wrongly, please
[open a GitHub issue](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/new) with the title
starting `3D building reference:`. Please include:

- the dataset or model name, and its `id` (datasets) or `model_url` (landmarks) if it is already
  listed;
- what should change: a licence, the derived-tiles answer, coverage, LoD, format or access;
- a link to the publisher's own page that shows it (a licence page, terms of use or catalogue
  record), and the date you checked it.

If you publish a 3D building dataset or model yourself, a short note confirming its licence is the
most useful correction of all. We record what publishers state on their pages and do not give legal
advice; a correction changes our table, not anyone's rights.

Pull requests that edit the CSV files in [`data/3d-buildings/`](data/3d-buildings/) are also
welcome. Please change one source per pull request and keep the existing columns. The tables on
these pages are regenerated from the CSV files.

## Files and columns

| File | Contents |
|---|---|
| [`datasets.csv`](data/3d-buildings/datasets.csv) | One row per 3D building dataset or service (88). |
| [`dataset_subregions.csv`](data/3d-buildings/dataset_subregions.csv) | Per-Land rows for the German LoD2 record (`deu-lod2-laender`). |
| [`landmarks.csv`](data/3d-buildings/landmarks.csv) | One row per landmark model (396). |
| [`licences.csv`](data/3d-buildings/licences.csv) | The licence families used, with their attributes. |

**`datasets.csv`**

| Column | Meaning |
|---|---|
| `id` | Short kebab-case id. City models start with `city-`, national ones with the ISO3 code. |
| `name`, `publisher` | As stated by the publisher. |
| `scope` | `global`, `continental`, `national`, `regional`, `city`, or `service` (proprietary or service-only; context only). |
| `countries` | ISO3 codes, `;`-separated; empty for global. |
| `coverage_notes` | Extent in words. |
| `lod` | `;`-separated: `2.5D` (footprints with a height, or a height raster), `LoD1`, `LoD1.x`, `LoD2`, `LoD2.2`, `LoD3`, `LoD4`, `mesh` (textured reality mesh). |
| `semantics`, `textures` | Whether surfaces are classified (roof, wall, ground), and whether they are textured. |
| `formats`, `crs_and_vertical` | Delivery formats; horizontal and vertical reference. |
| `building_count`, `height_source`, `vintage`, `update_cycle` | As stated. |
| `access`, `key_required` | `bulk`, `API`, `tiles service`, `WFS`, `portal` or `viewer only`; whether a key or login is needed. |
| `licence`, `licence_id`, `licence_url` | The licence as stated, its family id (`licences.csv`), and the page consulted. |
| `derived_redistribution` | May 3D Tiles derived from it be published? `yes`, `no`, `conditional` or `unknown` (see above). |
| `attribution` | Required attribution text. |
| `adapter_fit` | How 3DGeo-Tiles could read it: `existing:<adapter>`, `cityjson-spike` (the CityJSON/CityGML reader, ADR 0053), `new: <pattern>` or `manual`. |
| `source_url`, `checked`, `verify`, `verify_note`, `notes` | Source, date checked, whether a person needs to check it, and why. |

**`landmarks.csv`**

| Column | Meaning |
|---|---|
| `landmark`, `city`, `iso3` | A building, bridge, tower or monument of building size. |
| `lat`, `lon` | Approximate WGS84 position of the landmark (not of the model). |
| `source`, `author`, `model_url` | Repository, uploader or publisher, and the model's own page. |
| `licence`, `licence_id`, `licence_url` | As shown on the model page. |
| `derived_redistribution` | As for datasets. Uploads that are probably captured from Google Earth or Maps, or re-upload other people's data, are `no` or `unknown` whatever licence the uploader chose. |
| `format`, `triangles`, `textures` | As stated (Sketchfab's `faceCount` for triangles). |
| `georeferenced` | `yes` (real-world coordinates), `approximate` (pinned to a point, as on 3dmr.eu) or `no`. |
| `scale_known` | Whether the model is in real units. |
| `capture` | `photogrammetry`, `LiDAR`, `CAD`, `procedural`, `mixed` or `unknown`. |
| `checked`, `verify`, `notes` | As for datasets. |
