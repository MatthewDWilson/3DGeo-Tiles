# Add your own location

The work depends on what already exists for your area. Find your case below.

| Case | Example | What you write | Effort |
|---|---|---|---|
| **A. Inside an existing profile's area** | Another suburb of Christchurch | An AOI GeoJSON | Minutes |
| **B. A new area in a supported region** | Dunedin (NZ), Bern (CH) | An AOI, 3–4 source descriptors, a profile | 1–2 hours |
| **C. A new country with open LiDAR** | Denmark, the Netherlands | All of B, plus a region profile and a tiling grid; perhaps an adapter | 1–3 days |
| **D. No open LiDAR** | Most of the world | Not supported yet (plan M14) | — |

Nothing in the pipeline assumes a country (ADR 0079). Every source profile names its **region**, which fixes the CRS, the height system and the geoid. The supported regions are listed in `config/regions/`:

| Region | Country | CRS | Heights |
|---|---|---|---|
| `nz` | New Zealand | NZTM2000 | NZVD2016 |
| `ch` | Switzerland | LV95 | LN02 |
| `lu` | Luxembourg | LUREF | NG95 |
| `us-utm12` | United States, UTM zone 12 (Arizona) | NAD83(2011) / UTM 12N | NAVD88 |

## Before you start
- Run `pixi install`, `pixi run node-install` and `pixi run install-roofer` once.
- Fetch your region's geoid grid once: `pixi run fetch-geoid --region <id>`.
- `pixi run doctor` checks the grids you have fetched.

## Your AOI
- Draw a polygon in CRS84 (longitude and latitude), for example in QGIS or geojson.io. Save it as GeoJSON, a `Feature` or a one-feature `FeatureCollection`.
- **Size:** most sites so far are 5–20 km². Build time and disk grow with the area.
- **Naming:** give each AOI its own `--aoi-id`: lower-case letters, digits, `-` and `_`. It names the work folder (`$THREEDGEO_DATA_DIR/work/<aoi_id>`) and the product folder (`build/<aoi_id>`). Without it, the profile's `aoi_id` is used, so two AOIs built with one profile would share folders. The second would then replace the first's `latest.json`.

## A. Inside an existing profile's area
1. Find a profile that covers your AOI.
   - In `config/sources/profiles/`, the comment at the top of each file says what it covers.
   - Or, with the service API running, `GET /api/v1/sources?bbox=minlon,minlat,maxlon,maxlat` lists the profiles that cover a box (`docs/API.md`).
2. Check coverage before downloading anything:
   ```bash
   pixi run 3dgeo-tiles sources check --aoi my-aoi.geojson \
       --profile config/sources/profiles/nz-christchurch.yml --aoi-id riccarton
   ```
   It prints each source's coverage of the AOI. A required source below its `min_coverage` stops the run, so choose another profile or a smaller AOI.
3. Download, then build:
   ```bash
   pixi run 3dgeo-tiles acquire --aoi my-aoi.geojson \
       --profile config/sources/profiles/nz-christchurch.yml --aoi-id riccarton
   pixi run 3dgeo-tiles build --aoi my-aoi.geojson \
       --profile config/sources/profiles/nz-christchurch.yml --aoi-id riccarton \
       --style styles/canterbury.json --output build/
   pixi run 3dgeo-tiles serve build/riccarton
   ```
   - **Style:** styles are opt-in. Without `--style` you get `styles/default.json`; the regional ones are listed in `styles/`. A style can also name a regional building style pack; see `docs/ADD-A-STYLE-PACK.md`.
   - **Repeat a build:** pass `--lock $THREEDGEO_DATA_DIR/work/riccarton/resolve/source_lock.json` to `acquire` and `build`.

## B. A new area in a supported region
Each survey area has its own LiDAR, DEM, DSM and imagery collections. Copy the descriptors of a neighbouring site and change them.

1. **Find the collections.**
   - **NZ:** LINZ publishes elevation and imagery as static STAC catalogues:
     - <https://nz-elevation.s3.ap-southeast-2.amazonaws.com/catalog.json>
     - <https://nz-imagery.s3.ap-southeast-2.amazonaws.com/catalog.json>

     The point clouds are on OpenTopography (`https://opentopography.s3.sdsc.edu/pc-bulk/<collection>/`).
   - **Switzerland:** the swisstopo descriptors (LiDAR, DEM, DSM and imagery from the STAC API, and swissBUILDINGS3D) cover the whole country, so a new Swiss site needs only a profile and an AOI. The building register `bfs.gwr_zh` covers canton Zurich only.
   - **US:** USGS 3DEP projects.
