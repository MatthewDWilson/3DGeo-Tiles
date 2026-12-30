# Architecture

This page explains how the pipeline is put together, for anyone who is going to change it. For the method inside each stage, see [METHODS.md](METHODS.md). For what comes out, see [PRODUCTS.md](PRODUCTS.md). For why things are as they are, see the [decision records](decisions/README.md).

## In brief

```text
AOI + source profile ──acquire──▶ source lock + cached files
                                        │
             style + settings ──────────┤
                                        ▼
                                 build: 14 stages ──▶ QA ──▶ product, latest.json
```

Four ideas explain most of the code:

1. **The lock fixes the inputs.** `acquire` finds the current version of each source, downloads it and records versions and checksums in `source_lock.json`. `build` reads only what the lock names. It checks each file's checksum before using it.
2. **A stage is a function of its inputs.** The same inputs give the same files. No stage writes times or other run-dependent values into tile content.
3. **Every stage has a fingerprint,** a hash of its inputs. If a result with that fingerprint exists, the stage doesn't run again.
4. **A product is published only if it passes QA.** Otherwise `latest.json` stays on the previous one.

## Where the code is

Everything below is in `packages/core/src/three_dgeo_tiles/`, unless it says otherwise.

| Path | Purpose |
|---|---|
| `cli.py` | The commands |
| `sources/` | Finding and downloading data. One adapter for each kind of service, plus `config.py` (descriptors and profiles), `registry.py` (the list of adapters) and `lock.py` |
| `pipeline/runner.py` | Fingerprints, caching, and running stages and steps |
| `pipeline/build.py` | The list of stages, and the settings of a build |
| `prepare/`, `features/`, `context/` | Stages that prepare data for the others |
| `terrain/`, `transport/`, `water/`, `buildings/`, `vegetation/`, `barriers/`, `furniture/`, `groundcover/` | Stages that make a layer. The stage itself is in `stage.py` of each. |
| `citymodel/` | The optional CityJSON and CityGML export |
| `tiles/` | The tiling grid, tilesets, and the stage that assembles the product |
| `gltf/` | Writing and reading GLB files, and the metadata schema |
| `qa/`, `validator.py`, `publish.py` | The QA report, the 3D Tiles validator, and publishing |
| `style.py`, `stylecal/` | Style profiles and their seeds; `style-calibrate` |
| `crs.py` | Regions, coordinate systems and heights |
| `layout.py`, `street_width.py`, `surfaces.py`, `companion.py` | Shared by several stages: street surfaces and widths, ground sampling, the feature table's fields |
| `jobs.py`, `api/` | One request in, one product out; and the web service around it |
| `packages/eddie-plugin/` | The EDDIE plugin, which calls `jobs.py` |
| `viewer/` | The web viewer that `serve` shows |
| `config/` | Pipeline settings, sources, profiles, regions and tiling grids |
| `styles/` | Style profiles |

Only `api/` and the plugin may import FastAPI, Flask, Celery or EDDIE.

## The stages

They run in this order, in one process. Work inside a stage is shared among `runtime.workers` processes.

| Stage | Makes | Reads |
|---|---|---|
| `prepare` | Rasters and LiDAR for the area, in the region's coordinate systems | The lock |
| `features` | Map features, cut to the area | The lock |
| `terrain` | Ground meshes with imagery, and measured street widths | prepare, features |
| `transport` | Roads, rail and bridges | prepare, features, terrain |
| `water` | Water surfaces and dry beds | prepare, features, terrain |
| `context` | Labels for neighbourhoods and land. Not a layer | prepare, features, terrain, transport, water |
| `landcover` | A map of the land, for choosing plants, if the settings ask. Not a layer | prepare, and the lock |
| `buildings` | Buildings | prepare, features, terrain, context |
| `vegetation` | Trees and canopy | All of the above; `landcover` only when it is on |
| `barriers` | Fences, hedges and walls | prepare, features, terrain |
| `furniture` | Street furniture, if the style asks | prepare, features, terrain, and parking bays from transport |
| `groundcover` | Grass tufts, if the style asks | prepare, features, terrain |
| `citymodel` | CityJSON and CityGML, if asked | terrain, buildings, water |
| `tiles` | The root tileset, feature table, credits and manifest | Every layer, and citymodel |

An optional stage always runs. When it is off, it writes nothing.

`build --until <stage>` stops after a stage. The table's order is set in `default_pipeline()` in `pipeline/build.py`, and each stage's inputs are its `upstream` attribute.

**Stages meet on the ground.** Roads, buildings and trees are placed on the terrain mesh that is drawn, not only on the ground model, so that they neither float nor sink. That is why almost everything depends on `terrain`.

## Fingerprints and caching

A stage's fingerprint is the sha256 of these inputs (`fingerprint_inputs` in `pipeline/runner.py`):

