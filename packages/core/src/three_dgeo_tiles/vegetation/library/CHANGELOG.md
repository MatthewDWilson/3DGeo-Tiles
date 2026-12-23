# Tree library changelog

The `trees` library's own versions (see `README.md`). Package versions are in the repository's `CHANGELOG.md`.

## [1.6.0]

- Batch 1 of the genus models (hub #47): Acer, Platanus, Prunus, Tilia and Ulmus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group (chosen by tree height), with its own leaf and bark kind. Acer, Platanus and Prunus have photo leaf and bark textures (CC BY or CC0 / public domain, credited in `library.json`); Tilia and Ulmus use generated textures for now, because Wikimedia refused the original downloads (HTTP 429), and get their chosen photos (all CC0 / public domain) in 1.6.1. Chosen by species input only (`by_shape` false), so products without species input draw the same models as before.

## [1.5.0]

- `catalogue.json` describes all 38 models (package 0.68.0): genus, species, family (GBIF Backbone), form, size, regions, season, source, recipe, seed, licence, textures, references, the version each model was added in, and status. The standing-dead snag and the stump have no genus (ADR 0111 state-model rule). The model files are unchanged and still match `library.lock`.
- Models and textures made by this project's generators are licensed **CC BY 4.0** (credit "3DGeo-Tiles tree library"), not AGPL. This was the owner's decision on hub #47 (ADR 0111). The model buffers and textures have the same bytes; only `library.json` changes, with the licences and the version.
- `scripts/library_build.py` builds the library, checks it against `library.lock`, the catalogue and the budgets, and writes the release zip.
- `taxa.json` 1.2.0 adds the Amazon genera of the 1.4.0 models (palms, Brazil nut, cecropia and the canopy-filler genera), all evergreen.

## [1.4.0]

- The first Amazon batch: Brazil nut (three states), five Amazon palms, umbrella emergent, cecropia, snag and stump (ADR 0096).
- From package 0.62.0 (ADR 0111), the library has its own folder (`vegetation/library/`), with `VERSION`, `catalogue.json`, `library.lock`, README and licence notes. The models and their bytes are unchanged.

## [1.3.0]

- The approved model batch: palms, tree fern, pōhutukawa, multi-stem, weeping and rain tree (ADR 0090).

## [1.2.0]

- Desert plants for Tucson (saguaro, prickly pear, ocotillo, creosote, desert tree), and photo textures from anywhere (ADR 0089).

## [1.1.0]

- A retuned pine, photo textures from New Zealand open images, and models as data in `tree_models.json` (ADR 0088).

## [1.0.0]

- The first shared library: EZ-Tree models, tint and crown-shape variants (ADR 0086).
