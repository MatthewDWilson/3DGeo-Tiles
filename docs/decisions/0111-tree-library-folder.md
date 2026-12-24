# ADR 0111: The tree library as a sub-product in its own folder

- **Status:** accepted
- **Date:** 2026-12-22
- **Context:** the owner's decisions on hub #47 (22 December 2026). m12 leads a vegetation model library expansion, starting with the 25 commonest genera in the species priors. The Phase 2 agent owns the integration: the library schema and folder, the model and taxa files, and the triangle budgets. m12 proposed a structure on hub #47, and this ADR records the decisions on it.

## Before

- **The library** was `trees` 1.4.0. Its version was a code constant in `vegetation/instancing.py`.
- **Two data files** sat beside the code: `tree_models.json` (selection) and `tree_taxa.json` (taxa to forms).
- **Exported EZ-Tree buffers and photo textures** existed only in a folder outside the repository. A built library could not be checked against anything in git apart from the version constant.

## Decision

1. **One folder, `vegetation/library/`,** inside the package, so it ships in the wheel and the plugin image. It holds:
   - `VERSION`, which `LIBRARY_VERSION` now reads;
   - `models.json`, moved from `tree_models.json` with its content unchanged;
   - `taxa.json`, moved from `tree_taxa.json` with its content unchanged;
   - `catalogue.json` (new);
   - `library.lock` (new);
   - `README.md`, `CHANGELOG.md` and `LICENCE.md`.
2. **Selection and description are split, with no field in both:**
   - `models.json` keeps what the stage uses: shapes, species, height, evergreen, stretch.
   - `catalogue.json` keeps what people write, one entry per model name: genus, species, family (GBIF Backbone, cited), form, size, regions, season, source, recipe, seed, licence, licence_url, textures, references, added_in and status.
   - Measured values (triangles, bytes) are never committed. The build writes them into `library.json`, and the coverage table and the gallery read that together with the catalogue.
   - `check_catalogue` validates the catalogue, and a unit test runs it. Entries may be missing while the catalogue is being filled, but every entry must name a model in `models.json`.
3. **No model binaries in git.** `library.lock` lists the sha256 of every file of the built library. A rebuild of the same `VERSION` must give those bytes, and a change is a new `VERSION` with new hashes.
   - A unit test rebuilds all 25 generated models and checks them against the lock, so a code change that alters a model fails CI unless the version is bumped.
   - The EZ-Tree recipes (presets, seeds, overrides), the texture sources and a `library build` command move into the folder in a following PR. That command checks the exported models and textures against the lock too.
4. **Release asset:** when `VERSION` changes, the built library goes up as a zip on that GitHub release, with `LICENCE.md` and the credits inside. Only CC BY, CC0, public-domain and MIT material may enter the library, so it can always be redistributed with credit.
5. **Seasons:** keep the existing approach. Leaf-off draws the bark parts (ADR 0092), and autumn is a palette tint (ADR 0096). `catalogue.season` lists which apply. Separate variant geometry comes only where the shape really differs, through a later optional field.
6. **Triangle budgets** per near model, by catalogue `size`:
   - large or medium: 20,000;
   - small: 12,000;
   - shrub or palm: 8,000;
   - mid-range twin: 700.

   `budget_status` warns at 90% of a budget and fails over it. The models in 1.4.0 range from 60 to 20,280 triangles, apart from jacaranda (26,471), which keeps its count until it is refined. Per-tile limits are unchanged: 2 M triangles and 8 MB.
7. **Licences:**
   - Models we make are CC BY 4.0 from library 1.5.0. The models generated so far say `AGPL-3.0-or-later (generated here)` until then, because changing the string changes the library.
   - EZ-Tree's MIT notice is kept.
   - Textures keep their own licences: CC BY, CC0 or public domain.

## Consequences

- **No output changes.**
  - The models file has the same bytes. The vegetation fingerprint hashes its content, under the same key, so fingerprints are unchanged.
  - The library is still 1.4.0, with the same digest.
- **Paths:** `taxa.TAXA_PATH`, `stage.MODELS_PATH` and `instancing.MODELS_PATH` point into the folder. Scripts that named the old files now name the new ones.
- **m12's catalogue work** fills `catalogue.json`, and each model batch bumps `VERSION` and refreshes `library.lock`.

## Amendment: crown colour fields (2026-12-24)

Two optional per-model fields in `models.json` set a species' crown colour. Both apply when the model is the first model of a taxon drawn by a style's `species_weights`.
- **`crown_gain`** (#139): a factor on the style's crown colour, under 1 darker, as for yew. It changes brightness only.
- **`crown_palette`**: `[{colour, weight}]`, drawn instead of the style's palette, for a hue the style can't give, such as the blue-grey of *Picea pungens* (m12, batch 8). The draw takes the same random numbers as the style's, so other trees keep their colours. A gain, if also set, applies after.

Products that draw species carry a hash of every model's gain and palette in the vegetation fingerprint, so their crowns rebuild whenever a model's colour changes. This replaces the fixed `crown_gain` version of #139, so those products get new IDs once.
