# Plan: applying 3DGeo-Tiles in Europe

> **History.** A proposal of 11 December 2026, kept as written. Zurich, Luxembourg and Basel have been built since. To build in a new country, see [ADD-A-LOCATION.md](../ADD-A-LOCATION.md).

- **Status:** proposed (2026-12-11), for the human's review. Nothing here is implemented.
- **Asked for at R4 (dev issue 16):** after M10, a plan for a European application, focused on source data availability.
- **Basis:** desk research on 15 countries and the German and Austrian states, plus keyless spikes against the official endpoints (§3). The research notes cite a source for every claim, and the plan marks anything not yet verified as **[verify]**, as CLAUDE.md §8.3 requires.

## 1. What the pipeline needs from a region

| Input | New Zealand today | What a European region must provide |
|---|---|---|
| Classified airborne LiDAR | OpenTopography LAZ tiles plus a tile index (`http_bulk_tiles`) | Bulk LAZ/COPC tiles with ground (2) and building (6) classes, ≥ 4 pts/m², keyless |
| DEM and DSM, 1 m | LINZ static STAC, COG (`stac_static`) | ≤ 1 m GeoTIFF/COG, bulk or STAC |
| Orthophoto, ≤ 0.1 m | LINZ static STAC, COG, window-read | ≤ 0.1 m, downloadable (WMS-only is not enough for determinism) |
| Buildings, roads, water | Overture (global, ODbL) | Overture works unchanged. An official footprint set is optional (§5) |
| Vertical datum | NZVD2016 with NZGeoid2016 (PROJ grid) | The national height system and its PROJ grid on the PROJ CDN |
| Licence | CC BY 4.0, keyless | Open for derivatives and redistribution, attribution at most, keyless |

## 2. Where Europe stands (summary)

**Fully suitable: open, keyless, and every input available.**
- **Switzerland:** swisstopo, through a STAC API.
- **Netherlands:** AHN (CC0) and Beeldmateriaal (CC BY 4.0).
- **North Rhine-Westphalia:** opengeodata.nrw.de, a plain HTTP directory under Datenlizenz Deutschland.
- **France:** IGN LiDAR HD and the RGE ALTI, MNT and MNS products under Licence Ouverte 2.0. The orthophoto is only 20 cm.
- **Poland and Berlin:** both open. Poland has no named licence; Berlin's orthophoto is 20 cm.

**Open, but not usable as is:**
- **Account or key needed:**
  - Denmark: a token;
  - Sweden: a Geotorget account;
  - Finland: an API key;
  - Norway: some projects.

  This conflicts with "builds succeed with no keys", and the credentials would be the human's decision.
- **Licence:** some Bavarian products are CC BY-ND 4.0. No-derivatives rules out publishing tiles made from them, so each product must be checked.
- **Gaps:**
  - England: no open orthophoto at ≤ 0.1 m;
  - Ireland: patchy LiDAR and no open orthophoto;
  - Hamburg and Baden-Württemberg: no open point clouds;
  - Finland: dense LiDAR is paid.
- **Geoid:** Estonia has no grid on the PROJ CDN.

Pan-European products, such as the Copernicus DEM and EU-DEM, are 25 m or coarser. They are useful only for context terrain outside an AOI.

## 3. Spikes run on 2026-12-11 (keyless, plain HTTP)

