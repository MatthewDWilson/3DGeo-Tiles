# The tree library (`trees`)

The instanced tree, palm, shrub and plant models that the vegetation stage places near the viewer (ADR 0086 onwards). The library is a sub-product with its own version, and this folder holds everything that defines it (ADR 0111).

| File | What it is |
|---|---|
| `VERSION` | The library version. Bump it whenever any model, texture or the layout changes. The history is in `CHANGELOG.md`. |
| `models.json` | Which models exist and how the stage picks them: crown shapes, species, height, evergreen, stretch, and the optional crown colour fields `crown_gain` (a brightness factor, under 1 darker) and `crown_palette` (`[{colour, weight}]`, used instead of the style's palette for a hue the style can't give, such as blue spruce); and `base` (`"lowest"`, the default, puts the lowest vertex on the ground; `"trunk"` keeps the trunk base as the origin and lays anything lower on the ground, for weeping curtains). |
| `ranges.json` | Where each species and genus named by the catalogue, the mixes and `taxa.json` is native and introduced, and its climate (ADR 0151, amendment of January 2027). From the World Checklist of Vascular Plants, Kew (CC BY 4.0). Made by `scripts/plant_ranges.py`: run it again after adding a species or naming one. |
| `areas.geojson` | Coarse outlines of the areas `ranges.json` names, from Natural Earth (public domain). Made by the same script. |
| `gaps.geojson` | Areas where a genus that the ranges and mixes allow is naturally missing, such as southern beech in the middle of the West Coast (ADR 0151). Drawn by hand from open GBIF records; each says how. |
| `taxa.json` | Taxon to crown form to archetype (ADR 0091): cultivar rules, species and genus forms, spelling fixes. |
| `catalogue.json` | The description of each model for people, the coverage table and the gallery: the plant's names, genus, family, regions, size, source and recipe, licence, texture credits, references. Measured values are not kept here. |
| `reference_licences.json` | The licence of each source in `catalogue.json`'s `references`, by host or by item, the judgement calls for models with no open source, and the references not yet checked (ADR 0158). Schema: `reference_licences.schema.json`. |
| `library.lock` | The sha256 of every file of the built library. A rebuild of this `VERSION` must give these bytes. |
| `flora.lock.json` | The 3DGeo-Flora release that builds fetch (`3dgeo-tiles fetch-library`): a copy of its `library-lock.json`, never edited by hand. A new exported model or photo texture needs a new release and its lock here. |
| `LICENCE.md` | The licences of the models and textures. |

**Built library:** the stage writes it once per version to `$THREEDGEO_DATA_DIR/libraries/trees/<VERSION>/`, as model buffers, textures and `library.json`. `library.json` holds each file's sha256 and each model's triangles, licence and source, plus the texture credits.

**Rebuilding:** generated models come from the `*_models.py` generators and `GENERATED_MODELS` in `instancing.py`. A unit test rebuilds all of them and checks them against `library.lock`. EZ-Tree models and photo textures are made by `scripts/spike_instancing/` (`eztree_export.mjs`, `make_textures.py`) into a models and textures folder outside the repository (`vegetation.instancing.models_dir`, `textures_dir`). **Build and check:** `pixi run python scripts/library_build.py --models-dir DIR --textures-dir DIR` builds the whole library and compares every file with `library.lock`. It also runs the catalogue check and the triangle budgets; models from 1.5.0 on fail when over budget. For a new version, bump `VERSION`, add a CHANGELOG entry and run it with `--update-lock`. `--zip FILE` writes the whole library as one zip.

**Names of a plant** in `catalogue.json`:

- `scientific_name` comes first and is required: the species the model was drawn from, or "Ferocactus spp." for a whole genus. No author. A model of no one plant, such as the stump, says why in `no_scientific_name`.
- `name_basis` says why the model has that name, such as the preset's note or the references it was drawn from. It is required with a scientific name.
- `common_names` lists the other names by language (`en` English, `mi` te reo Māori, `haw` Hawaiian; add a country where names differ, such as `en-AU`), the preferred name first. New Zealand's plants have their Māori names.
- `name_sources` says where the scientific name and each language's names come from. A name with no open source is a judgement.
- `wikipedia` is a page to read more, not a source. `wikidata` is the plant's item there, which often lists names in more languages.

The names are in each released model's `LICENCE.txt` and in `library-lock.json`. New names alone make a new download, but no new model version.

**Release files for 3DGeo-Flora** (ADR 0149): `pixi run python scripts/library_release.py --models-dir DIR --textures-dir DIR --out DIR --previous LOCK` writes one zip per new or changed model, the new textures, `library-lock.json` and `ATTRIBUTION.md`. It fails if a model changed but its `version` in `catalogue.json` didn't. `--check LOCK` compares the generated models and textures here with a published lock.

**When a release is needed:** when an exported model or a photo texture changes. `test_flora_library.py` fails until `flora.lock.json` names a release that holds it. A change to a generated model needs no release, but must raise the model's `version` in `catalogue.json`. The steps:

1. **Release last.** Make the release after the pull request is approved, from the branch as it will be merged, together with the version files. Then copy its `library-lock.json` to `flora.lock.json` in the same pull request. If the library changes after that, delete the release and make it again before merging.
2. **Keep it a pre-release until the merge.** Its tag is the library version, which belongs to that pull request only. If the pull request is closed without merging, delete the release.
3. **Never replace a file of a release that `flora.lock.json` on `main` names** (no `gh release upload --clobber`). A published address always gives the same bytes; a fix is a new version.

**Triangle budgets** per near model, by catalogue `size` (ADR 0111):

| Size | Budget |
|---|---|
| large, medium | 20,000 |
| small | 12,000 |
| shrub, palm | 8,000 |
| mid-range twin | 700 |

The build warns at 90% of a budget and fails over it. Models listed before 1.5.0 keep their sizes until they are refined (jacaranda has 26,471 triangles).

**Limits:** at up to 20,000 triangles a model gives a genus's crown form, leaf and season colour. It is not a botanical likeness of a species.

**New leaf and bark kinds** need no code. A kind named in `models.json` (`"leaf": "acer"`, `"bark": "acer"`) that has no built-in material gets the material `leaves_acer` (alpha), using `leaf_acer.png`, or `bark_acer`, using `bark_acer.png`. It also gets a generated fallback texture: a broadleaf card, or another `leaf_texture` kind given by the entry's `"leaf_card"` (for example `"needle"`), and bark with a seed and colour taken from the kind's name. Photo textures of those names in `textures.json` replace the fallbacks (`instancing.data_kinds`).

**Sizes of one genus:** give the models the same `"group"` in `models.json` (for example `"group": "platanus"` on `platanus_medium` and `platanus_small`), each with its own `height_m` range. Keep the `species` lists disjoint. A size with no species of its own (a young form of one species, say) may leave `species` out: it is drawn for its partners' names. A tree whose taxon names any model of the group may be drawn as any of them: the tree's height picks the model whose range holds it, and the crown shape decides among those that fit (`taxa.size_groups`, `instancing.choose_model`).
