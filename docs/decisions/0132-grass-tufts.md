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
- The library gains 15 models and their cards (library 1.26.0). Seasonal products gain eight phenology profiles. Adding profiles shifts the profile code order, as every profile addition does.
- The M12 agent's photo cards replace the generated fallback cards: drawn leaf cards stay (no photo gives a clean whole-clump cut-out), and photo heads are cut out where they stand against sky.
- Generic lawn grass for urban use (tropical and temperate) is planned separately. The owner asked that it be left out of any vegetation-model release (hub #47, 22:58 UTC 26 December 2026).
