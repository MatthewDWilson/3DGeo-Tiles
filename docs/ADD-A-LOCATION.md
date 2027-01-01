# Build your own area

This guide is for building a site of your own. If you haven't installed the software yet, or want to see one build work first, start with [GETTING-STARTED.md](GETTING-STARTED.md).

How much work it takes depends on the data that exists for your area:

| Case | Example | What you write | Effort |
|---|---|---|---|
| **[A. Inside a shipped profile's area](#a-inside-a-shipped-profiles-area)** | Another suburb of Christchurch | An area file | Minutes |
| **[B. A new area in a supported region](#b-a-new-area-in-a-supported-region)** | Dunedin (NZ), Bern (CH) | An area file, 3–4 source descriptors, a profile | 1–2 hours |
| **[C. A new country or map zone](#c-a-new-country-or-map-zone)** | Denmark, the Netherlands | All of B, plus a region profile and a tiling grid; perhaps an adapter | 1–3 days |
| **[D. No LiDAR, or LiDAR for only part of the area](#d-no-lidar-or-only-some)** | Much of the world | As B, with global sources in place of the missing ones | As B, or as C in a new region |

## Your area

Draw one polygon in longitude and latitude, for example in QGIS or at geojson.io, and save it as GeoJSON. We call this file the AOI (area of interest).

- **One polygon only.** A multi-polygon, or a file with several features, is refused.
- **Size:** most sites so far are 3–50 km². Build time and disk use grow with the area.
- **Don't edit the file after `acquire`.** The source lock records its checksum, so even saving it again unchanged can mean running `acquire` again.
- **Name it with `--aoi-id`:** lower-case letters, digits, `-` and `_`. The name is used for the work folder and the product folder. Without it, the profile's own name is used, so two areas built with one profile would overwrite each other's `latest.json`. Give the same `--aoi-id` to every command.

## A. Inside a shipped profile's area

The example is Riccarton, a suburb of Christchurch. To try it, save this as `riccarton.geojson`:

```json
{"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [[
  [172.590, -43.535], [172.605, -43.535], [172.605, -43.527], [172.590, -43.527], [172.590, -43.535]
]]}}
```

It uses the New Zealand geoid grid. If you haven't fetched it, run `pixi run fetch-geoid --region nz` first.

**1. Choose a profile.** Each file in `config/sources/profiles/` starts with a comment or description that says what it covers.

**2. Check that the data covers your area:**

```bash
pixi run 3dgeo-tiles sources check --aoi riccarton.geojson \
    --profile config/sources/profiles/nz-christchurch.yml --aoi-id riccarton
```

```text
| Source | Role | Version | Assets | Coverage |
|---|---|---|---|---|
| `linz.elevation.christchurch_2020-2021_dem_1m` | dem | `01HQREEBV79GH7Y7YGR103KRGT` | 1 | 100.00% |
| `linz.imagery.christchurch_2020-2021_0.075m` | imagery | `01GSY1N10TQEPGS0MK8G1TVJZK` | 21 | 100.00% |
| `opentopography.nz20_canterbury` | lidar | `NZ20_Canterbury` | 8 | 100.00% |
| `overture.buildings` | buildings | `2026-12-16.0` | 1 | n/a |
...
Skipped optional sources:

- `linz.parcels`: MissingCredentialError: LINZ_DATA_SERVICE_API_KEY is not set
```

It writes no lock and doesn't fetch the LiDAR or imagery, though it may download small index files.

- A required source that covers too little stops the command. Choose another profile or a smaller area.
- `n/a` means that the source publishes no footprint. Overture Maps is global.
- A skipped optional source is not a problem. This one needs a key.
- A source with the `url_cog` adapter always shows 100%. Check the extent of such an image yourself.

**3. Download, build and look:**

```bash
pixi run 3dgeo-tiles acquire --aoi riccarton.geojson \
    --profile config/sources/profiles/nz-christchurch.yml --aoi-id riccarton
pixi run 3dgeo-tiles build --aoi riccarton.geojson \
    --profile config/sources/profiles/nz-christchurch.yml --aoi-id riccarton --output build/
pixi run 3dgeo-tiles serve build/riccarton
```

For this area of 1.1 km², `acquire` downloads about 300 MB in two minutes. The build takes about four minutes with four workers, and gives 1,636 buildings and 4,421 trees. The last line should end with `(QA pass); latest.json updated`.

Then [check the result](#check-the-result).

**Build it again** with the same `build` command. It uses the lock that `acquire` wrote, so the sources stay the same. Don't repeat `acquire` unless you want newer data: without `--lock`, it looks up the latest versions and rewrites the lock.

## B. A new area in a supported region

A **region** fixes the map projection, the height system and the geoid grid. No region is assumed: every source profile names one. Fetch its geoid grid once, with `pixi run fetch-geoid --region <id>`.

| Region | Where | Map projection | Heights |
|---|---|---|---|
| `nz` | New Zealand | NZTM2000 | NZVD2016 |
| `ch` | Switzerland | LV95 | LN02 |
| `ch-utm32` | Across the Swiss, French and German border at Basel | UTM 32N | EGM2008 |
| `lu` | Luxembourg | LUREF | NG95 |
| `us-utm12` | United States, UTM zone 12 (Arizona) | NAD83(2011) / UTM 12N | NAVD88 |
| `us-utm18` | United States, UTM zone 18 (Vermont) | NAD83(2011) / UTM 18N | NAVD88 |
| `ca-utm18` | Canada, UTM zone 18 (Ottawa) | NAD83(CSRS) / UTM 18N | CGVD2013 |
| `br-utm20` | Brazil, UTM zone 20 south | SIRGAS 2000 / UTM 20S | EGM2008 |
| `br-utm21` | Brazil, UTM zone 21 south | SIRGAS 2000 / UTM 21S | EGM2008 |

**1. Find the data.** You need LiDAR, a ground model (DEM) and aerial imagery. A surface model (DSM) helps, and is made from the LiDAR if there is none.
- **New Zealand:** LINZ lists its [elevation](https://nz-elevation.s3.ap-southeast-2.amazonaws.com/catalog.json) and [imagery](https://nz-imagery.s3.ap-southeast-2.amazonaws.com/catalog.json) collections. The point clouds are on OpenTopography.
- **Switzerland:** the swisstopo descriptors already cover the whole country, so you need only a profile. The building register `bfs.gwr_zh` covers canton Zurich only.
- **United States:** USGS 3DEP projects for LiDAR and ground models, and NAIP for imagery.
- **Elsewhere:** the [data availability reference](reference/README.md) lists open LiDAR and imagery by country.

Use one survey for the LiDAR, the ground model and the surface model. Where you can, take imagery from the same season.

**2. Describe each source** in `config/sources/defaults.yml`. Copy a neighbour's entry, then change the `id`, `title`, `attribution` and URLs. This is the ground model for Christchurch:

```yaml
- id: linz.elevation.christchurch_2020-2021_dem_1m
  adapter: stac_static
  role: dem
  native_res_m: 1.0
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

| Field | Meaning |
|---|---|
| `adapter` | How the data is fetched. `config/sources/schema.json` lists the choices. |
| `role` | What the data is used for, such as `lidar`, `dem`, `dsm` or `imagery` |
| `native_res_m` | On a `dem`: the grid spacing of the original data, in metres. Without it, street widths are not measured from the ground and the build uses standard widths. |
| `licence`, `attribution` | Copy them from the provider's page. They go into every product. If the licence restricts use, see `licence_terms` in `schema.json`. |
| `min_coverage` | The share of your area that the source must cover |
| `required: false` | Carry on without this source if it isn't available |

**3. Write a profile,** `config/sources/profiles/<region>-<site>.yml`:

```yaml
id: nz-dunedin
description: Dunedin central
aoi_id: dunedin-central
region: nz
halo_m: 50               # data is read this far beyond the edge, so that the edge is right
sources:
  - opentopography.<your lidar>
  - linz.elevation.<your dem>
  - linz.elevation.<your dsm>
  - linz.imagery.<your imagery>
  - overture.buildings
  - overture.transportation
  - overture.water
  - overture.land_use
  - overture.land_cover
  - overture.infrastructure
  - proj.nzgeoid2016
```

The Overture and `esa.worldcover_2021` sources work anywhere. A profile may also have:
- `overrides:` to change a descriptor for this site only;
- `pipeline:` to change a build setting from `config/pipeline.yml` for this site only.

**4. Build it** as in case A: `sources check`, then `acquire`, then `build`.

**Files you already have.** To use a local file in place of a download, change that source's adapter to `local_file` and give its path. [`examples/kaiapoi-small.yml`](examples/kaiapoi-small.yml) does this for every source. For a change that only your machine needs, use `config/sources/user.yml`, which git ignores; `user.example.yml` shows the form. Every source named there must be in the profile you build, or the command stops.

**Add only open data for now.** Whether non-commercial data may be combined with OpenStreetMap data, which almost every build uses, is still to be confirmed. [Adding your own data](licences.md#adding-your-own-data) has the advice and the alternative.

**A list of trees with their species.** If you have one, such as a council's tree survey, the build can give those trees their species. Each tree matched to a name that the build recognises takes the shape of that species, and its record names the species (`taxon_drawn`), and its `licence_refs` name the list. This needs no land cover data.

1. **Prepare the file:** points in a GeoJSON, GeoPackage or shapefile, with a column `species` or `genus` that holds the scientific name. Without a map projection in the file, the points are read as longitude and latitude.
2. **Add a descriptor** to `config/sources/defaults.yml`, with the file's true licence and credit:
   ```yaml
     - id: example.my_trees
       adapter: local_file
       role: tree_points
       title: "My tree survey"
       crs: EPSG:4326
       licence: CC-BY-4.0
       attribution: "Example Council tree survey, CC BY 4.0"
       required: false
       params:
         paths: ["/path/to/my-trees.geojson"]
         version: "2026-12"
   ```
3. **In your profile,** list the id under `sources`, and turn the switch on:
   ```yaml
   pipeline:
     vegetation:
       species_from_land: true
   ```
4. **Check the result.** After the build, look at `species_from_land.recorded` in `$THREEDGEO_DATA_DIR/work/<aoi_id>/vegetation/<fingerprint>/vegetation_qa.json`. It has the number of points read and matched, and the names that the build didn't recognise.

A point must lie within the tree's crown, or within 1.5 m of its centre if the crown is smaller. Each tree takes one point at most, the nearest first, so a second point in the same crown isn't used for that tree. A point with no tree there adds none, because the LiDAR decides where trees are. For the trees that OpenStreetMap names, list the shipped source `osm.trees` instead of a file.

**A worked example** is Porirua: `aois/porirua.geojson` and `nz-porirua.yml`. It needed four descriptors and a profile, and nothing else.

## C. A new country or map zone

This is developer work. Read [ADR 0039](decisions/0039-region-profiles.md) on regions first, then [ADR 0042](decisions/0042-luxembourg-official-buildings.md) (Luxembourg) or [ADR 0065](decisions/0065-us-region-and-tucson.md) (United States) as an example. A country that uses UTM needs one region for each zone.

**1. The region profile,** `config/regions/<id>.yml`. Copy an existing one and set every field:

| Field | Value |
|---|---|
| `id` | The file name without `.yml` |
| `country` | Two-letter ISO code. It also chooses the models for signs and signals. |
| `horizontal_crs`, `horizontal_name` | The map projection: EPSG code and name |
| `vertical_crs`, `vertical_name` | The height system: EPSG code and name |
| `geoid_grid`, `geoid_sha256` | The geoid grid file in PROJ-data, and its checksum |
| `geoid_operation` | `proj` if PROJ can convert the two systems together with the grid, otherwise `compose` |
| `check_point`, `separation_range` | A point in the country, and the range that the geoid separation must fall in there. Measure it; don't guess. The build stops if it is outside. |
| `grid` | The tiling grid file from step 2 |
| `traffic_side` | `left` or `right`. Always set it: a missing value means `left`, with no warning. |

**2. The tiling grid,** `config/tiling/<country>-<projection>-quadtree.yml`. Copy one, then change `id`, `crs` and `tile_id_format`.

**3. The geoid source.** Add a `proj.<name>` entry to `defaults.yml`, unless one exists for the same grid. List it in your profile. Then run `pixi run fetch-geoid --region <id>` and `pixi run doctor`.

**4. Descriptors and a profile,** as in case B. If the national portal works like none of the existing adapters, it needs a new one in `three_dgeo_tiles/sources/`.

**5. A test** like `packages/core/tests/unit/test_br_region.py`, and an ADR that records what you checked.

**6. Check the heights** in the finished product against a published benchmark. An error of a few metres here is usually a mistake in the height system.

**7. Plants, if you know them.** A [land cover mapping and a species mix](EXTENDING.md#plants-from-land-cover) give the country's own trees to its forests. The build works without them.

## D. No LiDAR, or only some

Where there is no LiDAR, the pipeline models the site from three global datasets ([ADR 0097](decisions/0097-br-region-and-no-lidar-sites.md), [ADR 0153](decisions/0153-global-ground-and-height-datums.md)):
- **GEDTM30** (30 m) gives the ground.
- **The Meta/WRI canopy heights** (1 m) are added to that ground to make the surface and the trees.
- **Copernicus GLO-30** (30 m) shows where the water is, and how high.

**What to expect.** This is much less accurate than LiDAR.
- **Ground under forest** is usually too high, because the global models keep part of the canopy. Checked against LiDAR at ten forests, GEDTM30 was too high at eight, by up to 13.4 m (median, in the tall rainforest of Danum Valley). The RMSE was from 3.8 to 16.3 m ([the figures](METHODS.md#terrain-scored-against-lidar-ground)).
- **Open ground** is closer. At 13 sites the median error was from 5.0 m too low to 2.1 m too high, and the RMSE from 1.2 to 4.4 m.
- **Your QA report repeats these figures** under "Expected ground error". They come from other sites: they are what to expect, not a measurement of yours.
- **Ground under large buildings:** the global model takes part of a very large building for ground, so there is a mound under it. Since version 0.302.0 the build lowers the ground under buildings of 2,000 m² and more to fit the ground around them. Mounds under smaller buildings stay, but they are small.
- **Trees:** tall forest comes out too low.
- **Buildings:** a 30 m surface model can't show a building, so none of their heights or roof shapes is measured. They come from the building style pack, or are a standard 6 m block.
- **Labels:** `height_source` is `procedural` for an estimated building, and `model` for a height measured on the modelled data, such as a tree's. A user of the product can tell them from surveyed heights.

### A site with no LiDAR

Copy a shipped example: `de-emmendingen.yml` for a town, or `br-tapajos.yml` for forest. Both are in `config/sources/profiles/`.

1. **Three modelled sources** in `defaults.yml`, with the adapter `modelled_terrain`. They have the roles `dem`, `dsm` and `lidar`, and the `output` values `dtm`, `dsm` and `points`. Copy the three `model.tap_a03_g30_...` entries. Give them new titles and new ids (`model.<site>_g30_dtm`, `_dsm` and `_points`), and list the ids in your profile. Change `crs` to your region's projection in all three (`sources check` doesn't notice a wrong one), and `dsm_url` and `chm_url` to the tiles that hold your area. Leave the rest as it is: `vertical_crs` stays `EPSG:3855`, because GLO-30 and GEDTM30 both give EGM2008 heights, and one GEDTM30 file (`ground_url`) covers the world.
   - `dsm_url`: GLO-30 tiles are named by the latitude and longitude of their south-west corner, for example `Copernicus_DSM_COG_10_S04_00_W055_00_DEM`.
   - `chm_url`: canopy-height tiles are named by zoom-9 quadkey, for example `210110201.tif`. To get the name for a longitude and latitude:

     ```bash
     python3 -c "
     import math
     lon, lat = 7.8495, 48.1215
     x = int((lon + 180) / 360 * 512)
     y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 512)
     print(''.join(str((x >> i & 1) + 2 * (y >> i & 1)) for i in range(8, -1, -1)))"
     # 120221013
     ```

   **Pick an area that lies inside one tile of each kind,** with its margin (`halo_m`). Each source reads only one. `acquire` stops if the area is wholly outside a tile, but not if part of it is. That part then has no trees (canopy tile) or no water (GLO-30 tile).

   Keep the whole `attribution`: the licences of Copernicus, GEDTM30 and the canopy heights all require credit.

   `acquire` stops if the ground's median is more than 10 m above GLO-30's or more than 30 m below it. That usually means a wrong unit or height system.
2. **Imagery:** a cloud-free Sentinel-2 true-colour scene, with the adapter `url_cog`. Copy `copernicus.sentinel2_tci_21mys_20240714`, then change the `id`, `title`, `crs`, the year in `attribution`, and the URL. This lists the clearest scenes of a summer over an area (west, south, east, north). Each line gives the share of cloud in percent, the EPSG code for `crs`, and the URL:

   ```bash
   curl -s https://earth-search.aws.element84.com/v1/search -H 'Content-Type: application/json' -d '{
     "collections": ["sentinel-2-l2a"], "bbox": [7.846, 48.118, 7.856, 48.124],
     "datetime": "2025-05-01T00:00:00Z/2025-09-30T23:59:59Z", "limit": 5,
     "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}]}' |
     python3 -c 'import json, sys
   for f in json.load(sys.stdin)["features"]:
       p = f["properties"]
       print(p["eo:cloud_cover"], p.get("proj:epsg"), f["assets"]["visual"]["href"])'
   ```

   The cloud share is for the whole 110 km scene, so look at the picture over your own area before you choose.
3. **A region whose heights are EGM2008,** the height system of GEDTM30 and GLO-30: today `br-utm20`, `br-utm21` or `ch-utm32`. Elsewhere, add one as in case C.
4. **The profile,** with the Overture sources, `proj.egm2008` and these settings:
   ```yaml
   pipeline:
     prepare:
       ortho: {res_m: 2.0}                 # 10 m imagery needs no finer image
     buildings:
       unobserved: {mode: procedural}      # estimate buildings instead of leaving them out
   ```
   Without `mode: procedural`, many buildings are left out, and the rest get heights that are only noise in the surface model. `br-tapajos.yml` has further settings for closed forest.
5. **Build with `--style auto`,** in both `acquire` and `build` ([below](#choose-a-style)). Most buildings then get a typical height and roof for their region. With the default style they are all 6 m blocks.

**A worked example.** We tested these steps on the centre of Emmendingen, a small town in Germany: about 0.5 km² with 801 buildings. Both builds passed QA. The files are in the repository: `aois/emmendingen.geojson` and the profile `de-emmendingen.yml`.

| Style | Median building height | Buildings with a pitched roof |
|---|---|---|
| default | 6.0 m (all the same) | None |
| `--style auto` | 6.5 m (most between 3.5 and 12.6 m) | 507 |

![The same town twice. Left: the default style, where every building is a flat-roofed block of the same height, and bare ground bulges through the roof of a large hall. Right: with --style auto, buildings of different heights, many with pitched and tiled roofs](img/no-lidar-town.jpg)

*Left: the default style. Right: `--style auto`. Contains modified Copernicus Sentinel data (2025); ground from GEDTM30 (Ho and Hengl, 2026), CC BY 4.0; water levels produced using Copernicus WorldDEM-30 © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union and ESA, all rights reserved; canopy heights by Meta and World Resources Institute, CC BY 4.0; map data © OpenStreetMap contributors, Overture Maps Foundation.*

These are typical heights for the region, not the real height of any building. The picture was made before version 0.302.0. The ground that comes through the large hall's roof on the left is fixed since then.

### The earlier ground model

Before version 0.285.0, the ground was GLO-30 minus a share of the canopy height. Neither model is better everywhere: at the ten forests, the earlier one had the lower RMSE at six and GEDTM30 at four, and their mean RMSE is about the same (9.4 and 9.3 m). To use the earlier one, leave `ground_url` and `ground_expect` out of all three entries, or name the older `model.<site>_dtm`, `_dsm` and `_points` sources of a shipped site. Always take all three from the same model, so that the trees stand on the ground that is drawn. A build from an older `source_lock.json` keeps the ground it had.

### A site with LiDAR for part of the area

A profile may list one measured and one modelled source for each of `lidar`, `dem` and `dsm`. The measured source is used where it has data, and the modelled one fills the rest ([ADR 0145](decisions/0145-partial-lidar-mosaic.md)). `ch-basel-tripoint.yml` is the example: Swiss LiDAR on the Swiss side, modelled data in France and Germany.

1. List the modelled sources as above, and the measured ones beside them. (Basel still uses the earlier ground model outside Switzerland; this is under review.) If you list both kinds of `lidar`, list both kinds of `dem` too.
2. Lower the coverage that the measured sources must have:
   ```yaml
   overrides:
     swisstopo.swisssurface3d: {params: {min_coverage: 0.2}}
   ```
3. Fetch the geoid grids of both height systems. Basel needs `fetch-geoid --region ch-utm32` and `fetch-geoid --region ch`, and both `proj.` sources in the profile.

The two ground models are blended over 50 m where they meet. If they differ there by more than 5 m (the median), the build stops, because that usually means a wrong height system.

## Choose a style

Data gives the shapes. A style gives the look: wall and roof colours, windows, road surfaces and tree forms. Choose one with `--style`:

| Option | Result |
|---|---|
| None | `styles/default.json`, a neutral look for anywhere |
| `--style styles/canterbury.json` | A regional style. The folder also has `switzerland`, `luxembourg`, `sonoran`, `eastern-ontario` and `amazon`. |
| `--style auto` | Each building takes the building style pack for the place it stands in, found from OpenStreetMap boundaries ([ADR 0144](decisions/0144-style-auto.md)). Everything else is as in the default style. |
| `--style auto-naturalearth` | The same, with Natural Earth boundaries |
| `--style detailed` | The default style with street detail and `--style auto`. [detail.md](detail.md) explains it, and how to add the same detail to a regional style, the seasons and vehicles. |

**Give `--style auto` to `acquire` as well as `build`,** because it needs the boundary data:

```bash
pixi run 3dgeo-tiles acquire --style auto --aoi ... --profile ... --aoi-id ...
pixi run 3dgeo-tiles build --style auto --aoi ... --profile ... --aoi-id ... --output build/
```

If you have already run `acquire` without it, add only the boundaries:

```bash
pixi run 3dgeo-tiles acquire --only osm.boundaries --style auto --aoi ... --profile ... --aoi-id ...
```

On the Kaiapoi sample, all 51 buildings then take the `nzl-canterbury` pack.

**To make a style** from your own imagery, `style-calibrate` measures roof, road, tree and water colours and writes a draft. Run it after `acquire`:

```bash
pixi run 3dgeo-tiles style-calibrate --aoi my-area.geojson --aoi-id my-area \
    --id my-region --scope NZ --description "Trial style for my region" \
    --out styles/my-region.json
```

**Always give `--id` and `--out`.** Their defaults are the Canterbury style, so without them the command overwrites `styles/canterbury.json`. For building style packs, see [ADD-A-STYLE-PACK.md](ADD-A-STYLE-PACK.md).

## Check the result

**1. Read the last line of the build.**
- `published ... (QA pass); latest.json updated` means that the product passed.
- `QA blockers, latest.json not updated: ...` means that it did not. The product and its report are still written, but `serve build/<aoi_id>` goes on showing the previous product. To see the new one, serve its own folder.

**2. Read `qa/qa-report.md`** in the product folder. Any of these blocks a product:

| Check | Limit |
|---|---|
| Ground against LiDAR ground points within 1 m of it, RMSE | 0.15 m |
| The same, 95th percentile | 0.35 m |
| LiDAR ground points more than 1 m from the ground surface | 1% |
| Buildings over 30 m² with a measured roof shape (LoD2.2) | Fails below 70%; warns below 80% |
| Measured roofs against the surface model, median difference | 0.5 m (official 3D buildings: 1.0 m) |
| Height conversion, checked at the centre of the area | 0.15 m |
| Terrain area against your area | 0.5% |
| Roads that overlap each other or sink into the ground | None |
| 3D Tiles validator errors | None |
| Sources, licences and feature records | All present and matching |
| Time, memory, disk or file size | More than twice the budget |

- **The time, disk and product-size budgets** are 2 hours, 30 GB and 1.5 GB for 5.28 km², and grow with the area above that.
- **With any modelled source,** the first five checks are for information only, across the whole product. A pass then says little about accuracy.
- **What QA can't tell you:** heights are compared with the LiDAR they were made from, not with an independent survey.

**3. Look at it in the viewer.** Check that buildings sit on the ground, roads follow the terrain, and trees and houses are where the imagery shows them.

## When something goes wrong

| Message | What to do |
|---|---|
| `profile ... has no region:` | Add `region: <id>` to the profile. |
| `no geoid grid` | Run `pixi run fetch-geoid --region <id>`. |
| A required source is below its coverage | Your area runs past the edge of the survey. Shrink it, choose another survey, or see [case D](#d-no-lidar-or-only-some). |
| `AOI must be a single Polygon` | Save one polygon, not a multi-polygon. |
| The AOI doesn't match the lock | The AOI file or the `--aoi-id` has changed. Run `acquire` again with the same `--aoi-id`. |
| `--style auto needs the osm.boundaries source in the lock` | Run the `--only osm.boundaries` command in [Choose a style](#choose-a-style). |
| `lock has more than one observed source with role ...` | List one measured source for each role. Only `lidar`, `dem` and `dsm` may also have a modelled one. |
| `another run holds .../.lock` | Another command is working on the same `--aoi-id`. Wait for it to finish. |
