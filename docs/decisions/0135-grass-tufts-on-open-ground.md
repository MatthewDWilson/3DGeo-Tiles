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

## Amendment, 30 December 2026: plants chosen by the land map (ADR 0151, step 6)

- **Status:** proposed. With `vegetation.species_from_land` off it changes no product, and the stage's fingerprint inputs are the same as before. With the switch on, a product gains low plants.

### What changes

The stage gains a second way to choose its plants, as ADR 0151 section 5 sets out:

- **A style that names its plants still wins** (`groundcover.tufts.by_land`). Nothing changes for it, with the switch on or off.
- **Otherwise, with `vegetation.species_from_land` on,** the stage plants by the land map. It needs no `groundcover` section in the style. A section without `by_land` still sets the budgets and clearances.
- **Where:** the land map's scrub, wetland and bare cells, grassland that the map calls native, and forest as an understorey. Built land, cropland, orchard, mangrove, water and unknown cells are not planted. The water edge stays a zone of its own and comes first, as before.
- **What:** the `low` list of the plant mix for each land class. The mix is picked once for the site, at its centre: ecoregion, then country, then biome. The water edge takes the wetland mix. (From 2 January 2027: once for each ecoregion the site touches, and filtered by natural range; see ADR 0151.)
- **Everything else holds:** the clearances, repeatable placement, the budgets and the two tile levels.

### Choices made here

A mix's `low` list gives only the plants and their shares. Two things are set in the stage (`groundcover/land.py`), and are estimates:

