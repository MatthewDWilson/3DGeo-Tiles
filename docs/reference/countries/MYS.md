# Malaysia (MYS)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-19

**Route C.** National mapping data from JUPEM (LiDAR DTM/DSM of river basins, orthophoto, 1:50k DTM) is sold or restricted. JUPEM's own product pages call orthophotos and aerial photos 'Dokumen Geospatial Terperingkat' (classified geospatial documents) and the DTM_MY501T a 'Peta Topografi Terhad' (restricted map). MyGDI sharing is limited to government agencies, public universities and data-supplier agencies. Open data on data.gov.my is CC BY 4.0, but has no elevation, imagery or building layers (JUPEM publishes only coverage lists there). Use global layers: Copernicus DEM, Sentinel-2, WorldCover, Overture/OSM, and Google Open Buildings (covers MYS).

**Legal limits:** JUPEM classifies orthophotos and aerial photos as classified geospatial documents (Dokumen Geospatial Terperingkat) and its 1:50k DTM as restricted (Terhad).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial |  | 2016 (Kelantan and Terengganu river basins, per dataset name) | request | no | [Only the coverage lists (XLSX/CSV) are open data, under 'Terma Penggunaan Data Terbuka Kerajaan 1.0'. The LiDAR DTM/DSM products are sold by JUPEM.](https://www.jupem.gov.my/ms/orang-awam) | no | manual | check |
| DEM | national | 1:50,000 DTM (Peninsular Malaysia, series DTM_MY501T, 2008; also MY511 DTM) | 2008 | request | no | [Restricted: JUPEM describes DTM_MY501T as 'Peta Topografi Terhad' (restricted topographic map); sold through JUPEM sales centres or the E-Biz JUPEM Geoportal](https://www.jupem.gov.my/ms/orang-awam) | no | manual |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial | series MY701P 1:5,000 and 1:10,000 |  | request | no | [Classified: 'Ortofoto ini dikategorikan sebagai Dokumen Geospatial Terperingkat' (JUPEM product page). Aerial photos are classified the same way.](https://www.jupem.gov.my/ms/orang-awam) | no | manual |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national |  |  | bulk | no | [No official open footprints. Google Open Buildings v3 covers MYS, CC BY 4.0 or ODbL v1.0 at the user's choice.](https://sites.research.google/gr/open-buildings/) | yes | existing:overture |  |
| Cadastre | national |  | NDCDB since 2009 | request | no | [NDCDB/PDUK available from JUPEM customer service counters; no open licence](https://www.jupem.gov.my/ms/orang-awam) | no | manual |  |
| Geoid / height system | national |  | 2004 (Airborne Gravity & Geoid Determination project); Pekeliling KPUP Bil. 10/2015 | request | no | [Sold: available from JUPEM geospatial data sales centres or online through E-Biz JUPEM Geoportal](https://www.jupem.gov.my/ms/orang-awam) | no | manual |  |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** CRS GDM2000 (RSO / Cassini); [source](http://archive.data.gov.my/data/ms_MY/dataset/digital-surface-model-dsm-lidar-lembangan-sungai-kelantan-dan-terengganu-2016); attribution: Jabatan Ukur dan Pemetaan Malaysia (JUPEM); **to check:** JUPEM's Data Terbuka tab lists 'Digital Terrain Model (DTM) Lidar Bagi Kawasan/Lembar Lembangan Sungai', 'DSM Lidar Lembangan Sungai' and 'Senarai Liputan Kawasan Ortofoto LiDAR' as XLSX/CSV lists, not rasters or point clouds. archive.data.gov.my was unreachable, so the record contents and the text of the Terma 1.0 were not read. No open Kuala Lumpur LiDAR or 3D model was found (PLANMalaysia states no open-data licence; DBKL not examined)..
- **DEM:** CRS GDM2000, RSO (Peninsular); [source](https://www.jupem.gov.my/ms/orang-awam); attribution: JUPEM; **to check:** Use Copernicus GLO-30..
- **Orthophoto:** CRS GDM2000, RSO (Peninsular); [source](https://www.jupem.gov.my/ms/orang-awam); attribution: JUPEM.
- **Building footprints:** formats GeoParquet; CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings (Sirko et al. 2021, arXiv:2107.12283); or Overture/OSM; **to check:** Coverage of MYS by the Open Buildings 2.5D Temporal (heights) dataset was not confirmed..
- **Cadastre:** CRS GDM2000 Cassini (state); [source](https://www.jupem.gov.my/ms/orang-awam); attribution: JUPEM.
- **Geoid / height system:** CRS MyGEOID = WMGEOID04 (Peninsular) + EMGG05A (Sabah/Sarawak); heights relative to MSL (Peninsular datum DTGSM; MSL datums at Sarawak and Kota Kinabalu); [source](https://www.jupem.gov.my/ms/orang-awam); attribution: JUPEM; **to check:** Not openly downloadable. Fall back to EGM2008..

## Notes

Licences: data.gov.my datasets are 'made open under CC BY 4.0' (dataset pages and FAQ: 'Yes. It is all licensed as CC-BY 4.0'), but the current catalogue (368 datasets) holds no geospatial layers. JUPEM's open-data tab links its tables to 'Terma Penggunaan Data Terbuka Kerajaan 1.0' on archive.data.gov.my, which was unreachable. MyGDI/PGN (mygeoportal.gov.my): the FAQ says basic geospatial data requests apply only to government agencies (G2G), public-university students via their Dean (G2Edu, fee-exempt, subject to the data supplier's consent) and data-supplier agencies (APD). The 2026 category chart dropped the older G2B (private) and G2C (public) categories. So private or commercial users must go to each data-supplier agency. Legal: JUPEM classifies orthophotos and aerial photos as 'Dokumen Geospatial Terperingkat' (classified) and its 1:50k DTM as 'Terhad'. Derived public redistribution of JUPEM imagery or elevation is therefore not possible without approval. CRS: GDM2000 (EPSG:4742); Peninsular RSO EPSG:3375, Borneo RSO EPSG:3376. Sources reached: data.gov.my, mygeoportal.gov.my (home, data-sharing, FAQ, terms), www.jupem.gov.my (curl -k; WebFetch failed on its certificate chain), planmalaysia.gov.my, Google Open Buildings. Unreachable: archive.data.gov.my. Web search budget ran out before Malaysia, so no KL-specific search was done. No open KL 3D or LiDAR was found; the PLANMalaysia home page (i-Plan, MURNInet etc.) states no open-data licence, and DBKL was not examined beyond reachability.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
