# Serbia (SRB)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, DEM or orthophoto. RGZ issues DTM (5/10/25 m photogrammetric; 1 m LiDAR for flood areas: Tisa 2012 about 2,020 km2, plus IPA II flood project about 9,427 km2) and orthophoto (aerial 2007-2010, 2011-2013; satellite 2015-2016, 2020-2021) only for fees under the Law on republic administrative fees (orthophoto also under a licence agreement with the satellite imagery distributor). The only RGZ open datasets on data.gov.rs are registers (addresses, licences, condominiums); the address register is a national open geodataset. Use global layers for terrain, imagery, buildings.

**Legal limits:** Under the Law on State Survey and Cadastre (Sl. glasnik RS 72/09 ff.) and RGZ's Pravilnik o izdavanju kartografskih publikacija (2011), "cartographic publications" (explicitly including digital orthophoto, digital terrain models, aerial images, maps and "digital data and databases about space" reproduced for publication) may be published and put on the market only with prior RGZ consent per edition (fees, an editor with a geodesy/geography degree, the source must be proven, "adequate depiction of areas of special importance for national defence"). Whether this applies to web-published 3D Tiles is not stated.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | partial | 1 m DTM grid derived; point density not published (DTM mean accuracy 0.07 m for Tisa) | 2012 (Tisa floodplain, IGIS project); IPA II flood-risk project (74 flood areas), years not stated | request | no | [Not open. Issued under the Law on republic administrative fees (fee-based); no reuse licence published](https://rgz.gov.rs/digital-terrain-model) | no | manual | check |
| DEM | national | 5 m, 10 m, 25 m grid + break lines (photogrammetric); 1 m (LiDAR, flood areas only) | 2007-2010, updated from 2011-2013 aerial imagery; LiDAR 2012 and IPA II project | request | no | [Fee-based issue (Law on republic administrative fees); no open licence](https://rgz.gov.rs/digital-terrain-model) | no | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national | not stated on RGZ page | aerial 2007-2010, 2011-2013 (some sites 2001, 2003, 2007); satellite 2015-2016, 2020-2021 | request | no | [Fee-based (Law on republic administrative fees) and the licence agreement between RGZ and the satellite imagery distributor; viewing on GeoSrbija](https://rgz.gov.rs/digital-orthophoto) | no | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | partial | Basic Topographic Model (BTM) 3D vector 'Constructions' theme, about 17,000 km2 (south-east Serbia, Belgrade; Novi Sad in progress) | not stated | request | no | [Fee-based (Law on republic administrative fees); not open](https://rgz.gov.rs/basic-topographic-model) | no | manual | check |
| Cadastre | national | Real estate cadastre (parcels, buildings), view-only on e-katastar/GeoSrbija | current | portal | no | [No open-data release of cadastral geometry found; RGZ's data.gov.rs datasets are registers only](https://data.gov.rs/sr/organizations/republichki-geodetski-zavod/) | unknown | manual | check |
| Geoid / height system | national | SQM2011 quasigeoid (NVT2 normal heights) | 2011 | request | no | [Implemented in RGZ's GRIDER 3.1 software; no open grid published](https://rgz.gov.rs/en-grider) | unknown | manual | check |
| Land cover | partial | BTM 'Land cover' theme (same 17,000 km2 as BTM) | not stated | request | no | [Fee-based; not open](https://rgz.gov.rs/basic-topographic-model) | no | manual |  |

### Layer details

- **LiDAR point clouds:** CRS SRB_ETRS89/UTM 34N + quasigeoid SQM2011 heights (NVT2); [source](https://rgz.gov.rs/digital-terrain-model); **to check:** RGZ page describes only LiDAR-derived DTMs; whether raw point clouds are issued at all, and on what terms, is not stated. derived_redistribution "no" reflects fee-based issue plus the cartographic-publication consent rule, not an explicit licence clause..
- **DEM:** CRS SRB_ETRS89/UTM 34N + SQM2011 (NVT2); [source](https://rgz.gov.rs/digital-terrain-model); **to check:** Terms of reuse of issued DTM not published; publication of DTM-derived products needs RGZ consent (Pravilnik 2011, Art. 2 and 8)..
- **Orthophoto:** CRS SRB_ETRS89/UTM 34N; [source](https://rgz.gov.rs/digital-orthophoto); **to check:** Excludes Kosovo (AP KiM). GeoSrbija (geosrbija.rs) was unreachable from here (connection timeout), so the viewer's terms and resolutions could not be read..
- **Building footprints:** CRS SRB_ETRS89/UTM 34N; [source](https://rgz.gov.rs/basic-topographic-model); **to check:** Cadastral building outlines exist (e-katastar) but no open download found. Use Overture/OSM footprints..
- **Cadastre:** CRS SRB_ETRS89/UTM 34N; [source](https://data.gov.rs/sr/organizations/republichki-geodetski-zavod/); **to check:** GeoSrbija unreachable; could not check its 'open data' layers beyond the address register..
- **Geoid / height system:** CRS ETRF2000 ellipsoidal to NVT2; [source](https://rgz.gov.rs/en-grider); **to check:** No SQM2011 grid on RGZ pages or cdn.proj.org seen; fallback EGM2008 (SQM2011 was computed from EGM2008 + GNSS/levelling; 2022 study: mean difference to SGG-UGM-2 about 1 cm, sd 6 cm)..
- **Land cover:** CRS SRB_ETRS89/UTM 34N; [source](https://rgz.gov.rs/basic-topographic-model).

## Notes

Open data: data.gov.rs (udata 10.x, API /api/1/) carries all datasets under the "Serbian open data licence" (sodl, https://data.gov.rs/sr/terms/, Law on Electronic Government Art. 26): commercial and non-commercial reuse, redistribution and adaptation allowed, free of charge; cite the public body, the download date and URL, and mark changes (CC BY-like). RGZ publishes only 5 datasets there; the one geodataset is the Address register (streets, house numbers; CSV/GPKG via download.geosrbija.rs/download-api/opendata-proxy/export?category=ar&layer=kucni_broj_ar\|ulica_ar), usable as existing:http_file (or existing:udata for discovery). Searches of data.gov.rs for LiDAR, orthophoto, DEM, cadastre and buildings returned nothing relevant (2026-12-19). RGZ products (DTM, DOF, BTM, satellite imagery) are fee-based; satellite imagery viewing needs signed registration forms. Serbia is not an EU member (High-Value Datasets regulation 2023/138 does not apply). Sources reached: rgz.gov.rs (via curl; WebFetch loops on redirects), data.gov.rs API; geosrbija.rs timed out.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