| Land class | Share of lattice cells planted |
|---|---|
| grassland | 0.7 |
| wetland | 0.7 |
| scrub | 0.6 |
| forest (understorey) | 0.45 (0.2 before PR #542) |
| bare (dunes, sand) | 0.15 |

- **Arrangement by the model's size:** a tall model stands in loose groups 2.5 m apart; any other in drifts 0.8 m apart. These are the values of the Kaiapoi evidence style.
- **Bare land only near the sea:** the mixes' bare plants are dune plants (marram, pīngao, spinifex), and the map's bare class is also riverbed, quarry and rock. Bare cells are planted only within 500 m of mapped sea (salt water, or water classed as ocean, sea, bay or strait). A site with no mapped sea plants no bare land.
- **Flowering forms:** the lists name base models. Where the style sets no `flowering_share`, raupō flowers at 0.4 (the flora agent's estimate); other models do not flower by this route.
- **Wetland plants are tufts too:** the stage takes the library's grass and wetland modules as its models.
- **Mapped lawns and fields are not planted:** the land map can call a park's lawn or a playing field grassland. Land mapped as park, grass, garden, pitch, golf course, residential, farmland and the like (`KEPT_SHORT` in `groundcover/land.py`) is left out. The water edge inside it is still planted. A lawn that is not mapped, such as a private yard outside a residential polygon, is not caught.
- **One exception to the arrangement:** pūrei stands as a drift 1.5 m apart (the flora agent's value).
- **Grassland only where the map says it is native. This is narrower than ADR 0151 section 5,** which lists grassland among the planted classes without a condition. The first Kaiapoi build showed why: the map's grassland there is mostly grazed paddock that nothing maps as farmland, and tufts scattered across a paddock look worse than plain ground. From global data the origin is always unknown, so no grassland is planted until a source gives the origin (in New Zealand, LCDB). The flora agent proposed the rule after seeing the pictures. The owner agreed (hub #65, 30 December 2026: "I agree about the grassland. This is a source data issue - and another to flag for the issues register, in case we can think of another solution."). It is in the issues register as a source data issue.
- **The water edge, in two zones** (the flora agent's rule; the 5 m and 2 m are its estimates):
  - raupō and kuawa grow in shallow water, so they stand only in a margin 2 m out from water areas at least 5 m wide (a wide reach, a lake or a pond);
  - the other edge plants keep the whole 3 m strip, beside streams too;
  - drains and ditches are kept clear, so nothing is planted beside them;
  - nothing is planted beside swimming pools, reflecting pools, fountains and wastewater ponds, which are built, nor along the sea (salt water, or water classed as ocean, sea, bay or strait), because the edge plants are freshwater plants. The review agent found plants around a pool in the Kaiapoi build.
- **A plant the stage has no model for** is left out and named in QA (`from_land.unknown_models`). Its share is not planted, but the others are scaled to the class's cover.

### Fingerprint and records

- The stage reads the landcover stage's site record as an optional output; the record carries the digests of the map and the ecoregions. That record, the version of these rules and a digest of the mixes join the stage's fingerprint only when the land route is taken.
- The `generator` input stays the digest of the grass models' file. The wetland models' code has its own input, `generators_more`, added only on the land route or when a style names a wetland plant. So a style of grasses keeps its fingerprint.
- The land and origin codes are read through the land map's reader (`landcover/reader.py`), at the centre of every cell.
- Each row's `reconstruction_method` names the land class and the mix, and `style_choices` carries the mix id. `licence_refs` name the land map's sources in place of the mapped land use.
- QA gains `from_land`: the mix of each class, unknown models, and the area of each zone.

### Checks

- **Switch off:** with a ground cover style of grasses, the stage's fingerprint inputs are the same under main 0.273.0's code and under this branch's (the same six keys and the same digest). A unit test holds the `generator` value and the key set. Kaiapoi was not rebuilt with the switch off for this.
- Unit tests cover the rules: the shares, the zones from a map, the AOI and the clearances, and the stage's fingerprint inputs.

### Kaiapoi with the switch on (on main 0.273.0, plant library 1.45.0)

- 19,290 low plants; none dropped by the site budget, 111 by the tile budget; validator 0 errors and 0 warnings. The ground cover stage took 16 s.
- Mixes: the Australasian rows of biome 8 (temperate grasslands), `biome:08/<land>/native/Australasia`.
- Water margin (1.7 ha): raupō 9,804, of which 3,954 with spikes (40%), and kuawa 3,344.
- Water edge (1.2 ha): wīwī 3,252, pūrei 916, oioi 785, harakeke 97, toetoe 52.
- Wetland (0.19 ha): 670. Scrub (0.11 ha): 370.
- Grassland: none, because the global map gives no native origin. Forest: none in this build (the ferns came after; see below). Bare: none, because no sea is mapped at this site.
- Before the pool rule the count was 19,327, equal to the earlier trial's, which took the mixes and the wetland models from their branches. The 37 plants that are gone stood around the site's one swimming pool. The flora agent checked the plants in two rounds of that trial's pictures. A first trial without these rules put 39,766 tufts on paddocks and 8,576 unseen under trees.
- The build's profile lists the ecoregion source (`resolve.ecoregions_2017`), and its lock has no parcels.
- Picture: `docs/evidence/street-realism/groundcover/land-map.jpg`.

### Forest-floor ferns (31 December 2026)

The owner welcomed a few understorey plants (hub #65, 30 December 2026: "Just a few though, as it won't often be seen"). The flora agent made two ferns, and the mixes name them for forest in biomes 4, 5, 8 and 12.

- **The fern module joins the stage's tuft models,** with the grasses and the wetland plants.
- **Their arrangement** (the flora agent's sizes): bracken, 1.1 m tall in patches about 2 m across, stands as a drift 2.0 m apart; crown fern, 0.6 m, in loose groups 1.0 m apart. Forest keeps its share of 0.2.
- **Only under or beside trees.** The land map's forest cells are 10 m to 100 m wide and take in clearings, verges and paddock edges. In the first Kaiapoi build 35% of the ferns stood under a tree's crown and some stood in open paddock. So a forest plant stands only where the surface model is at least 3 m above the ground, or within 2 m of such a place (`under_canopy` in `groundcover/land.py`; the 3 m and 2 m are estimates). Buildings are kept clear already. The QA file counts the plants left out (`from_land.forest_off_canopy`).
- **A site without a surface model** (no LiDAR) keeps every forest plant: the map is all there is. The same holds where the surface model has a hole.
- **Drawn minor roads are kept clear at their width** (the review agent's finding on #401): living streets and service roads were cleared only as paths, 1.2 m each side of the centre line, so plants stood on their tarmac. This holds for plants named by a style too (`PLACEMENT_VERSION` 2).
- **Kaiapoi with the switch on (main 0.284.0 with this change and the bracken of #402, which is on main since 0.288.8):** 4,094 ferns (bracken 1,600, crown fern 2,494) on 17 ha of mapped forest; 2,392 left out as off the canopy. Of the ferns, 86% stand under a tree crown or a mapped canopy area (56% before the rule), and 0.6% are more than 12 m from any tree (16% before). 23,306 low plants in all; 268 dropped by the tile budget of 12,000 triangles (111 before the ferns), which thins every plant of a tile alike, so a few dozen fewer water-edge plants stand where forest meets water. Validator 0 errors and 0 warnings. The ground cover stage took 16 s.
- The review agent measured 97.8% of the ferns under or within 2 m of a drawn tree or mapped canopy in the build before the road fix, and found the 36 plants on minor roads that the fix removes.
- Picture: `docs/evidence/street-realism/groundcover/forest-ferns.jpg`.

### A denser understorey, and the other forest-floor plants (1 January 2027)

The owner looked at the ferns (hub #65, 31 December 2026): "these look good but I would generally expect there to be more in the understory."

- **Forest's share goes from 0.2 to 0.45.** A drift stands on about half of its lattice and a group fills a part of its cell, so the plants still cover well under half of the floor.
- **The flora agent's nine forest-floor plants join the tuft models** (`floor_models`, library 1.48.0): bilberry, bramble, cottongrass, prayer plant, sword fern, understorey palm, vegetable fern, wild coffee and woodland sedge. The mixes name them for forest in other regions; cottongrass and the sedge also stand in tundra wetland.
- **Their spacing is about one plant's width** (twice the radius the flora agent gives): from 0.6 m for bilberry and cottongrass to 2.4 m for bramble. Carpets and thickets are drifts; sword fern, understorey palm and wild coffee stand in groups.
- **Kaiapoi with the switch on:** 7,939 ferns (bracken 3,037, crown fern 4,902) against 4,094 before, on the same 17 ha. None of the nine new plants appears, as none is in a New Zealand mix. The tile budget (12,000 triangles a tile) now drops 2,148 of the site's 29,020 low plants, against 268 of 23,574.
- **Limit:** the canopy rule needs the site's surface grid. A site without one plants the whole of each forest cell.

### Not done yet

- Shrubs (kānuka, mānuka) are not tuft models: they come with the shrub placement of #310, by the same rule.
- Hard ground that nothing maps (a yard or a quay beside water) can get a few edge plants.
- ~~One mix for a site: a site that spans two ecoregions takes its centre's.~~ Done on 2 January 2027 (ADR 0151, "Areas are not zones"): a site is planted part by part, one part for each ecoregion with at least 2% of it.
