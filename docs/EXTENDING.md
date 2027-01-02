# Extend 3DGeo-Tiles

This guide is for adding to the project: a data source, a region, a building style pack, the plants for a kind of land, a tree, a small plant or a piece of street furniture. To build a site with what is already here, see [ADD-A-LOCATION.md](ADD-A-LOCATION.md).

| To add | You need | Effort |
|---|---|---|
| [A data source that an existing adapter can read](#a-data-source) | YAML | Under an hour |
| [A data source with a new adapter](#a-new-adapter) | Python | A day or more |
| A region | YAML and a test. See [ADD-A-LOCATION.md, case C](ADD-A-LOCATION.md#c-a-new-country-or-map-zone) | A day |
| A building style pack | JSON and research. See [ADD-A-STYLE-PACK.md](ADD-A-STYLE-PACK.md) | An hour to several days |
| [A land cover mapping](#a-land-cover-mapping) | YAML and the source's class list | An hour or two |
| [A species mix for a region](#a-species-mix) | YAML and knowledge of the plants | Hours |
| [A tree species, without a new model](#a-tree-species-without-a-new-model) | JSON | Under an hour |
| [A tree model](#a-tree-model) | EZ-Tree settings, or Python | Hours. A maintainer finishes some of it |
| [A small plant](#a-small-plant) | Python and JSON | Hours |
| [Street furniture](#street-furniture) | Python and JSON | Hours |

## Before you start

[CONTRIBUTING.md](../CONTRIBUTING.md) covers what every change needs: the checks to run, the rules, licences and versions. Two of them matter most here:

- **Photographs** must be CC0, CC BY or public domain, with their author and source recorded.
- **The trees, furniture and building styles are libraries with versions of their own.** If you change one, update its `VERSION`, its `CHANGELOG.md` and then its `library.lock`. A test fails if the lock doesn't match.

In the paths below, `core/` stands for `packages/core/src/three_dgeo_tiles/`.

## A data source

If one of the existing adapters can read the service, you need no code:

1. Add a descriptor to `config/sources/defaults.yml`. [ADD-A-LOCATION.md](ADD-A-LOCATION.md#b-a-new-area-in-a-supported-region) explains the fields, and [METHODS.md](METHODS.md#1-sources-resolution-and-the-source-lock) describes the adapters.
2. List its `id` in a source profile.
3. Run `sources check` with that profile on a small area.

### A new adapter

Example to read: `core/sources/overpass.py`, with its test `test_sources_overpass.py`.

1. **Try the service by hand first.** Check the addresses, licence, coverage and file format. Record what you find in an ADR.
2. **Write the adapter** in `core/sources/<adapter>.py`, as a class with two methods:
   - `resolve(desc, ctx)` finds the current version and the files for the area, and how much of the area they cover. If that is less than `min_coverage`, raise `CoverageError`. Download no data here.
   - `acquire(entry, desc, ctx)` downloads what the lock entry names, and records each file's path, size and sha256. It must not look for a newer version. Running it twice must download nothing the second time.
3. **Register it:** the name in `AdapterName` in `core/sources/config.py`, and the class in `ADAPTERS` in `core/sources/registry.py`.
4. **For a new kind of data,** add a role:
   - to `Role` in `core/sources/config.py`;
   - to `lock_roles` of the stage that reads it, so that new data rebuilds the stage;
   - to `LAYER_SOURCES` in `core/tiles/stage.py`. **Without this, the source is missing from the product's credits.**
5. **Write the schemas again:**
   ```bash
   pixi run python scripts/gen_source_schemas.py
   ```
6. **Add a descriptor,** with `required: false` if a build can do without it.
7. **Write tests** in `packages/core/tests/unit/test_sources_<name>.py`, with the network replaced by `respx`. Cover `resolve`, `acquire`, a second `acquire` that downloads nothing, and an area with too little coverage. Mark a test that uses the real service with `@pytest.mark.network`.

**Keys:** if the service needs one, name its environment variable under `credential` in the descriptor. A key must never be in a URL that is saved, in the lock, or in a log.

## Plants from land cover

With `vegetation.species_from_land: true`, a build chooses tree species by the land they stand on, and plants low plants on scrub, wetland and beside fresh water ([ADR 0151](decisions/0151-plants-from-land-cover.md)). It is off by default while it is tested. Two kinds of YAML file drive it, and neither needs code:

- **a mapping** says what each class of a land cover source means;
- **a species mix** says which plants grow on that land in one region.

### A land cover mapping

**What works today:** a build reads two global sources, ESA WorldCover and the Copernicus forest type. A mapping for a national source can be written, checked and merged now, but no build uses it yet. Reading national sources comes with a later step of ADR 0151.

1. **Check the licence** of the source first. The [country pages](reference/countries.md) list national land cover for many countries.
2. **Find the class list** in the provider's own documentation: the codes, the names and what each class means.
3. **Write the file** `core/landcover/mappings/<source id>.yml`. Its name must be the `source_id` inside it. Copy `usgs.nlcd_2021.yml` or `nrcan.land_cover_2020.yml`:
   ```yaml
   source_id: xx.land_cover_2023        # <provider>.<dataset>
   source_version: Land Cover 2023
   author: your name
   date: '2026-12-31'
   status: draft
   nodata: 0                            # the raster's code for "no data", if it has one
   classes:
     1: {name: Native broadleaf forest, land: forest, origin: native, leaf_type: broadleaf}
     2: {name: Pine plantation, land: forest, origin: planted, leaf_type: needleleaf, leaf_habit: evergreen}
     3: {name: Pasture, land: grassland, origin: planted}
     4: {name: Unclassified}
   ```
4. **Set only what the class's definition says.** Leave out the rest: a property that is left out is unknown, and a later source can fill it. A wrong value can't be corrected that way.

   | Property | Values | Take care |
   |---|---|---|
   | `land` | `built`, `forest`, `scrub`, `grassland`, `cropland`, `orchard`, `wetland`, `mangrove`, `bare`, `water` | Snow and ice are `bare` |
   | `origin` | `native`, `planted` | Only a local source can say this. It tells native forest from plantations, and native grassland from pasture |
   | `leaf_type` | `needleleaf`, `broadleaf`, `mixed` | |
   | `leaf_habit` | `evergreen`, `deciduous`, `mixed` | "Needleleaf" doesn't mean evergreen: larch loses its needles |

5. **Explain your choices** in comments at the top: where the class list came from, the date you read it, and anything you weren't sure of.
6. **Check the file against the data.** Save this as `check_mapping.py`. It lists every code in a raster that your file doesn't cover. It is for rasters with whole-number codes from 0 upwards:
   ```python
   import sys
   from pathlib import Path

   import numpy as np
   import rasterio

   from three_dgeo_tiles.landcover import mapping

   m = mapping.load(Path(sys.argv[1]))
   counts = np.zeros(65536, dtype=np.int64)
   with rasterio.open(sys.argv[2]) as src:
       print("no-data value in the raster:", src.nodata, "- in the mapping:", m.nodata)
       for _, window in src.block_windows(1):
           counts += np.bincount(src.read(1, window=window).ravel(), minlength=65536)
   for value in np.flatnonzero(counts):
       if value != m.nodata:
           name = m.classes[value].name if value in m.classes else "NOT IN THE MAPPING"
           print(value, counts[value], name)
   ```
   ```bash
   pixi run python check_mapping.py packages/core/src/three_dgeo_tiles/landcover/mappings/<source id>.yml <raster>
   ```
7. **Run the tests** `test_landcover_mappings.py` and `test_landcover.py`.

**Draft and reviewed:** send it in with `status: draft`. A maintainer changes that to `reviewed` after checking it against the class definitions. Builds read only reviewed files, unless `landcover.drafts` is `true` in the pipeline settings. The same goes for the species mixes below.

### A species mix

The shipped mixes cover all 14 of the world's biomes, and all of them are estimates. A mix for your country or ecoregion replaces them there, and builds use it as soon as it is merged as `reviewed`.

1. **Choose the area.** A build looks for the ecoregion's file first, then the country's, then the biome's. Within a file, a row that fits better wins. If no row fits the land, the next file is tried, so a file may hold only the rows you know about.

   | Area | File name in `core/vegetation/mixes/` |
   |---|---|
   | An ecoregion of [RESOLVE 2017](https://doi.org/10.1093/biosci/bix014) | `ecoregion-<number>.yml` |
   | A country | `country-<two-letter code>.yml` |
   | A biome | `biome-<two digits>.yml` |

   To find your ecoregion's number, build a small area with the switch on. `landcover_qa.json` gives it as `eco_id`.
2. **Write the rows.** Copy a shipped file. Each row has:
   - `land`: one value or a list, from the table above;
   - `origin`: `native` (the default) or `planted`. Land of unknown origin takes the native row;
   - `leaf_type`: optional, for forest;
   - `trees`: genera or species with weights. Each name must be in `taxa.json`;
   - `low`: small plants with shares that add up to 1. Use the names in the library's `models.json`, without the flowering versions. The wetland row also serves the edges of rivers and ponds. [METHODS section 16](METHODS.md#plants-chosen-by-the-land-map) says where they are planted, and where not;
   - `evidence`: a citation, or `estimate`.
3. **Cover the common shapes.** A tree gets only species whose form matches its shape. Give each row at least one round broadleaf and one conifer, or say in `shapes_missing` why there is none, such as `{conifer: "no native conifers"}`. The test checks this.

   **Don't add a rare species only to fill a shape.** If it is the row's only species of that shape, it gets every tree of that shape, however low its weight. In a test at Tapajós in the Amazon, *Podocarpus* had a weight of 2% and became 36% of all trees. With `shapes_missing`, those trees keep the general choice instead.
4. **Run the test** `test_mixes.py`.
5. **Build a small area** with a profile that lists `esa.worldcover_2021`, `copernicus.cgls_lc100_forest_type_2019` and `resolve.ecoregions_2017`, and has this block:
   ```yaml
   pipeline:
     vegetation:
       species_from_land: true
   ```
   In the vegetation stage's `vegetation_qa.json`, `species_from_land` shows which mixes were used and for how many trees. `no_shape_match` counts the trees that a mix had no matching shape for. If it is high, add species of the missing shape.

   In the ground cover stage's `groundcover_qa.json`, `from_land` shows the mix used for each kind of land. `unknown_models` lists the low plants that the stage couldn't place: names that are not tuft models in the library (shrubs, for example, which the stage doesn't place yet). `forest_off_canopy` counts the forest plants left out because no tree stands near them.

The stage files are under `$THREEDGEO_DATA_DIR/work/<aoi_id>/`, in `landcover/`, `vegetation/` and `groundcover/`.

## A tree species, without a new model

Most species need no model of their own. A name that comes from map data or a tree list is matched in this order:
1. a rule for the cultivar;
2. a model made for that species;
3. a rule for the species;
4. a model made for the genus, or for another species of it with the right form;
5. the genus's general form.

To improve the match for a species, edit `core/vegetation/library/taxa.json`:
- `genera` gives each genus its `form`, and its `leaf`: `E` for evergreen, `D` for deciduous, `-` for unknown.
- `species` does the same for a species that differs from its genus.
- `genus_fixes` and `species_fixes` correct spellings and old names.

Raise the `version` in that file. Then update the library's version, changelog and lock. The lock step is under [Lock the library](#lock-the-library). The test is `test_taxa.py`.

## A tree model

There are two ways to make one:

| | EZ-Tree | Python |
|---|---|---|
| **Good for** | Ordinary broadleaves and conifers | Palms, grasses, cacti, and unusual shapes |
| **You write** | A settings file | A function that builds the mesh |
| **Examples** | `scripts/spike_instancing/presets/` | `core/vegetation/nz_models.py` |

**Triangle limits:** 20,000 for a large or medium tree, 12,000 for a small one, and 8,000 for a shrub or palm.

### With EZ-Tree

1. **Write the settings** in `scripts/spike_instancing/presets/<name>.json`. The file holds only what differs from one of EZ-Tree's own presets. Names are usually `<genus>_medium` and `<genus>_small`. Say in `_note` what the shape is based on.
2. **Export it.** The usual seed is 12345.
   ```bash
   pixi run npm ci --prefix scripts/spike_instancing     # once
   pixi run node scripts/spike_instancing/eztree_export.mjs <models-dir> 12345 \
       "Oak Medium=scripts/spike_instancing/presets/<name>.json:<name>"
   ```
   It writes `<name>.json` and its `.bin` files into `<models-dir>`.
3. **Textures, only if no existing one fits.** Add the leaf or bark photograph to `texture_sources.json` in the same folder, with its source page, licence, author and checksum. The file it makes is `leaf_<key>.png` or `bark_<key>.png`, where `<key>` is the `leaf` or `bark` value in `models.json`. Then make the textures folder:
   ```bash
   pixi run python scripts/spike_instancing/make_textures.py <textures-dir>
   ```
   The first run downloads every photograph in the list, about 300, at one a second, into `$THREEDGEO_DATA_DIR/sources/textures/`. Don't copy a PNG into the folder by hand: the build refuses a file that isn't in the folder's `textures.json`.
4. **Check how it looks.** No test covers these two, so reviewers do:
   - leaf cards are at most 50% larger than the real leaves, measured from the ruler on the herbarium sheet;
   - seen from the side, the crown covers at least 85% of its outline, or 78% for a species whose crown is known to be open.
5. **Describe the model** as below.

### In Python

1. **Write a function** that returns a `Model`, in one of the `core/vegetation/*_models.py` files, and add it to that file's `MODELS`.
2. **Register it** in `FORM_MODULES` in `core/vegetation/instancing.py`.
3. **Make it the same on every computer.** Use a fixed seed and the functions in `core/vegetation/vecmath.py`. Avoid `np.linalg.norm` and matrix products, whose last digits differ between processors.
4. **Describe the model** as below, and add a test file like `test_nz_models.py`.

### Describe the model

All three files are in `core/vegetation/library/`. The easiest way is to copy the entries of a similar model.

- **`models.json`** says how the model is used: `source` (`exported` for EZ-Tree, `generated` for Python), its `leaf` and `bark`, the `species` it is for, its `height_m` range, and `by_shape`. With `by_shape: false`, it is drawn only for its species, never as a general tree.
- **`catalogue.json`** says what it is: the plant's names (the scientific name is required; see the library's `README.md`), genus, family, form, size, regions, licence, references and the textures it uses. **Put the entry inside `models`,** or the checks will not see it. Here `source` is `ez-tree` or `generator`.
- **`taxa.json`** needs the genus, if it is new.
- **`reference_licences.json`** needs the licence of each new reference (ADR 0158). Cite sources under CC BY (any version, ported ones included), CC0 or in the public domain. A Wikipedia page may be cited only beside one of those, never alone. With no open source, record the reason under `judgements`. `test_reference_licences.py` checks it.

For autumn colour, blossom or fruit, add a profile to `core/vegetation/phenology_profiles.json`.

### Lock the library

```bash
pixi run python scripts/library_build.py --models-dir <models-dir> --textures-dir <textures-dir> --update-lock
```

**This needs every exported model and texture in the library, not only yours.** Download them as described in [seasons.md](seasons.md#get-the-tree-models), then:
- **your model:** copy its `.json` and `.bin` files into the download's `models` folder, and give that folder as `<models-dir>`;
- **no new texture:** give the download's `textures` folder as `<textures-dir>`;
- **a new texture:** give the folder that `make_textures.py` made.

The command takes about half a minute. It prints `0 errors` when all is well; a warning about triangles means that a model is near its limit. `--out <dir>` keeps the built library, for the gallery; without it, the command uses a temporary folder.

**In your pull request,** attach your exported model files, because they aren't kept in this repository. A maintainer adds them to the next [3DGeo-Flora](https://github.com/MatthewDWilson/3DGeo-Flora) release.

Then run the tests `test_tree_library.py`, `test_taxa.py` and `test_instancing.py`, and look at the tree in the [vegetation gallery](catalogue/vegetation-gallery.md).

## A small plant

**Say what kind of plant it is.** In `models.json`, give it `"kind"`: `shrub`, `grass` or `groundcover`. Without one it counts as a tree, and trees could then be drawn as your plant. If a city's tree records should be drawn as it, also add its species or genus to `plants` in `taxa.json`. The name must be in the model's own `species` list too, or the library check fails. Don't do that for a genus that is often a street tree, such as *Pittosporum* ([ADR 0132](decisions/0132-grass-tufts.md), amendment).

Small plants are written in Python, and their leaf and flower pictures are usually drawn in code too. There are two generators, both in `core/vegetation/`:

| | Grasses and tufts | Shrubs, agaves and aloes |
|---|---|---|
| **File** | `grass_models.py` | `shrub_models.py` |
| **Shape** | An entry in `FORMS`: its layout (`crossed`, `star`, `fan`, or `mat` for creeping grass), height, width, number of cards and lean | A leafy shrub: an entry in `SHRUBS`. An agave or aloe: an entry in `ROSETTES` |
| **Leaves** | Drawn in the plant's own colours: an entry in `BLADES` | An entry in `TWIGS`, for a leafy shrub |
| **Seed** | The next free number in `_LATER_SEEDS` | The next free number in `SEEDS` |

1. **Add the entries** in the table. Never change a number that another plant already has, because that changes a locked model.
2. **Register the name** under `grass_models` or `shrub_models` in `FORM_MODULES` in `core/vegetation/instancing.py`.
3. **Flowers or seed heads that show only in season** are a part called `flower_<name>`. It needs four things:
   - its name in `FLOWER_KINDS` in `instancing.py`;
   - its picture, `flower_<name>.png`: an entry in `TEXTURES` for a shrub, or in `_HEAD_CARDS` for a grass. `HEAD_RGB` is only for grass heads that show all year;
   - a `grass-<name>` or `shrub-<name>` profile with a `blossom` window, in `phenology_profiles.json`;
   - a `flower` entry in `models.json`, such as `"flower": {"part": "flower_photinia", "profile": "shrub-photinia"}`. Without it, the flowers never show in a build.

   If only some grass plants carry heads, add a second form called `<name>_flowering`. Its part and profile use the plain plant's name: `spinifex_flowering` has `flower_spinifex` and `grass-spinifex`.
4. **Describe it** in `models.json` and `catalogue.json`. The easiest way is to copy a similar plant, such as `spinifex` or `photinia`.
   - `size_m` is required: the real `height` and footprint `radius` in metres.
   - Add `"size": "tall"` for a shrub over 1 m, or a grass of about 1.8 m or more. It marks plants to keep back from streets and junctions.
   - A flowering form has `variant_of` and an empty `species` list.
5. **Make a low version of a shrub over 300 triangles.** The generator makes `<name>_low` for every shrub that isn't named as an exception in `LOW`. If yours has 300 triangles or fewer, add it to the exceptions. Otherwise register the low version as well, and describe it with `low_of` and an empty `species` list. It may have at most 300 triangles.
6. **Give a shrub that loses its leaves its bare twigs:** `wood` in its `SHRUBS` entry, and an entry in `WOOD` for how the twigs look. Its profile also needs `colours`, the autumn days (`colour_start`, `peak`, `fall_end`, `leafout`) and `leaf_piece_m`, the size of the pieces its leaves fall in. Copy `hydrangea`.
7. **Update the library's version, changelog and lock,** as for trees.
8. **Run the tests** `test_grass_models.py`, `test_shrub_models.py`, `test_phenology.py`, `test_season_windows.py`, `test_groundcover.py`, `test_taxa.py` and `test_tree_library.py`.

**Look at it in the real viewer,** not only in a drawing. Dark leaf backs and stalks that vanish at a distance show up only there. Look at a shrub standing alone, too: in a crowd, its neighbours hide a dark centre. Three settings help: `back_from` (back faces for the upper leaves), `core_rough` (an uneven centre) and `flower_in` (flowers set further in).

**To see it in a build,** use a style with a `groundcover` section that names the plant for a kind of land. No shipped style has one. [ADR 0135](decisions/0135-grass-tufts-on-open-ground.md) and `styles/schema.json` describe the section. Name the plain form there; `flowering_share` brings in the flowering one. Shrubs aren't placed in any build yet.

## Street furniture

1. **Write the model** as a function in `core/furniture/models.py`, from boxes, posts and faces. Use metres and real sizes, with the base at height 0 and the front towards +z. There are no textures, so a new colour goes in `MATERIALS`. Add the function to `GENERATED_MODELS`.
2. **Describe it,** in `core/furniture/library/`:
   - `models.json`: its `class`, its `variant` and a triangle budget. Every class needs a variant called `default`.
   - `catalogue.json`: description, size, triangle count and materials. A test compares these with the model.
3. **For one country's version** of an object that already exists, add it to `countries.json`, or to `signals.json` for traffic signals. It is then used in that country without any change to the style.
4. **For a new class of mapped object,** use the class name from Overture's infrastructure data, and add it to the list in `test_every_class_has_a_default_model`. The style's `furniture.classes` can then name it. A new rule for placing objects needs code in `core/furniture/rules.py` and an ADR.
5. **Update the library's `VERSION` and `CHANGELOG.md`, then its lock.** There is no command for the lock yet. Save this as a file and run it with `pixi run python <file>`:
   ```python
   import hashlib
   import json

   from three_dgeo_tiles.furniture import models as fm
   from three_dgeo_tiles.vegetation import instancing as inst


   def sha(data):
       return hashlib.sha256(data).hexdigest()


   path = fm.LIBRARY_DIR / "library.lock"
   lock = json.loads(path.read_text())
   lock["version"] = fm.LIBRARY_VERSION
   lock["files"] = {m.bin_name: sha(m.blob) for m in map(inst.library_model, fm.all_models())}
   lock["tables"] = {
       n: sha((fm.LIBRARY_DIR / n).read_bytes()) for n in ("countries.json", "signals.json")
   }
   path.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n")
   ```
6. **Run the tests** `test_furniture_models.py` and `test_furniture_rules.py`.

**To see it in a build,** build with `--style detailed`, or with a style of your own that has a `furniture` section. [`styles/README.md`](../styles/README.md) describes it.

## Changing how a stage works

See [ARCHITECTURE.md](ARCHITECTURE.md#changing-a-stage-a-checklist).
