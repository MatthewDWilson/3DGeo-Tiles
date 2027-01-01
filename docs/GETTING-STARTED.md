# Getting started

This page takes you from a fresh clone to a 3D scene in your browser. You build a 200 m square of Kaiapoi, New Zealand, from the small set of real data that the tests use, so there is no source data to download. The build took 41 seconds on the development workstation.

Every command here was run at version 0.238.0, and the output is real. Long lines are shortened with `...`.

## What you need

- **Linux on x86-64.** The project is developed on Ubuntu 24.04, in WSL2 on Windows 11. The environment is locked for `linux-64` only, and the roof reconstruction tool, roofer, is installed as an x86-64 Linux binary.
- **[pixi](https://pixi.sh) 0.86 or later.** It installs everything else: Python 3.12, GDAL, PDAL, PROJ and Node 22.
- **Disk:** about 2.3 GB for the environment and tools.
- **Internet access** for the installation, and in the browser that shows the viewer, which loads CesiumJS from `cdn.jsdelivr.net`.

No API keys are needed.

## 1. Install

```bash
git clone https://github.com/MatthewDWilson/3DGeo-Tiles.git
cd 3DGeo-Tiles
pixi install                       # Python, GDAL, PDAL, PROJ, Node
pixi run node-install              # 3D Tiles validator and glTF Transform
pixi run install-roofer            # roof reconstruction from LiDAR
pixi run fetch-geoid --region nz   # New Zealand's geoid grid
```

The geoid grid converts heights above sea level to the ellipsoidal heights that 3D Tiles use. Each region has its own, so fetch it once for every region you build in.

Data goes to `~/3dgeo-data`, outside the repository. To keep it elsewhere, set `THREEDGEO_DATA_DIR` in your shell before you run anything.

Check the installation:

```bash
pixi run doctor
```

```text
[OK     ] python           3.12.16; three_dgeo_tiles 0.238.0
[OK     ] gdal             GDAL 3.13.3; drivers GTiff/COG/Parquet/WEBP/GPKG/JPEG; codecs LERC/WEBP/JPEG
[OK     ] pdal             PDAL 2.10.2; python-pdal 3.5.5
[OK     ] proj             PROJ 9.9.0; pyproj 3.8.0; network off
[OK     ] geoid            nz_linz_nzgeoid2016.tif in ~/3dgeo-data/proj; h-H at the nz check point = 12.168 m
[OK     ] node             node v22.23.5
[OK     ] node-tools       3d-tiles-validator@0.6.1, @gltf-transform/cli@4.5.1
[OK     ] docker           Docker Engine 29.10.1
[OK     ] roofer           ~/src/3DGeo-Tiles/tools/bin/roofer: roofer 1.1.0-beta.2 (4c7e18312c4eb90ad31be1b8e523726ba646b333)
[WARN   ] citymodel-tools  optional, for --citymodel: citygml-tools, cjval, val3dity not installed (scripts/install_citymodel_tools.sh)
...
13 checks: 0 failed, 0 pending (later milestone).
```

`geoid` and `roofer` must be `OK` before you build. Docker is optional: builds don't use it, so you can ignore a `docker` message. The `citymodel-tools` warning matters only if you want the CityJSON output ([CITYMODEL.md](CITYMODEL.md)).

## 2. Get the sample data ready

Copy the sample files into the data folder, where the sample's source profile looks for them:

```bash
cp -r packages/core/tests/fixtures/kaiapoi_small "${THREEDGEO_DATA_DIR:-$HOME/3dgeo-data}/"
```

Then lock the sources:

```bash
pixi run 3dgeo-tiles acquire \
    --aoi packages/core/tests/fixtures/kaiapoi_small/window.geojson \
    --profile docs/examples/kaiapoi-small.yml
```

```text
[info     ] resolved                       assets=1 coverage=None source=opentopography.nz20_cant2
[info     ] resolved                       assets=1 coverage=None source=linz.elevation.dem_1m
...
~/3dgeo-data/work/kaiapoi-small/resolve/source_lock.json
~/3dgeo-data/work/kaiapoi-small/resolve/coverage.md
0 downloads
```

- **The AOI** (area of interest) is a polygon in longitude and latitude. It says what to build.
- **The source profile** says which data to use: LiDAR, elevation models, aerial imagery, and Overture Maps buildings, roads and water. For a real site, `acquire` downloads them. This profile, [`docs/examples/kaiapoi-small.yml`](examples/kaiapoi-small.yml), points each source at a local file instead.
- **The source lock** records the exact version and checksum of every file, so that a build can be repeated.

## 3. Build

```bash
pixi run 3dgeo-tiles build \
    --aoi packages/core/tests/fixtures/kaiapoi_small/window.geojson \
    --profile docs/examples/kaiapoi-small.yml \
    --output build/
```

```text
[info     ] stage start                    fp=d611b89092fe336b resumed=False stage=prepare
[info     ] stage done                     fp=d611b89092fe336b seconds=2.4 stage=prepare
...
[info     ] buildings done                 base_gap_over_0_3m=0 base_gap_p95_m=-0.1 buildings=51 lod22_share_over_min_area=0.9762 ...
[info     ] vegetation done                canopy_patch_area_m2=33.0 canopy_patches=3 ... trees=291
...
published build/kaiapoi-small/2209d705b305699d (QA pass); latest.json updated
```

The build runs in stages: it prepares the data, makes each layer (terrain, roads, water, buildings, trees), then writes the tiles and checks them. The last line gives the product folder. Its name, `2209d705b305699d` here, is a fingerprint of the inputs, the settings and the code version, so yours will differ if any of those do.

**Run the same command again** and it finishes in about 5 seconds, because stages whose inputs haven't changed are reused:

```text
...
tiles      2209d705b305699d  up to date  ~/3dgeo-data/work/kaiapoi-small/tiles/2209d705b305699d
published build/kaiapoi-small/2209d705b305699d (QA pass); latest.json updated
```

## 4. Look at it

```bash
pixi run 3dgeo-tiles serve build/kaiapoi-small
```

Open <http://127.0.0.1:8080/>. In WSL2, a browser on Windows can open the same address. If port 8080 is taken, add `--port 8090` or another free port. Ctrl-C stops the server.

![The sample product in the viewer: houses, trees and a road in Kaiapoi, with the layer list on the left](img/getting-started-viewer.jpg)

- Click a building, tree or road to list its properties: where its height came from, how it was made, and which source it belongs to.
- The checkboxes on the left turn layers on and off.
- The [viewer's own page](../viewer/README.md) has the rest: options in the web address, viewpoints for your own site, and how to measure the speed.
- The *Season* slider is inactive here. It needs a product built with `--season time-slider` ([seasons.md](seasons.md)).

The square is small, so the ground stops at its edge. The roofs and heights come from LiDAR. The windows and wall colours are generated by the style, and so are most of the roof colours here.

## 5. Check the result

**The QA report** is in the product folder, at `qa/qa-report.md`. It starts with the verdict, then lists each check with its value and limit:

```text
- **Status: PASS**
- Product `2209d705b305699d`, 3dgeo-tiles 0.238.0, schema `three_dgeo_tiles@1.4.0`, style `default@1.17.0`
- Validator: 0 errors, 0 warnings, 5 infos
...
| Share of buildings > 30 m² with LoD2.2 | 0.9762 | >= 0.8 | pass | §6.6 |
| Median |LoD2.2 roof − DSM|, reconstructed roofs (m) | 0.0524 | <= 0.5 | pass | §6.6 |
```

LoD2.2 means a building with its real roof shape. Of the 51 buildings in the sample, 48 have one, and the other three are plain blocks at their measured height.

**The feature table,** `metadata/features.parquet`, has one row for every building, tree, road and water body. It opens in QGIS, or in Python:

```bash
pixi run python - <<'EOF'
import json
import geopandas as gpd

product = json.load(open("build/kaiapoi-small/latest.json"))["product"]
f = gpd.read_parquet(f"build/kaiapoi-small/{product}/metadata/features.parquet")
buildings = f[f.feature_type == "building"]
print(buildings[["height_m", "height_source", "lod"]].head(3))
EOF
```

```text
   height_m     height_source     lod
0     7.690      lidar_roofer  LoD2.2
1     2.374  lidar_percentile    LoD1
2     7.458      lidar_roofer  LoD2.2
```

`metadata/FIELDS.md`, beside the table, describes the columns.

## Where things are

| Path | What it holds |
|---|---|
| `build/<aoi_id>/<fingerprint>/` | A finished product. It is never changed after it is published. |
| `build/<aoi_id>/latest.json` | The name of the newest product. `serve` reads it. |
| `~/3dgeo-data/sources/` | Downloaded source data, kept for later builds. The sample adds nothing here. |
| `~/3dgeo-data/work/<aoi_id>/` | The source lock and each stage's results |

To remove the sample, delete `build/kaiapoi-small`, `~/3dgeo-data/work/kaiapoi-small` and `~/3dgeo-data/kaiapoi_small`.

## Next steps

- **A whole town:** the [README](../README.md) has the commands for the first full site, all of Kaiapoi. That one downloads its sources.
- **Your own area:** [ADD-A-LOCATION.md](ADD-A-LOCATION.md).
- **More detail:** [detail.md](detail.md) shows how to turn on street detail, the seasons and vehicles.
- **How it works:** [METHODS.md](METHODS.md) describes every stage.

## If something goes wrong

| Message | What to do |
|---|---|
| `doctor`: `no geoid grid in ~/3dgeo-data/proj` | Run `pixi run fetch-geoid --region nz`. |
| `doctor`: `roofer ... not installed` | Run `pixi run install-roofer`. |
| `acquire`: `.../kaiapoi_small/lidar.laz does not exist` | The sample files aren't in the data folder. Repeat the copy in step 2. If you set `THREEDGEO_DATA_DIR` only in `.env`, your shell doesn't see it, so copy to that folder by name. |
| The viewer page is blank | The browser can't reach `cdn.jsdelivr.net`, or WebGL is off. |