| Check | Result |
|---|---|
| swisstopo STAC API: `swisssurface3d`, `swissimage-dop10`, `swissalti3d`, `swissbuildings3d_3_0` | Each returns 200 with items over central Zurich (bbox 8.53–8.55 E, 47.37–47.38 N). The details are in the three rows below. |
| swissSURFACE3D at Zurich | Tiles from 2018. Each 1 km tile is a single LAS, zipped (`…_2056_5728.las.zip`). This is the pre-2024 product: ≥ 5 pts/m², mean 15–20. The 25–40 pts/m² COPC product has not reached Zurich yet. |
| SWISSIMAGE 10 cm at Zurich | 2019 tiles, 1 km, COG |
| swissALTI3D at Zurich | 0.5 m and 2 m COG, 2019–2020, EPSG:2056 with LN02 heights (EPSG:5728) |
| swisstopo licence field in STAC | `proprietary`. The swisstopo OGD terms, which allow free use including commercial use, with "© swisstopo", are what apply. **[verify]** by reading the terms page in full before a build. |
| NRW 3D-Messdaten | A keyless directory of 1 km LAZ tiles (`3dm_32_280_5652_1_nw.laz`), with `3dm_meta.zip` |
| NRW DOP10 | A keyless directory of JPEG 2000 tiles with world files (`dop_jp2_f10`, `dop_j2w.zip`). The resolution is 10 cm; the format is JP2, not COG. |
| NRW licence variant (zero or by) | **[verify]**: the open.nrw catalogue API timed out or returned an error twice |
| PDOK AHN ATOM | 200. The feed lists the 0.5 m DSM and DTM. **The point clouds are not in this feed.** The TU Delft GeoTiles mirror serves AHN4 LAZ keyless: `AHN4_T/37EN1_14.LAZ` returned 200, 518 MB, so a tile is large. AHN's own point-cloud route is **[verify]**. |
| opendata.beeldmateriaal.nl (NL orthophoto) | 200. **[verify]** the bulk download route and its tiling |
| PROJ CDN grids: `ch_swisstopo_chgeo2004_ETRS89_LN02.tif`, `nl_nsgi_nlgeo2018.tif`, `de_bkg_gcg2016.tif` | All 200 |

## 4. What has to change in the code

The pipeline was built for the NZ case, but most of the region-specific parts are already config. Here is what is not.

1. **The CRS module** (`crs.py`) fixes NZTM (EPSG:2193), NZVD2016 (EPSG:7839), the NZGeoid2016 grid and its checksum, and the 11.9–12.5 m sanity range.
   - **Change:** make these a **region profile**: horizontal CRS, compound vertical CRS, geoid grid file, checksum, expected separation range and check point. The NZ values become the `nz` region.
   - **Examples:** Switzerland would be EPSG:2056 with LN02 (5728); NRW, EPSG:25832 with DHHN2016 (7837); the Netherlands, EPSG:28992 with NAP (5709).
2. **The tile grid** is already config (`config/tiling/nztm-quadtree.yml`), and plan §5.2 says "Other regions get their own grid file later".
   - **Change:** add a grid per region, with the ISO 3166-1 alpha-2 country code in the tile ID prefix (decided by the human on dev PR 30, 2026-12-12): for example `config/tiling/ch-lv95-quadtree.yml` with tile IDs `ch-lv95-q/<l>/<x>/<y>`, and `nl-rd-q`, `be-…`, `lu-…`. NZ keeps `nztm-q`, so existing products and their IDs are unchanged.
   - **Contract:** the human approved region prefixes in principle (dev PR 30). The §5.4–5.6 text is amended in the E2 PR, which still shows the human the exact wording before merging.
3. **Source adapters.**
   - **Reused as they are:** `overture` (global) and `local_file`.
   - **New:**
     - **`stac_api`:** a dynamic STAC search (`/search` with bbox and collections). It is needed for swisstopo, and the same pattern serves any STAC API. Most of the item and asset handling in `stac_static` can be shared.
     - **`http_dir_tiles`:** a tile directory where the tile names encode the grid (NRW `3dm_32_<E>_<N>_1_nw.laz`). The candidate names are computed from the AOI, as `nztiles` does for NZTopo50 sheets.
     - **`atom_feed`:** INSPIRE ATOM feeds (PDOK AHN rasters, Berlin, Bavaria, Poland).
   - **Unpacking:** zipped LAS (swisstopo) and JPEG 2000 (NRW DOP) need an unpack or convert step in `acquire`/`prepare`. GDAL reads JP2 through OpenJPEG, which conda-forge GDAL already includes **[verify]**.
