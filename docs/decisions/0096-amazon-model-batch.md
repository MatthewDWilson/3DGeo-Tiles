# ADR 0096: The first Amazon model batch

- **Status:** accepted
- **Date:** 2026-12-21
- **Context:** the owner's work plan on hub #24 (20 December 2026): distant-tree seasons, then
  the Amazon (Tapajós TAP_A03 and Mamirauá várzea), starting with "the 8 Amazon models".
  The M12 scan (season-amazon-scan, Part B) lists the batch and corrects the species list
  (ter Steege et al. 2013).

## Decision

1. **Eight forms, 17 models, all generated here** (`vegetation/amazon_models.py`,
   AGPL-3.0-or-later). No external model is imported, so there is no licence question and
   every model is lean by construction:

   | Form | Models | Triangles |
   |---|---|---|
   | Round canopy filler | `canopy_filler_0`…`_3` (round, broad, tall, two-tiered) | 526–568 |
   | Brazil nut emergent | `brazil_nut_alive`, `_dying`, `_dead` | 1,196 / 980 / 684 |
   | Umbrella emergent with buttress fins | `umbrella_emergent` | 894 |
   | Single-stemmed feather palm | `euterpe_palm`, `oenocarpus_palm`, `attalea_palm`, `babassu_palm` (stemless) | 336–612 |
   | Clumping açaí | `acai_palm` (6 stems) | 2,544 |
   | Buriti fan palm | `buriti_palm` | 1,204 |
   | *Cecropia* candelabra | `cecropia` | 1,420 |
   | Snag and stump | `snag`, `stump` | 300 / 60 |

   Crowns are low-poly ellipsoid lobes in the alpha-cut broadleaf leaf texture. Palms
   reuse the ribbon and fan-blade leaves of ADR 0090. No new material or texture.
2. **Budgets** (the check posted on hub #24 before building): fillers stay under 600
   triangles, so a 128 m detail tile at 100–120 crowns/ha is 0.18–0.53 M triangles,
   far under the 2 M per-tile limit; every other model stays under 3,000. Tests enforce both.
3. **Chosen by species or state only.** Every entry is `by_shape: false` and `evergreen:
   true`, so no existing product changes its trees. Species keys: *Bertholletia excelsa*,
   *Ceiba pentandra*, *Parkia*, *Dinizia excelsa*, *Euterpe precatoria*, *E. oleracea*,
   *Oenocarpus*, *Attalea butyracea*, *A. maripa*, *A. speciosa*, *Mauritia flexuosa*,
   *Cecropia*, and the commonest canopy genera for the fillers (*Protium*, *Eschweilera*,
   *Pouteria*, *Pseudolmedia*, *Licania*, *Virola*, *Inga*, *Swartzia* and others).
   Only the exact species *Ceiba pentandra* moves to the umbrella model; the genus *Ceiba*
   (and *C. speciosa*) keeps its `tall_emergent` form rule.
4. **A new registry field, `state`** (`dying`, `dead`, `cut`): a model that is a
   condition of a tree rather than a taxon (the dying and dead Brazil nut, the snag, the
   stump). It needs no species; the clearing and fire time slider (MapBiomas, Hansen)
   will choose it.
5. **Library 1.4.0.** The library bundles every registered model, so every instanced
   product gains these 17 (about 13 k triangles in all), and the generator code is in
   the library fingerprint, so instanced detail tiles rebuild once.

## Found on the way

Bark materials are one-sided, and `Builder.tube` winds its triangles against its normals
in the builder frame (the library's axes mirror them). A flat part must follow the same
convention, or the lit face is culled and it renders black, as the first buttress fins
did. A test now checks the fins against the tube.

## Not in this batch

- Merged-tree archetypes for the Amazon forms (umbrella, palm variants) and their L1/L2
  low-poly levels (hub #24: about 120 triangles at L1, about 1 k at L2).
- The Brazil region, the canopy surface, and the per-tile instance benchmark.
- Catalogue rows: `docs/catalogue/vegetation.md` is generated from product renders,
  and no product draws these models yet. The line-up is
  `docs/evidence/amazon/amazon-models-lineup.jpg`.

## Alternatives

- **The open models from the scan** (Brazil nut, Poly by Google, CC BY, 812 faces;
  babassu and *Livistona*, CC BY): each needs a per-model licence check and adds
  attribution to every product through the shared library, for little gain over a
  generated form at the same triangle count. They remain an option for close-up detail.
- **EZ-Tree presets**, as for the temperate models: 7–26 k triangles each, an order of
  magnitude over the filler budget.
