# Tree library changelog

The `trees` library's own versions (see `README.md`). Package versions are in the repository's `CHANGELOG.md`.

## [1.51.0]
### Changed
- **Prayer plant (`prayer_plant`, *Goeppertia*), model version 1.1.0:** its leaf stalks are thicker (18 mm at the foot, was 12) and darker. From about 5 m they were thinner than a pixel and had the ground's colour, so the leaves seemed to float. The new thickness and colour are judgements, as the old ones were. Still 112 triangles.

## [1.50.0]
### Changed
- **Ten grasses drawn leaf by leaf** (`grass_models.py`; the owner's yes on hub #65, 1 January 2027). They still had a placeholder picture, and stood as brown or green stumps close up. Triangle counts don't change.

| Model | Plant | Triangles |
|---|---|---:|
| tussock_red | *Chionochloa rubra*, red tussock | 12 |
| tussock_silver | *Poa cita*, silver tussock, wī | 12 |
| toetoe | *Austroderia richardii*, toetoe | 12 |
| harakeke | *Phormium tenax*, harakeke, New Zealand flax | 84 |
| grass_rough | *Dactylis glomerata*, cocksfoot | 20 |
| marram | *Ammophila arenaria*, marram | 24 |
| triodia_hummock | *Triodia basedowii*, hard spinifex | 20 |
| pampas | *Cortaderia selloana*, pampas | 36 |
| bluestem_little | *Schizachyrium scoparium*, little bluestem | 20 |
| alang_alang | *Imperata cylindrica*, cogongrass | 12 |

- **New shapes, model version 1.1.0:** harakeke has pointed sword leaves that bend evenly (radius 1.15 m, was 1.39; flowering form 0.44 m, was 0.50). Hard spinifex is a mound of leaning leaf cards, not a flat table (0.76 m, was 0.82; flowering form 0.49 m, was 0.56).
- **Own flower heads for five:** cocksfoot, silver tussock and marram follow the Flora of New Zealand (nzflora.info, CC BY 3.0 NZ). Red tussock and little bluestem are estimates, because no source with a usable licence was found.
- **Every grass card has a faint border round its blades,** just under the alpha cut-off, so tips no longer vanish or turn black at a distance. This changes the pictures of six later grasses too. Plants whose pictures change but not their shape become model version 1.0.1.

## [1.49.0]
### Added
- **Ten plants of gardens and streets, generated models** (`shrub_models.py`, `town_models.py`; asked for by the owner on hub #65, 30 December 2026):

| Model | Plant | Height | Triangles | Low version |
|---|---|---:|---:|---:|
| croton | *Codiaeum variegatum* | 1.4 m | 482 | 188 |
| ixora | *Ixora coccinea* | 1.2 m | 772 | 284 |
| rosemary | *Salvia rosmarinus* | 1.0 m | 882 | 288 |
| lantana | *Lantana camara* | 1.0 m | 842 | 272 |
| azalea | *Rhododendron indicum* | 1.0 m | 978 | 298 |
| camellia | *Camellia japonica* | 2.4 m | 1066 | 298 |
| bird_of_paradise | *Strelitzia reginae* | 1.11 m | 210 | - |
| sago_cycad | *Cycas revoluta* | 1.19 m | 456 | - |
| snake_plant | *Dracaena trifasciata* | 0.8 m | 220 | - |
| agapanthus | *Agapanthus praecox* | 0.38 m (flowers to 0.9 m) | 240 | - |

- Drawn in code, within the sizes given by the sources each catalogue entry names, all CC BY 4.0, CC0 or in the public domain. Where none gave a figure (the number of leaves, some leaf widths, a garden camellia's height, all colours) it is a judgement.
- Seven of them flower, as a seasonal part. The small or rare flowers of the croton, the sago cycad and the snake plant are not drawn.
- A record of one of these plants in an inventory is drawn as its model, except camellias and azaleas, which keep the tree model of their genus, and *Strelitzia nicolai*, which is a tree.

## [1.48.0]
### Added
- **Nine plants of the forest floor, generated models of kind `grass`** (`floor_models.py`; ADR 0151 section 5; asked for by the owner on hub #65, 30 December 2026):

| Model | Plant | Height | Triangles |
|---|---|---:|---:|
| woodland_sedge | *Carex* | 0.3 m | 108 |
| bilberry | *Vaccinium myrtillus* | 0.36 m | 96 |
| cottongrass | *Eriophorum* | 0.42 m | 116 |
| sword_fern | *Polystichum* | 0.65 m | 120 |
| bramble | *Rubus* | 0.8 m | 120 |
| prayer_plant | *Goeppertia*, *Calathea* | 0.85 m | 112 |
| vegetable_fern | *Diplazium* | 0.92 m | 98 |
| understorey_palm | *Geonoma*, *Chamaedorea* | 1.0 m | 112 |
| wild_coffee | *Psychotria*, *Palicourea* | 1.2 m | 88 |

- Drawn in code, within the sizes given by the sources each catalogue entry names, all CC BY 4.0, CC0 or in the public domain. Where none gave a figure it is a judgement, listed in `floor_models.py`.
- Left out: flowers, fruit, autumn colour, and the bare winter stems of bilberry and bramble.
- Forest rows of the biome mixes 1, 2, 4, 5, 6 and 12, and the tundra (11) and boreal wetland (6) rows, name them. In Africa and Asia the prayer plant stands in for the other big-leaved herbs of its family (Marantaceae). New Zealand's rows are unchanged. The shares are estimates.
- **The names of every plant** in `catalogue.json` (asked for by the owner on hub #65, 30 December 2026): the scientific name, common names by language with their sources, and links to Wikipedia and Wikidata. All 453 models have a scientific name, except seven that say why not: the snag, the stump, the four canopy fillers and the generic many-stemmed tree. 48 models of New Zealand plants have te reo Māori names. Tree names: m12.
- A released model's `LICENCE.txt` and its record in `library-lock.json` carry the names.
- `check_names` stops a plant from being added without them.
### Changed
- **crown_fern**: fronds 17 cm wide instead of 19, as Flora of New Zealand gives at most 17.5 cm.
- **Four desert plants, after a check against open sources:** hedgehog_cactus 0.3 m tall (was 0.39), candelabra_euphorbia's crown 15% wider, ruschia 0.6 m (was 0.5), desert_bunchgrass 0.3 m with heads to 0.55 m (was 0.35 and 0.65).
- **yucca_soaptree, sotol**: more and narrower leaves on each card (about 9 mm and 17 mm wide). The yucca's heads disappeared at about 150 m, because so little of each card was leaf.
- **References** of the 13 desert plants and bracken: open sources instead of Wikipedia and pages without an open licence, each with its licence in `reference_licences.json` (ADR 0158).

## [1.47.1]
### Fixed
- **Bracken's fronds floated.** The bare stalk was a line about 7 texels wide in the frond's texture, and it fell below the alpha cut-off a few metres away (seen at Kaiapoi, #401). Each stalk is now a thin solid tube. The bare part is about 0.4 m on the longest frond (it was 0.54 m), and fronds vary more in length, so some are low. 98 triangles (it was 72); height and radius are unchanged.

## [1.47.0]
### Added
- **Desert plants, 13 generated shapes and 4 low versions** (`arid_models.py`, `shrub_models.py`, `grass_models.py`; asked for by the owner on hub #65, 30 December 2026):

| Model | Plant | Drawn height | Triangles | Low version |
|---|---|---:|---:|---:|
| barrel_cactus | *Ferocactus*, *Echinocactus* | 1.1 m | 278 | - |
| hedgehog_cactus | *Echinocereus*, *Copiapoa* | 0.39 m | 576 | - |
| cushion_euphorbia | *Euphorbia resinifera* | 0.47 m | 296 | - |
| sotol | *Dasylirion* | 1.22 m, plume to 3.4 m | 488 | - |
| sagebrush | *Artemisia*, *Atriplex*, *Ambrosia* | 1.1 m | 806 | 298 |
| brittlebush | *Encelia* | 0.75 m | 654 | 272 |
| ruschia | *Ruschia* | 0.5 m | 742 | 288 |
| calotropis | *Calotropis* | 2.1 m | 776 | 288 |
| desert_bunchgrass | *Stipagrostis*, *Aristida* | 0.35 m, heads to 0.65 m | 24 | - |
| organ_pipe_cactus (tree) | *Stenocereus*, *Lophocereus*, *Eulychnia*, *Pachycereus marginatus* | 4.3 m | 2,048 | automatic twin |
| candelabra_euphorbia (tree) | *Euphorbia ingens*, *E. candelabrum* and three more tree species | 6.8 m | 4,432 | automatic twin |
| yucca_soaptree (tree) | *Yucca* | 2.9 m | 1,588 | automatic twin |
| tamarisk (tree) | *Tamarix* | 4.1 m | 2,318 | automatic twin |

- Textures are drawn in code. Sizes are within the ranges of the pages each catalogue entry names, mostly English Wikipedia. Stem, branch and leaf numbers, the tree euphorbia's crown width, several flowering months and all colours are judgements, listed in the modules and the season profiles.
- `mixes/biome-13.yml`: low plants for desert scrub and forest land in North America, Africa and Asia. The shares are estimates.
### Changed
- `taxa.json`: *Stenocereus* is drawn as the many-stemmed cactus instead of a single column, and *Tamarix* as a tamarisk instead of a small many-stemmed tree. *Atriplex* and *Encelia* records are drawn as the new shrubs.
- A record that says only *Euphorbia* gets no model: in a city it is more often a garden shrub than a tree.

## [1.46.0]
### Added
- **Two ferns for the forest floor, generated models of kind `grass`** (`fern_models.py`; ADR 0151 section 5; approved by the owner on hub #65, 30 December 2026):

| Model | Plant | Height | Triangles |
|---|---|---:|---:|
| crown_fern | *Lomaria discolor* (piupiu); stands in for male fern and other *Dryopteris* | 0.6 m | 108 |
| bracken | *Pteridium* | 1.1 m | 72 |

- Fronds are drawn in code. Their sizes are within the ranges of the NZ Flora factsheet and NZPCN. The number of fronds, how far they arch and the greens are judgements, listed in the module.
- Left out: the crown fern's fertile fronds and short trunk, and bracken's dead winter fronds.

## [1.45.0]
### Added
- **Wetland plants, 6 generated models of kind `grass`** (`wetland_models.py`), for the wetland and water-edge land classes (V1-PLAN V3s, ADR 0151 section 5):

| Model | Plant | Height | Triangles |
|---|---|---:|---:|
| raupo / raupo_flowering | *Typha orientalis*, and other *Typha* | 2.2 m | 36 / 56 |
| kuawa | *Schoenoplectus tabernaemontani*, and other *Schoenoplectus* | 1.7 m | 36 |
| purei | *Carex secta* | 1.4 m | 42 |
| wiwi | *Juncus edgariae*, and other *Juncus* | 1.1 m | 20 |
| oioi | *Apodasmia similis* | 1.1 m | 36 |

- Raupō, kuawa and oioi are patches of a stand; pūrei and wīwī are single tussocks. Leaves, stems, heads and pūrei's trunk are drawn in code.
- Heights and leaf and stem widths are from NZPCN's species pages. Patch widths, the trunk, stem numbers and all colours are judgements, listed in the module. Stems thinner than about 4 mm are drawn up to three times too thick.
- Raupō's spikes are drawn from December to June (phenology profiles 1.10.0, `grass-raupo`). Its leaves stay green all year, although the real plant dies back in winter.

## [1.44.0]
### Changed
- **Texture credits as the source words them, with the source's title** (ADR 0150 part 1): `textures.json` (written by `scripts/spike_instancing/make_textures.py`) gives each photo or print texture its `title` and `credit`, and `library.json` carries both. CC BY 2.0 and 3.0, the licences of about a hundred of the textures, ask for the work's title where one is given. iNaturalist asks for "(c) Name, some rights reserved (CC BY)", and herbarium credits keep their specimen numbers. The texture images are byte-identical to 1.43.0; only the records change.

## [1.43.0]
### Added
- **Kānuka and mānuka, 3 generated trees** (`kunzea_models.py`), for New Zealand's native scrub (V1-PLAN V3s). They are of kind `tree`, because LiDAR trees start at 3 m:

| Model | Drawn at | Trees | Triangles |
|---|---:|---|---:|
| kanuka | 12 m | *Kunzea*, 6.5 m and up | 16,536 |
| kanuka_young | 5 m | *Kunzea*, under 6.5 m | 10,088 |
| manuka | 4 m | *Leptospermum scoparium* | 10,500 |

- Their white flowers are drawn in season only. They are at most 1.5 times life size at the height each tree is drawn for (the owner's limit), and many. Phenology profiles 1.9.0 add `kunzea` (mid-November to early February) and `leptospermum` (October to late January), from dated flowering observations in New Zealand on iNaturalist (n=714 and 1,659).
- The other *Leptospermum* species take `manuka` as their genus's modelled species, instead of the generic multistem.
- Leaves, flowers and bark are drawn in code. The leaf cards are shaded towards the foot of each twig, so the crown's colour matches its mid-range twin under the leaf gain of ADR 0101.
- Crown widths, openness, stem lean, the greens and kānuka's bark colour are judgements. The sourced figures are listed in the module.

## [1.42.0]
### Added
- **Batch E, 12 models** (EZ-Tree, seed 12345), each a medium and a small:

| Model | Triangles | Cover (row) | Leaf card |
|---|---:|---:|---|
| platycladus_medium / small | 17,460 / 11,050 | 0.94 / 0.99 | RBGE E00069525, CC0 |
| calocedrus_medium / small | 19,096 / 9,456 | 0.93 / 0.98 | RBGE E01021587, CC0 |
| cercidiphyllum_medium / small | 19,762 / 11,284 | 0.85 / 0.89 | RBGE E00424063, CC0 |
| gymnocladus_medium / small | 15,768 / 7,872 | 0.80 (open crown) / 0.91 | NYBG 01132371, CC BY 4.0 |
| elaeagnus_medium / small | 18,930 / 11,496 | 0.86 / 0.90 | RBGE E00710620, CC0 |
| cryptomeria_medium / small ('Elegans') | 19,536 / 10,900 | 0.89 / 0.99 | RBGE E00913213, CC0 |

- Leaf cards are drawn at most 50% over true size, from each sheet's ruler. Barks are iNaturalist research-grade photos, CC BY 4.0.
- The katsura medium reaches 0.85 at its 12 m reference height (0.79 measured at 15 m). The coffeetree medium is a sourced open crown (target 0.78).
- **Taxa 1.31.0:** 21 species fixes for synonyms and inventory spellings (for example *Biota orientalis*, *Libocedrus decurrens*, *Gymnocladus dioica*, *Cupressus japonica*). The genus rows already had the right forms.

## [1.41.0]

- **Batch D: 12 new models for six of the most-tagged genera without one** (OSM tag survey, ranks 101-121). Each genus has a medium and a small model, and all are within budget:

  | Genus | Medium cover | Small cover | Target |
  |---|---|---|---|
  | *Diospyros* (persimmon) | 0.87 | 0.96 | 0.85 |
  | *Lagunaria* (Norfolk Island hibiscus) | 0.86 | 0.94 | 0.85 |
  | *Broussonetia* (paper mulberry) | 0.91 | 0.90 | 0.85 |
  | *Handroanthus* and *Tabebuia* (ipê, pink poui) | 0.84 | 0.89 | 0.78, a sourced open crown |
  | *Angophora* (*A. costata*; small *A. hispida*) | 0.80 | 0.94 | 0.78, a sourced open crown |
  | *Toona* (Chinese toon) | 0.79 | 0.93 | 0.78, a sourced half-open crown |

  - **Cards:** leaf cards are herbarium sheets: Naturalis, RBGE and NSW (CC0, and CC BY 4.0 for *A. hispida*), each at most 50% over true size. Barks are CC0, CC BY or public domain.
  - **Persimmon:** carries 30 fruit (`fruit_persimmon`).
  - **Taxa 1.30.0:**
    - 41 species fixes for synonyms and inventory spellings, checked against the GBIF Backbone (for example *Lagunaria patersonii*, old *Tabebuia* names, *Cedrela sinensis*);
    - *Lagunaria* becomes `broad_round`;
    - *Handroanthus* and *Tabebuia* become evergreen, with a dry-season bare spell;
    - a species rule for *Angophora hispida* (`small_multistem`).
  - **Phenology profiles 1.9.0:** `diospyros` gives autumn colour, and fruit from solstice +100 to +177. `handroanthus` gives the dry-season bare spell.
- **The default licence string for exported models** now reads "textures: see their own credits" instead of "textures generated here". Many of them use photo textures, and their credits were already right. The jacaranda keeps its own string. Only that field of `library.json` changes for existing models.
- **Batch A rework: fuller crowns for the six genera of 27 December.** Their leaf cards were too sparse or too small, so the crowns read as twigs. The rework has new cards, more cards per twig and fewer triangles in the finest branches. Shapes and budgets are unchanged.
  - **Cards:**
    - *Zelkova*: Naturalis L.3986576, CC0, a vigorous leafy shoot, alpha fill 0.34.
    - *Koelreuteria*: RBGE E01358452, CC0.
    - *Styphnolobium*: the existing sheet refit to the card (`fit: bottom`).
    - Each card is drawn at most 50% over the leaves' true size, measured from the sheet's ruler.
  - **Cover** (row envelope, target 0.85), medium / small:

    | Genus | Medium | Small |
    |---|---|---|
    | *Koelreuteria* | 0.87 | 0.93 |
    | *Chamaecyparis* | 0.88 | 0.91 (unchanged) |
    | *Styphnolobium* | 0.87 | 0.89 |
    | *Zelkova* | 0.76 (was 0.42) | 0.92 |
    | *Cinnamomum* | 0.80 | 0.86 |
    | *Persea* | 0.76 | 0.87 |

    The three mediums below 0.85 are the best reached within the budget and the card limit.
- `make_textures.py`: cards can be fitted to the frame (`fit: bottom`), and the minimum blob area can be set for herbarium sheets (`min_area`).
- `library_build.py` builds each model with `build_model`, as the vegetation stage does, so a `foliage_normals` entry is applied and checked there too. The output is unchanged.
- **Small fixes:** the ʻōhiʻa catalogue entry moves inside `models`, where the checks see it. Six texture licences read "CC0 1.0" like the rest.
- **Autumn and winter forms for the five deciduous shrubs** (owner, hub #65, 28 Dec 2026: "Yes, this is good [...] Please go ahead with the PR and merge."): bush rose, *Rosa rugosa*, mophead and panicle hydrangea and guelder rose, with their low versions. The leaves colour and fall by the plant's profile. Bare twigs stand inside the leaves all year and show when they have gone, and the hydrangeas keep some dead heads.
- **Fuller shrubs when they stand alone** (same approval). Fourteen of the 22 shrubs showed a smooth dark core with leaves stuck on and some flowers in the air: ten evergreens, and all the deciduous ones but the bush rose. They now have:
  - back faces on the leaf cards of the upper crown, so the far side shows;
  - an uneven core in the plant's own leaf colours, lit like the crown;
  - flowers set further into the leaves.
- **Triangles:** bush rose 592 to 616, hydrangea 1,060 to 1,160, panicle hydrangea 512 to 636, rugosa rose 744 to 872, guelder rose 972 to 1,278, and the ten evergreens from 540–868 to 674–1,106. Low versions stay at 300 or fewer. Heights are unchanged, and footprint radii change by 2 cm at most.
- **Catalogue:** the first fifteen tufts now have entries (the checks passed them over until now), and the shrubs' texture lists are complete.
- The lavenders, the clipped balls, the agaves, the aloe, the grasses and every tree model are unchanged.

## [1.40.0]

- **Autumn and winter forms for the five deciduous shrubs** (owner, hub #65, 28 Dec 2026: "Yes, this is good [...] Please go ahead with the PR and merge."): bush rose, *Rosa rugosa*, mophead and panicle hydrangea and guelder rose, with their low versions. The leaves colour and fall by the plant's profile. Bare twigs stand inside the leaves all year and show when they have gone, and the hydrangeas keep some dead heads.
- **Fuller shrubs when they stand alone** (same approval). Fourteen of the 22 shrubs showed a smooth dark core with leaves stuck on and some flowers in the air: ten evergreens, and all the deciduous ones but the bush rose. They now have:
  - back faces on the leaf cards of the upper crown, so the far side shows;
  - an uneven core in the plant's own leaf colours, lit like the crown;
  - flowers set further into the leaves.
- **Triangles:** bush rose 592 to 616, hydrangea 1,060 to 1,160, panicle hydrangea 512 to 636, rugosa rose 744 to 872, guelder rose 972 to 1,278, and the ten evergreens from 540–868 to 674–1,106. Low versions stay at 300 or fewer. Heights are unchanged, and footprint radii change by 2 cm at most.
- **Catalogue:** the first fifteen tufts now have entries (the checks passed them over until now), and the shrubs' texture lists are complete.
- The lavenders, the clipped balls, the agaves, the aloe, the grasses and every tree model are unchanged.

## [1.39.0]

- **No more dashes above the first fifteen grass tufts** (owner, hub #65, 28 Dec 2026, from before and after pictures). Textures repeat, so a card that reached the very top of its image showed the image's opaque foot as thin dashes in the air above the plant. These cards now stop 2% short, as the newer grasses' already did. Only the texture coordinates of the 15 models change: their shapes, normals, triangles and textures do not.

## [1.38.0]

- **Small plants: grasses, garden shrubs and succulents** (owner, hub #65, 28 Dec 2026: "Yes, they are to go in the library"). 47 generated models by the small-plants agent (`flora`), from its own sourced reports. Leaves, flowers and seed heads are drawn in code, so there is no photo and no credit. ADR 0132, second amendment.
  - *Grasses* (7 models, 12–64 triangles): pīngao and spinifex, each also `_flowering`, deergrass, kikuyu and paspalum.
  - *Flowering shrubs* (11, 296–1,060): oleander, bougainvillea, hibiscus, bush rose, *Rosa rugosa*, mophead and panicle hydrangea, two lavenders, laurustinus and guelder rose.
  - *Evergreen and hedge shrubs* (8, 296–836): kohuhu, its dwarf ball, tobira, a broad-leaved and a box-leaved hebe, box, a clipped box ball and red robin.
  - *Succulents* (3, 448–1,180): *Agave attenuata*, *Agave americana* and *Aloe maculata*.
  - *Low versions* (18 `_low` models, 192–298) of the shrubs over 300 triangles, tied to the full model by `low_of`.
- **Real sizes:** every small plant, the first fifteen tufts included, has `size_m` (height and footprint radius in metres). The build checks sizes and low versions (`instancing.check_small_plants`).
- **Seasons:** 19 new phenology profiles (4 grass, 15 shrub). Flowers and seed heads show only in their windows. Many exact dates and colours are estimates, marked so. Leaves do not change with the season yet, so the deciduous shrubs (roses, hydrangeas, guelder rose) stay green in winter.
- **Where they appear:** no shrub is used in a product until a placement asks for it. Taxa 1.29.0 adds seven grass names to the `plants` table, so an inventory record of one of those grasses is drawn as its tuft.
- The existing models are unchanged.

## [1.37.0]

- Taxa 1.27.0: genus fixes for 25 names that OpenStreetMap trees carry in the `genus` tag but that are not genera, found by extending the QLever tag survey (26 Dec 2026) to the 300 most-tagged values. Common names: Mango, Birch, Linden, Basswood, Ash, Elm, Walnut, Chestnut, Beech, Fir, Cottonwood, Poplar, Mulberry and Mullberry, German *Apfel*, French *Chêne*, Portuguese *Coqueiro* and *Jambalão*, and Pindo. Misspellings: *Thuya*, *Cypressus*. Segregate genera, mapped to the library's genus: *Hesperotropsis* to *Hesperocyparis*, *Hedlundia* and *Scandosorbus* to *Sorbus*, *Macromeles* to *Malus*. About 3,900 tagged trees that resolved to nothing now get their genus's model or form. Ambiguous names (Cedar, *Kastanie*, *Palmera*) are left alone. No model changes.

## [1.36.0]

- **Top-100 genera, batch C** (owner, hub #41: models for the 100 genera most tagged on OpenStreetMap trees). Six more genera that had no model, each with a medium and a small EZ-Tree model (seed 12345), species-true textures and a sourced form report. Side-view leaf cover is the corrected measure (1 cm pixels at true height, texels with alpha ≥ 0.5, row envelope). Several are Santiago de Chile street trees. The she-oaks (*Casuarina* and *Allocasuarina*) were left out after the gallery review: flat branchlet cards read as slabs, so they wait for the fine-needle form (owner, hub #65, 28 Dec 2026); their name fixes are in taxa 1.26.0. OSM tag counts are from the QLever survey (26 Dec 2026).
  - *Lophostemon* (brush box, *L. confertus*, 2.8k): `lophostemon_medium` (18,832, a dense dark oval on a clean trunk, 0.86); `lophostemon_small` (11,208, 0.89). Leaf whorl: iNaturalist photo 395632842 (Scott W. Gavins), CC BY 4.0; salmon-pink bark: Forest and Kim Starr, CC BY 3.0.
  - *Nothofagus* (southern beech, 3.0k): `nothofagus_medium` (evergreen coigüe *N. dombeyi* and the NZ and Australian beeches, 18,728, an ovoid crown of level limbs, 0.85); `nothofagus_small` (deciduous ñire *N. antarctica* and the other deciduous species, 11,176, 0.78, sparse tiers on near-vertical stems). No shared group, so short evergreen beeches do not draw the deciduous model. Leaves: Sydney Parkinson's *N. betuloides* watercolour and Hooker's *Flora Antarctica* plate (W. H. Fitch), public domain; bark: Krzysztof Ziarnek (Kenraiz), CC BY 4.0.
  - *Luma* (arrayán, *L. apiculata*, 3.5k): `luma_medium` (16,674, a multi-stemmed dense crown, bare to about 2 m so the bark shows, 0.88); `luma_small` (11,064, 0.91). Leaf: Daderot, CC0; cinnamon bark peeling to cream: Jamesjhawkins, CC0.
  - *Maytenus* (maitén, *M. boaria*, 2.5k): `maytenus_medium` (19,436, a weeping evergreen of fine pendulous twigs, 0.91); `maytenus_small` (10,788, 0.92). Leaf: Herbario SQF, CC BY 4.0; bark: iNaturalist photo 90416139 (Chris Ecroyd), CC BY 4.0.
  - *Parrotia* (Persian ironwood, *P. persica*, 2.2k): `parrotia_medium` (16,392, a broad low dome, 0.91); `parrotia_small` (the upright 'Vanessa', 9,570, 0.95). Leaf: iNaturalist photo 645806018 (jamie-aa), CC BY 4.0; bark: iNaturalist photo 295311992 (anneleen_kool), CC0. Red, orange and yellow autumn palette proposed for a phenology profile.
  - *Quillaja* (quillay, *Q. saponaria*, 1.9k): `quillaja_medium` (19,680, a dense rounded evergreen, 0.87); `quillaja_small` (11,700, 0.92). Leaf: a pressed shoot, Royal Botanic Garden Edinburgh herbarium E00822498 (wild, Tiltil, Chile), CC0; bark: Krzysztof Ziarnek (Kenraiz), CC BY 4.0.
- Taxa 1.26.0: deciduous southern beeches as species rules with leaf `D`; name fixes for the seven genera, synonyms checked against the GBIF backbone (old *Tristania* names → *Lophostemon*, *Casuarina* names now in *Allocasuarina*, *Nothofagus procera* and *nervosa* → *N. alpina*, *Quillaja smegmadermos* → *Q. saponaria*, *Maytenus chilensis* → *M. boaria*, and misspellings).

## [1.35.0]

- **Top-100 genera, batch B** (owner, hub #41: models for the 100 genera most tagged on OpenStreetMap trees). Six more genera that had no model, each with a medium and a small EZ-Tree model (seed 12345, `group` per genus), species-true leaf and bark textures, and a sourced form report. Side-view leaf cover was measured on every model with the corrected measure (1 cm pixels at true height, only texels with alpha ≥ 0.5), after the first gallery review found the earlier measure overcounted sparse cards; four mediums were reworked with denser leaf cards. OSM tag counts are from the QLever survey (26 Dec 2026).
  - *Larix* (larch, *L. decidua*, 6.1k OSM trees): `larix_medium` (19,692 triangles, 22 m, an open tiered cone of downswept branches, cover 0.78); `larix_small` (11,136, 0.87). Leaf: iNaturalist photo 271945156 (Stephen James McWilliam), CC0, a spring long shoot; bark: MONGO, public domain. Deciduous (gold autumn: the existing `larix` phenology profile).
  - *Metasequoia* (dawn redwood, *M. glyptostroboides*, 2.7k): `metasequoia_medium` (19,512, 25 m, a dense narrow feathery cone, cover 0.90); `metasequoia_small` (11,888, 0.87). Leaf: Wouter Hagens, public domain, a spray of branchlets; bark: Darij & Ana, CC BY 2.0. Deciduous (the existing red-bronze `metasequoia` profile).
  - *Paulownia* (*P. tomentosa*, 4.3k): `paulownia_medium` (19,680, a broad rounded crown of very large heart-shaped leaves, cover 0.82; the leaf draws within +50% of true size up to about 12 m); `paulownia_small` (4,836, 0.85). Leaf: Siebold and Zuccarini, *Flora Japonica* plate 10, public domain; bark: Alex Abair, CC BY 4.0.
  - *Pterocarya* (wingnut, *P. fraxinifolia*, 3.5k): `pterocarya_medium` (18,312, a broad low dome on heavy limbs, cover 0.88); `pterocarya_small` (4,464, 0.92). Leaf: a pressed *P. stenoptera* shoot (no free *P. fraxinifolia* leaf on a plain background was found), iNaturalist, CC0; bark: Sascha Haberkorn, iNaturalist, CC0.
  - *Azadirachta* (neem, *A. indica*, 4.0k): `azadirachta_medium` (16,872, a dense rounded evergreen crown, cover 0.88); `azadirachta_small` (8,736, 0.91). Leaf: iNaturalist photo 763370938 (Mitul and Vijul Singh), CC BY 4.0, a young shoot crowded with pinnate leaves; bark: Biswarup Ganguly, CC BY 3.0.
  - *Tipuana* (tipu tree, *T. tipu*, 3.5k): `tipuana_medium` (13,052, a broad flat-topped canopy wider than tall, cover 0.85); `tipuana_small` (6,084, 0.90). Leaf: iNaturalist photo 719651747 (Wallace Carneiro Almeida), CC BY 4.0, a spray of young leaves; bark: CamaraDeLobos, CC BY 4.0. Evergreen here, with a short spring leaf drop left to a phenology profile.
- Taxa 1.25.0: *Tipuana* leaf habit `E`; name fixes for the six genera, with synonyms checked against the GBIF backbone (*Larix leptolepis* → *L. kaempferi*, *L. russica* → *L. sibirica*, *L. dahurica* → *L. gmelinii*, *Paulownia imperialis* → *P. tomentosa*, *Pterocarya caucasica* → *P. fraxinifolia*, *Melia azadirachta* → *Azadirachta indica*, *Tipuana speciosa* → *T. tipu*, and misspellings).

## [1.34.0]

- **Top-100 genera, batch A** (owner, hub #41, 27 Dec 2026: models for the 100 genera most tagged on OpenStreetMap trees). Six genera that had no model, each with a medium and a small EZ-Tree model (seed 12345, `group` per genus), a leaf and a bark texture, and a sourced form report by the M12 agent's genus agents. OSM tag counts are from the QLever survey (26 Dec 2026).
  - *Styphnolobium* (pagoda tree, *S. japonicum*, 22k OSM trees): `styphnolobium_medium` (16,600 triangles), a broad, rounded, fairly open crown on a short trunk; `styphnolobium_small` (7,648). Leaf: Loudon, *Arboretum et Fruticetum Britannicum* (1838), public domain; bark: Commons, public domain (MONGO).
  - *Cinnamomum* (camphor laurel, *C. camphora*, tagged as *Camphora officinarum*, 10.5k): `cinnamomum_medium` (19,486), a dense broad dome wider than tall; `cinnamomum_small` (10,792). Leaf: Auckland Museum herbarium AK355617 (A. E. Wright), CC BY 4.0; bark: John Tann, CC BY 2.0.
  - *Zelkova* (*Z. serrata*, 8.7k): `zelkova_medium` (18,844), an elm-like vase of steep limbs; `zelkova_small` (10,430). Leaf: iNaturalist photo 444800206 (WATANABE Hitoshi), CC BY 4.0; bark: iNaturalist photo 171156091 (Marco Mussita), CC BY 4.0.
  - *Chamaecyparis* (Lawson cypress, *C. lawsoniana*, 8.6k): `chamaecyparis_medium` (19,616), a narrow dense cone furnished to the ground with a nodding top, about three times as tall as wide; `chamaecyparis_small` (11,180; *C. obtusa*, *C. pisifera*). Leaf: Auckland Museum herbarium AK375029 (Ewen Cameron), CC BY 4.0, drawn 36% over true scale on the medium for a closed crown; bark: iNaturalist photo 10985511 (John Brew), CC BY 4.0.
  - *Koelreuteria* (golden rain tree, *K. paniculata*, 7.7k): `koelreuteria_medium` (10,396), a spreading crown wider than tall; `koelreuteria_small` (4,630). Leaf: *The Floral World and Garden Guide* (BHL scan), public domain; bark: Chhe, public domain.
  - *Persea* (avocado, *P. americana*, 7k): `persea_medium` (19,176), a dense low-branched evergreen; `persea_small` (11,616). Leaf: Auckland Museum herbarium AK347201 (Steve Benham), CC BY 4.0; bark: iNaturalist photo 397857946 (Patricio Novoa), CC BY 4.0.
- Taxa 1.24.0: *Koelreuteria* genus form `small_round` → `broad_round` (mature trees 9–13 m, about as wide as tall); misspelling fixes for the six genera (*Koelreutaria*, *Cinnamomun*, *Zelkova seratta* and others) and synonyms checked against the GBIF backbone (*Zelkova crenata* → *Z. carpinifolia*, *Koelreuteria henryi* and *K. formosana* → *K. elegans*, *Cinnamomum zeylanicum* → *C. verum*, *Persea gratissima* → *P. americana*, *Chamaecyparis funebris* → *Cupressus funebris*).

## [1.33.0]

- **Taxa 1.23.0: three genera fixed for the genus-model step** (ADR 0091 amendment, 0.210.0). No model changes.
  - *Agathis*: `conical_conifer` → `tall_emergent`. Kauri are broad-leaved emergents, so *A. robusta* (Queensland kauri) and the bare genus now draw the kauri models instead of pines.
  - *Vachellia*: `desert_broadleaf` → `umbrella_spreading`. Most are savanna umbrella thorns (*tortilis*, *erioloba*, *karroo*, *nilotica*), so the genus now draws the umbrella thorn and fever tree models. Species rules keep the American *V. farnesiana* and *V. constricta* on the desert models.
  - *Hesperocyparis*: a genus entry the same as *Cupressus*, so species without a model of their own draw the cypress models.

## [1.32.0]

- **Tree leaves stand the right way up in glTF viewers.** glTF puts texture v = 0 at the image's top row; the leaf images have their stem at the bottom. Before this, leaf cards drew upside down in CesiumJS, with the leaf tips at the twig (found by the procgen agent on the grass cards, 1.28.0, and checked on trees with marked textures in the gallery).
  - **Generated models (35):** the Phase 2 agent's `card()`, clump spray, ocotillo tufts, `ribbon()` fronds and `fan_blade()` now run v from 1 at the base to 0 at the tip (palms, tree ferns, Norfolk pine, baobabs, pōhutukawa, ʻōhiʻa and others).
  - **Exported models (all 229):** the EZ-Tree exporter writes the leaf part as 1 − v (EZ-Tree's quad has v = 0 at the stem, for three.js's flipped textures), and the jacaranda converter puts v = 0 at the card's top. Only the leaf UVs change, each exactly 1 − v of before; branches, fruit, flowers and textures are unchanged.

## [1.31.0]

- **More OSM tree tags resolve** (owner, hub #41, 27 Dec 2026: "it would be good to have the fallback and additional genera coverage"). Taxa 1.22.0, from the M12 agent's survey of OpenStreetMap `natural=tree` tags worldwide (QLever `osm-planet`, planet of 14 Dec with updates to 26 Dec 2026; 2.14 M species tags and 1.67 M genus tags). No model changes.
  - Crown forms for 21 tagged genera that resolved to nothing, so their trees get a stand-in of the right shape: *Allocasuarina*, *Areca*, *Averrhoa*, *Azadirachta*, *Buxus*, *Cananga*, *Cedrela*, *Chionanthus*, *Cladrastis*, *Cotinus*, *Elaeagnus*, *Gevuina*, *Litchi*, *Mespilus*, *Myrica*, *Phillyrea*, *Psidium*, *Spondias*, *Tetradium*, *Toona* and *Triadica*.
  - Genus fixes for synonyms: *Cerasus* → *Prunus* (Japanese cherries, 17k tags), *Camphora* → *Cinnamomum* (10k), and *Aria* and *Cormus* → *Sorbus*.
  - Genus fixes for common names used as tags: Pear, Apple, Crabapple, Cherry, Olive, Oak, Willow, Maple, Pine, Spruce, Hackberry, Coconut, and Linde, Tilla, Platane, Mangueira and Abacateiro.
  - Tags that resolve to nothing fall from 2.9% to 1.5% of species tags and from 2.5% to 0.9% of genus tags.

## [1.30.0]

- **ʻŌhiʻa lehua (*Metrosideros polymorpha*) for the Hilo test site** (owner, hub #24, 27 Dec 2026: "Can we add the ʻōhiʻa species to our inventory?"): impl's generated form `ohia` (`nz_models.ohia`, seed 7), species-only (`by_shape: false`), built to the M12 agent's sourced form report (USDA Silvics of North America; Little & Skolmen, *Common Forest Trees of Hawaii*; NPS Hawaiʻi Volcanoes; Cole et al. 2025 and others).
  - About 18 m tall on one upright trunk (2-3 stems in about one tree in five), with an open, irregular crown of leaf tufts on stiff, ascending, much-forked limbs, a few dead lower stubs and occasional aerial roots. Narrower and less dense than the pōhutukawa dome, with no limbs on the ground.
  - Lehua blossom card `ohia` (profile `metrosideros-polymorpha`): scarlet-red, #C83C3A (median of Commons photos of lehua: a CC0 close-up from Kauaʻi and Forest and Kim Starr's Hawaiʻi Volcanoes photos, CC BY 3.0), redder and less blue than the pōhutukawa's crimson, mid-March to June in Hawaiʻi.
  - Crown colours (`crown_palette`) photo-sampled from the same sources: glabrous leaf #536130 (weight 2), crown at distance #465036 (1), and a lighter grey-leaved crown #6E7856 (1), standing in for the pubescent form (photo median #828A71, darkened because the tint multiplies the card). Not drawn yet: the red liko flush on new shoots (#C8564F in photos), which needs a per-tree seasonal flush.
  - *M. polymorpha* now draws `ohia`, not `pohutukawa_dome`, through the model's species list; taxa 1.21.0 adds a species rule (`broad_round`, evergreen) in place of the genus's `umbrella_spreading`.

## [1.29.0]

- **Grass tufts lit from above** (owner, hub #47, 27 Dec 2026: lighting option (b)): every grass leaf card gets a back twin 2 cm behind it, and both cards' normals lean 60% upwards. The `leaves_grass_*` materials are single-sided, so CesiumJS no longer negates the normal on the back face of a double-sided card. Before this, the vertical cards caught little light under a high sun and drew dark olive. Heads and flowers are unchanged. Only the 15 grass models' geometry changes; their textures are unchanged.

## [1.28.0]

- **Grass tufts stand upright in glTF viewers:** the tuft cards and strips (`grass_models`) now run texture v from 1 at the base to 0 at the tip, matching glTF's convention (v = 0 is the image's top row) and the grass cards, whose bases are at the bottom of the image. Before this they drew upside down in CesiumJS, with the tips at the ground and the heads at the base (found by the procgen agent). Only the 15 grass models' geometry changes; their textures are unchanged.

## [1.27.0]

- **Grass and tussock tufts for close views** (owner, hub #47, 26 Dec 2026: "Can we generate some grasses for use in very close views?"; species approved 21:46Z): impl's 15 generated tuft models (`grass_models`), registered species-only, with forms from the M12 agent's sourced reports.
  - New Zealand: `tussock_red` (*Chionochloa rubra*, with *C. rigida* and *C. flavescens*), `tussock_silver` (*Poa cita*), `toetoe` (*Austroderia*), `harakeke` (*Phormium tenax* and *P. colensoi*), and `grass_rough`, rough verge grass in seed (cocksfoot, tall fescue).
  - Elsewhere: `marram` (*Calamagrostis arenaria*, syn. *Ammophila arenaria*), `triodia_hummock` (*Triodia*), `pampas` (*Cortaderia selloana*), `bluestem_little` (*Schizachyrium scoparium*, with *Andropogon gerardii*) and `alang_alang` (*Imperata cylindrica*).
  - `_flowering` variants of red tussock, toetoe, harakeke, *Triodia* and alang-alang carry the heads; placement sets their share. Seasonal heads are flower parts drawn in their windows (profiles `grass-<id>`).
  - Toetoe, pampas and harakeke (with their variants) are `size: "tall"`.
  - Photo head cards (make_textures.py kind `card`, cut from a plain sky, colour kept): `flower_toetoe.png` from Bernard Spragg's toetoe plumes (Commons, CC0); `flower_pampas.png` from Pexego's "Plumeiro da pampa – Alvedro" (Commons, public domain); `heads_grass_harakeke.png`, the kōrari stalk, from Kahuroa's "Phormium tenax Piha01" (Commons, public domain); `flower_harakeke.png` from Pseudopanax's flower spike against a blue sky (Commons, public domain; the orange flower form shifted to bright crimson, #C8102E, as the owner asked, on the black kōrari). The other cards are the generator's drawn blades, in the reports' photo-sampled colours.

## [1.26.0]

- `pohutukawa_dome` (impl's generator `nz_models.pohutukawa`, CC BY 4.0): pōhutukawa (*Metrosideros excelsa*) and northern rātā (*M. robusta*) as a broad dome about 1.6 times as wide as tall, on three to five outward-leaning trunks, with low sweeping limbs, tufts of hanging aerial roots and a lumpy shell of leaf clusters Its form was checked claim by claim against sources by the M12 agent (Bergin & Hosking 2006, Allan 1961, NZPCN, the NZ Myrtaceae key, NZ Tree Register trees): the crown's edge falls to about 1.5 m, the low limbs sag towards the ground and one rests on it, and the generator draws the sources' mix of single-, few- and many-trunked trees. The exported `pohutukawa` (an oak preset, which the owner found did not read as the species, hub #47, 24 Dec 2026) is retired.
- `taxa.json` 1.20.0: the umbrella_spreading form draws `pohutukawa_dome`.
- The exported `pohutukawa` (EZ-Tree) is retired; the dome keeps its pōhutukawa blossom cards (`blossom_card`).

## [1.25.0]

- **Malaysian rainforest batch** (owner, hub #47, 25 Dec 2026: "Yes add a Malaysian rainforest batch"): five generated forms (impl's `malaysia_models`) from the M12 agent's sourced form report (Tree Flora of Sabah and Sarawak, PROSEA, ICRAF). All evergreen, species-only:
  - `meranti_red_lowland`: the red merantis *Shorea leprosula* and *S. parvifolia*, also standing in for yellow and white meranti and *Parashorea*: a cauliflower dome on a long clear bole, about 50 m. The bare genus *Shorea* draws it; *S. robusta* (sal) keeps its own model.
  - `seraya_hill`: *S. curtisii*, the same form with its sea-green, grey-green crown (a `crown_palette` from the report's colours).
  - `kapur`: *Dryobalanops aromatica* and *D. lanceolata*: the longest clear bole and a broken crown of separate sub-crowns.
  - `chengal`: *Neobalanocarpus heimii*, with *Hopea odorata* and *Cotylelobium* standing in: straight branches radiating at 40–65° inside a dense, rounded crown about as wide as deep (crown base at about 60% of the height, as the report gives). The crown shape is inferred from the related *Hopea*.
  - `hopea_subcanopy`: *Hopea nervosa*, giam, and *Vatica*: a narrow tiered crown with flying buttresses and stilt roots, about 24 m.
  - *Anisoptera* is added to `keruing`.
- Taxa 1.19.0: genus rules for *Dryobalanops*, *Neobalanocarpus*, *Hopea*, *Parashorea*, *Anisoptera*, *Vatica* and *Cotylelobium*. The genus-family table gains these seven (GBIF Backbone, exact matches).

## [1.24.0]

- **Seventeen generated iconic forms registered** (impl's iconic forms 2 and 3, from the M12 agent's sourced form reports; owner's second iconic list, hub #47). Every one is species-only (`by_shape: false`), chosen by its taxon:
  - New Zealand: `kauri_mature` and `kauri_ricker` (*Agathis australis*, one size group: the ricker up to 25 m, the mature emergent from 20 m), `nikau_palm` (*Rhopalostylis sapida*).
  - Africa: `quiver_tree` (*Aloidendron dichotomum*), `kigelia_sausage` (*Kigelia africana*, with its hanging fruit as a fixed `pods_kigelia` part), `umbrella_thorn_flat` and `umbrella_thorn_round` (*Vachellia tortilis*, one size group).
  - South America: `wax_palm` (*Ceroxylon quindiuense*), `ombu` (*Phytolacca dioica*), `silk_floss` (*Ceiba speciosa*).
  - Southeast Asia: `tualang` (*Koompassia excelsa*), `keruing` (the genus *Dipterocarpus*).
  - North America: `bristlecone_strip` and `bristlecone_young` (*Pinus longaeva*, *P. aristata*, one size group), `montezuma_cypress` (*Taxodium mucronatum*).
  - Socotra and the Pacific: `dragon_blood` (*Dracaena cinnabari*), `pandanus` (*Pandanus tectorius*, with a fixed `pods_pandanus` part).
- Taxa 1.18.0: genus rules for *Aloidendron*, *Kigelia*, *Ceroxylon*, *Phytolacca*, *Dracaena* and *Pandanus*, and the synonyms *Aloe dichotoma*, *Chorisia speciosa* and *Acacia tortilis*. The genus-family table gains five genera (GBIF Backbone, exact matches).
- The catalogue gives each model's sourced references and its form report.

## [1.23.0]

- **The golden shower tree's hanging racemes** (owner, hub #47, 25 Dec 2026: "the long hanging clusters of bright yellow blooms ... are very distinctive"; "build the flower nodes as suggested"; after the first renders: "very bright yellow and dense ... increasing the brightness and doubling the density"). `cassia_fistula` gains a `flower_cassia` part, which the near tiles draw only in its blossom window (profile `cassia-fistula`, about 7 Apr–11 Jun in India):
  - 380 racemes of about 45 cm (1.9 times the first 200: exactly double would pass the budget) (Cassia notes: 35 ± 10 cm, range 20–60 cm; 50–300 per tree, unsourced), hanging straight down, singly or up to four together, from the outer twig tips 4–10.5 m up on the 11 m tree. Each is two crossed see-through cards (4 triangles).
  - Texture `flower_cassia.png`: one hanging raceme (iNaturalist 10643975, Marco Mussita, CC BY 4.0, Luang Prabang), cut out from the foliage by a yellow key and brought to a golden yellow (target mean 250, 212, 20, measured 243, 212, 20, with half the red channel at full; the photo's was a greenish 194, 186, 50).
  - To fit the racemes in the 20,000-triangle budget, the tree has 9 leaf cards per twig, not 10 (the sources say the crown is often thinned in flower). EZ-Tree's random stream is shared, so the whole tree regenerates from the same recipe: its branch layout differs from 1.22.0 and the pods sit in new places. Triangles: branches 5,848, leaves 11,880, pods 720, racemes 1,520, so 19,968 in all. Raising the raceme count changes only the racemes (their own random stream).
- `eztree_export.mjs`: an optional `_flower` spec alongside `_fruit` (part `flower_<kind>`, `flower: true`), and a `cross` shape. The other five fruiting models export byte-identical.
- `make_textures.py`: kind `flower` with `"background": "foliage"` (a yellow key) and `mean_colour`; flower textures keep their colour. Every other texture is unchanged.

## [1.22.0]

- **Fruit at the twig tips and hanging pods** (owner, hub #47, 24 Dec 2026: "Yes to fruit - these are a key feature of those species"). Each model draws its fruit only inside its profile's fruit window:
  - `artocarpus_altilis` (breadfruit): 40 fruit of about 20 × 16 cm, singly or in twos and threes, hanging on short stalks at the twig tips just inside the leaf tufts, 3–13 m up in the outer crown (Ragone 2006: "Male flowers and fruits develop at the tips of branches"). The count is derived from 150–200 fruits a year; the stalk length is unsourced. Profile `artocarpus-altilis`: the main crop, solstice −30..+120.
  - `cassia_fistula` (golden shower tree): 60 ripe pods, 45 cm long and 2 cm thick (ICRAF, PROSEA, Flora of China), hanging straight down in loose bunches of 2–6 below the outer foliage, 4.7–8.1 m up on the 11 m tree. Count and bunching are unsourced. Profile `cassia-fistula`: the dark pods from about December to September (Troup: they start to fall in April–May, and old pods often hang on into September), so they hang among the yellow racemes in the bloom. The green-pod months (August–November) are not drawn, because one fruit node has one texture.
- **Photo textures for every fruit:** `fruit_breadfruit.png` (iNaturalist 32673741, Samuel Brown, CC BY 4.0, Samoa) and `fruit_cassia_pod.png` (iNaturalist 661403245, Aparna Shyam, CC BY 4.0, India). The jackfruit, durian and fig photo textures, which 0.129.0 shipped as their generated stand-ins because the textures index missed them, are now in the index too. 0.129.0 added the jackfruit, durian and fig fruit parts without bumping this library's version; 1.22.0 records them.
- `cassia_fistula` no longer has a flower card (owner, hub #47, 25 Dec 2026). The card turned the leaf cards yellow; it didn't draw the long hanging racemes. Cassia keeps its gold crown tint from afar in its flowering window (profile `cassia-fistula`, about 7 Apr–11 Jun in India). Hanging raceme geometry follows with the flower node. `leaf_cassia_blossom.png` (iNaturalist 662101032, Suhas Saya, CC BY 4.0) is removed from the library and from `texture_sources.json`.
- `eztree_export.mjs`: a `tips` placement (fruit hanging below the ends of branches of the given levels, on a short stalk, optionally in the outer crown only) and a `pod` shape (an open tube of `sides` × `sections`, bowed by `curve`). The four existing fruiting models export byte-identical (56 of 56 files).
- Triangles with fruit: breadfruit 14,636 + 1,440 = 16,076; golden shower tree 19,048 + 720 = 19,768 (3-sided pods keep it under 20,000).

## [1.21.0]

- **Iconic species, second list, completed** (owner, hub #47, 24 Dec 2026): ten models of seven species, each tuned to a sourced form report (`Forms_iconic/` reports; every number with a source, estimates marked), with drawn leaf sizes checked against the real leaf length:
  - `garcinia_mangostana` (mangosteen): a dense, dark-green broad pyramid on a single straight trunk (crown palette an estimate). It also takes the other *Garcinia* species, which share its form; *G. madruno* outnumbers mangosteen in the inventories. "Rheedia" now maps to *Garcinia*.
  - `artocarpus_heterophyllus` (jackfruit): a rounded dome branching low from a stout trunk.
  - `artocarpus_altilis` (breadfruit): a rounded dome with one large lobed leaf per card, at its true size of about 45 cm (an 1899 Rarotonga herbarium sheet). "Artocarpus communis" and "A. incisus" map to it.
  - `pinus_thunbergii` (Japanese black pine, wild coastal tree, 9–40 m) and `pinus_thunbergii_small` (the garden and street tree the inventories mostly hold): a leaning trunk with heavy wind-shaped limbs and flat tufted needle clouds, on dark plated bark. `pinus_thunbergii_upright` and `pinus_thunbergii_small_upright` are the same trees standing nearly upright (3–6°), as sheltered and street pines grow; coastal stems lean with the wind (Shirahata et al. 2016). All four share one group and similar crown ratios, so about half the pines of a size are drawn upright (owner, hub #47: "as long as they don't all look the same").
  - `ficus_sycomorus` (sycamore fig): a broad, dense, low dome about one and a half times as wide as tall, on a massive trunk with smooth yellowish-grey bark (form `umbrella_spreading`).
  - `khaya_senegalensis` (African mahogany): a straight clean bole under heavy limbs and a dense rounded crown, on grey bark flaking in round scales. *K. ivorensis*, *K. anthotheca* and *K. nyasica*, forest emergents, take `tall_emergent`. "Swietenia senegalensis" now maps here, not to the Swietenia model.
  - `shorea_robusta` (sal): a tall clean bole with no buttresses under a dome crown. Only the species maps to it; the South-East Asian *Shorea* keep their genus form.
- `macadamia_integrifolia`: a leafy-shoot spray card (iNaturalist 324965868, CC BY 4.0) in place of the single whorl, so the crown reads dense, as the sources describe it (owner, hub #47); leaves draw at about 14 cm (real 7–15 cm). The African mahogany has a spray card for the same reason.
- Before this release, the Japanese black pine was drawn as the generic pine and the sycamore fig as the street fig. The other five matched no model.
- Leaf and bark textures from iNaturalist research-grade observations, Wikimedia Commons, Naturalis and old botanical plates (CC BY 3.0–4.0, CC0 or public domain; credited in `library.json`).
- The sycamore fig, African mahogany and sal thin or lose their leaves in the dry season. They are evergreen in `taxa.json` and `models.json`, and their dry spells come from their dry-season profiles.
- taxa 1.17.0: genus rules for `Garcinia`, `Artocarpus` and `Khaya`; species rules; and name fixes.
- `vegetation-genus-family.csv`: rows for Khaya and Shorea.
- `make_textures.py`: opt-in keys for the macadamia card: `rotate` (degrees), and in green-key mode `hole_max` (fill only small enclosed holes, e.g. flash highlights) and `min_area` (drop stray pieces). Every other texture is unchanged.

## [1.20.0]

- **Iconic species, second list, continued** (owner, hub #47, 24 Dec 2026): seven species models, each tuned to a sourced form report (`Forms_iconic/` reports; every number with a source, estimates marked). Drawn leaf sizes are checked against the real leaf length. Before this release none of the seven matched a model except the golden shower tree, which was drawn as a generic multi-stemmed shrub:
  - `combretum_imberbe` (leadwood): a single, slightly crooked trunk with heavy spreading limbs under an open, irregular, grey-green crown (crown palette an estimate), on the "snakeskin" bark of small rectangular plates.
  - `embothrium_coccineum` (notro, Chilean firebush): a small multi-stemmed evergreen tree with a flower card of its scarlet spring flowers.
  - `cassia_fistula` (golden shower tree): an open spreading crown with a flower card of the long hanging yellow racemes. Only *Cassia fistula* maps to it. Other *Cassia* species, such as the pink-flowered ones, keep their own form, and the old *Cassia* names of *Senna* species now map to *Senna*.
  - `paubrasilia_echinata` (pau-brasil, brazilwood): an open rounded crown of small leaflets on dark flaking bark with orange-red patches, with a flower card. "Caesalpinia echinata" now maps to it.
  - `macadamia_integrifolia` (macadamia; also *M. tetraphylla*): the open-grown park tree that the inventories hold, with a flower card of the cream racemes.
  - `pterocarpus_indicus` (narra, angsana): a broad dome about as wide as tall, with drooping outer shoots and a flower card of its golden bursts. Only the species maps to it; other *Pterocarpus* species keep the genus form.
  - `cyrtophyllum_fragrans` (tembusu): near-horizontal tiers of limbs on a straight trunk (form `tiered_broadleaf`). "Fagraea fragrans" and its synonyms map to it; the genus *Fagraea* stays separate.
- Leaf, bark and flower textures from iNaturalist research-grade observations and Wikimedia Commons (CC BY 2.0–4.0, CC0 or public domain; credited in `library.json`).
- The leadwood, golden shower tree and narra lose some or all of their leaves in the dry season. They are evergreen in `taxa.json` and `models.json`, and their dry spells come from their dry-season profiles.
- taxa 1.16.0: genus rules for `Combretum`, `Embothrium`, `Paubrasilia`, `Macadamia`, `Pterocarpus`, `Cyrtophyllum` and `Senna`; species rules; `Cassia` as `broad_round`; and name fixes.
- `vegetation-genus-family.csv`: rows for Embothrium, Paubrasilia and Cyrtophyllum.

## [1.19.0]

- **Iconic species, second list, continued** (owner, hub #47, 24 Dec 2026; "keep all those you have suggested … ensure the forms are appropriate (from an ecologist's perspective)"): ten models of six species, each tuned to a sourced form report (`Forms_iconic/` reports; every number with a source, estimates marked):
  - `sequoiadendron_giganteum` (giant sequoia, old grove tree, 55–100 m) and `sequoiadendron_giganteum_small` (young spire, up to 60 m), one group: a massive column, flared at the base, with cinnamon bark under a rounded crown high up, and the narrow young cone. It was drawn as the coast redwood.
  - `quercus_suber` (cork oak): a short trunk in thick grey furrowed cork under a broad, irregular dome, on its own cork bark, with the holm oak's leaf spray (the two leaves are alike; the single-leaf cork oak card read 5–10× too large) and a grey-green crown palette (an estimate). It was drawn as the holm oak.
  - `tectona_grandis` (teak, natural tree, 26–60 m) and `tectona_grandis_small` (plantation and street tree): a straight clear bole under an open crown of very large leaves, the leaf card at true size.
  - `sclerocarya_birrea` (marula): a single grey trunk under a broad round crown of pinnate leaves.
  - `colophospermum_mopane` (cathedral mopane) and `colophospermum_mopane_small` (woodland mopane): an upright, narrow crown of butterfly-shaped leaves on dark, deeply fissured bark.
  - `durio_zibethinus` (durian, village tree, 16–45 m) and `durio_zibethinus_small` (orchard tree): a single straight trunk to the top, with near-horizontal limbs.
- Before this release teak, marula, mopane and durian matched no model and were drawn by crown shape alone.
- Leaf and bark textures from Wikimedia Commons, the Wellcome Collection and iNaturalist research-grade observations (CC BY 4.0, CC0 or public domain; credited in `library.json`).
- Teak, marula and mopane lose their leaves in the dry season. As agreed with the Phase 2 agent, they are evergreen in `taxa.json` and `models.json`, and their bare spell comes only from their dry-season profiles (#156).
- taxa 1.15.0: genus rules for `Sclerocarya`, `Colophospermum`, `Tectona` and `Durio`, and name fixes, including the synonyms *Sclerocarya caffra*, *Hardwickia mopane*, *Copaifera mopane* and *Wellingtonia gigantea*. "Sequoiadendron giganteum" leaves `sequoia_medium`, and "Quercus suber" leaves `quercus_ilex`.

## [1.18.0]

- **Iconic species, second list** (owner, hub #47, 24 Dec 2026): six species models, each tuned to a sourced form report (`Forms_iconic/` reports; every number with a source, estimates marked):
  - `dacrydium_cupressinum` (rimu): an adult podocarp, 30 m, with a long bare bole, a few spreading limbs and hanging needle tassels. It was drawn as a generic pine.
  - `fitzroya_cupressoides` (alerce): a straight columnar trunk, about 2 m thick, under a narrow crown of several leaders (form `columnar_conifer`). It was drawn as a generic pine.
  - `eucalyptus_regnans` (mountain ash, old growth, 62–110 m) and `eucalyptus_regnans_small` (regrowth, a narrow cone, up to 68 m), one group: a long pole bole under a small, high crown, on the smooth pale upper bark. It was drawn as the river red gum.
  - `eucalyptus_deglupta` (rainbow eucalyptus): the park tree, an open spreading crown on a long bole, with the multicoloured bark kept in its real colours.
  - `ficus_religiosa` (sacred fig, peepal, bodhi tree): a broad, irregular, spreading dome on a short stout trunk, with its own heart-shaped, drip-tipped leaf and pale grey bark. It was drawn as the street fig.
  - `vachellia_xanthophloea` (fever tree): a low fork into ascending limbs under a flat, open top, with the yellow bark. "Acacia xanthophloea" now maps to it; it was drawn as the Australian wattle.
- Leaf and bark textures of each species from Wikimedia Commons, Auckland Museum herbarium sheets and iNaturalist research-grade observations (CC BY or CC0; credited in `library.json`).
- The fever tree is drawn evergreen until its dry-season profile (#156) lands.
- `make_textures.py`, three opt-in entry keys (existing textures unchanged): `"tile": "separable"` (tiling one axis at a time, no cross seam; on the rainbow eucalyptus and fever tree barks), `"mean_colour"` (a bark photo taken in shade scaled to its sourced colour; the fever tree's lemon-yellow, an estimate) and `"background": "green"` (a green key for leaves on a mixed background).
- taxa 1.14.0: species rules for the six species, `Fitzroya` as `columnar_conifer`, and name fixes.

## [1.17.0]

- **Flower cards** (blossom level 2; owner's §5.4 approval on hub #47, 24 Dec 2026; impl's #153): 21 models name a `blossom_card`, so in their flowering window real flower photos replace part of the leaves up close. Kinds and models:
  - `prunus_serrulata` (double pink 'Kanzan', with its bronze young leaves kept as leaf through `leaf_hue`), `prunus_cerasifera`, `magnolia_small`, `jacaranda` and `pohutukawa`, one model each;
  - `pyrus`, `malus`, `cornus` (*C. florida* bracts), `aesculus` (horse chestnut candles), `sorbus`, `robinia`, `crataegus` and `sophora` (kōwhai), on each genus's `_medium` and `_small` models.
  - The 13 card photos are of the species itself, from Wikimedia Commons and iNaturalist research-grade observations (CC0, CC BY or public domain; each credited in `library.json`). The library scales each card's flower pixels to the species' sourced blossom colour; leaves, buds and twigs keep the photo's colour.
- `scripts/spike_instancing/blossom_cards.py`: the colour-preserving cutout for texture entries of kind `<kind>_blossom` (`make_textures.py`); an entry's `leaf_hue` is carried into `textures.json`.

## [1.16.0]

- Batch 11 (hub #47): the owner's iconic species. Every form was checked against published sources before modelling (the M12 agent's form reports: floras, monographs and measured trees; values without a source are marked as judgements in the generators' docstrings).
  - **Generated forms** (impl's generators, `emergent_models`, `stiltpalm_models`, `baobab_models`), CC BY 4.0:
    - `ceiba_emergent` (kapok, *Ceiba pentandra*: a tall clear bole on plank buttresses, a flat crown of whorled limbs above the canopy);
    - `dinizia_emergent` (angelim vermelho, *Dinizia excelsa*: fluted buttresses, fine bipinnate foliage);
    - `dipteryx_emergent` (cumaru, *Dipteryx micrantha*);
    - `socratea_palm` (walking palm, *Socratea exorrhiza*: an open cone of stilt roots) and `iriartea_palm` (*Iriartea deltoidea*: a dense cone of spiny stilt roots, a swollen stem on some trees);
    - `baobab_digitata` (African baobab; also *A. kilima*), `baobab_grandidieri` (a tall column with a flat crown; also *A. za*, *A. perrieri* and *A. suarezensis*) and `baobab_gregorii` (the bottle-shaped boab; also *A. rubrostipa* and *A. madagascariensis*).
    - *Ceiba pentandra* and *Dinizia excelsa* leave the generic `umbrella_emergent`, which keeps *Parkia*.
  - **Species models** (EZ-Tree, no group, every height): `swietenia_macrophylla` (big-leaf mahogany: a long clear bole, an umbrella crown on heavy rising limbs), `hevea_brasiliensis` (rubber tree, the wild form: a slender bole under an open, conical crown; also *H. guianensis* and *H. pauciflora*) and `carapa_guianensis` (andiroba: a long cylindrical bole under a dense, rounded crown; also *C. surinamensis*). Leaf and bark textures are of the species itself, from Wikimedia Commons, iNaturalist research-grade observations, the Auckland Museum herbarium and a public-domain 1828 plate (each credited in `library.json`).
- `taxa.json` 1.13.0: a `baobab` form; genera Adansonia, Dinizia, Dipteryx, Socratea, Iriartea, Swietenia, Hevea and Carapa; *Swietenia mahagoni* and *S. humilis* (small, rounded crowns) go to the broad round form; four `species_fixes`. Kapok, the baobabs and mahogany are drawn evergreen until a dry-season leaf-off phase exists (impl's branch `dry-season`); a temperate deciduous profile would give them autumn colour and a winter leaf-off, which is wrong for them.
- `scripts/spike_instancing/make_textures.py`: an opt-in `fill_holes` key for leaf cutouts (pale highlights on botanical plates); no existing texture changes.

## [1.15.0]

- Eight generated forms (impl's generators, 0.105.0, #146), registered as library models, CC BY 4.0:
  - `norfolk_pine` (*Araucaria heterophylla* and *A. columnaris*: whorled tiers; off `araucaria_medium`);
  - `terminalia` (tropical almond: pagoda tiers);
  - `banyan` (*Ficus benghalensis*, Moreton Bay fig: prop roots);
  - `mangrove` (*Rhizophora*: stilt roots);
  - `bamboo` (*Phyllostachys*, *Bambusa*: a clump of arching culms, with a new generated culm texture `bark_bamboo.png`);
  - `cholla` (*Cylindropuntia*: chains of jointed stems);
  - `coconut_palm` (*Cocos*: a leaning, bowed trunk);
  - `frangipani` (*Plumeria*: candelabra limbs with leaf tufts at the tips).
- `taxa.json` 1.12.0: the araucaria_tiered, tiered_broadleaf, banyan, palm_coconut, frangipani and cholla_opuntia forms draw these models (the mangrove and bamboo are chosen by genus: grey mangrove, *Avicennia*, has no stilt roots and keeps the mangrove shape); *F. benghalensis* and *F. macrophylla* go to the banyan form; *Plumeria obtusa* is evergreen.

## [1.14.0]

- Batch 9 (hub #22, #47): species that look clearly different inside genera the library already draws, and the oaks.
  - **Quercus** as a genus: `quercus_medium` (English oak, *Q. robur*, 329k inventory trees, and the other deciduous broad oaks) and `quercus_small`, in group `quercus`. *Q. robur* leaves the generic `oak_medium`, which stays the by-shape broadleaf.
  - **Oak species models** (no group unless stated): `quercus_palustris` (pin oak, a pyramid with drooping lower limbs); `quercus_ilex` with `quercus_ilex_small` in group `quercus_ilex` (holm oak, and the other evergreen oaks: cork, Japanese white, ring-cup, canyon live, kermes and interior live oak); `quercus_virginiana` (live oak and coast live oak, a crown about twice as wide as tall).
  - **Magnolia** as a genus: `magnolia_medium` (southern magnolia and the evergreen Michelia group) and `magnolia_small` (the deciduous saucer and star magnolias), in group `magnolia`. Magnolia leaves the generic `multistem`.
  - **Salix**: `salix_medium` (white and crack willow) and `salix_small` (goat willow and the shrub willows), no group; `salix_babylonica` (weeping willow, a balanced crown of curtains that hang to about 5% of its height, with `"base": "trunk"` so the few whip tips below the trunk base lie on the ground), which leaves the generic `weeping` and joins the weeping form.
  - **Cherries**: `prunus_serrulata` (Japanese flowering and Yoshino cherry, a flat-topped vase) and `prunus_cerasifera` (cherry plum, with a purple `crown_palette` for the 'Pissardii' and 'Nigra' that most inventories hold), off `prunus_small`.
  - **Japanese maple**: `acer_palmatum`, a low, layered, wide crown, off `acer_small`.
  - **Textures:** from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`).
- `taxa.json` 1.11.0: leaf habit for the evergreen oaks (species rules `leaf` "E") and the deciduous magnolias (`leaf` "D"); the Magnolia genus form is `broad_round`; Michelia → Magnolia; *Q. × warei* goes to the column form; 'Tortuosa' no longer matches the weeping rule (corkscrew willow and contorted hazel are upright); the weeping form also draws `salix_babylonica`; 58 more `species_fixes`.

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
