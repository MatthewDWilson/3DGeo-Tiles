# Tree library gallery

A static page that shows every model of a built tree library on a grid, for review (the
owner reviews each new model here before its batch merges; hub #47). It reads the
library's own manifest (`library.json`) and catalogue (`catalogue.json`), so a new model
appears with no code change.

## What it shows
- **Every model on a grid.** Each model has a label (model name, genus and family, display height and size), a **1.8 m figure** and a **height pole** banded every metre (red and white, black every 5 m).
- **Grouping switch.** *Region → genus* (the default, for users) or *Family → genus* (for assessment). A model listed for several regions stands in each of them.
  - Regions come from `catalogue.json` `regions`: the continents where the genus is at least 1% of the genus-identified inventory trees, as the mean of the city shares (see [vegetation-coverage.md](vegetation-coverage.md)).
- **Model list.** Choosing a model zooms the camera to it. *Only the selected model* hides everything else.
- **Season.** Leaf-on, leaf-off and autumn:
  - Leaf-on uses the default style's crown colour for the model's archetype.
  - Leaf-off draws the non-leaf parts only, as the products do. Evergreen models keep their leaves.
  - Autumn tints the leaves with the peak colour of the genus's phenology profile (ADR 0092). Models without an autumn window, such as jacaranda, stay green.
- **Level of detail.** The near model, or its mid-range twin (ADR 0101), made by the products' own `mid_model`.
- **Side panel** for the selected model:
  - the catalogue fields;
  - the triangle counts (the near model from `library.json`, and the twin);
  - the licences;
  - the credits for every texture the model uses (author, licence and source link).

  *All texture credits* lists every texture in the library.

The trees are written by the products' instancing code (`instanced_glb`, the same materials, leaf tint and leaf-off drawing). Their buffers and textures are the built library's own files. The generator rebuilds each model from `models.json` and checks it byte for byte against `library.json`, and it stops if any model differs.

Display heights are a convention of the gallery, because the models are normalised to 10 m. A height is chosen from the first of these that is set:
1. the catalogue entry's `height_m`;
2. the middle of the model's `height_m` range in `models.json`;
3. the catalogue `size`: large 25 m, medium 15 m, small 8 m, shrub 2.5 m, palm 12 m;
4. the model's `state`: cut 1.2 m, dead 15 m, dying 25 m.

## Build and open
```bash
pixi run python scripts/catalogue/library_gallery.py \
    --library ~/3dgeo-data-m12/library/built/trees-1.5.0/trees-1.5.0 \
    --out ~/3dgeo-data-m12/library/gallery \
    --serve 8765
```
Then open <http://127.0.0.1:8765/>.
- `--library` is a built library: the unzipped release asset `trees-<version>.zip`, or the `--out` of `scripts/library_build.py`.
- `--models-dir` gives the exported EZ-Tree models (default `~/3dgeo-data/spikes/instancing/models`), as for `library_build.py`.
- `--catalogue` overrides the catalogue. By default the script uses the library's own `catalogue.json` if it lists models, and the repository's otherwise.
- Leave out `--serve` to write the folder only.

The output folder is static: `index.html`, `gallery.js`, `gallery.css`, `gallery.json`, `models/` and `lib/`, about 20 MB. It can be put on any static host. CesiumJS loads from jsDelivr, pinned as in the viewer, with no Cesium ion token.

URL parameters keep the view, so a link can be shared. For example, `?group=family&season=autumn&lod=near&model=oak_medium&solo=1`. `shadows=1` turns shadows on (off by default), and `labels=0` hides the labels.

The page's source is in `viewer/gallery/`, and the generator is `three_dgeo_tiles.vegetation.gallery`.

## Limits
- The display heights are a convention (above), not measured sizes.
- Every model is drawn at the same orientation, with no random yaw and no crown stretch.
- The view frame is a flat local frame at an arbitrary anchor (5° E, 45° N), chosen so that the viewer's fixed sun lights the trees from behind the camera. The ground is the bare ellipsoid, with no terrain and no imagery.
