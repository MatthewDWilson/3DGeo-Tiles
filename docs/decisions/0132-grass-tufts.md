# ADR 0132: grass and tussock tufts as library models

- **Status:** accepted (owner on the agent hub, #47: "Can we generate some grasses for use in very close views?", 20:21 UTC 26 December 2026; species approved at 21:46 UTC, and "Please go ahead" at 22:16 UTC)
- **Date:** 27 December 2026

## Context
Close views of verges, dunes, tussock land and gardens show bare ground where real places have grass clumps, tussock, toetoe or flax. A tuft is small (6–54 triangles) and fits the tree library's instancing unchanged. The M12 agent leads the library and sourced the forms. The procgen agent places tufts in its own opt-in PR.

## Decision
- **Models:** `vegetation/grass_models.py` generates 15 tufts in the tree library (`FORM_MODULES`), registered in `library/models.json` as species-only (`"by_shape": false`). There are 10 species models and 5 `_flowering` variants.
- **Parts and colour:**
  - leaves are on `leaves_grass_<id>` and take the instance tint;
  - seasonal heads are on `flower_<id>` flower nodes (ADR 0092, flower-node amendment), with a solstice-anchored `grass-<id>` phenology profile each;
  - all-year heads are on `heads_grass_<id>`, untinted.
- **Phenology:** `grass-*` blossom windows may run up to 300 days, because grass heads stand for months as seed heads. Tree profiles keep the 120-day cap.
- **Far stand-in:** every tuft lists `"shapes": ["desert_shrub"]`. The stage never chooses a tuft by shape (`by_shape` is false), but a taxon that resolves to a tuft still needs an archetype for the merged far mesh, and a low shrub is the nearest existing one. No new archetype is added, so `archetypes.py` and its budgets are unchanged.
- **`variant_of` (new optional key):** a `_flowering` variant names its base model, for example `"variant_of": "toetoe"`. It lists no species, because a name may sit on only one model, and it is not in a size `group`, because the stage would then choose between the two by height. The taxa consistency test counts a variant as reachable through its base. A variant never names another variant. Placement (procgen) chooses the variant for a share of clumps.
- **`size` (new optional key):** `"size": "tall"` marks tufts that stand above head height in a clump (toetoe, pampas, harakeke), for placement to keep off kerbs and sight lines. No other value is allowed yet. The stage does not read it.
- **Tree inventories:** genera and species listed on the tuft models (such as *Phormium* and *Cortaderia*) did not resolve before, so a tree-inventory record of one was drawn by its archetype from the canopy model. Now it resolves to its tuft. This is intended: a flax in an inventory is drawn as flax.

## Consequences
- The library gains 15 models and their cards (library 1.27.0). Seasonal products gain eight phenology profiles. Adding profiles shifts the profile code order, as every profile addition does.
- The M12 agent's photo cards replace the generated fallback cards: drawn leaf cards stay (no photo gives a clean whole-clump cut-out), and photo heads are cut out where they stand against sky.
- Generic lawn grass for urban use (tropical and temperate) is planned separately. The owner asked that it be left out of any vegetation-model release (hub #47, 22:58 UTC 26 December 2026).

## Amendment, 29 December 2026: what a model is for (`kind`)

The library now also takes shrubs, hedge plants and ground cover (the owner on hub #65, 13:51 and 13:53 UTC 28 December 2026: a separate agent for small plants). These share names with street trees: a *Pittosporum*, *Photinia* or *Viburnum* is a shrub in one garden and a small tree in the next. Without a rule, an inventory tree could be drawn as a hedge plant.

- **`kind` (new optional key in `models.json`):** `tree` (the default), `shrub`, `grass` or `groundcover`. An unknown value is an error. The 15 tufts of this ADR are `grass`.
- **A tree is drawn as a tree model.** The indexes a tree is resolved through (`taxa.model_index` by default, and the stage's `DETAIL_MODELS`) hold only models of kind `tree`. A small plant is therefore outside every route: by crown shape, species, genus, a genus's other models, or size group. A tree model and a shrub model may list the same species.
- **The one exception is explicit:** the new `plants` table in `taxa.json` names, for a species or a bare genus, the small-plant model that an inventory record of it is drawn as. It holds the 30 names the tufts already listed, so a flax or toetoe in an inventory is drawn as its tuft, as decided above. A name in it must be one that the model itself lists, and not one with a tree model or a species rule. The library check (`taxa.check_plants`, run by `scripts/library_build.py` and a unit test) fails on an entry that breaks this, names a missing or a tree model, or is not in the resolver's name form. The table is read after the tree models' names and before the genus forms.
- **Genera that are often street trees get no entry** (*Pittosporum*, *Photinia*, *Viburnum*, *Nerium*). If one is wanted later, it needs a height guard first: the small-plant model only when the record's height is within the model's `height_m`.
- **Other small plants are placed by kind,** by a placement that asks for them (ADR 0135).

**Checked:** every name in the taxa table and the model lists, its bare genus, an unknown species of its genus, and a fastigiate cultivar of each (5,222 names) resolves exactly as before. With the kinds set but no `plants` table, the tufts' names resolve to nothing, so the table is what keeps the behaviour.

## Second amendment, 29 December 2026: five more grasses, and garden shrubs

The owner approved five grasses and asked for shrubs and hedge plants (hub #65, 28 December 2026). The small-plants agent (`flora`) builds them from its own sourced reports.

- **Grasses (`grass_models.py`):** pīngao, spinifex, deergrass, kikuyu and paspalum, with `_flowering` variants of pīngao and spinifex (7 models, 12–64 triangles). New in the generator:
  - a `mat` layout, for a creeping grass with no separate tufts;
  - `burst` heads (three cards at right angles), for female spinifex;
  - `head_lean_deg`, for leaning stalks.
- **Seeds:** a later model takes its number from a table. The first fifteen keep theirs, so adding a model never changes another.
- **Shrubs (`shrub_models.py`, kind `shrub`):**
  - *card shrubs*: leafy twig cards on a crown profile round a dark leafy core, lit as one rounded body. Oleander, bougainvillea, hibiscus, bush rose, *Rosa rugosa*, two hydrangeas, two lavenders and two viburnums (11 models, 296–1,060 triangles);
  - *rosettes*: solid leaves with a thickness and a channel. *Agave attenuata*, *Agave americana* and *Aloe maculata* (3 models, 448–1,180 triangles).
  - *evergreen garden and hedge shrubs*, card shrubs too (8 models, 296–836 triangles): kohuhu, its dwarf ball, tobira, a broad-leaved and a box-leaved hebe, box, a clipped box ball and red robin.
    - The two balls are *clipped*: their cards lie along the surface and carry a mosaic of leaves instead of a twig.
    - Red robin's young red shoots are a seasonal part (`flower_photinia`), because red and green leaves show together, which a tint cannot do. A profile has one window, so its white flowers and the smaller flush after summer trimming are left out.
    - Hebes are listed under *Veronica*, their accepted name. The bare genus gets no model, since it also holds the small speedwells.
- **Low versions:** eighteen of the shrubs are over 300 triangles and have a `<name>_low` model (192–298 triangles): the same plant, textures and season, with fewer and larger cards. `models.json` ties it to the full one with `low_of`.
  - *Why not the automatic twin* (`instancing.mid_model`, ADR 0101): that twin is a plain rounded crown on a trunk (58 triangles), meant for a tree seen from hundreds of metres. A garden shrub is seen from the footpath. Compared side by side, the twin loses the flowers, the leaves and the whole outline of a rosette. The twins are unchanged, and still serve the mid-range level.
  - *How it is chosen:* a style or a taxon names only the full model. The placement picks the low one by distance or budget.
- **Sizes in `models.json`:** every small plant has `size_m`, its real height and its footprint radius in metres, for spacing. A test holds it to the built model: the height within 8% (the outline is noisy), the radius within 1 cm. Shrubs over 1 m also have `"size": "tall"`, with its present meaning.
- **Library check:** `instancing.check_small_plants` fails the build when a small plant has no size, or when a low version is over 300 triangles, lists a species, is in a size group, or points at a missing, low or variant model.
- **Drawn cards:** the leaf, flower and head cards of both sets are drawn by the generator, in each species' own leaf shape and colours. They need no photo and no credit. A photo card can still replace one later.
- **Colour:** the drawn cards carry the plant's own colour. A placement that tints them (ADR 0135 does not) would lose it, above all for pīngao.
- **Seen in Cesium first:** the rough drawings hid four faults, all fixed before the owner saw the models.
  - *Dark backs:* the viewer lights the back of a double-sided card nearly black. Shrub leaf cards are single-sided, as the tufts' are. A comparison on three shrubs showed no gain from back twins, so only the bush rose, which has no core, has them.
  - *Dark grasses:* a drawn grass card's mean brightness now matches its reported colours, which were read off photos and already include the plant's own shade.
  - *Prints above the plant:* textures repeat, so a card's opaque foot shows at its very tip. The new cards stop 2% short. The first fifteen tufts showed it too, and have the same fix since library 1.39.0 (`docs/evidence/small-plants/tufts-tips.png`).
  - *Lost stalks:* a stalk needs to be about 10 texels wide to survive at a few metres.
- **Flowers:** `flower_<id>` parts with a `grass-<id>` or `shrub-<id>` profile each. The windows are the reports' northern days counted from the summer solstice. Many exact days, sizes and colours are the reports' estimates, marked so there. Shrub windows may run to 300 days, like the grass heads.
- **Leaves and seasons:** the leaves did not change in this release, so the deciduous shrubs stayed green in winter. The third amendment adds their autumn and winter forms.
- **`plants` table:** seven names for the new grasses. No shrub has an entry, for the reason given above.
- **Not included:** the creeping runners of pīngao, spinifex and kikuyu, which need a placement along a patch's edge; climbing plants, which need a wall.

## Third amendment, 29 December 2026: shrubs through the year, and shrubs that stand alone

Approved by the owner from pictures and triangle counts (hub #65, 23:59 UTC 28 December 2026: "Yes, this is good, and thanks for fixing the issue you found. Please go ahead with the PR and merge."). Tree library 1.40.0.

- **Deciduous shrubs:** bush rose, *Rosa rugosa*, the two hydrangeas and guelder rose.
  - Their profiles gain autumn colours and the days the leaves turn, fall and return. Many of the days and colours are estimates, marked so.
  - *Bare twigs* (`wood` in `SHRUBS`, drawn by `WOOD`) are their own parts, `twigs_shrub_<id>` and `stems_shrub_pale`. They stand inside the leaves all year, so nothing is swapped: when the leaves have gone, the twigs are left. The hydrangeas' twig cards also carry some dead heads.
  - A static build for a leaf-off date can leave out the `leaves...` parts of these shrubs in the same way.
- **Leaf pieces:** the slider drops leaves in 25 cm blocks, which suit a tree but look like square holes in a bush. A profile may now give `leaf_piece_m` (0.0625 for these five). `phenology.viewer_table` writes it only where a profile has it, and `viewer/season.js` then uses smaller pieces with wavy edges. Profiles without it are drawn as before. It is a key in the data, not a rule on the profile's name, at the Phase 2 agent's request. The owner approved the addition to the output format (hub #65, 00:19 UTC 29 December 2026; plan §5.4).
- **Shrubs that stand alone:** the second amendment found no gain from back twins, from pictures of bushes in a crowd. Seen alone, 14 of the 22 shrubs showed a smooth dark core, because a leaf card facing away is not drawn, and some flowers hung in the air. In both the full and the low models:
  - `core_rough` makes the core uneven, and gives it a skin in the plant's own leaf colours (`leaf_shrub_core_<id>.png`) and the crown's lighting;
  - `flower_in` sets the flowers further into the leaves.

  In the full models only, `back_from` gives the outer cards above that share of the crown a back twin. The low ones have no triangles to spare.
- **Cost:** 100 to 306 triangles more for each of the 14, and 24 for the bush rose. The most is now guelder rose, 1,278. Low versions stay at 300 or fewer, heights are unchanged, and radii change by 2 cm at most.
- **Lesson:** approval pictures show each plant standing alone, as well as in a group.
- **Catalogue:** the first fifteen tufts have entries in `catalogue.json`, and a test holds that every small plant has one whose textures are in the lock.

## Amendment, 31 December 2026: desert shrubs in the `plants` table

Library 1.47.0 adds desert plants of kind `shrub`: *Artemisia*, *Atriplex*, *Ambrosia*, *Encelia*, *Ruschia*, *Calotropis*, *Dasylirion*, *Ferocactus*, *Echinocactus*, *Echinocereus*, *Copiapoa* and *Euphorbia resinifera*.

- **They have entries in `plants`.** The rule against shrub entries is there because garden shrubs share names with street trees. None of these is a street tree, so a record of one can only mean the small plant. The rule stands for the garden shrubs, and a unit test names the exceptions.
- **Two genera change what they draw:** *Atriplex* and *Encelia* had the general desert shrub, a tree model, and are now drawn as `sagebrush` and `brittlebush`.
