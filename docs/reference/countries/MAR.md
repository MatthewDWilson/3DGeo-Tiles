# Morocco (MAR)

[Country data availability](../countries.md) · Tier 4 · checked 2026-12-19

**Route C.** ANCFCC holds colour orthoimages (10 cm and 20 cm ADS80, 40 cm DMC IIe 230), 1:25k/50k/100k vector and raster topographic maps, and an MNT, but sells them; nothing is open. data.gov.ma (ODbL) has no ANCFCC data. No open LiDAR. Global layers only, plus a CC BY 4.0 Pleiades photogrammetric point cloud (Guemassa fault, 375 km2) on OpenTopography and Google footprints for the 2023 earthquake area only. Morocco is not in Google Open Buildings v3 or the 2.5D Temporal country lists.

**Legal limits:** ANCFCC states it is "le producteur exclusif des cartes topographiques, conformément à la loi 58-00" (https://www.ancfcc.gov.ma/nos-métiers/cartographie/produits/). Topographic maps, aerial photographs, orthophotos and the MNT are sold at ANCFCC points of sale, with no open licence. Drone import and use are banned except by authorisation (secondary sources only). No text was found that restricts publishing derived 3D products from global data. Unconfirmed; see notes.

## Layers

| Layer | Coverage | Resolution | Years | Access | Key | Licence | Derived tiles | Reader | Verify |
|---|---|---|---|---|---|---|---|---|---|
| LiDAR point clouds | none |  |  |  | no |  | unknown |  | check |
| DEM | national | 30 m (Copernicus GLO-30, global fallback) | 2011-2015 | bulk | no | Copernicus DEM licence (global fallback). ANCFCC sells a 'Modèle numérique du terrain (MNT)' (resolution not stated), not open. | yes | existing:grid_tiles | check |
| DSM | partial | 2.84 pts/m2 point cloud from 0.5 m Pleiades stereo (photogrammetric, not LiDAR); 374.57 km2 | 2025 (acquired 27 Jul - 8 Aug 2025; published 2026) | bulk | no | [CC BY 4.0](https://portal.opentopography.org/dataspace/dataset?opentopoID=OTDS.102026.32629.1) | yes | existing:http_bulk_tiles | check |
| Orthophoto | national | 10 cm and 20 cm (ADS80), 40 cm (DMC IIe 230); 'selon les zones, les dates et la résolution' | not stated | request | no | [Sold by ANCFCC (points of sale in Rabat, Fes, Casablanca, Marrakech, Tanger and others); no open licence](https://www.ancfcc.gov.ma/produits-et-formalités/produits/cartographie/) | no | manual | check |
| 3D buildings | none found |  |  |  |  |  |  |  |  |
| Building footprints | partial | Google Open Buildings polygons, 2023 Al Haouz earthquake area only (as of May 2023) | 2023 | bulk | no | [CC BY 4.0 (HDX 'openbuildings_morocco_earthquake_footprint', Google Research)](http://www.opendefinition.org/licenses/cc-by) | yes | existing:http_file | check |
| Cadastre | partial |  |  | portal | yes | ANCFCC e-services (Plan cadastral, professional portal espaceigt.ancfcc.gov.ma); not open | no | manual | check |
| Geoid / height system | national |  | 2016 | request | no | Not published; GHM16 grid not offered for download | unknown | existing:local_file (EGM2008 fallback) | check |
| Land cover | none found |  |  |  |  |  |  |  |  |

### Layer details

- **LiDAR point clouds:** **to check:** No airborne LiDAR offered by ANCFCC (its product pages list aerial photos, orthophotos, maps, geodetic data and an MNT only). HDX search 'morocco lidar' returns nothing. Only point cloud found is the photogrammetric Pleiades one (see dsm)..
- **DEM:** formats COG; CRS EPSG:4326 + EGM2008; [source](https://www.ancfcc.gov.ma/produits-et-formalités/produits/cartographie/); attribution: Copernicus DEM, (c) DLR e.V. / Airbus, provided under COPERNICUS by the European Union and ESA; **to check:** Copernicus licence page not re-opened in this check. The ANCFCC MNT is listed on the products page with no resolution, price or licence (tariffs are in a 2023 catalogue published as images). HDX 'morocco-elevation-model' (OCHA ROMENA, ODC-BY) is an SRTM-class model, no better than GLO-30..
- **DSM:** formats LAZ; CRS EPSG:32629 (WGS 84 / UTM 29N); vertical reference N/A; [source](https://doi.org/10.5069/G9319T4B); attribution: High-Res Pleiades Point Clouds of the Guemassa Fault, Marrakech-Morocco. OpenTopography, https://doi.org/10.5069/G9319T4B; **to check:** Research dataset south-west of Marrakech only; a photogrammetric surface, not usable for LiDAR-grade LoD2. adapter_fit assumes OpenTopography Community Dataspace files fit the http_bulk_tiles pattern; the file layout was not checked (no download)..
- **Orthophoto:** CRS Merchich / Lambert Nord Maroc zones (historic); not stated on the page; [source](https://www.ancfcc.gov.ma/nos-métiers/cartographie/produits/); **to check:** 'Coverage: national' is ANCFCC's own phrase ('couverture territoriale ... des orthoimages couleur à différentes échelles et résolutions'); actual extent and dates are not published. No sale terms seen, so 'no' means no open licence, not a stated ban. Sentinel-2 is the open fallback. CRS from general knowledge..
- **Building footprints:** formats CSV, GeoJSON; CRS EPSG:4326; [source](https://data.humdata.org/dataset/openbuildings_morocco_earthquake_footprint); attribution: Google Open Buildings; **to check:** Morocco is NOT in the Google Open Buildings v3 or 2.5D Temporal country lists (https://sites.research.google/gr/open-buildings/, opened 2026-12-19). Nationwide footprints must come from Overture/OSM (ODbL; HOT export hotosm_mar_buildings on HDX). Whether Overture includes Microsoft ML footprints for Morocco was not checked. ITOS Al Haouz structures (HDX, CC BY, 2023) also exist..
- **Cadastre:** [source](https://www.ancfcc.gov.ma/); **to check:** Only the ANCFCC home-page menu was seen; no open cadastral layer found on data.gov.ma..
- **Geoid / height system:** CRS Géoïde Hybride du Maroc 2016 (GHM16), preliminary; national gravimetric geoid in progress; heights on the NGM levelling network; [source](https://www.ancfcc.gov.ma/nos-métiers/cartographie/geoide/); **to check:** GHM16 name and status from the ANCFCC geoid page; the PROJ CDN index has no Moroccan grids. 'NGM' as the levelling datum name is from general knowledge..

## Notes

Sources reached: ANCFCC site (home, cartographie, produits, geoide pages; plain curl gets 403, a browser user-agent works), data.gov.ma CKAN API (licence list has only ODbL; no ANCFCC or elevation datasets), HDX CKAN API, OpenTopography catalogue and dataset page, Google Open Buildings pages, PROJ CDN index. geoportail.ancfcc.gov.ma and geoportail.ma did not resolve or answer. World Bank data catalogue API rate-limited (HTTP 429). Legal: no Moroccan text on aerial-photo permits or map publication was found (searches in French found only aeronautical/marine-chart and military air navigation decrees); drone restrictions come from secondary guides only. Territory note: ANCFCC 1:100k sheets cover 'les zones sahariennes'; AOIs in Western Sahara are a disputed territory, so check boundary handling before release.

Corrections are welcome: see [How to help](../countries.md#how-to-help). Nothing here is legal advice; check the cited licence page before relying on a call.