4. **Keyed sources** (decided by the human on dev PR 30: include the machinery, the human provides keys and tests).
   - **Secrets file:** keys live in a user secrets file outside the repository, `$THREEDGEO_SECRETS` (default `~/.config/3dgeo-tiles/secrets.json`, mode 600), or in environment variables named in the source entry (`auth: {env: DATAFORSYNINGEN_TOKEN}`). The file maps a source ID to its credential: a token, a header, or a username and password.
   - **Code:** code reads a key only to make the request. Keys never enter cache keys, the lock, manifests, logs, URLs that are saved, or errors. Logging redaction already covers query parameters; it is extended to headers.
   - **Builds without keys:** a keyed source with no key is reported as `unavailable: no credentials` and the build falls back to the next source (as for rate limits), so builds still succeed with no keys (CLAUDE.md).
   - **Licence carried through:** each keyed source entry records its licence and terms URL like any other. Products built from it carry them in `ATTRIBUTION.md`, the manifest and the viewer. A source whose terms forbid redistribution of derived products is marked `redistribute: false`, and such a build is refused publication unless the profile opts in for local use.
   - **Doctor:** `doctor` reports for each keyed source whether its key is set (never the value).
5. **The NZ-specific naming** in `nztiles.py` and in the profile's `sheet_scale` stays NZ-only.
6. **Attribution:** today's attribution model, a per-source list carried into `ATTRIBUTION.md` and the viewer, already covers attribution licences. The swisstopo Planet credit over lakes (SWISSIMAGE) must be passed through.
7. **The style profile:** a regional style (for example `styles/zurich.json`) for roof and facade colours, following ADR 0027. This is optional for a first pilot.
8. **QA:**
   - the anchor check uses the region's geoid range;
   - the terrain-against-LiDAR check uses the region's ground class (2 everywhere checked).

## 5. Official buildings versus Overture

- **Overture** keeps the pipeline uniform: one schema, attribute mapping already done, and ODbL as in NZ.
- **Official sources are better in places:**
  - NL BAG/3DBAG: every building, plus LoD2.2 under CC BY 4.0;
  - DE ALKIS/LoD2;
  - Swiss swissBUILDINGS3D.

  **Decision (the human on dev PR 30, 2026-12-12):** use the official 3D buildings where they are **LoD2 or better and the licence permits redistribution**; otherwise reconstruct from Overture footprints and LiDAR as in NZ. Europe has many landmark buildings (cathedrals, towers, bridges) that official models capture far better than roofer can.
  - **New adapter, `official_3d_buildings`:** reads CityGML or CityJSON, keeps LoD2+ solids, maps attributes to our building schema, and records `reconstruction_method: official_lod2` with the source and licence.
  - **Conflation:** an official building replaces the Overture building it overlaps most (≥ 50% of either footprint); Overture fills gaps.
  - **Landmarks:** where an official LoD3 or detailed landmark model exists under a permitted licence, a per-region list of landmark IDs can take that model in preference.
  - **QA:** roof heights of official models against the DSM, as for roofer models; the official models are also a reference for our roofer output where both exist.

## 6. Pilot recommendation

1. **Zurich** (first). It is the closest analogue to the LINZ STAC case: one agency, a keyless STAC API, 10 cm COG orthophotos, 0.5 m DEM COGs, and classified LiDAR. The new work is the `stac_api` adapter, an LV95 grid and an LN02 region profile.
   - **Risks:**
     - LiDAR at Zurich is the 2018 product (15–20 pts/m²), not the denser COPC;
     - the "proprietary" label in the STAC metadata;
     - the Planet credit over the lake.
   - **Terrain:** the hilly ground (Zürichberg, Uetliberg) tests terrain and draping, as Auckland did.
2. **Delft** (second, chosen by the human on dev PR 30). CC0 LiDAR and DEM, 8 cm CC BY orthophotos, and 3DBAG LoD2.2 (CC BY 4.0) as the buildings (§5). It tests a second adapter family (ATOM or GeoTiles) and a flat delta with much water.
3. **Belgium and Luxembourg** (test cases asked for by the human on dev PR 30; `docs/evidence/europe/sources.md` §19):
   - **Luxembourg City:** all CC0 and keyless, with COPC LiDAR 2024 (building class), a ≤ 10 cm orthophoto and national LoD2.2 buildings. The gap is the vertical datum: PROJ has no NG95 geoid grid, so we need a measured offset or an accepted ballpark.
   - **Brussels centre:** 67 pts/m² CC BY LiDAR, a 5 cm CC0 orthophoto, CC0 3D buildings (converted from SHP, SketchUp or GPKG), keyless ATOM feeds and an open PROJ height grid.
   - **Wallonia:** possible later (CC BY, but non-standard classes, 25 cm imagery and huge downloads).
   - **Flanders:** waits for DHMV III (2028); the current LiDAR's redistribution terms are unclear.
