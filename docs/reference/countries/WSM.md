# Samoa (WSM)

[Country data availability](../countries.md) · Tier 2 · checked 2026-12-20

**Route C.** National topo-bathymetric LiDAR exists (2015, Upolu and Savai'i, 4.73 pts/m2, 1 m DEM). It is held by MNRE/PUMA with a planned pricing model (government, public non-commercial, commercial tiers) and is not openly downloadable, so it is not usable for route A or B without a licence agreement. Use global layers. Do not confuse with American Samoa (USA), which has open NOAA LiDAR.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | national | 4.73 pts/m2 (pulse density); ground 0.77 pts/m2; about 15% of Upolu and 5% of Savai'i filled with NEXTMap satellite radar under cloud | 2015 (6 July - 9 August 2015) | request | yes | [No published licence. The 2016 FIG paper lists a planned 'Data Licensing Framework: Creative Commons products, licence templates' and a 'Data Pricing Model: Samoan government access, public non-commercial pricing, commercial pricing'.](https://www.fig.net/resources/proceedings/fig_proceedings/fig2016/papers/ts05e/TS05E_quadros_chamberlain_8169.pdf) | unknown | manual | check |
| DEM | national | 1 m (land); 5 m seamless topo-bathy | 2015 | request | yes | [As LiDAR: MNRE holds it, pricing tiers planned, no open licence published.](https://www.fig.net/resources/proceedings/fig_proceedings/fig2016/papers/ts05e/TS05E_quadros_chamberlain_8169.pdf) | unknown | manual | check |
| DSM | national |  | 2015 | request | yes | [As LiDAR](https://www.fig.net/resources/proceedings/fig_proceedings/fig2016/papers/ts05e/TS05E_quadros_chamberlain_8169.pdf) | unknown | manual | check |
| Orthophoto | national |  | 2015 (aerial, gaps filled with Pleiades) | request | yes | [As LiDAR](https://www.fig.net/resources/proceedings/fig_proceedings/fig2016/papers/ts05e/TS05E_quadros_chamberlain_8169.pdf) | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | partial |  | 2021 | portal | no | [SPREP Public Licence (CC BY-NC-SA 4.0 according to the coordinator; non-commercial) for 'PCRIFI Samoa Datasets' (MNRE, released 5 July 2021, 'spatial data layers for Samoa')](https://pacific-data.sprep.org/resource/public-data-license-agreement-0) | no | manual | check |
| Cadastre | none found |  |  |  |  |  |  |  |  |
| Geoid / height system | national |  |  |  |  |  | unknown |  | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** formats LAS; CRS probably UTM zone 2S (the FIG paper gives coordinates E 416886 / N 8471110); heights above MSL; [source](https://www.fig.net/resources/proceedings/fig_proceedings/fig2016/papers/ts05e/TS05E_quadros_chamberlain_8169.pdf); attribution: Government of Samoa, MNRE / PUMA (Enhancing the Climate Resilience of Coastal Resources and Communities project, World Bank funded); captured by Fugro; **to check:** Re-checked 2026-12-19: mnre.gov.ws now loads but its site search for 'lidar' returns no results (no data or licence page); samoa-data.sprep.org search returns 403; SPC GeoNode (geonode.pacificdata.org) has only '5m_dem_upolu_lidar_only' and '5m_dem_savai'i_lidar_only' (licence not_specified, no download_urls, view-only); no point cloud anywhere. Licence still unpublished. The paper is a 2016 description, not a licence. There is no MNRE download or licence page; mnre.gov.ws and the samoa-data.sprep.org search were not reachable (403/404), and web search ran out. The CRS is inferred from coordinates. Products listed: classified LAS, DSM, DTM, CHM, contours, intensity, aerial imagery, seamless DTM..
- **DEM:** formats ESRI grid; CRS as LiDAR (unconfirmed); [source](https://www.pacificclimatechange.net/sites/default/files/LiDAR-Samoa.pdf); attribution: Government of Samoa, MNRE; **to check:** 2026-12-19: SPC GeoNode resources 1309/1310 (Upolu) and 1303/1304 (Savai'i) are 5 m LiDAR-only DEMs with licence not_specified, anonymous view-only and no download URLs; pacificclimatechange.net still does not resolve. The 1 m / 5 m ESRI grid figures come from a 2013 MNRE/Australian Government factsheet as quoted in search results; the PDF host did not resolve when fetched. Use Copernicus GLO-30 meanwhile (existing:grid_tiles)..
- **DSM:** attribution: Government of Samoa, MNRE; **to check:** The DSM is listed as a 2015 deliverable; resolution and access are unknown..
- **Orthophoto:** attribution: Government of Samoa, MNRE; **to check:** The paper shows merged orthometric imagery for Upolu and Savai'i; resolution and access are unknown..
- **Building footprints:** [source](https://samoa-data.sprep.org/dataset/81); attribution: MNRE Samoa, via SPREP Samoa Environment Data Portal; **to check:** The layers in the PCRAFI (PCRIFI) dataset were not listed; it probably includes building exposure footprints. The licence resource page only links a .docx titled '(Creative Commons)'; NC-SA comes from the coordinator's note. Use Overture/OSM instead..
- **Geoid / height system:** CRS No EPSG CRS for independent Samoa in the PROJ database (only American Samoa 1962). The LiDAR uses MSL heights.; **to check:** The national datum (possibly Samoa Geodetic Datum 2005) and any geoid grid could not be confirmed. Use EGM2008 with the global layers..

## Notes

Reached: the FIG 2016 paper (Cowdery & Quadros, Fugro; text extracted), the samoa-data.sprep.org dataset/81 page, the SPREP licence resource page, the OpenTopography catalogue (only global COP30/GEDTM30 over Samoa), LINZ STAC catalogues (no Pacific collections) and the local PROJ database. Not reached: Pacific Data Hub (Cloudflare 403), the SPREP portal search (403), pacificclimatechange.net (DNS failure), tDAR 'Navigating Public LiDAR in Samoa' (403; it suggests the data has been shared with archaeologists on request). Web search ran out mid-task. The LiDAR is excellent (whole-country ridge-to-reef), so it is worth asking MNRE for a licence; route A would follow if MNRE grants CC BY terms.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
