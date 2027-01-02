# Vietnam (VNM)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-19

**Route C.** Global data only. No open LiDAR, national DEM or orthophoto was found. National survey and mapping data come under the Law on Survey and Mapping (27/2018/QH14) and the state-secrets rules, and are provided on request, with fees, by the Department of Survey, Mapping and Geographic Information Vietnam (DOSMGIV, now under the Ministry of Agriculture and Environment). Use Copernicus DEM, Sentinel-2, WorldCover and Overture, with Google Open Buildings (CC BY 4.0 / ODbL) for footprints and 2.5D heights.

**Legal limits:** Law on Survey and Mapping 27/2018/QH14 with Decree 27/2019/ND-CP and the state-secrets law: foreign surveying needs permission, maps must show national borders and sovereignty, classified data cannot be released.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  | request | no | No open LiDAR found | unknown | manual | check |
| DEM | national | unknown (national DEMs are derived from the 1:2,000-1:10,000 national geographic database and aerial survey) |  | request | no | Not open. Under Law 27/2018/QH14 (effective 1 Jan 2019), survey and mapping information, data and products are provided by the state on request, with fees, and products classified as state secrets are restricted. The terms could not be read from an official page. | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national |  |  | request | no | Not open. Aerial and satellite imagery are provided by the state on request (the remote-sensing data portal dulieuvientham.gov.vn is linked from the ministry site). Terms not read. | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons. Temporal dataset 2016-2023 gives building presence, counts and heights (relative heights, about 4 m effective resolution, 1.5 m MAE measured outside Asia). Overture/OSM (HOT export on HDX, ODbL) also cover the country. | v3 (2023); temporal 2016-2023 | bulk | no | [CC BY 4.0 or ODbL v1.0, at the user's choice](https://sites.research.google/gr/open-buildings/) | yes | existing:overture (Overture carries Google/Microsoft footprints). Direct Open Buildings: new: S2-cell tiles listed in tiles.geojson. |  |
| Cadastre | national |  |  | request | no | Not open (land administration records held by provincial authorities) | unknown | manual | check |
| Geoid / height system | national |  |  | request | no | Not found | unknown | manual | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** **to check:** Not settled from agency pages: dosm.gov.vn did not respond and web search was exhausted. Project-level LiDAR (cities, the Mekong delta) may exist but would be request-only..
- **DEM:** CRS VN-2000 (EPSG:4756) + Hon Dau height datum; [source](https://vnsdi.mae.gov.vn/); **to check:** The law's articles on provision, fees and state secrets could not be opened: vbpl.vn only shows a JS loading screen, thuvienphapluat.vn returns 403, and dosm.gov.vn did not respond. The DEM's resolution and terms are unconfirmed. Use Copernicus GLO-30..
- **Orthophoto:** CRS VN-2000; [source](https://dulieuvientham.gov.vn/); **to check:** Portal not opened; terms unknown. Use Sentinel-2..
- **Building footprints:** formats CSV (WKT), GeoTIFF (temporal); CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/); attribution: Google Open Buildings (cite Sirko et al. 2021, arXiv:2107.12283); temporal: also Copernicus Sentinel data.
- **Cadastre:** CRS VN-2000; **to check:** Not researched; not needed..
- **Geoid / height system:** CRS VN-2000; national height datum Hon Dau (Hai Phong); **to check:** The name and availability of the national geoid model are unconfirmed. Use EGM2008 (global)..

## Notes

Legal: Vietnam's Law on Survey and Mapping No. 27/2018/QH14 (adopted 14 Jun 2018, effective 1 Jan 2019), with its implementing decree 27/2019/ND-CP and the Law on Protection of State Secrets, controls national survey and mapping data. Foreign organisations need permission to survey, maps must show the national borders and sovereignty correctly, and classified data cannot be released. A derived national 3D product from official Vietnamese data would therefore need legal clearance. The article numbers are not cited because no official text could be opened (verify). Global layers are not affected; a user AOI in Vietnam takes route C. Map display of disputed areas (Paracel/Spratly, the East Sea) is a known sensitivity for publishing. Sources reached: mae.gov.vn (the ministry home page; links to vnsdi.mae.gov.vn, the 'Vietnam Geospatial Information Portal', and dulieuvientham.gov.vn). vnsdi is an Esri-based SPA backed by https://dosm.vnsdi.gov.vn/portal with user registration (CreateUserSdi); its public item search returned HTTP 500. Also reached: Google Open Buildings v3 and temporal pages (VNM listed), and HDX (HOT OSM buildings of Vietnam, ODbL). Not reachable: dosm.gov.vn, monre.gov.vn, bandovn.vn (timeouts); thuvienphapluat.vn (403); vbpl.vn (JS only). Web search ran out after one query.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