4. **Cologne or Bonn (NRW)**. A third access pattern (an HTTP directory with grid-named tiles) and JP2 orthophotos. Only if the dl-de variant checks out.

**At the end, as lower-resolution test cases (the human on dev PR 30):** France (20 cm orthophoto, LiDAR HD) and England (Environment Agency LiDAR; no open high-resolution orthophoto, so coarser imagery). They test how the procedural textures and the evidence rules behave when the photo is coarse.

**Not first:**
- France: kept for the end (above).
- Poland: no named licence.
- Denmark and Sweden: keys or accounts.
- Ireland: no open orthophoto.

## 7. Milestones (proposed)

| Step | Work | Exit |
|---|---|---|
| E0 | Spikes: swisstopo terms read in full; one Zurich LAS tile through PDAL (classes, density, LAS version); one SWISSIMAGE COG window read; LV95+LN02 through PROJ against a swisstopo check point | Results in STATUS. An ADR if a decision changes. |
| E1 | Region profile (`crs.py` from config), with NZ unchanged byte for byte. The existing tests, the Kaiapoi determinism check and the validator all pass. | 0 changed GLBs for Kaiapoi |
| E2 | `stac_api` adapter, swisstopo source entries, Zurich AOI (about 5 km², the POC size) and grid config `lv95-q` | Contract approval for the grid ID; resolve and acquire with 100% coverage |
| E3 | Zurich build: QA, validator, viewer suite and screenshots; swissBUILDINGS3D (LoD2+, if its terms permit redistribution **[verify]**) through `official_3d_buildings`, with Overture and roofer filling gaps | Evidence as for M10 item 9 |
| E4 | Delft (NL), with the ATOM or GeoTiles adapter, `nl-rd-q` grid and NAP profile; 3DBAG LoD2.2 through `official_3d_buildings` | As E3 |
| E5 | Keyed-source machinery (secrets file, redaction, fallback, `doctor`); the human tests with a Danish or Finnish key | A keyed source resolves with a key and falls back without one; no key in any output |
| E6 | Luxembourg City, then Brussels centre (`lu-…`, `be-…` grids; NG95 offset spike for Luxembourg) | As E3 |
| E7 | Lower-resolution cases: France, England | As E3, with a note on what coarse imagery loses |

Each step is a PR in the usual way. E2's grid ID needs the human's approval before merging.

## 8. Decisions (the human on dev PR 30, 2026-12-12)

1. **Pilots:** Zurich first, Delft second. Belgium and Luxembourg are to be checked as test cases.
2. **Tile IDs:** region prefixes are allowed, using the ISO country code (§4.2).
3. **Keyed sources:** build the machinery for user-provided keys (a secrets file or environment variables), carry the source licence through, and the human will test (§4.4, E5).
4. **Buildings:** use the official 3D buildings where they are LoD2+ and the licence permits, including landmark buildings (§5).
5. **Later:** France and England as lower-resolution cases at the end (E7).

## 8a. Longer term

- **OSM and coarse satellite only:** a mode that builds from OpenStreetMap and coarse (about 10 m, e.g. Sentinel-2) imagery where there is no LiDAR or fine orthophoto. Building shapes (roof forms, heights) would be predicted from footprint, context and land use, using shapes learnt from regions where we have LiDAR (NZ, CH, NL).
  - This needs a labelled training set from our own outputs and a model whose licence suits AGPL distribution.
  - It would carry an explicit "synthetic" flag per building in the metadata.

## 9. Sources

The research notes, with a source URL for every claim and a licence table, are in `docs/evidence/europe/sources.md` (desk research, 2026-12-11; its "unverified" marks are the plan's **[verify]** items). The key official pages are:
- swisstopo OGD terms: https://www.swisstopo.admin.ch/ogd-conditions
- STAC API: https://data.geo.admin.ch/api/stac/v0.9/
- AHN: https://www.ahn.nl/
- PDOK ATOM: https://service.pdok.nl/rws/ahn/atom/index.xml
- NRW: https://www.opengeodata.nrw.de/produkte/geobasis/
- IGN LiDAR HD: https://geoservices.ign.fr/lidarhd
- PROJ CDN index: https://cdn.proj.org/files.geojson
