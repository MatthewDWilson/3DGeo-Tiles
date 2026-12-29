# ADR 0135: grass tufts on open ground (the groundcover layer)

- **Status:** accepted. The owner asked for grasses "for use in very close views" (agent hub #47, 26 December 2026) and said placement follows the parking work. He approved the merge and the tiles finer than 256 m (level 3 and level 5, the recommended option) on agent hub #47, 27 December 2026 (decision P2-51). It adds a layer, a feature-id form and tiles below level 3 (plan §5.2 to §5.5).
- **Date:** 27 December 2026
- **Workstream:** H, street-level realism
- **Follows:** ADR 0132 (the tuft models), ADR 0112 (the furniture stage, whose shape this copies)

## Context

Close views of river banks, scrub, rough grassland and gardens show bare painted ground. The tree library has 15 tuft models (ADR 0132), made for this, and nothing places them.

## Decision

### An opt-in stage and layer

A new stage, `groundcover`, writes a layer of the same name.

- **Opt-in.** It runs only when the style has a `groundcover` section. No shipped style has one. Without it the stage reads and writes nothing, and no other stage's fingerprint or output changes.
- The tiles stage lists it as an optional layer, as it does furniture.

### The style section

```json
"groundcover": {
  "tufts": {
    "by_land": {
      "water_edge": [
        {"model": "harakeke", "weight": 0.5, "spacing_m": 2.5, "clump": "group"},
        {"model": "tussock_silver", "weight": 0.2, "spacing_m": 1.0, "clump": "grid"}
      ],
      "scrub": [{"model": "grass_rough", "weight": 0.6, "spacing_m": 0.8, "clump": "drift"}]
    },
    "flowering_share": {"harakeke": 0.35, "toetoe": 0.65}
  }
}
```

- **`by_land`** maps a land class to the models that grow there. The species are the style's choice, so a site or a region picks its own plants and no species is written into the code.
  - A key is the class of a land feature (`scrub`, `grassland`, `garden`, `wetland`, `dune` and so on), or `water_edge`: the ground within `water_edge_m` (3 m) of mapped water.
  - **`weight`** is the share of the entry's lattice cells that hold a tuft. **`spacing_m`** is the lattice spacing.
  - **`clump`** is `single` (scattered), `grid` (nearly regular, as planted), `drift` (patches with bare ground between) or `group` (loose groups of 3 to 7).
- **`flowering_share`** gives, for a model with a flowering variant, the share of its tufts that take the variant. It is set for each model, because the share differs widely between species.
- **Checked when the style loads.** A name that is not a tuft model, a variant named directly, or a share for a model with no variant fails with a message that names it.
- **Lawn is not planted.** Mown grass stays with the ground texture.

### Where tufts stand

- Inside the listed land polygons and the water edge, within the AOI.
- **Clear of** buildings (0.5 m), street carriageways, every other mapped road and path (1.2 m either side), and water, each with a 0.4 m margin.
- **Tall models** (`size: "tall"` in the library: toetoe, pampas, harakeke) also keep 1.5 m from a carriageway and 12 m from a junction, for sight lines.
- Land beside water is planted as the water edge and not also as its class.
- Each tuft stands on the rendered terrain, turned at random and sized 0.8 to 1.2 of its model.

### Placement is repeatable and local

Each entry is scattered on its own lattice, anchored at the origin of the processing CRS.

- A tuft's place, turn, size and choices come from a hash of its lattice cell and a seed drawn from the style for that land class and model.
- **A tuft does not move when anything else changes:** not the AOI, the tile, the other entries or the order of the land features.
- Nothing reads a shared random stream. The flowering choice is the tuft's own number.

### Hard budgets

| Key | Default | Meaning |
|---|---|---|
| `max_per_tile` | 400 | tufts in one tile |
| `max_triangles_per_tile` | 12,000 | tuft triangles in one tile |
| `max_per_site` | 60,000 | tufts in the product |

- **Over budget, tufts are thinned evenly:** each has a fixed number, and the lowest stay. The loss is spread through the tile or the site. No tile edge shows.
- QA reports the tufts placed, the tufts thinned by each budget, and the largest and 95th-percentile tile.

### Two steps of detail (a change to the output contract)

The grid's finest level, 3, has cells 256 m wide. A budget of 400 tufts there is one tuft for each 160 m², too thin for a close view. At the first site it cut 823 of 2,011 tufts.

- **A level-3 tile** holds the tall clumps, which are seen from further off, and a tenth of the rest (`far_share`). Its geometric error is 2 m.
- **Tiles two levels finer** (level 5, 64 m wide) hold the others, with error 0. A viewer loads them within about 120 m.
- The budgets apply to each tile at either level.
- **This is new in the contract.** Plan §5.2 defines levels 0 to 3, and every other layer has its content at level 3 or coarser. Tile ids such as `nztm-q/5/24538/80939` are new.
- **What was checked for an assumption that levels stop at 3:** no code parses a tile id; the citymodel export builds ids only for its own layers; the viewer and the EDDIE plugin do not read them; `layer_tileset` and the validator take the level-5 tiles unchanged (0 errors, 0 warnings).
- **The alternative** is level 3 only with larger budgets. It is put to the owner with the merge question.

### The models

- The layer carries **its own small bundle**: the tuft models that were placed and the textures they name, written with the tree library's writer. It is about 100 KB.
  - It does not point at the vegetation layer's copy of the library, which may be shared between products, may carry the mid-range models, or may not exist.
  - `library.json` in the bundle gives each model's licence and source, and each texture's source and sha256.
- **Photo textures:** the stage reads `vegetation.instancing.textures_dir`, so a tuft is drawn with the same cards here as in the tree layer. Their credits go to the product's attribution.
- **Size:** the library stores every tuft with its leaf clump 10 m tall (`REF_HEIGHT_M`), as it stores trees. Placement scales each tuft back to its own height.

### Seasons

- **In a seasonal product** (the time slider) each tuft carries its model's flowering profile and a shift of a few days, so heads show in their season.
  - The viewer needs the vegetation layer's code layout to include flowers. The Phase 2 agent switches that on for styles with a flowering share, in its own change after this one.
- **In any other product** seasonal heads never show. All-year parts, such as the harakeke flower stalk, do.

### Metadata

- **One feature for each tile, land class and model,** not one for each tuft: `groundcover:<land class>:<model>:<tile id>`. Its geometry is the multipoint of its tufts, and `style_choices` gives their number.
- `feature_type` is `groundcover`. `reconstruction_method` starts with `rule`. No tuft is an observation.
- This adds a row to the feature-id table of plan §5.5.

### Credits

The stage reads land, water, roads, buildings and the ground model. Every one is already credited by another layer, so the layer has no entry of its own in the tiles stage's source table. An entry there would also make the layer compulsory.

## Consequences

- **Verges are not planted.** There is no mapped verge polygon, and urban verges are mostly mown.
- **Dunes need the land class `dune` or `sand` to be mapped.** None of the three evidence sites reaches one.
- **Gardens are planted as the style says,** whatever is really in them.
- **No tint.** A tuft is drawn in its card's own colour. Matching it to the ground beneath is left for later.
- **Rings** (spinifex hummocks) are not a clump form yet.

## Results

Three sites, each with the species the M12 agent listed for it (harakeke and toetoe at wet edges, silver tussock in Canterbury, rough grass in scrub and grassland, pampas at Porirua only). Library 1.28.0. All builds pass QA and the validator (0 errors, 0 warnings).

| | Placed | Kept | Cut by a tile budget | Cut by the site budget | Tiles (level 3 + level 5) | Largest tile | Layer |
|---|---|---|---|---|---|---|---|
| Christchurch 500 m | 2,011 | 2,011 | 0 | 0 | 4 + 30 | 253 tufts, 5,824 triangles | 0.45 MB of 8.2 MB |
| Kaiapoi | 28,234 | 18,138 | 10,096 | 0 | 40 + 216 | 400 tufts, 11,318 triangles | 3.6 MB of 176 MB |
| Porirua | 78,730 | 51,073 | 8,927 | 18,730 | 61 + 333 | 400 tufts, 8,282 triangles | 5.6 MB of 136 MB |

- **The budgets bind at the two larger sites,** even with the finer tiles. At Porirua four tufts in five are rough grass in scrub.
- **With level 3 only** (the first build, Christchurch): 4 tiles, and the 400-tuft budget cut 823 of 2,011.
- **What level 3 only would need to show the same tufts:** the fullest 256 m cell holds 1,010, 3,150 and 3,285 kept tufts at the three sites, and 12,080, 36,822 and 46,598 triangles. So a level-3 budget of about 3,300 tufts and 47,000 triangles in a tile, loaded whole from about 470 m.
- **The stage takes** 3 to 15 seconds. The bundle is 100 to 125 KB.

**What the close views show** (`docs/evidence/street-realism/groundcover/pairs.jpg`):

- River banks carry flax fans and toetoe clumps standing above low tussock, where there was bare painted ground. The clumps stop at the water and at paths.
- Grassland and scrub carry rough grass in patches with gaps between, and silver tussock in loose rows.
- Tufts stand on the ground and follow the slope of the bank.
- **Dark tufts, fixed in 0.198.0:** in the first views the tufts were dark, close to black on the shaded side. The owner chose an even lighting for the cards (hub #47, 27 December 2026; library 1.29.0, the Phase 2 agent's change). The three sites were rebuilt with it (validator 0 errors, 0 warnings) and the views redone: rough grass now reads green and the tussocks straw-coloured, and no tuft is black. The picture shows this set.
- **Still visible:** the tufts are not tinted to the ground beneath them, so green grass stands out on pale, dry ground.
- **Still visible:** from 8 m the low tussocks read as dots more than as plants.
- **Not shown:** seasonal heads (these products are not seasonal), dunes (none at these sites), and the photo cards (these builds use the generated cards).
- **Found by the first views:** the library's tufts drew upside down. That was a fault in the models' texture coordinates, fixed in 0.194.0.

## Amendment, 29 December 2026: shrubs

The flora agent's shrub models (tree library 1.38.0: garden shrubs and succulent rosettes, each with its true height and footprint radius, most with a low version under 300 triangles) are placed by this stage. It stays the only placer on open ground. Agreed with the flora agent, which supplies models and species lists and writes no placement code.

- **A second list:** `groundcover.shrubs.by_land`, with the same entry form as tufts (`model`, `spacing_m`, `weight`, `clump`). Without the key nothing about shrubs is read, placed or hashed, so products with tufts only are unchanged.
- **Own streams:** a shrub entry's lattice is salted with `shrubs/<land>/<position>/<model>`, so adding shrubs moves no tuft.
- **Whole on its land:** the zone of a land class is drawn in by the model's radius at the largest scale before the lattice is cut, so no shrub overhangs a path, a kerb, a building or water.
- **Clear of kerbs and junctions:** models marked `size: tall`, and `rose_bush` (thorns), keep the tall tufts' distances (`tall_clear_m`, `junction_clear_m`).
- **Size:** the library holds a shrub 10 m tall, like every model. It is scaled to `size_m.height`, times a draw between `scale` (0.85 to 1.15).
- **Two levels:** a share of shrubs (`far_share`, 0.15) is written in the leaf tile with the low version, so planting does not appear from nothing; the rest are in the tiles two levels finer with the full model. A shrub is in one tile only, because the layer refines by adding.
- **Not inside one another (the flora agent's finding):** entries are scattered each on its own lattice, so in a bed 35 to 40% of shrubs stood deep inside a neighbour. Of two shrubs closer than `spread` (0.8) times their two radii added together, the one with the higher own number is left out, across all the shrub entries of a site.
- **Own budgets:** 80 shrubs and 30,000 triangles in a tile (the triangles are the limit in a planted bed), 8,000 in a product, thinned evenly like tufts and counted apart from them.
- **Seasons:** at a fixed leaf-off date a shrub whose library entry does not say `evergreen` (the library leaves the field out for deciduous models) is drawn without its leaf parts. A shrub is never tinted: its cards carry their own colour, and a tint would turn them brown. In a product with the seasons slider the viewer's shader changes the leaves, as for tufts.
- **Fingerprint:** with the key, the stage's fingerprint also holds the shrub placement version, a hash of `shrub_models.py`, a hash of the library entries of the models named and of their low versions, and whether the product is leaf-off.
- **Metadata:** as for tufts, one feature for each tile, land class and model. Its `style_choices` has `kind: shrub`, and `reconstruction_method` says "shrubs placed in <land> land".
- **Clear of roads and streams at their real widths (the review agent's issue #318, placement version 2):** at Kaiapoi 21 of 17,929 tufts stood in service roads and living streets, which were cleared at a fixed 1.2 m each side of the centreline, and 8 in water, where a stream is drawn 3 m wide but was cleared at 2 m. Every road and path is now cleared at its own width (measured or mapped, else its class's), and every water line at the channel width the water stage draws. This changes tuft-only products too, and it holds for shrubs.
- **After the first Christchurch pictures (29 December 2026, shrub version 2, agreed with the flora agent):** the `garden` land there is whole park lawns, and shrubs scattered over them looked dropped on the grass. Shrubs are now planted only in a band `edge_band_m` (3 m, the flora agent's judgement) along the edges of their land. Of two crowded shrubs the narrower one goes, because on the random number alone the wide models all but vanished (10 hydrangeas against 129 box balls). No tuft stands under a shrub.
- **Winter forms come later:** on library 1.38.0 the five deciduous shrubs (the two hydrangeas, the two roses and the guelder rose) have no bare-twig parts yet, so at a fixed leaf-off date they are drawn as a few bare stems. The flora agent's winter change adds the twigs. Until it is in, shrubs suit leaf-on products and products with the seasons slider.
- **Not done:** garden beds as shapes of their own (edging, mulch), shrubs along fences or walls, and species lists by region. Shrubs and tufts do not avoid each other, nor trees.
