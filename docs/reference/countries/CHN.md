# China (CHN)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-19

**Route C.** No open LiDAR, open high-resolution DEM or open orthophoto. Surveying and Mapping Law (2017) art. 8 restricts foreign surveying; maps published in China need map review (art. 38) and use GCJ-02-offset coordinates; classified surveying results need State Council/CMC approval for external provision (art. 34). Global layers only (Copernicus DEM, Sentinel-2, WorldCover, Overture) plus academic building datasets (3D-GloBFP CC BY 4.0). Legal exposure for publishing derived maps of China is a policy question for the human.

**Legal limits:** Surveying and Mapping Law (2017): foreign surveying needs approval (art. 8); published maps need map review (art. 38); classified results restricted (art. 34); internet maps use GCJ-02 offset coordinates and servers in mainland China (secondary sources).

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  |  |  | no |  | check |
| DEM | national | 30 m (ASTER GDEM v1/v2) and 90 m (SRTM), redistributed by Geospatial Data Cloud (CAS) |  | portal | yes | Not stated on the gscloud.cn home page ('永久免费' / permanently free, login needed). The upstream licences (NASA/METI ASTER GDEM, SRTM) apply. | unknown | existing:grid_tiles (use Copernicus DEM GLO-30 instead; no reason to use gscloud) | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  | API | yes | Tianditu (天地图) tile services require a developer key; terms not read | unknown | manual | check |
| 3D buildings | none |  |  |  |  |  | unknown |  |  |
| Building footprints | national | Footprints with estimated height (3D-GloBFP, Asia v1; the China archive is 15.7 GB, RAR shapefiles) | published 2024-05-30 (v1; a newer version exists) | bulk | no | [CC BY 4.0 (Zenodo record 10.5281/zenodo.11397015)](https://zenodo.org/records/11397015) | yes | new: Zenodo RAR shapefile per country (one 15.7 GB archive, not range-readable); preprocess to GeoParquet once | check |
| Cadastre | none |  |  |  |  |  | no |  | check |
| Geoid / height system | national |  |  |  |  |  | unknown | existing:local_file (use EGM2008 as the fallback) | check |
| Land cover | national | 30 m (GlobeLand30, NGCC) | 2000, 2010, 2020 | portal | yes |  | unknown | manual (use ESA WorldCover 10 m instead) | check |

### Layer details

- **LiDAR point clouds:** **to check:** No public LiDAR is known; national surveying results at large scale are treated as controlled or classified. Not checked on an MNR page because mnr.gov.cn did not resolve..
- **DEM:** formats GeoTIFF; CRS EPSG:4326; [source](https://www.gscloud.cn/); **to check:** No national DEM better than 30 m is openly available. AW3D30 (JAXA) terms could not be checked because the JAXA site was down. Copernicus GLO-30 is the default..
- **Orthophoto:** CRS CGCS2000 (EPSG:4490); [source](https://www.tianditu.gov.cn/); **to check:** tianditu.gov.cn and mulu.tianditu.gov.cn returned HTTP 418 (bot block), so the service terms could not be read. Tianditu is a viewing or tile API, not an open download. Use Sentinel-2..
- **3D buildings:** **to check:** No official open LoD1 or LoD2 data. Academic height datasets are listed under building_footprints..
- **Building footprints:** formats Shapefile (RAR); [source](https://zenodo.org/records/11397015); attribution: Che, Li, Liu et al., 3D-GloBFP building height of Asia, Zenodo, doi:10.5281/zenodo.11397015, CC BY 4.0; **to check:** The licence was confirmed by the Zenodo API (cc-by-4.0). Whether publishing building data derived from imagery over China is legally safe under Chinese map rules is a policy question. The positional frame (WGS84, not GCJ-02) was not checked. The alternative, CMAB (figshare 10.6084/m9.figshare.27992417 v7, 2025-04-20; about 31 M buildings in 3,667 cities, with height, function and age; 17 GB), has NO licence set in the figshare metadata (license null), so redistribution is unknown. Do not use CMAB until its licence is confirmed. Overture (ODbL) is the third option; its China coverage was not checked..
- **Cadastre:** **to check:** No open cadastre is known; not checked on an official page..
- **Geoid / height system:** CRS CGCS2000 (EPSG:4490) + 1985 National Height Datum; **to check:** The national quasi-geoid (CNGG2011 or later) is not published openly as far as is known; not checked. Use EGM2008 or EGM96 heights. Note GCJ-02: internet maps published in China apply a non-linear offset of about 100-700 m to WGS84 (per Wikipedia, which cites GB 20263-2006). Never mix Tianditu, Gaode or Baidu data with WGS84 layers..
- **Land cover:** formats GeoTIFF; [source](https://www.webmap.cn/); **to check:** webmap.cn now says the catalogue service has moved to mulu.tianditu.gov.cn, which blocks automated fetches (HTTP 418). The terms were not read. ESA WorldCover is better (10 m) and openly licensed..

## Notes

Route C. Reached: Zenodo (API), the figshare API, gscloud.cn, webmap.cn (moved notice), zh.wikisource (2017 law text) and Wikipedia (GCJ-02 background). Blocked or unreachable: tianditu.gov.cn and mulu.tianditu.gov.cn (HTTP 418), mnr.gov.cn (DNS), npc.gov.cn (SSL), JAXA AW3D (site down). Web search ran out. Recommendation: treat China as global-data-only. Ask the human whether to serve Chinese AOIs at all, given the art. 38 map-review rule and the art. 8 surveying restriction. Building heights: 3D-GloBFP (CC BY 4.0) is usable; CMAB has no licence.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
