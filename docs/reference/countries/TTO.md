# Trinidad and Tobago (TTO)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** A national airborne LiDAR exists: the '2014 National Lidar survey' covering Trinidad and Tobago. It is held by the Surveys and Mapping Division (SMD, Ministry of Agriculture, Land and Fisheries), together with 2014 orthophotos. SMD lists LiDAR and orthophotos among its products and may charge for use and reproduction. The public versions are cached ArcGIS tiles from UWI's GIRI Group: a 1 m Trinidad DTM as LERC elevation tiles, hillshades, and the 2014 orthophoto. All have no licence. No open download and no open licence was found, so the route is C until SMD grants a licence. If SMD releases the 2014 LiDAR openly, the route would become A.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | national | 1 m bare-earth DTM derived (point density not stated) | 2014 | request | no | [None stated. The SMD hillshade item says it was made by UWI's GIRI Group 'based on LiDAR data provided by the Surveys and Mapping Division'; licenseInfo is empty. SMD's ministry page lists 'height data (Spot heights, Contours and LiDAR) and orthophotos', and the division's mandate is to 'authorize and where appropriate charge for the use or reproduction' of survey information.](https://agriculture.gov.tt/?p=5838) | unknown | manual | check |
| DEM | national | 1 m (LiDAR DTM, Trinidad tiles public; Tobago hillshade only) | 2014 | request | no | [none stated (see lidar)](https://www.arcgis.com/sharing/rest/content/items/4846c48a536d4e248d7b2e7e3c308827?f=json) | unknown | manual | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | national | unknown (aerial, 2014) | 2014; also 1994 aerial, 2007 IKONOS | request | no | [None stated on the items (TRN_Orthophoto_2014, TGO_Orthophoto_2014, owner surmaptt). SMD says photographic products exist 'from as early as 1951 to more recent 2015' and are sold.](https://agriculture.gov.tt/?p=5838) | unknown | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | partial | 536,793 polygons for Trinidad (Buildings_Merge_v1-v5, 14 July 2018); no height fields | 2018 | API | no | [None stated (empty licenseInfo; service in the UWI ArcGIS org, item owner surmaptt)](https://www.arcgis.com/sharing/rest/content/items/e5c22af9a66d43ed97a752070c568d5b?f=json) | unknown | new: ArcGIS FeatureServer query | check |
| Cadastre | national | parcels (CMIS) | current | API | no | [None stated (empty copyrightText and serviceDescription)](https://cmis.surveys.gov.tt/server/rest/services/CMIS_Parcels/Cadastral_Parcels_Public/FeatureServer?f=json) | unknown | new: ArcGIS FeatureServer query | check |
| Geoid / height system |  |  |  |  |  | unknown |  | manual | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** formats ArcGIS tiled image service (LERC elevation tiles, Trinidad DTM only); point clouds not public; CRS WGS 84 / UTM zone 20N (EPSG:32620) for the public DTM tiles; [source](https://tiles.arcgis.com/tiles/NUSHso3rgWERZOFF/arcgis/rest/services/TRN_LiDAR_DTM_UTM20N/ImageServer); attribution: Surveys and Mapping Division, Ministry of Agriculture, Land and Fisheries, Government of the Republic of Trinidad and Tobago; **to check:** The year 2014 and the national scope come from metadata of the Institute of Marine Affairs (a 1 m DEM 'derived from the 2014 National Lidar survey', used for Tobago mangroves). I saw that only as a search snippet: mdh.ima.gov.tt has an expired TLS certificate, so I did not open it. The public DTM image service is TilesOnly with exportTilesAllowed false. Point density, vendor and the price or licence for the point clouds are unknown: ask SMD. Tobago is also covered (TGO_Hillshade on the SMD org). surveys.gov.tt did not resolve, and agriculture.gov.tt/?p=5826 returned 404..
- **DEM:** formats ArcGIS tiled image service; CRS EPSG:32620; [source](https://tiles.arcgis.com/tiles/NUSHso3rgWERZOFF/arcgis/rest/services/TRN_LiDAR_DTM_UTM20N/ImageServer); attribution: Surveys and Mapping Division; UWI GIRI Group; **to check:** Technically readable as LERC tiles, but there is no licence. Do not use without SMD permission..
- **Orthophoto:** formats ArcGIS tiled map service (view only); CRS WGS 84 / UTM 20N; [source](https://tiles.arcgis.com/tiles/NUSHso3rgWERZOFF/arcgis/rest/services/TRN_Aerial_2014/MapServer); attribution: Surveys and Mapping Division; **to check:** View-only tiles; resolution and licence unknown..
- **Building footprints:** formats ArcGIS FeatureServer; CRS unknown; [source](https://services1.arcgis.com/NUSHso3rgWERZOFF/arcgis/rest/services/TRN_Buildings_View/FeatureServer/0); attribution: Surveys and Mapping Division / UWI GIRI Group; **to check:** Unlicensed. Use Overture/OSM (HOT export, ODbL) unless SMD grants a licence..
- **Cadastre:** formats ArcGIS FeatureServer; CRS EPSG:32620; [source](https://cmis.surveys.gov.tt/server/rest/services/CMIS_Parcels/Cadastral_Parcels_Public/FeatureServer); attribution: Surveys and Mapping Division (CMIS); **to check:** The service is named 'Public', but no terms of use were found..
- **Geoid / height system:** **to check:** No SMD page reachable on the height system. Use EGM2008..

## Notes

Sources reached: ArcGIS Online search API (UWI org NUSHso3rgWERZOFF and the SMD-linked org AHlNpA8CDt3bXVVp; items owned by 'surmaptt'), agriculture.gov.tt/?p=5838 (SMD products), OpenTopography catalogue (nothing for TTO), and HDX (HOT/OSM only). Not reachable: surveys.gov.tt (DNS), mdh.ima.gov.tt (expired certificate), and data.gov.tt (no CKAN API response). ODPM: no geospatial data portal found. CHARIM and CDEMA projects do not cover TTO with LiDAR. NGC (National Gas Company) has run project LiDAR since 2016, which is not public. Historical 1:25,000 sheets (1961-1981) are on UC Berkeley GeoData, copyrighted by Land Info. A third-party AGOL layer 'Trinidad and Tobago Building Footprint' (owner DayreonM4) exists, with an unknown source and licence.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
