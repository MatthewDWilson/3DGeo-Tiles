# Bulgaria (BGR)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, no open national DEM and no open orthophoto. The national digital orthophoto (ЦОФК), 25 cm since 2023 and 40 cm before, and a 4 m DEM (DTM for 2023-2025, DSM earlier) are produced by the Ministry of Agriculture and Food (МЗХ) for the LPIS. They are sold per map sheet under a contract with a signed non-distribution declaration (rules dated 2025-09-10). The cadastre agency АГКК (AGKK) shows the 2011, 2019, 2022 and 2023-25 orthophotos in KAIS as a public view-only base map (since 2026-10-21). Cadastral data is supplied for fees through KAIS and Geokartfond. No HVD release of elevation, orthoimagery or buildings was found. Use route C (global data). Sofia municipality has reportedly opened some city geodata (orthophoto, addresses); not verified.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  | no |  | unknown |  |  |
| DEM | national | 4 m (МЗХ DEM: DTM for 2023-2025, DSM for earlier years); Military Geographic Service grid coverage (1:25,000 source) | МЗХ 2023-2025; MGS record 2023-12-20 | request | no | [МЗХ dataset metadata: "public access limited according to Article 13(1)(d) of the INSPIRE Directive", "Charges and forms". MGS grid coverage: "No conditions apply to access and use", but the MGS download service cites the commercial-confidentiality limitation (Art. 13(1)(d)).](https://inspireportal.egov.bg/geonetwork/srv/eng/csw?service=CSW&version=2.0.2&request=GetRecordById&id=ac4118bf-b7b8-460b-822e-06757790a54e&elementSetName=full&outputSchema=http://www.isotc211.org/2005/gmd) | no | manual | check |
| DSM | national | 4 m (МЗХ DSM, years before 2023) | before 2023 | request | no | [As for the DEM (charges, limited public access)](https://inspireportal.egov.bg/geonetwork/srv/eng/csw?service=CSW&version=2.0.2&request=GetRecordById&id=ac4118bf-b7b8-460b-822e-06757790a54e&elementSetName=full&outputSchema=http://www.isotc211.org/2005/gmd) | no | manual | check |
| Orthophoto | national | 25 cm (since 2023), 40 cm before; 3-year national cycle | 2006-2025 (latest cycle 2023-2025; new flight 2026) | request | no | [Sold per map sheet by МЗХ ("Правила за възмездно предоставяне ... на Цифрова ортофотокарта", price list, draft contract and "Декларация за неразпространение" (non-distribution declaration), all dated 2025-09-10). View-only via МЗХ INSPIRE WMS and the AGKK KAIS portal.](https://www.mzh.government.bg/bg/politiki-i-programi/programi-za-finansirane/direktni-plashaniya/cifrova-ortofotokarta/) | no | manual |  |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | none |  |  |  | no |  | unknown | existing:overture (global fallback) | check |
| Cadastre | national | Cadastral map and registers (parcels, buildings); about full coverage expected | ongoing | portal | no | [Public view and reference in KAIS; data supplied for fees (AGKK services/Geokartfond)](https://www.cadastre.bg/uslugi) | no | manual | check |
| Geoid / height system | national |  |  |  | no |  | unknown | manual | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** [source](https://inspireportal.egov.bg/geonetwork/srv/eng/catalog.search#/search); **to check:** No LiDAR record in the national INSPIRE catalogue (CSW AnyText 'LiDAR': 0 records, 2026-12-19)..
- **DEM:** formats GeoTIFF; CRS WGS 84 / UTM 35N (EPSG:32635) per download-service metadata; [source](https://gis.armf.bg/en/Services); **to check:** The МЗХ DEM is assumed to be sold under the same rules as the orthophoto. The MGS "Grid Coverage" (WFS/WMS on gis.armf.bg) has contradictory constraints. Its resolution and whether it can be downloaded were not checked..
- **DSM:** formats GeoTIFF; CRS EPSG:32635; [source](https://inspireportal.egov.bg/geonetwork/srv/eng/catalog.search#/metadata/ac4118bf-b7b8-460b-822e-06757790a54e); **to check:** Photogrammetric, not LiDAR..
- **Orthophoto:** formats GeoTIFF; CRS EPSG:32635; [source](https://www.mzh.government.bg/bg/politiki-i-programi/programi-za-finansirane/direktni-plashaniya/cifrova-ortofotokarta/); **to check:** I did not read the rules PDF itself. The non-distribution declaration is listed as a required document, which rules out publishing derived textures..
- **Building footprints:** **to check:** Buildings exist in the cadastral map (KAIS) but are view-only or supplied for a fee. No open national building layer found in the INSPIRE catalogue..
- **Cadastre:** CRS BGS2005 (EPSG:7801); [source](https://kais.cadastre.bg/bg/Map/Index); **to check:** The fee schedule and the reuse terms for extracted cadastral data were not read in detail..
- **Geoid / height system:** CRS BGS2005 (ETRS89) + EVRS-based Bulgarian height system; [source](https://www.cadastre.bg/gnss); **to check:** No national geoid grid identified. Fall back to EGM2008 or the EVRF2019 geoid..

## Notes

HVD status: the national INSPIRE catalogue (inspireportal.egov.bg GeoNetwork CSW, reached 2026-12-19) shows МЗХ orthophoto and DEM with "Charges and forms" and Art. 13(1)(d) access limits, and no HVD release. The open-data portal data.egov.bg returned 403 to this client, and inspire-geoportal.ec.europa.eu failed DNS, so a Bulgarian HVD listing on data.egov.bg could not be checked. Reached: cadastre.bg, kais.cadastre.bg (front page), mzh.government.bg, inspireportal.egov.bg. Blocked or unreachable: data.egov.bg (403), urbandata.sofia.bg (WAF block), geoportal.egov.bg, opendata.government.bg. Sofia: a BTA news item (title only seen) says Sofia made part of its city geodata (orthophoto maps, addresses, green areas) public. A city-level route B might exist there; not verified.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