| Input | Detail |
|---|---|
| Stage name and `algorithm_version` | |
| Fingerprints of its upstream stages | An `optional_upstream` stage counts only when it wrote a layer |
| Lock entries for its `lock_roles` | Without the retrieval time and the file's place in the cache |
| Its section of the pipeline settings | Including the profile's `pipeline:` overrides |
| The area, the halo and the tiling grid | |
| The style | The whole profile, or only the stage's `style_sections`. Terrain uses only `ground`, so that most style changes don't rebuild it. |
| Side tables that it reads from another stage | By content |
| `extra_fingerprint` | Whatever else the stage says matters, such as the version of an opt-in feature |
| Encoding, metadata schema and 3D Tiles version | Only for stages that write those files. The 3D Tiles version counts only when it isn't the default. |
| Software version and git commit | Only for `tiles`, which writes them into the product ([ADR 0150](decisions/0150-v1-output-fields.md)) |

**The code itself is not hashed.** If you change what a stage produces, you must raise its `algorithm_version`. If you don't, old results will be reused as if they were new.

For a feature that is off by default, give it a version of its own and add that in `extra_fingerprint` only when the feature is on. Products that don't use it then keep their fingerprints and don't rebuild ([ADR 0054](decisions/0054-citymodel-stage.md)).

**What a change rebuilds**

| You change | What runs again |
|---|---|
| The area, or data that `prepare` or `features` reads | That stage, and all that depends on it |
| A setting in `config/pipeline.yml` | The stage with that section, and all that depends on it |
| Any part of the style, including its version | transport, water, buildings, vegetation and tiles, and through them context and citymodel |
| The style's version | Also barriers, furniture and groundcover, because their random choices depend on it. Before 0.243.0 they wrongly kept their old results. Terrain is kept. |
| The style's `ground` section | Also terrain, and so everything after it |
| The style's `barrier`, `furniture` or `groundcover` section | Also that stage |
| The style's `road` section | Also barriers, furniture and groundcover; and terrain, where street widths are measured |
| Only the software version or commit | tiles |

### Where results are kept

```text
$THREEDGEO_DATA_DIR/                      default ~/3dgeo-data
  sources/                                downloads, shared by all areas
  proj/                                   geoid grids
  work/<aoi_id>/
    resolve/source_lock.json
    <stage>/<first 16 digits>/            a finished result, with _stage.json
    <stage>/.partial-<first 16 digits>/   a result in progress
    <stage>/.lock
```

- `_stage.json` lists the exact inputs behind the fingerprint. To find out why a stage ran again, compare `inputs` in the old and new files.
- A stage works in the `.partial-` folder, which is renamed when it finishes. Its work is divided into steps, and each finished step is recorded, so a build that was killed carries on from there.
- Two builds of the same area can't run the same stage at once. The second one stops with an error; it doesn't wait.

## Making the same thing twice

**Generated choices** such as wall colours and tree forms are random but repeatable. The seed for a feature is:

```text
first 16 hex digits of sha256("<feature_id>|<style id>@<style version>|<global_seed>")
```

It feeds NumPy's PCG64 generator (`Style.seed` in `style.py`). It follows that:
- the same feature looks the same in every build with the same style;
- **a new style version draws every choice again,** even if nothing else in the style changed.

When you add a new random choice, **give it a stream of its own**: add a suffix to the feature id, as in `<feature_id>/pack-door`. If you take another number from an existing stream, every choice after it changes.

A few things don't use the style seed. Hedge leaf cards, and the choice between detailed tree models, are seeded from the feature id alone. Textures and generated models use fixed seeds.

**In stage code:** sort before writing, never write the time or an absolute path into content, and don't let the number of workers affect the result.

## Coordinates

- Stages work in the region's map projection and height system, which come from the lock. In New Zealand these are NZTM2000 and NZVD2016.
- Tiles use local metres about the *anchor*, the centre of the area. A transform in each layer's root places them on the globe, with ellipsoidal height from the region's geoid grid.
- Convert with the functions in `crs.py`. Some have `nztm` in their names for historical reasons, but they use the build's region.

## Quality checks and publishing

After `tiles`, `publish.py`:
1. assembles the product in a `.staging-` folder;
2. runs the 3D Tiles validator and writes the QA report;
3. renames the folder to its fingerprint;
4. updates `latest.json`, if nothing blocks the product.

[ADD-A-LOCATION.md](ADD-A-LOCATION.md#check-the-result) explains how to read the report.

## The service and the plugin

`jobs.run_build` takes one request, with an area, a profile and a style, and returns one published product. The web service in `api/` ([API.md](API.md)) and the EDDIE plugin both call it, so a build is the same whichever way it starts. A request names its profile and style by id, never by path.

## Tests

| Command | What it runs |
|---|---|
| `pixi run lint` | Style, format and types |
| `pixi run test` | Unit tests, on made-up data |
| `pixi run test-integration` | Builds of the small Kaiapoi sample |
| `pixi run test-viewer` | The viewer, in a headless browser |
| `pixi run test-network` | Tests that use the network. Never run in CI |

## Changing a stage: a checklist

- [ ] If the output changes, raise `algorithm_version`. For an option that is off by default, raise its own version.
- [ ] New settings go in the stage's section of `config/pipeline.yml`. If the stage starts to read a new kind of source, add its role to `lock_roles`. For a new style section, add it to `style_sections`, if the stage has that attribute.
- [ ] New random choices have their own stream.
- [ ] New columns are described in `companion.py`. A change to the output contract (plan §5.4 to §5.6) needs the owner's approval.
- [ ] Tests come with the code, and a decision worth explaining gets an ADR.
- [ ] Building twice gives the same files.
