# Ghana (GHA)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, DEM or orthophoto. The Survey and Mapping Division (SMD) of the Lands Commission holds orthophoto at 1:2,500 from the Land Administration Projects (15,000 km2 in 2008; 25,000 km2 in 2013) and LiDAR for about 4,000 km2 (LAP-2, 2013), and planned a national 30 cm orthophoto/LiDAR flight (10 cm for 16 regional capitals); a 2026 Land Banks and Digitisation Secretariat is to produce new national orthophoto. None of this is published openly. Accra has a few open drone orthomosaics on OpenAerialMap (Open Cities Africa 2018-19, CC BY-SA 4.0 / CC BY 4.0; OSM Ghana 2024, CC BY 4.0). Use global layers.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial |  | 2013 (Land Administration Project Phase 2), ~4,000 km2 | request |  | No open release found; SMD (Survey Act 1962, Act 127; Lands Commission Act 2008, Act 767) regulates mapping. | unknown | manual | check |
| DEM | none found |  |  |  |  |  |  |  |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | Government: 1:2,500 orthophoto; open: 2-5 cm drone mosaics in Accra | Government 2008, 2013; open drone 2018-2024 | API | no | [Open drone scenes: per-scene OpenAerialMap licence - GFDRR Open Cities Africa (Alogboshie, Akweteman, Nima) CC BY-SA 4.0; Open Cities Africa Alajo and OSM Ghana 2024 scenes CC BY 4.0; Maxar 2019 Accra mosaic CC BY-NC 4.0 (not usable). Government orthophoto: no open licence found.](https://api.openaerialmap.org/meta?bbox=-0.4,5.5,0.0,5.75&limit=20) | conditional | new: OpenAerialMap catalogue API with per-scene licence filter | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 (GHA listed); Open Buildings 2.5D Temporal heights 2016-2023; OSM; via Overture | 2023 | bulk | no | [Open Buildings: CC BY 4.0 or ODbL 1.0 (user's choice). See _global.yml.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | none found |  |  |  |  |  |  |  |  |
| Land cover | partial | SPOT-5 derived, 4 urban classes (Accra only) | c. 2014 | bulk | no | [CC BY 4.0](https://datacatalog.worldbank.org/search/dataset/0039825) | yes | existing:http_file |  |

### Layer details

- **LiDAR point clouds:** [source](https://fig.net/resources/proceedings/fig_proceedings/fig2019/ppt/DG_forum/DG_forum_Overviw_of_Mapping_in_Ghana_Kyei_23.pdf); **to check:** Source is a 2019 FIG presentation by SMD's deputy director ('LiDAR Mapping for 4,000 sq. km'); location, density and access terms not stated. Research UAV-LiDAR of three Accra sites (Trepekli et al. 2022, 0.3 m DTMs) and a GARID mini-LiDAR trial are not published datasets. Not on OpenTopography..
- **Orthophoto:** formats COG; CRS EPSG:4326 metadata; [source](https://api.openaerialmap.org/meta?bbox=-3.3,4.7,1.2,11.2&limit=500); attribution: Per scene (GFDRR / Open Cities Africa; OpenStreetMap Ghana); **to check:** Licences are uploader-declared in OAM metadata. CC BY-SA 4.0 scenes impose share-alike on derived imagery. Government orthophoto access terms unknown..
- **Building footprints:** formats GeoParquet, CSV, GeoTIFF; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings; OpenStreetMap contributors; Overture Maps Foundation.
- **Land cover:** formats zip; [source](https://datacatalog.worldbank.org/search/dataset/0039825); attribution: World Bank; **to check:** Coarse urban-form classes, not better than WorldCover for vegetation; listed only for completeness..

## Notes

Reached: FIG 2019 SMD presentation (text extracted), Ghana News Agency 2026-03 (national orthophoto plan; no word on open access), World Bank data catalogue page 0039825, OpenAerialMap API (67 scenes nationally, 11 over Accra), OpenTopography (none), HDX (none). World Bank data catalogue API rate-limited (HTTP 429), so GARID project datasets were not searched systematically. No Lands Commission data-sales or licensing policy was found. Ghana National Grid (Accra datum, War Office ellipsoid) is the legacy CRS; height datum not checked.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
