# Tree library changelog

The `trees` library's own versions (see `README.md`). Package versions are in the repository's `CHANGELOG.md`.

## [1.13.0]

- Batch 8 (hub #22, #47), the next trees by frequency across all layers:
  - **Genus models** in a medium and a small size (one size group each, chosen by tree height): Abies (fir), Sequoia (coast redwood; giant sequoia, *Sequoiadendron giganteum*, also uses it), Grevillea (silky oak), Banksia, Syzygium (lilly pilly, Java plum), Eugenia (pitanga), Myrcia, Umbellularia (California bay), Erythrina (coral tree), Delonix (flame tree; off the generic `raintree` model), Syringa (Japanese tree lilac; small: common lilac), Sambucus (elder), Mangifera (mango) and Tecoma (yellow bells).
  - **Black pine:** `pinus_nigra` with `pinus_nigra_small`, in group `pinus_nigra`, on the library's needle leaf and pine bark.
  - **Species model** (no group, every height): `picea_pungens` (blue spruce), on the picea textures; *Picea pungens* leaves `picea_medium`.
  - **Crown colours:** blue spruce and black pine set `crown_palette` (impl's #143): blue-grey and dark green.
  - **Textures:** from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`).
- `taxa.json` 1.10.0: Eugenia, Erythrina, Mangifera and Myrcia join the genera; `genus_fixes` Tecomaria → Tecoma; 62 more `species_fixes`, among them the inventory "Eugenia" that are Syzygium (*E. myrtifolia* → *S. paniculatum* and 14 others), the current names *Acmena smithii* → *Syzygium smithii* and *Waterhousea floribunda* → *Syzygium floribundum*, *Syringa japonica* → *S. reticulata*, *Erythrina indica* → *E. variegata* and the old *Sequoia gigantea* names → *Sequoiadendron giganteum*.

## [1.12.0]

- Batch 7 (hub #22, #47), the next trees by frequency across all layers:
  - **Genus models** in a medium and a small size (one size group each, chosen by tree height): Cercis (redbud), Melia (chinaberry), Citrus, Ligustrum (tree privet; small: Japanese privet), Amelanchier (serviceberry), Castanea (sweet chestnut), Bauhinia, Brachychiton (kurrajong), Ostrya (hop-hornbeam), Catalpa (small: the globe-headed standard), Arbutus (madrone, strawberry tree) and Pseudotsuga (Douglas fir).
  - **Scots pine:** `pinus_sylvestris` with `pinus_sylvestris_small`, in group `pinus_sylvestris`.
  - **Species models** (no group, every height), where a genus has two forms: `schinus_medium` (weeping pepper tree, *S. molle*, now off the generic `weeping` model) and `schinus_small` (Brazilian pepper); `corylus_medium` (Turkish hazel, a cone) and `corylus_small` (common hazel, a clump); `brachychiton_rupestris` (bottle tree); `populus_nigra_broad` (the native and hybrid black poplars and cottonwood, *P. deltoides*: a broad crown; bare *Populus nigra* now resolves here, the Lombardy column keeps its Lombardy names).
  - **Textures:** from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). The broad black poplar reuses the poplar bark and aspen leaf. The Ostrya leaf is an 1812 Michaux plate that Commons marks "No known copyright restrictions" (Flickr Commons); it is recorded as public domain by age.
- `taxa.json` 1.8.0: 54 more `species_fixes` (misspellings and synonyms in the 15 genera, plus *Citrus citrinus* → *Melaleuca citrina*).

## [1.11.0]

- Batch 6 (hub #22, #47), the next items by frequency across all layers:
  - **Genus models** in a medium and a small size (one size group each, chosen by tree height): Ailanthus, Ilex (holly), Lagerstroemia (crape myrtle), Acacia, Albizia, Cornus (dogwood), Ficus (street figs), Morus (mulberry), Tsuga (hemlock), Thuja, Juniperus, Araucaria, Carya (hickory, pecan) and Melaleuca (paperbark; the small size also serves the bottlebrushes, *Callistemon*).
  - **Species models** (no group, every height): `acer_negundo` (box elder), `populus_nigra` (Lombardy poplar, listed by its Lombardy names only: bare *Populus nigra* is often the broad native black poplar), and `ficus_small` (common fig, deciduous, chosen for *Ficus carica* only, so young street figs keep the evergreen model).
  - **Textures:** from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Box elder uses the maple bark, the Lombardy poplar the aspen leaf.
- `taxa.json` 1.7.0: about 70 more `species_fixes`:
  - misspellings in Acacia, Araucaria, Carya, Cornus, Melaleuca and others;
  - synonyms: *Acacia karroo* → *Vachellia*, *Albizia lophantha* → *Paraserianthes*, *Thuja orientalis* → *Platycladus*, the bottlebrushes → *Melaleuca*;
  - "Acacia robinia" → *Robinia pseudoacacia* (Spanish and Italian "acacia").

## [1.10.0]

- Batch 5 (hub #22, #47): New Zealand natives and conifers, ranked by frequency across the city inventories, OSM and GBIF. Genus models in a medium and a small size (one size group each, chosen by tree height): Cupressus (C. macrocarpa), Taxus, Podocarpus (tōtara), Dacrycarpus (kahikatea), Pittosporum, Pseudopanax (lancewood; the small size is the juvenile "lollipop"), Plagianthus (ribbonwood; the small size is the divaricating juvenile), Hoheria (lacebark), Sophora (kōwhai), Liquidambar, Juglans, Liriodendron, Cedrus, Olea and Ginkgo. Species models whose shape differs from their genus: `cupressus_sempervirens` (Italian cypress, a column) and `pinus_pinea` with `pinus_pinea_small` (stone pine: umbrella crown; young globe). Each has leaf and bark textures from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`); Hoheria shares the ribbonwood bark, stone pine the library's needle leaf. Chosen by species input only (`by_shape` false).
- `taxa.json` 1.6.0: `species_fixes` for *Fagus sylvaticia*, *F. grandiflora*, *Crataegus lavallei* (to the accepted *lavalleei*), *C. crusgalli*, *Cedrus deodora*, *C. libanii*, *Sophora microhylla* and *Olea europea* (impl's review of #125). *Fagus grandifolia* (American beech, a tall tree) moves to `fagus_medium`. Bare "Sophora" resolves to the kōwhai model again, now that *Sophora japonica* goes to *Styphnolobium*. Cultivar names that parse to their species (olive 'Little Ollie', ginkgo 'Princeton Sentry') are no longer listed: they collided with the species; the small sizes are reached by height.

## [1.9.0]

- Batch 4 of the genus models (hub #47): Gleditsia, Crataegus, Alnus, Corymbia and Fagus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group (chosen by tree height), with its own leaf and bark texture from Wikimedia Commons (CC BY 2.0/3.0/4.0, CC0 or public domain; each credited in `library.json`). Corymbia is evergreen. Chosen by species input only (`by_shape` false), so products without species input draw the same models as before. With batches 1–4 the library has a medium and a small model for 20 genera.

## [1.8.0]

- Batch 3 of the genus models (hub #47): Pyrus, Aesculus, Celtis, Robinia and Sorbus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group (chosen by tree height), with its own leaf and bark texture from Wikimedia Commons (CC BY 3.0/4.0, CC0 or public domain; each credited in `library.json`). Chosen by species input only (`by_shape` false), so products without species input draw the same models as before.
- `taxa.json`: Pyrus's genus form is `broad_round` (was `small_round`): Callery pear, the common street pear, is a 10–15 m single-trunk tree. Common misspellings and cultivar names recorded as species in city inventories (`Pyrus chanticleer`, `Pyrus capital`, `Pyrus calleriana` and others) are listed on the Pyrus models.

## [1.7.0]

- Batch 2 of the genus models (hub #47): Eucalyptus, Betula, Picea, Carpinus and Malus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group (chosen by tree height), with its own leaf and bark texture from Wikimedia Commons (CC BY 4.0, CC0 or public domain; each credited in `library.json`). Picea is a conifer (`leaf_card` needle); Eucalyptus and Picea are evergreen. Chosen by species input only (`by_shape` false), so products without species input draw the same models as before.

## [1.6.0]

- Batch 1 of the genus models (hub #47): Acer, Platanus, Prunus, Tilia and Ulmus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group (chosen by tree height), with its own leaf and bark texture from Wikimedia Commons (CC BY 4.0, CC0 or public domain; each credited in `library.json`). The Tilia leaf is from an 1895 botanical plate (Kohl, CC0 on Commons): no CC BY or CC0 photo of a lime leaf on a plain background was found. Chosen by species input only (`by_shape` false), so products without species input draw the same models as before.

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
