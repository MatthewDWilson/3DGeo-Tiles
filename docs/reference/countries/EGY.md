# Egypt (EGY)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** No open LiDAR, DEM or orthophoto. ESA sells digital maps (1:50,000, 1:5,000, 1:2,500; AutoCAD, GIS, PDF, JPG or orthophoto) on request, with no open licence. Global layers only (Copernicus DEM, Sentinel-2, WorldCover, Overture/OSM), plus Google Open Buildings v3 and the 2.5D Temporal heights (both cover Egypt; CC BY 4.0 or ODbL).

**Legal limits:** Law No. 216 of 2017 bans importing, making, trading, possessing or using drones without a permit. The Executive Regulations (No. 931 of 2018) make the Ministry of Defence the only licensing authority. Penalties are 1-7 years' prison and/or a fine of EGP 5,000-50,000 (Legal 500 / Youssry Saleh summary, 19 Jan 2022). Egyptian Survey Authority (ESA) maps are sold case by case, after a letter to the Chairman and a quotation. The ESA site terms forbid copying, publishing or downloading its content "under no circumstances". The Military Survey Department takes part in national mapping. No statute on publishing maps or high-resolution imagery was found; see notes.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  | no |  | unknown |  | check |
| DEM | national | 30 m (Copernicus GLO-30, global fallback) | 2011-2015 | bulk | no | Copernicus DEM licence (global fallback); no open national DEM found | yes | existing:grid_tiles | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | unknown |  |  | request | no | [Sold by the Egyptian Survey Authority on request (letter to the Chairman, quotation, payment at the ESA treasury); no open licence. Site terms forbid copying, publishing or downloading site content.](https://www.esa.gov.eg/TERMSOFUSE.aspx) | no | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | national | Google Open Buildings v3 polygons (inference May 2023); 2.5D Temporal 2016-2023 with building-height raster (~4 m effective; 1.5 m MAE validated only in North America, Europe, Japan) | 2023 (v3); 2016-2023 (temporal) | bulk | no | [CC BY 4.0 or ODbL v1.0, user's choice](https://sites.research.google/gr/open-buildings/) | yes | new: Google Open Buildings S2 shards (or existing:overture) |  |
| Cadastre | partial |  |  | request | no | ESA cadastral and survey services (coordinate certificates, allocation surveys); not open | no | manual | check |
| Geoid / height system | none |  |  |  | no |  | unknown | existing:local_file (EGM2008 fallback) | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** **to check:** OpenTopography catalogue (point clouds, Egypt bbox, federated) returned nothing; HDX has none; ESA lists no LiDAR product..
- **DEM:** formats COG; CRS EPSG:4326 + EGM2008; attribution: Copernicus DEM, (c) DLR e.V. / Airbus, provided under COPERNICUS by the European Union and ESA; **to check:** Global layer; licence page not re-opened in this check. ESA's digital-map sales page does not mention a DEM..
- **Orthophoto:** formats orthophoto (format on request); [source](https://www.esa.gov.eg/sellingmaproomdigital.aspx); **to check:** The sales page lists 'orthophoto' as a delivery format but gives no coverage, resolution, price or use terms. The terms-of-use page covers website content, not purchased data, so 'no' reflects the absence of any open licence plus that general ban. NARSS (narss.sci.eg) did not answer, so its imagery terms were not checked. Sentinel-2 is the open fallback..
- **Building footprints:** formats CSV (WKT), GeoTIFF (temporal); CRS EPSG:4326; [source](https://sites.research.google/gr/open-buildings/temporal/); attribution: Google Open Buildings (cite Sirko et al. 2021, arXiv:2107.12283); **to check:** Egypt is in the v3 and Temporal country lists (pages opened 2026-12-19). The page notes that sensitive areas were omitted. OSM/HOT export hotosm_egy_buildings on HDX (ODbL)..
- **Cadastre:** [source](https://www.esa.gov.eg/); **to check:** Only the ESA services list was seen; no open cadastral layer found..
- **Geoid / height system:** CRS Heights on the national precise-levelling network (mean sea level); ESA is unifying national coordinate systems with a permanent GNSS station network (Delta and Nile Valley first); no public geoid grid; [source](https://www.esa.gov.eg/tawheed.aspx); **to check:** The ESA unification page names no datum, realisation or geoid model. The PROJ CDN index has no Egyptian grids..

## Notes

Sources reached: ESA site (home, digital-map sales, terms of use, coordinate unification pages), HDX CKAN API, OpenTopography catalogue API, Google Open Buildings pages, PROJ CDN index, Legal 500 (Law 216/2017 summary). narss.sci.eg did not answer; egsa.gov.eg is the Egyptian Space Agency (no data offer seen). World Bank data catalogue API rate-limited (HTTP 429). Legal: no Egyptian statute restricting high-resolution imagery or map publication was found in English or Arabic searches. The restriction recorded is the drone law (MoD permit) plus ESA's closed sale model; the actual role of the Military Survey Department and any security clearance on ESA sales is unconfirmed (verify). Military and sensitive areas may be missing from Google footprints.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
