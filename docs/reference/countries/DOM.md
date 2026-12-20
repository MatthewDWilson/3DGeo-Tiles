# Dominican Republic (DOM)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, orthophoto or national DEM yet. A nationwide aerial survey (imagery plus LiDAR, DSM/DTM, true orthoimages at 10 cm urban and 25 cm rural) is being procured, World Bank-financed (P180163, 'Agriculture Resilience and Emergency Response Project'). A market-engagement event was held in March 2026; no award was found. IGN-JJHM has run 1:5,000/1:25,000 base cartography since 2022. Its IDE-RD geoservices publish only administrative boundaries and a hillshade. The National Geospatial Data Policy was still 'pending approval' in Dec 2025. So the route is C today, with a likely move to A or B when the World Bank survey is delivered, depending on the licence.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  | national imagery+LiDAR survey in procurement (market engagement 2026-03-27) |  | no | [not yet published](https://www.worldbank.org/en/events/2026/03/27/dominican-republic-generarci-n-de-mds-mdt-vuelos-fotogram-tricos-y-ortoim-genes) | unknown | manual | check |
| DEM | none |  |  |  | no | [No national DEM published. SINI's GeoServer has only a hillshade layer 'sombra_Isla_Completa_19N' (WMS).](https://ign.gob.do/terminos-de-uso) | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none | planned 10 cm urban / 25 cm rural | planned (WB P180163) |  | no | [not yet published](https://www.worldbank.org/en/events/2026/03/27/dominican-republic-generarci-n-de-mds-mdt-vuelos-fotogram-tricos-y-ortoim-genes) | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | none |  |  |  | no | [No official open footprints found (datos.gob.do search for 'edificaciones' returns only tabular datasets)](https://datos.gob.do/api/3/action/package_search?q=edificaciones) | unknown | existing:overture |  |
| Cadastre | none |  |  |  | no | [DGCN (Catastro Nacional) publishes only tabular datasets on datos.gob.do (ODbL); no parcel geometry found](https://datos.gob.do/api/3/action/package_search?q=catastro) | unknown | manual | check |
| Geoid / height system |  |  |  |  |  | unknown |  | manual | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://www.worldbank.org/en/events/2026/03/27/dominican-republic-generarci-n-de-mds-mdt-vuelos-fotogram-tricos-y-ortoim-genes); **to check:** The procurement is reference DO-MEPYD-470488-NC-RFB. GTAI lists a QC consultancy and a levelling-network tender under P180163. DR1 (2026-03-19) gives a US$200 million World Bank project. The LiDAR density, timeline and data licence are not stated. Check again in 2027. OpenTopography has only the 2010 Haiti lidar and the Haiti DTM 2014-2016, which may reach the border zone..
- **DEM:** [source](https://plataforma.sini.gob.do/geoserver/ows?service=wms&version=1.3.0&request=GetCapabilities); **to check:** The source of the SINI hillshade is unknown. Use Copernicus GLO-30..
- **Orthophoto:** **to check:** The 1:5,000 base-cartography project (from 2022) probably produced orthophotos for the northern provinces. IGN's 2024 UN-IGIF slides mention a download centre 'descargas.ign.gob.do' for base-cartography products, but that host did not resolve in DNS (2026-12-19). mapas.ign.gob.do is a JavaScript viewer backed by a third-party-hosted QGIS Server, and I could not see which layers it serves..
- **Cadastre:** **to check:** Parcel geometry sits with Jurisdicción Inmobiliaria (Mensuras Catastrales); I did not check it..
- **Geoid / height system:** [source](https://ign.gob.do/red-geodesica-nacional-activa/descarga-de-archivos-rinex/); **to check:** No national geoid grid found. Use EGM2008..

## Notes

Sources reached: ign.gob.do (terms of use: content protected by IGN-JJHM intellectual-property rights, no open licence named), iderd.gob.do geoservices directory, IDE-RD GeoServer WMS (6 layers, all boundaries; AccessConstraints none), SINI GeoServer WMS (25 layers), IDE-RD GeoNetwork CSW (8 records, Yaque del Sur thematic maps), datos.gob.do CKAN API (portal default ODbL; IGN publishes only CORS and admin datasets), OpenTopography and HDX (HOT/OSM only), and the IGN UN-GGIM slides (Dec 2025: geospatial policy pending approval; 'low willingness to share information'). Not reachable: descargas.ign.gob.do and geoportal.ign.gob.do (DNS). ONAMET (meteorology) holds no elevation data that I could find. No IDB-funded open LiDAR found. CHARIM does not cover the Dominican Republic.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
