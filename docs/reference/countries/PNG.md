# Papua New Guinea (PNG)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-20

**Route C.** No open LiDAR or national DEM/orthophoto download. The only LiDAR found (Geoscience Australia / PACCSAP, 2012) covers Vanimo, Wewak, Madang, Lae and the coastal strips between them, NOT Port Moresby; data is by request to Geoscience Australia or the PNG climate change office, and the only copy on the PNG SPREP portal is the final report PDF under CC BY-NC-SA 4.0. Use the global layers.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | about 3.3 pts/m2 planned in towns (report: 0.42 m average spacing), 0.85 pts/m2 coastal strips | 2012 (flown 5 May to 13 July 2012, Optech ALTM Orion M200, contractor AAM) | request | no | [Not published for the point cloud. Catalogue record of the final report on png-data.sprep.org uses the 'SPREP Public Licence', whose text is CC BY-NC-SA 4.0.](https://pacific-data.sprep.org/resource/public-data-license-agreement-0) | unknown | manual | check |
| DEM | none |  |  |  | no |  | unknown | existing:grid_tiles |  |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | partial |  | 2012 | request | no |  | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national |  |  | bulk | no | Overture/OSM (ODbL) and ML-derived footprints; no official national footprints found | conditional | existing:overture |  |
| Cadastre | none |  |  |  | no |  | unknown | manual | check |
| Geoid / height system | national |  | PNG08 (interim, EGM2008 fitted to MSL); PNG2020 datum in development | bulk | no |  | unknown | existing:local_file | check |
| Land cover | national | 5 m (resampled from 6.5 m), 1:25,000-1:50,000 | Forest Base Map 2012; Forest Cover Map 2015 | portal | no | [SPREP Public Licence = CC BY-NC-SA 4.0 (on the PDF atlas record)](https://pacific-data.sprep.org/resource/public-data-license-agreement-0) | no | manual | check |

### Layer details

- **LiDAR point clouds:** formats LAS; CRS PNG94 / UTM 54S and 55S (also WGS84); heights EGM2008 and PNG08; [source](https://png-data.sprep.org/dataset/95); **to check:** Re-checked 2026-12-19: png-data.sprep.org/dataset/95 (released 2021-07-19, modified 2022-02-11; publisher CEPA / National Fisheries Authority; RFQ RFTGA 2012/715, AAM for Geoscience Australia) holds only the final report under the SPREP Public Licence; no public GA eCat record for the PNG LiDAR; OpenTopography lists no point clouds in the PNG bbox; SPC GeoNode has no PNG elevation layers. Point cloud licence still unknown. Coverage: towns of Vanimo, Wewak, Madang, Lae plus about 1066 km of coastline (629 km2 town area); Port Moresby explicitly not covered per the PACCSAP factsheet (seen via search, factsheet site unreachable). Point cloud availability and licence unknown: factsheet says to email Geoscience Australia or the country's climate change office. The SPREP portal record holds only the final report PDF; its licence (CC BY-NC-SA 4.0, non-commercial) applies to that record, not demonstrably to the point cloud. Point densities in search snippets are inconsistent; check the final report..
- **DEM:** [source](https://png-data.sprep.org/dataset/digital-elevation-model); **to check:** No open national high-resolution DEM found. The PNG SPREP portal 'Digital Elevation Model' (CEPA, 2000) is a 1 km product delivered only as a PDF map (CC BY-NC-SA 4.0 via SPREP Public Licence): unusable. LiDAR DEMs from 2012 exist for the four towns but by request only. Use Copernicus GLO-30 (grid_tiles)..
- **Orthophoto:** CRS PNG94 / UTM 54S and 55S; [source](https://png-data.sprep.org/dataset/95); **to check:** Coincident orthophotos were captured with the 2012 LiDAR (same four towns and coastal strips), same request-only access. No open national orthophoto found; use Sentinel-2..
- **Building footprints:** formats GeoParquet; CRS EPSG:4326; [source](https://overturemaps.org); attribution: OpenStreetMap contributors; Overture Maps Foundation; **to check:** Global layer only; no PNG government footprint dataset found..
- **Cadastre:** CRS PNG94; **to check:** Department of Lands and Physical Planning (DLPP) holds the cadastre; no open download or portal found (web search budget ran out before a DLPP portal search). Most land is customary and unsurveyed..
- **Geoid / height system:** formats DAT; CRS PNG94 (EPSG:5545) to PNG08 height (EPSG:7447) via EPSG:7655, grid PNG08.DAT, accuracy 0.2 m; [source](https://epsg.io/7655); **to check:** Grid name and EPSG codes confirmed on epsg.io. Distribution source and licence of PNG08.DAT not checked (likely via DLPP / Office of Surveyor-General, possibly in PROJ-data); PNG08 is interim and not gazetted; PNG2020 (semi-kinematic) under development since 2024 per search snippet. WGS84 is not a legal datum in PNG; do not substitute GDA94..
- **Land cover:** formats PDF; [source](https://png-data.sprep.org/dataset/851); attribution: JICA and PNG Forest Authority; **to check:** PNG Forest Authority/JICA Forest Base Map is better than global for forest classes, but only the PDF atlas is downloadable (GIS only in a viewer at map.pacificdata.org); licence is non-commercial. Use ESA WorldCover..

## Notes

Sources reached: png-data.sprep.org (dataset pages), pacific-data.sprep.org licence page and its licence .docx (read: the 'SPREP Public Licence' used across SPREP national portals is CC BY-NC-SA 4.0, i.e. non-commercial - important for every Pacific record that cites it), epsg.io. Not reachable: pacificdata.org CKAN API and risk.spc.int (Cloudflare/403), pacificclimatechange.net (DNS failure), terranova.org.au (timeout). LINZ nz-imagery/nz-elevation STAC catalogs have no PNG collections. OpenTopography: no PNG datasets found (via search). Web search budget ran out mid-task, so DLPP and PNG NSDI portals were not checked directly.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
