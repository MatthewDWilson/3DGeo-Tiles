# United Arab Emirates (ARE)

[Country data availability](../countries.md) · Tier 3 · checked 2026-12-19

**Route C.** No open LiDAR, DEM, orthophoto or 3D city model found on any UAE portal that could be reached. Dubai Municipality and Abu Dhabi hold high-resolution DSM/DTM, aerial imagery and 3D/digital-twin models, but their pages describe them as internal or stakeholder services, not open downloads. Use the global layers: Copernicus DEM, Overture buildings, Sentinel-2, WorldCover.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  |  |  | unknown |  | check |
| DEM | none |  |  |  |  |  | unknown | existing:grid_tiles (fall back to Copernicus DEM GLO-30) | check |
| DSM | none found |  |  |  |  |  |  |  |  |
| Orthophoto | none |  |  |  |  |  | unknown |  | check |
| 3D buildings | none |  |  |  |  |  | unknown |  | check |
| Building footprints | partial |  |  | bulk | no | ODbL 1.0 (Overture buildings theme: OSM plus Microsoft ML footprints) | conditional | existing:overture | check |
| Cadastre | none |  |  |  |  |  | unknown |  | check |
| Geoid / height system | national |  |  |  |  |  | unknown | existing:local_file (use EGM2008 as the global fallback) | check |
| Land cover | none |  |  |  |  |  | unknown | existing:zenodo_cog (fall back to ESA WorldCover) | check |

### Layer details

- **LiDAR point clouds:** [source](https://www.dm.gov.ae/municipality-business/planning-and-construction/geographic-information-systems/gis-projects/); **to check:** Dubai Municipality's GIS projects page mentions a laser-scanning 'Geospatial Car', drone and aerial imagery, DTM/DEM in its Base map project, and a 3D digital twin. It says nothing about public access, and neither the GeoDubai portal nor Dubai Pulse answered. No open LiDAR was found for Abu Dhabi either (sdi.gov.abudhabi did not resolve)..
- **DEM:** [source](https://www.dm.gov.ae/municipality-business/planning-and-construction/geographic-information-systems/gis-projects/); **to check:** Dubai Municipality has DTM/DEM in its Base map project, but no open download was found. The national Bayanat Geo-Data page lists only viewers and dashboards (AD-SDI, MoCCAE environmental platform and others), with no DEM..
- **Orthophoto:** [source](https://www.dm.gov.ae/municipality-business/planning-and-construction/geographic-information-systems/gis-projects/); **to check:** Dubai Municipality's page mentions high-resolution aerial imagery in its Base map project, apparently viewable through its own map apps. No open download was found. Use Sentinel-2..
- **3D buildings:** [source](https://www.dm.gov.ae/municipality-business/planning-and-construction/geographic-information-systems/gis-projects/); **to check:** Dubai has a 3D digital twin (GeoDubai, Dubai Here app), but no open download in CityGML, CityJSON or 3D Tiles was found. The GeoDubai portal timed out..
- **Building footprints:** formats GeoParquet; CRS EPSG:4326; attribution: © OpenStreetMap contributors, Overture Maps Foundation; **to check:** No official open footprints were found. The Dubai Municipality open-data page lists only building attribute tables (Building Summary, Floor Level, Usages) and Makani geotags through Dubai Pulse, not geometry; Dubai Pulse could not be reached to check. The global Overture/ODbL route was not re-checked here. ODbL share-alike applies to derived databases..
- **Cadastre:** [source](https://www.dm.gov.ae/open-data2/); **to check:** Dubai Pulse (DLD and DM) lists community, sector and entrance tables and Makani data, but whether any parcel geometry is open could not be checked because the portal timed out..
- **Geoid / height system:** CRS WGS84 / UTM 40N (EPSG:32640) is commonly used; Dubai Local Transverse Mercator (DLTM) in Dubai; **to check:** No open national geoid grid was found. Use EGM2008 (or the EGM96 heights of Copernicus DEM). Not checked against any UAE agency page..
- **Land cover:** [source](https://bayanat.ae/en/Geo-Data); **to check:** The MoCCAE Environmental Geospatial Platform is listed on Bayanat as a viewer. No downloadable national land-cover raster was confirmed..

## Notes

Most UAE government sites could not be reached from here: dubaipulse.gov.ae and geodubai.dm.gov.ae timed out, dubai.ae returned 503, opendata.fcsc.gov.ae returned 403, data.abudhabi blocked the request, and sdi.gov.abudhabi did not resolve. Reached: dm.gov.ae (open-data and GIS-projects pages) and bayanat.ae (Copyright, Terms, Geo-Data). Web search ran out after two queries. No open LiDAR, DEM, ortho or 3D buildings were found. Dubai's high-resolution GIS (DSM/DTM, imagery, 3D twin) looks available only by request or as a service. Route C, unless the human can confirm a Dubai Pulse or GeoDubai open release. Google Open Buildings (v3) is not believed to cover the Arabian Peninsula; not checked.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