2. **Write the descriptors** in `config/sources/defaults.yml`, one per collection, copying a neighbour's.

   Example: the Christchurch DEM.
   ```yaml
   - id: linz.elevation.christchurch_2020-2021_dem_1m
     adapter: stac_static
     role: dem
     title: "Canterbury - Christchurch LiDAR 1m DEM (2020-2021)"
     crs: EPSG:2193
     vertical_crs: EPSG:7839
     licence: CC-BY-4.0
     attribution: "... via Toitū Te Whenua LINZ, CC BY 4.0"
     params:
       collection_url: https://nz-elevation.s3.ap-southeast-2.amazonaws.com/canterbury/christchurch_2020-2021/dem_1m/2193/collection.json
       sheet_scale: 10000
       asset_key: visual
       download: true
       min_coverage: 0.99
   ```
   - **Fields to change:** `id`, `title`, `attribution` and the URLs. Copy the licence and attribution text from the provider's page.
   - **Same epoch:** use one survey for the LiDAR, the DEM and the DSM. Where you can, take imagery from the same season.
   - **Local overrides:** edits that only you need go in `config/sources/user.yml` (git-ignored), for example a `local_file` copy for offline work.
3. **Write a profile** in `config/sources/profiles/<region>-<site>.yml`. Copy a neighbour's, and keep `region:`.
   ```yaml
   id: nz-dunedin
   description: Dunedin central
   aoi_id: dunedin-central
   region: nz          # required: no region is assumed
   halo_m: 50
   sources:
     - opentopography.<your lidar>
     - linz.elevation.<your dem>
     - linz.elevation.<your dsm>
     - linz.imagery.<your imagery>
     - overture.buildings
     - overture.transportation
     - overture.water
     - proj.nzgeoid2016
   ```
   The global sources (Overture, ESA WorldCover, Sentinel-2, LCZ) work anywhere. Copy the optional ones from a neighbouring profile.
4. **Build:** run `sources check`, then `acquire` and `build`, as in case A.

**Worked example: Porirua** (`aois/porirua.geojson`, `nz-porirua`). No existing profile covered it, so it needed the four Porirua descriptors (NZ23_Porirua LiDAR, the 2023 DEM and DSM, the 2025 0.075 m imagery; found in the LINZ STAC catalogues and OpenTopography) and a profile copied from Southland's. Nothing else changed.

## C. A new country with open LiDAR
This is developer work. The Swiss, Luxembourg and US regions each took one to three days, fixes included. Read ADR 0039 (regions), then ADR 0042 (Luxembourg) and ADR 0065 (US) as worked examples.

1. **Region profile:** `config/regions/<id>.yml`.
   - The national CRS and height system (EPSG codes).
   - The geoid grid PROJ uses, with its sha256.
   - `geoid_operation`:
     - `proj` when PROJ has a grid-based transformation for the compound CRS;
     - `compose` when it does not (Luxembourg).
   - A check point in the country and the expected separation range there. Measure them; don't guess them.
   - `traffic_side` and the tiling grid.

   Countries that use UTM need one region per zone (`us-utm12`).
2. **Tiling grid:** `config/tiling/<cc>-<crs>-quadtree.yml`, a copy of an existing one in the new CRS. The ID prefix rule is ISO country code, CRS name, `q`.
3. **Descriptors and a profile,** as in case B.
   - The 14 adapters cover STAC APIs, static STAC, bulk tile indexes, EPT, USGS TNM, udata portals, 3D Tiles, WFS and plain files.
   - A national portal of another kind needs a new adapter in `three_dgeo_tiles/sources/` with unit tests.
4. **Style (optional):** `pixi run 3dgeo-tiles style-calibrate` measures roof, road, tree and water colours from your orthophoto and writes a provisional style. Facades and tree forms are written by hand.
5. **Check:** build, then check the result.
   - The QA report must pass.
   - Compare the terrain heights with a published benchmark or the national DEM.
   - Open the viewer and look at it. Record what you find in an ADR.

## D. No open LiDAR
Not yet. `prepare` needs a LiDAR point cloud and a DEM: they give the building heights, the vegetation and the terrain checks. A fallback is planned (plan M14):
- the Copernicus GLO-30 DEM;
- canopy height from a global model;
- building heights or storeys from Overture;
- colour from Sentinel-2.

Until then, an area without LiDAR can't be built.

## When something goes wrong
- **`profile ... has no region:`**: add `region: <id>` to the profile. Since 0.16.0, no region is assumed.
- **`no geoid grid`**: run `pixi run fetch-geoid --region <id>`.
- **A required source below `min_coverage`**: the AOI runs past the survey's edge. Shrink the AOI or choose another survey.
- **`--aoi-id ... does not match the lock's AOI`**: the lock was made for another AOI. Run `acquire` with the same `--aoi-id` first.
