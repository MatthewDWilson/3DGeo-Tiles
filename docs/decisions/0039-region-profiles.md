# ADR 0039: Region profiles for the processing CRS (Europe plan E0 and E1)

- **Status:** accepted. The human asked for the Zurich PoC on dev issue 31 (2026-12-12): "Zurich: go ahead with the first PoC for Zurich. Mostly that should just be changing where the data come from, plus a JSON style profile for Switzerland." This ADR covers the plan's steps E0 (spikes) and E1 (region profile); `docs/history/EUROPE-PLAN.md` §4.1 and §7 proposed them. It amends plan §5.1 (the processing CRS comes from the region).
- **Date:** 2026-12-13

## Context

The pipeline fixed NZTM2000 (EPSG:2193), NZVD2016 (EPSG:7839) and the NZGeoid2016 grid in `crs.py` and in about 15 call sites (GeoParquet CRS, raster warps, `vertical_datum` columns, three import-time transformers). Zurich needs LV95 (EPSG:2056) with LN02 heights (EPSG:5728). The data source change the human expected is real, but the CRS has to follow it.

## Decisions

1. **Region profile.** `config/regions/<id>.yml` holds `country`, `horizontal_crs` and its name, `vertical_crs` and its name, `geoid_grid` and its sha256, `separation_range`, `check_point` and the tile `grid` file. `crs.region()` returns the active one; `crs.NZ_REGION` is the built-in copy of `nz.yml` (a test keeps them equal), used outside a checkout.
2. **Where the region comes from.** The source profile's `region` (default `nz`). `resolve` copies it into the lock (`region`, left out of the file when it is `nz`), and `build` activates the lock's region before the AOI is projected. It also selects the tile grid and the style's `country` check.
3. **Worker processes** are spawned, so they do not share module state. `crs.set_region` sets `$THREEDGEO_REGION`, which spawned workers inherit.
4. **NZ unchanged.** NZ locks, fingerprints, metadata text (`FIELDS.md` renders the region's names, which for NZ are the old text) and GLBs are unchanged. Checked by building Kaiapoi from scratch with `main` and with this change and comparing every product file.
5. **Names kept.** `Aoi.nztm`, `nztm_to_enu` and similar names predate regions and now mean "the processing CRS". Renaming them would touch most stages for no behavioural gain.
6. **Geoid grids** are fetched per region: `3dgeo-tiles fetch-geoid --region ch`.

## Spike results (E0, 2026-12-12)

- **swisstopo terms** (read in full: https://www.swisstopo.admin.ch/ogd-conditions, "Terms of use for free geodata and geoservices (OGD) from swisstopo", and the FSDI general terms at http://www.geo.admin.ch/terms-of-use, German binding): "The free geodata and geoservices of swisstopo may be used, distributed and made accessible. Furthermore, they may be enriched and processed and also used commercially." Source credit is mandatory, for example "© swisstopo" or "Federal Office of Topography swisstopo". No registration or keys. Fair use: bulk data must come from the download service, not by crawling the web services. No no-derivatives or share-alike terms. The STAC `license: proprietary` label refers to these terms. Per-product terms in the geocat.ch metadata were not checked one by one; the OGD terms name no exceptions for the products used here (only swissALTIRegio and swissEO have a different credit). No Planet credit is mentioned in either page.
- **STAC API** (`https://data.geo.admin.ch/api/stac/v0.9`): `/collections/<id>/items?bbox=` works keyless for `ch.swisstopo.swisssurface3d`, `swissimage-dop10`, `swissalti3d`, `swisssurface3d-raster` and `swissbuildings3d_3_0`. Items are 1 km tiles named `<product>_<year>_<E km>-<N km>`. Several years can exist for one tile (swissALTI3D 2019 and 2020 at Zurich), so a resolver must choose one per tile.
- **LiDAR** (`swisssurface3d_2018_2683-1247`, 161 MB zip, 361 MB LAS): LAS 1.2, point format 1, **no CRS in the header** (the source entry must assign EPSG:2056 + 5728), 12.9 million points per km² (12.9 pts/m²). Classes: 1 unclassified 0.29 M, 2 ground 4.47 M, 3 vegetation 2.83 M, 6 building 5.22 M, 9 water, 17 bridge. Ground and building classes match what roofer and the terrain stage use.
- **Orthophoto** (`swissimage-dop10_2019_2683-1247`, 0.1 m asset): COG, 3 bands, 8-bit, EPSG:2056, 10,000 × 10,000 pixels per tile. A 100 m window read over HTTP took 5.4 s.
- **DEM and DSM:** swissALTI3D (DEM) and swissSURFACE3D Raster (DSM) are 0.5 m COGs in EPSG:2056 with LN02 heights.
- **Vertical datum:** PROJ 9 with `ch_swisstopo_chgeo2004_ETRS89_LN02.tif` (295,192 bytes, sha256 `ec9638c1…fd214`) transforms EPSG:2056+5728 to EPSG:4937 through the grid; the horizontal result agrees with swisstopo's REFRAME service to about 10⁻¹⁰ degrees. Heights: PROJ's LN02 and LHN95 grids agree with each other to 1 mm (using REFRAME's LN02 → LHN95 conversion). REFRAME's `lv95towgs84` heights differ from PROJ by 0.08–0.22 m at three Zurich points and 0.63 m at the Bern origin. That endpoint's height model is not documented in the response, so **[verify]** which one is right before relying on absolute heights better than about 0.3 m. Inside a product this does not matter: the LiDAR, DEM and DSM all use LN02, and the anchor uses the same transform. At the Zurich check point h − H = 47.22 m.

## Consequences

- A region is a config file plus its grid, a tile grid and source entries. Adding Delft (NL) or Luxembourg needs no further CRS code.
- The `ch` region itself, its tile grid and the swisstopo sources come with the Zurich PoC (E2/E3), whose tile ID prefix (`ch-lv95-q`) needs the human's approval of the §5.2 wording.
