# ADR 0090: Instanced detail trees: the approved model batch (palms, tree fern, pōhutukawa, multi-stem, weeping, rain tree)

- **Status:** accepted (approved by the owner on hub #22, 2026-12-20 04:18 UTC, on the M12 agent's tree-scan summary).
- **Builds on:** ADR 0089 (A3), ADR 0088 (models as data), ADR 0086 (A1).
- **Scope:** still opt-in (`vegetation.instancing.enabled: false` by default). No default product changes. Library 1.3.0.

## Context
The tree scan (hub `agents/3dgeo-tiles/outbox/tree-scan/`, M12 agent, commit 83ecbfc) ranked the crown forms that had no detail model by the trees they would cover in Christchurch, Auckland and Tempe. Its recommended first batch, approved by the owner, after A2 and A3:
- pōhutukawa spreading dome;
- small multi-stem tree (kōwhai, pittosporum, magnolia);
- one palm generator with fan, feather and crownshaft variants;
- tree fern (a rosette generator);
- rain tree and flame tree umbrella (the first tropical form);
- weeping.

All are to be `tree_models.json` entries. Per-species variants within a shape come later.

Species-point input and style species weights follow in their own ADR.

Until then the only choice within an archetype is by crown shape. Some forms are species-specific, though: weeping, rain trees, tree ferns and crownshaft palms. Chosen by shape alone they would turn up in the wrong places, as tī kōuka already does in Tucson (ADR 0089).

## Decision
1. **EZ-Tree presets** (`scripts/spike_instancing/presets/`):

   | Model | Preset | Form | Triangles |
   |---|---|---|---|
   | `pohutukawa` | `pohutukawa.json` | branches from near the base, wide angles, little upward pull: a low spreading dome | 16,780 |
   | `multistem` | `multistem.json` | stems from the base; up to 8 m | 12,588 |
   | `weeping` | `weeping.json` | a downward growth force on the outer branches: hanging curtains | 20,280 |
   | `raintree` | `raintree.json` | a bare trunk under long, near-horizontal limbs | 10,360 |

   The rain tree uses EZ-Tree's evergreen mode. Deciduous mode adds a terminal branch of the next level's length at every branch tip, and that pushed a leader up through the flat crown.
2. **One palm generator and a tree fern** (`vegetation/rosette_models.py`, AGPL): a crown of leaves on an unbranched trunk, like the tī kōuka's tufts.
   - **Fan** (*Washingtonia*): a straw petticoat of dead leaves under 26 palmate blades on stalks; 2,404 triangles.
   - **Feather** (*Phoenix*): a thick trunk under 40 long arching fronds; 1,160 triangles.
   - **Crownshaft** (king and royal palms): a green crownshaft under 11 strongly arching fronds; 612 triangles.
   - **Tree fern:** a fibrous trunk under 20 arching, finely divided fronds in a flat rosette; 740 triangles.

   The leaf detail is in alpha-cut textures (fan blade, pinnate frond, bipinnate fern frond). Fronds are V-keeled ribbons, so they show from the side.
3. **`"by_shape": false`** (new in `tree_models.json`): such a model is in the library but never chosen by crown shape alone. Species input (the next ADR) selects it.
   - Applies to `weeping`, `raintree`, `crownshaft_palm` and `tree_fern`.
   - `pohutukawa` and `multistem` join the `round_broadleaf` choice (multi-stem only up to 8 m). `fan_palm` and `feather_palm` give the `palm` archetype its first detail models.
4. **Leaf textures must survive mipmapping** (tested). The first frond and fern textures used 3 px leaflets. At a distance the GPU samples a small mip level, the averaged alpha falls under the 0.5 cutoff, and the leaves vanish: the first crownshaft render was a bare pole. The leaflets are now wider, and a unit test requires every generated leaf texture to keep at least 25% coverage at 16 px.

   | Texture | Coverage at 256 px | Coverage at 16 px |
   |---|---|---|
   | frond, before | 20% | 0% |
   | fern, before | 20% | 5% |
   | frond, after | 46% | 58% |
   | fern, after | 33% | 36% |
5. **Fix: the library fingerprint includes the generator code.** The vegetation fingerprint (ADR 0088) covered the library version, the model files, `tree_models.json` and the photo texture records. It did not cover the code that generates models and textures (`instancing.py`, `*_models.py`), so the texture fix above left the stage "up to date" with stale detail tiles. Publish then refused, rightly, because the library copy no longer matched. The sha256 of each generator file is now part of `library_inputs` (tested).
6. **Showcase builds for the catalogue.** Species-only models never appear in a normal product. Their catalogue images come from builds with `vegetation.instancing.only` set (one model for every tree) and are labelled as showcases.

## Evidence
Shared library 1.3.0; photo textures as in A3.

| | Tucson | Christchurch |
|---|---|---|
| build | 3:22 | 9:34 |
| validator | 0 errors, 0 warnings | 0 errors, 0 warnings |
| QA | pass | pass |
| detail tiles | 438 | 1,327 |
| instanced trees | 24,628 | 68,001 |
| kept as archetype | 0 (palms now instanced) | 0 |
| max triangles per tile | 1,935,424 | 1,919,850 |
| over budget | none | none |

**Model use (trees):**

| Model | Tucson | Christchurch |
|---|---|---|
| palo_verde | 12,001 | 0 |
| aspen_medium | 0 | 11,212 |
| jacaranda | 981 | 8,914 |
| pohutukawa | 943 | 8,115 |
| oak_medium | 1,076 | 7,857 |
| cabbage_tree | 1,026 | 7,370 |
| pine_medium | 1,332 | 7,010 |
| pine_mature | 1,392 | 6,856 |
| ash_medium | 1,003 | 6,792 |
| multistem | 422 | 3,875 |
| mesquite | 1,470 | 0 |
| saguaro | 1,192 | 0 |
| fan_palm | 970 | 0 |
| prickly_pear | 350 | 0 |
| creosote | 326 | 0 |
| ocotillo | 144 | 0 |

**Renders:** `docs/catalogue/vegetation.md`.
- The pōhutukawa sprawls low and wide; the multi-stem shows its stems from the base.
- The weeping tree hangs in curtains; the rain tree is an umbrella on a bare trunk.
- The fan palm has its petticoat. The feather and crownshaft palms and the tree fern show arching fronds from the side.

**Limitations:**
- **Pōhutukawa in the south.** By crown shape alone it stands in for 8,115 Christchurch trees, although it is mostly a northern tree (58% of Auckland's spreading domes). It also takes 943 Tucson trees. Tī kōuka falls from 8,793 to 7,370 in Christchurch. Species weights per site fix this, as for tī kōuka in Tucson (ADR 0089).
- **Feather palm never chosen by shape.** In Tucson every palm matches the fan palm's narrower crown better, so no tree gets the feather palm. Tucson has many date palms; species weights fix this.
- **Tree fern sits under the `palm` archetype**, the nearest crown form. Species input selects it; no style draws it by shape.
- **Rain tree only roughly to scale:** its bounding-box width is 1.5 times its height. Real rain trees reach 2–3 times; a wider variant can follow with species input.

## Consequences
- The six forms of the approved batch are in the library as data. Four of them wait for species input to be used.
- The palm archetype has detail models, so no archetype except the mangrove stays merged near the camera.
- Next, per the owner's order: species-point input (test sets: CCC as truth, Tempe, Gold Coast, Bogotá, Taipei) and style species weights, planned in an ADR.
