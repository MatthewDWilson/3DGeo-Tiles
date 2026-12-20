# Luxembourg (LUX)

[Country data availability](../countries.md) · Tier 1 · checked 2026-12-19

**Route A.** National LiDAR (2019 and 2024), DEM/DSM, 10 cm ortho and LoD2.2 buildings, all CC0 on data.public.lu (udata API, no keys). Already integrated (ADR 0042, profile lu-luxembourg); the only new findings are the 2026 ortho edition and the PCN licence change to CC BY 4.0.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | national | 2024: >30 pts/m2 emitted (about 19 pts/m2 measured in a rural test tile, ADR 0042); 2019: 15 pts/m2 emitted | 2024 (BD-L-Lidar2024); 2019 (February 2019 flight); 2012/2015 forest-only ONR flights | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | existing:udata |  |
| DEM | national | 0.5 m | 2024 (also 2019, 0.5 m TIF) | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | existing:udata |  |
| DSM | national | 0.5 m | 2024 (also 2019, 0.5 m TIF) | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | existing:udata |  |
| Orthophoto | national | <=10 cm | yearly editions 2001-2023, winter and summer 2025, 2026 (flown 23-24 June 2026, published 2026-12-15) | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | existing:udata |  |
| 3D buildings | national | LoD2.2, textured (roofs photogrammetric, RMSE xyz <= 20 cm; footprints > 20 m2) | 2023 (ACT2023 v2, republished 2026-03); earlier 2013 LoD1, 2017 LoD2.3, 2020 | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | existing:tiles3d |  |
| Building footprints | national | 2D footprints of the 2023 3D buildings; PCN buildings (cadastral) | 2023 (ACT2023v2) | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | existing:udata |  |
| Cadastre | national | parcels, buildings, topographic lines, toponyms; historic 1:2500 base mixed with recent surveys | updated weekly (last 2026-12-14) | bulk | no | [CC BY 4.0 (dataset plan-cadastral-numerise-pcn); the PCN WMS/WMTS dataset is CC0](https://creativecommons.org/licenses/by/4.0/) | conditional | existing:udata | check |
| Geoid / height system | national | no official grid | LUREF2025 transformation in force from 31 October 2026 (replaces LUREF2020) | portal | no | [No national geoid published; EGM2008 (public domain, PROJ-data us_nga_egm08_25.tif) used as approximation](https://act.public.lu/fr/gps-reseaux/spslux1/spsluxgeodeticdatum.html) | yes | existing:local_file |  |
| Land cover | national | very high resolution vector (LIS-L, polygon) and raster | 2018, 2021, 2024 (plus change layers); LIS-L Land Use 2007-2024 separately | bulk | no | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | yes | new: national zip (2.4-3.4 GB) only; udata can fetch it but needs unzip and window/clip of GDB or raster; INSPIRE WFS/ATOM via geoportail may be lighter | check |

### Layer details

- **LiDAR point clouds:** formats LAZ, COPC; CRS EPSG:2169 (LUREF / Luxembourg TM) + NG95 (EPSG:5774); no vertical CRS in the LAS header, assigned in prepare; [source](https://data.public.lu/fr/datasets/lidar-2024-releve-3d-du-territoire-luxembourgeois/); attribution: LiDAR 2024 © Administration du cadastre et de la topographie (ACT), Luxembourg, CC0 (attribution not required; we credit anyway).
- **DEM:** formats COG; CRS EPSG:2169 + NG95 (EPSG:5774); [source](https://data.public.lu/fr/datasets/lidar-2024-releve-3d-du-territoire-luxembourgeois/); attribution: MNT LiDAR 2024 © ACT, Luxembourg, CC0.
- **DSM:** formats COG; CRS EPSG:2169 + NG95 (EPSG:5774); [source](https://data.public.lu/fr/datasets/lidar-2024-releve-3d-du-territoire-luxembourgeois/); attribution: MNS LiDAR 2024 © ACT, Luxembourg, CC0.
- **Orthophoto:** formats JP2; CRS EPSG:2169; [source](https://data.public.lu/fr/datasets/orthophoto-officielle-du-grand-duche-de-luxembourg-edition-ete-2025/); attribution: Orthophoto 2025 © ACT, Luxembourg, CC0.
- **3D buildings:** formats 3D Tiles, CityGML, ESRI FileGDB multipatch; CRS 3D Tiles: EPSG:4979 positions but NG95 heights (not ellipsoidal); CityGML: EPSG:2169 + NG95; [source](https://data.public.lu/fr/datasets/base-de-donnees-nationale-des-batiments-3d-2023/); attribution: Bâtiments 3D 2023 (BD-L-BATI3D) © ACT, Luxembourg, CC0.
- **Building footprints:** formats GPKG, GeoJSON, FileGDB; CRS EPSG:2169; [source](https://data.public.lu/fr/datasets/base-de-donnees-nationale-des-batiments-3d-2023/); attribution: Empreintes 2D des bâtiments 2023 © ACT, Luxembourg, CC0.
- **Cadastre:** formats Shapefile, GeoJSON, WMS, WMTS; CRS EPSG:2169; [source](https://data.public.lu/fr/datasets/plan-cadastral-numerise-pcn/); attribution: Plan cadastral numérisé (PCN) © Administration du cadastre et de la topographie (ACT), Luxembourg, CC BY 4.0 (our wording); **to check:** data.public.lu API gives license cc-by (Creative Commons Attribution 4.0) for the vector PCN, unlike every other ACT dataset (cc-zero); no ACT-specified attribution text found. Derived redistribution allowed with attribution. The dataset warns it is a legal (de jure) state, not the ground truth. Confirm the exact attribution ACT wants before use..
- **Geoid / height system:** formats PDF parameters; CRS NG95 (EPSG:5774) heights; LUREF / LURES (EPSG:2169); [source](https://act.public.lu/fr/gps-reseaux/spslux1/spsluxgeodeticdatum.html); attribution: EGM2008 © US NGA, via PROJ-data.
- **Land cover:** formats FileGDB, GML (INSPIRE), GeoTIFF; CRS EPSG:2169; [source](https://data.public.lu/fr/datasets/lis-l-land-cover-2018-2021-2024/); attribution: LIS-L Land Cover 2024 © Ministère du Logement et de l'Aménagement du territoire / Ministère de l'Environnement, du Climat et de la Biodiversité, Luxembourg, CC0; **to check:** Raster resolution and class list are in the documentation PDF (not opened). Publisher is the Ministry (spatial planning), produced by space4environment, not ACT. Licence cc-zero per the portal API..

## Notes

Everything checked through the data.public.lu udata API (dataset 'license' field; cc-zero = CC0 1.0, cc-by = CC BY 4.0 per /api/1/datasets/licenses/). Matches the existing config (act.lidar2024, act.dtm2024, act.dsm2024, act.ortho2025_luxembourg, act.bati3d_2023, proj.egm2008). Changes since ADR 0042 (2026-12-13): (1) ortho edition 2026 published 2026-12-15, national JP2 only so far; (2) PCN vector licence now CC BY 4.0 (not used by us). Older options: LiDAR 2019 (CC0, 15 pts/m2), 'LiDAR 2019/2024 - Arbres' tree datasets (CC0) could help vegetation. Overture/WorldCover still used for transport, water and context land cover.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
