# ADR 0151: choosing plant species from land cover (V3s)

- **Status:** accepted. The owner, hub #65, 13:55Z 29 December 2026: "Yes, please go ahead with ADR 0151". At 13:34Z he said the LRIS key waits until 5 January, so the global route comes first. It follows the approved v1.0 plan (V3s; answer 7, 13:05Z: "Place plant species by land cover: it is needed for 1.0").
- **Date:** 30 December 2026
- **Lead:** m12. flora supplies the low-plant mixes and models, procgen adapts the ground cover stage, styles writes the mappings for other countries, and the coordinator reviews the vegetation stage.
- **Follows:** ADR 0073 (tree contexts), ADR 0104 (leaf habit from land cover, user species areas), ADR 0113 (city species priors), ADR 0135 (ground cover), ADR 0149 (model provenance) and ADR 0150 (the v1.0 output fields, which carries the new evidence field).

## Context

Today a tree's species comes from, in order:
- the user's species areas;
- one mix for the whole site, from the nearest city inventory (ADR 0113);
- otherwise, a generic choice by the tree's shape.

So a native forest near a city gets street trees, and a pine plantation gets the same mix as a park. Ground cover plants by the `class` of the mapped land-use polygons, with species named in the style (ADR 0135). Most sites have no style with a `groundcover` section, so they get no low plants at all.

**What exists already:**
- **ESA WorldCover 2021:** already fetched as `land_cover_grid` (ADR 0057).
- **The Copernicus forest type:** already fetched as `forest_type_grid` (ADR 0058), and read at each tree for its leaf habit (ADR 0104).
- **The tree contexts:** street, garden, park, woodland, riparian, wetland, mangrove and shelterbelt (ADR 0073).
- **The country pages:** they list national land cover and its licence. 32 of the 87 are open for this use.

**What's missing:**
- a land map that tells native from planted forest;
- species mixes by land and region;
- a link between the two.

**The owner's rules:**
- **Fallback:** use local land cover where a mapping exists, otherwise global data. A missing local source never stops a build (28 December).
- **v1.0:** low plants are placed by land cover too (29 December).
- **LCDB:** needs an LRIS key, which the owner will add later. So the global route comes first.

## Decision

### 1. One land map per site, with four properties

**A stage of its own.** A new stage, `landcover` (module `three_dgeo_tiles/landcover/`), makes one land map per site:
- **grid:** 10 m, on the site's grid;
- **coverage:** the AOI plus the vegetation halo;
- **where it runs:** after prepare, and upstream of only the vegetation and ground cover stages. A change to a mapping or a land source re-runs this stage and those two, and nothing else;
- **cache:** in `work/`, under the stage's own fingerprint: its sources, mapping versions and settings.

Each cell holds four codes:

| Property | Values |
|---|---|
| `land` | built, forest, scrub, grassland, cropland, orchard, wetland, mangrove, bare, water, unknown |
| `origin` | native, planted, unknown |
| `leaf_type` | needleleaf, broadleaf, mixed, unknown |
| `leaf_habit` | evergreen, deciduous, mixed, unknown |

**Who reads it:**
- **Trees:** the vegetation stage samples it at each tree, as it samples the forest type today.
- **Low plants:** the ground cover stage samples it at each placement cell (section 5).
- **Nothing else:** the map is not a published layer. A coloured preview goes into `qa/` for checking.

**Why a raster and not polygons:**
- National land cover such as LCDB can mean tens of thousands of polygons per site. Polygons as species areas would be slow, and awkward in that format.
- Both readers only need the value at a point.
- The 10 m grid matches WorldCover. LCDB's polygons are rasterised onto it.

### 2. Sources, mappings, and the order for each property

**Mapping files:** `packages/core/src/three_dgeo_tiles/landcover/mappings/<source>.yml`, one per source. Each records:
- the source id, its catalogue entry (ADR 0141) and the source version;
- author, date and `status: draft | reviewed`;
- for every class code in the source, its four properties. A property the class can't say is `unknown`.

Only `reviewed` mappings are used by default. The setting `landcover.drafts: true` allows drafts, for testing.

**The order for each property.** It runs one property at a time, so a later source fills only what an earlier one left `unknown`:
1. a **national source** with a reviewed mapping (LCDB v6.0 in New Zealand first; then the United States, Canada, Luxembourg and Brazil);
2. **mapped land use** (Overture or OSM). For `land` only, and only for classes with a clear meaning: orchard, vineyard, cemetery and allotment become their own classes, and grass becomes grassland. Today's ground cover already reads these;
3. **the forest type** (CGLS-LC100 2019), for `leaf_type` and `leaf_habit` in forest cells:
   - 1: evergreen needleleaf;
   - 2: evergreen broadleaf;
   - 3: deciduous needleleaf;
   - 4: deciduous broadleaf;
   - 5: mixed;
4. **WorldCover 2021**, for `land`:
   - 10 forest;
   - 20 scrub;
   - 30 grassland;
   - 40 cropland;
   - 50 built;
   - 60, 70 and 100 bare;
   - 80 water;
   - 90 wetland;
   - 95 mangrove.

**Origin needs local data.** It stays `unknown` from global data, because global maps can't tell native from planted forest. Where it is unknown, the species step (section 3) uses the mix for natural vegetation, except in the built class.

**The tree context wins at the tree.** Where a tree's context (ADR 0073) is street, garden or park, the land map's `land` is read as built for the species draw. The 100 m forest type, and WorldCover's 10 m cells at a forest edge, should not turn a garden tree into a forest tree.

**A class missing from a mapping:**
- it is reported in QA, with its code and cell count;
- it is treated as `unknown` for every property;
- it never stops the build.

**Without a key or a file,** the national source is skipped, and QA says so ("LCDB: no LRIS key; global route used"). A downloaded LCDB file passed with `--source-file` works too, as other sources do.

### 3. Species mixes, and the order for each tree

**Mix tables:** `packages/core/src/three_dgeo_tiles/vegetation/mixes/`, one YAML file per scope. A row is keyed by:
- **scope:** a RESOLVE ecoregion id, an ISO3 country code, or a RESOLVE biome id;
- **land and origin:** for example forest, native;
- **leaf type:** optional.

Each row gives:
- **`trees`:** genus or species weights, using the names of the taxa table (`taxa.json`);
- **`low`:** low-plant model weights, by flora, for section 5;
- **`evidence`:** a citation, or `estimate` when there isn't one;
- **author and status:** the same draft and reviewed rule as the mappings.

**Ecoregions:** RESOLVE Ecoregions 2017 (Dinerstein et al. 2017, CC BY 4.0) becomes a source role, `ecoregion`. It's a global vector file of 846 ecoregions in 14 biomes, fetched once and cached. Its download URL, size and licence were verified on 30 December 2026 (`docs/STATUS.md`, M12): `resolve.ecoregions_2017`, 149 MB, CC BY 4.0. The `landcover` stage reads the ecoregions meeting the site and writes them beside the map, for the mixes. The role gets an attribution entry in `licences.py`, and a source catalogue entry once ADR 0141 merges.

**Species for each tree:** the first of these that applies.

| Step | When | `species_source` |
|---|---|---|
| 1 | The tree is inside a user species area (ADR 0104) | `user` |
| 2 | The tree has a recorded species: an OSM `species`/`genus` tag, or a matched inventory tree (the old V3) | `recorded` |
| 3 | The tree's context is street, garden or park, or its land is built, and a city mix exists (ADR 0113) | `city` |
| 4 | A mix exists for its land and origin in its ecoregion, or else in its country. The land comes from a national source | `local_land_cover` |
| 5 | The same, with the land from global data, or a mix for its biome | `global_land_cover` |
| 6 | None of the above: today's choice by shape | `generic` |

**Shape limits the draw.** A tree is drawn only from the taxa in the mix whose form matches its shape class: the archetype from LiDAR, or the no-LiDAR route. If the mix has none, the step is skipped and the next one is tried. QA counts these as `no_shape_match`, for each mix. So every mix should list a candidate for each common shape (round broadleaf, conical conifer, columnar and palm where it applies), or say why not.

**The draw is seeded as today** (plan §5.10, from the tree's id). The same inputs give the same species.

**Positions and heights don't change.** They still come from LiDAR or the no-LiDAR route. Only the species changes, and with it the model and the leaf habit.

### 4. The evidence label

Each tree records `species_source`, using ADR 0150's values: `user`, `recorded`, `city`, `local_land_cover`, `global_land_cover` or `generic`.

- This is a new output field, so it goes into ADR 0150 (V5a) with the other v1.0 fields, and the sites are rebuilt once.
- Until ADR 0150 lands, it is written only to `vegetation_qa.json`, as shares of the trees.
- It is also the value the provenance graph (V5b) shows for a tree's species.

### 5. Low plants from the same land map

The ground cover stage (ADR 0135) gains a second way to choose its models:
- **A style's `groundcover.tufts.by_land` still wins.** A site or region that names its plants keeps them.
- **Without it,** when `vegetation.species_from_land` is on, each placement cell takes its land class from the land map. Its models come from the `low` list of the mix that steps 4 and 5 would pick there (ecoregion, then country, then biome).
- **The land classes that are planted:** scrub, grassland, wetland, the water edge and bare (dunes and sand); and forest, as an understorey (a low share). Built land and cropland are not planted.
- **Everything else in ADR 0135 holds:** the clearances around buildings, roads, paths and water; repeatable placement; the budgets; and the two tile levels. The tufts' recipe records which mix chose them.
- **Who does what:** procgen changes the stage, flora writes the `low` lists and adds the models (kānuka, mānuka, raupō, rushes and sedges), and #310's shrubs on open ground follow the same rule.

### 6. Switch, defaults and QA

**The switch:** `vegetation.species_from_land: false | true`.
- It is off while this is tested.
- It turns on for v1.0 after the Porirua, Northland rural, Waipoua, Carlisle and Tapajós checks (the owner, answers 3 to 6, 13:05Z 29 December).
- Turning it off gives today's products, unchanged.

**`vegetation_qa.json` reports:**
- the share of trees from each `species_source`;
- `no_shape_match` for each mix;
- unmapped classes, with codes and cell counts;
- the sources used for each property;
- the share of `unknown` for each property.

**Credits:** every land cover and ecoregion source used is credited in `ATTRIBUTION.md`. The existing check for restricted licences (ADR 0105) applies to these sources too.

**What re-runs:**
- **the `landcover` stage,** when its sources, mapping versions or settings change;
- **the vegetation stage,** when the land map, the mixes or the switch change;
- **the ground cover stage,** when it reads the land map.

No other stage's fingerprint changes. In particular, prepare doesn't, so terrain and buildings never re-run for a mapping change.

### 7. A helper for new sources

`pixi run 3dgeo-tiles landcover draft-mapping <file> [--class-field F]`:
- lists a source's classes, from a raster's codes or a vector's field;
- shows each class's cell or polygon count over a test AOI;
- writes a draft mapping with every class set to `unknown`, for a person to fill in and review.

The contributor guide (V9) uses it in "how to add a country".

### 8. Details settled in the code (step 3)

These follow from the sections above and change none of their rules.

- **Mix files:** one file per scope, named `ecoregion-<ECO_ID>.yml`, `country-<code>.yml` or `biome-<NN>.yml`.
- **Country codes:** ISO 3166-1 alpha-2, the region profile's `country` (e.g. `NZ`), not alpha-3. No alpha-3 table exists in the code, and the regions already carry alpha-2.
- **Realm rows in biome files:** a biome spans continents with different trees, so a biome row may name a RESOLVE `realm` (e.g. `Palearctic`). The most specific matching row wins (realm, then leaf type), and a row without a realm serves any.
- **Mangroves:** a mangrove cell takes the mangrove biome (14) last, wherever its ecoregion is.
- **Land read differently for trees:**
  - a tree in a 10 m water cell takes the wetland mix;
  - one in cropland takes the grassland mix (hedges and field corners);
  - built, bare, orchard and unknown keep today's choice.
- **City contexts** are `street_tree`, `garden` and `park` (ADR 0073's names).
- **Where a tree lands on the steps:** with the switch on, a tree that steps 5 and 6 don't reach (for example, a garden tree) takes the style's species weights where the style has them, recorded as `city`; otherwise `generic`.
- **Grassland low plants need a native origin:** ground cover plants grassland only where the map's origin is native (ADR 0135 amendment). Global maps call pasture and lawns grassland, and tussock across grazed paddocks looks worse than plain ground. So from global data grassland stays unplanted until a national source gives the origin (step 5). The grassland `low` lists are kept for then.
- **The map's site record:** the `landcover` stage writes `landcover_site.json`, with the digests of the map and the ecoregions and the country. The vegetation and ground cover stages take its digest as a side table (ADR 0134), wanted only when `species_from_land` is on. So with the switch off, their fingerprints and outputs are unchanged.

### 9. Details settled in the code (step 2, recorded species)

- **The points are a source:** role `tree_points`, read by the vegetation stage through the lock, and only with the switch on. `osm.trees` (Overpass) gives OpenStreetMap trees that name a species, genus or taxon. Any other source with the role is a user's vector file of points with a `species` or `genus` column, credited and licence-gated like any lock source.
- **A tree's name:** an OpenStreetMap tree is named by its `species` tag, else `genus`, else `taxon`. A file's point is named by its `species` column, else `genus`. Points with no name are counted and left out.
- **Matching is ADR 0091 §2's:** within `max(crown radius, 1.5 m)`, one to one, greedy by distance, ties by `feature_id` and then the point's id. An unmatched point adds no tree.
- **The record sets the archetype** (ADR 0091 §1, taxon over shape): a recorded *Washingtonia* on a crown the rules called round becomes a palm. Shape doesn't limit a record as it limits a draw, because a record is evidence, not an estimate.
- **A name that resolves to no archetype** is reported in QA, and the tree goes on to the next step.
- **A tree credits the sources that chose its species** in its own `licence_refs` (0.282.0; before, only the product credited them). The species is an attribute taken from them, and OpenStreetMap's points are ODbL, so per-feature provenance must name them.
  - A tree named from a point lists the point's source. A matched point whose name resolves to nothing gives no attribute and isn't listed.
  - A tree whose species a mix chose lists the map source that gave its cell's land; the source of its origin, where one gave it; the source of its leaf type, where the chosen row asks for one; and the ecoregions, where they picked the file (ecoregion or biome) or the row (realm). The land map records, per cell and property, which source gave the value (bands 5 to 8 of `landcover_map.tif`), and the site record lists the sources in order.
  - A tree that kept today's choice (a city context, land without a mix, or no matching shape) lists none of them.
- **QA** (`species_from_land.recorded`): the points read per source, the named points, the matched share, the resolved and unresolved counts, and the 20 commonest unresolved names.

## Order of work, each a small PR

1. **This ADR,** approved by the owner.
2. **The land map** from WorldCover and the forest type, with the mapping format and the global mappings. QA only: no species change yet.
3. **Ecoregions and biome mixes** (the global route): steps 5 and 6, behind the switch. Checked on Tapajós, Carlisle, Musina and Sihlwald.
4. **Recorded species** (step 2), from OSM tags and matched inventory trees.
5. **New Zealand:** the LCDB v6.0 source and its reviewed mapping, and ecoregion mixes for Northland, the North Island and Canterbury. Steps 4 and 5 with real origin. Checked on Porirua, Northland rural and Waipoua, with and without the key.
6. **Low plants:** the ground cover stage reads the map (procgen), and flora's `low` lists.
7. **The draft-mapping helper,** and the guide section.

Mappings for the United States, Canada, Luxembourg and Brazil (styles) follow PR 2's format, and may land in v1.x.

## Done when

The brief's checklist (hub inbox `05-vegetation-from-land-cover.md`):
- [ ] **Porirua and Northland rural:** native species in native forest, pine in plantations, and the city mix in streets.
- [ ] **Waipoua:** mostly native species, kauri included.
- [ ] **Without an LRIS key:** the same New Zealand site builds from global data, and says so.
- [ ] **Carlisle and Musina:** build from global data.
- [ ] **Tapajós and Sihlwald:** get tropical and central European species.
- [ ] **A missing class:** is reported and falls back.
- [ ] **QA:** reports each tree's `species_source` share and `no_shape_match`.
- [ ] **Credits:** every source is credited, and the restricted-licence check covers them.
- [ ] **Swapping WorldCover for Copernicus LCM-10** needs only a source entry and a mapping file.
- [ ] **With `species_from_land` off,** the vegetation and ground cover outputs are byte-identical to today's.
- [ ] **Independent check:** a sample is scored against records not used in the build (a city inventory or vegetation plots), with V5(d).

## Alternatives

- **Turning land cover polygons into species areas:** rejected. It would be slow for national data, and it mixes the user's own areas with derived ones.
- **sPlotOpen plot data for the mixes:** promising (95,104 plots in 114 countries). But it is thin in the tropics, and its data licence needs checking. It is noted as a later source of evidence for the mix tables, not a v1.0 dependency.
- **EcoSat** (New Zealand forest types at 15 m): its licence and accuracy aren't confirmed. Ecoregion mixes are used until they are.
- **One mix per country only:** too coarse for countries spanning biomes, such as the United States and Brazil. The ecoregion, then country, then biome order keeps it simple where little is known.

## Points for the owner

1. **The switch:** off by default until the checks pass, then on for v1.0, as you answered.
2. **The LRIS key for LCDB:** comes on 5 January (the owner, 13:34Z). The global route doesn't need it. PR 5 does, and until then a downloaded LCDB file works too. How the key reaches the workstation is on hub #65.
3. **Mixes without a citation** are marked `estimate` and still used. Approved as written.

## Amendment, 1 January 2027: each plant's natural range

- **Status:** accepted. The owner, hub #65, 13:38Z 31 December 2026: "Sounds like a good plan, and we will make sure it is in v1.0." The owner had asked for the best approach at 13:15Z: "Perhaps each vegetation model should carry a flag for where it can go [...] the alternative of maintaining lists per zone seems harder. But for urban areas often trees are outside their usual ranges".
- **Drafted by** flora, from its measurements; **m12** leads and reviews. With `species_from_land` off, no product changes.

### Why

- **A new model reaches nowhere by itself.** The mixes (section 3) are lists per biome: 14 files, 148 rows. Someone must add each new model to every row it suits.
- **The lists put plants outside their range.** At 16 places worldwide, 64 of 116 low-plant entries were outside the exact species' native range, and 39 of 153 tree entries were. (The places' biomes and realms were assigned by hand, so the numbers are indicative.)
- **The catalogue can't tell.** Its `regions` field names continents, and 63 of 469 models have none.

### The data

- **Ranges:** the World Checklist of Vascular Plants (WCVP; Royal Botanic Gardens, Kew; CC BY 4.0). For each species it gives the botanical countries where it is native and where it is introduced, and often its climate. A botanical country is a country, or a state or group of states in the large ones. The release is of 4 June 2026, downloaded on 1 January 2027; the licence is the one in its GBIF dataset record (`f382f0ce-323a-4091-bb9f-add557f3a9a2`). The table covers every species and genus named by the catalogue, the mixes and `taxa.json`: 1,173 of 1,287 species are found, and most of the others are garden hybrids.
- **A genus's climates:** the checklist gives a genus none, so `climates` lists each climate that at least a fifth of its species grow in, the commonest first. It is for adding a model of a whole genus from the catalogue, never for dropping a row's entry: most `Cyathea` are tropical, New Zealand's are not.
- **Genera the checklist has split or sunk:** 37 old names (`MOVED` in the script; the author's list) also take the range of each species that once had the name. Without that, `Cyathea` would not be native in New Zealand, where all are `Alsophila` or `Sphaeropteris` now. America's mesquites are `Neltuma` in the mixes and the catalogue, as in the checklist; the model still answers to `Prosopis`, which tree inventories use.
- **Outlines of the areas:** dissolved from Natural Earth's states and provinces (public domain) with a table of our own. The scheme's own outlines and its list of states come with no stated licence, and the owner's rule allows only CC BY, CC0 and public-domain sources, so neither is used. The table was checked against Wikidata's codes (CC0), which cover 196 states: 193 agree, and three islands differ. Most of Russia's regions, and countries whose split is by island, have no such check; a state we weren't sure of has two areas, which only widens the test.
- **Both are files of the library,** `ranges.json` and `areas.geojson` (0.8 MB together), made by `scripts/plant_ranges.py`. A build downloads nothing more.
- **Habitats:** each catalogue entry gains `habitats`, the land values of section 1 where the plant grows in nature. They are our own judgement and marked so.

### Areas are not zones

The botanical countries answer one question only: is this species native here? They say nothing about ecology, and many hold several ecological zones. The zone comes from RESOLVE Ecoregions 2017 (section 3), and a plant must fit both.

**The zone is taken where the plant stands,** so one site can hold several. Trees already do this. Ground cover takes one zone, at the site's centre, and changes to the zone of each cell. The owner asked for it (13:38Z): "multiple ecological zones in one site - say for example a mountain."

| Square of 5 km | RESOLVE zones in it |
|---|---|
| Franz Josef | montane grasslands 81%, temperate forest 19% |
| Catalina Foothills | Sonoran desert 95%, Chihuahuan desert 5% |
| Nairobi | montane forest 86%, acacia bushland 14% |
| Tongariro, Zermatt, Mount Lemmon, upper Kilimanjaro | one each |

**Altitude is the gap.** RESOLVE doesn't show the belts of a single mountain. The 10 m land map does show where forest gives way to scrub, grass and rock, which covers part of it. Belts of species by height are left for later:

- **USGS World Ecological Land Units 2015** (about 250 m; climate, landform, rock type and land cover) was supplied by the owner and compared by height on seven mountains on 1 January 2027. It shows belts where RESOLVE has one zone, but they often miss the edge of the forest (Zermatt: forest to about 2,200 m, class changes at 2,700 and 3,300 m; Franz Josef: 1,200 m, and 2,200 m), and near the tops of Kilimanjaro and Mt Washington their order is reversed. It isn't used. If it ever is, the record has to say that its climate layer was adapted from a dataset for non-commercial use (Metzger and others).
- **The forest limit from WorldCover and the ground heights** is the suggestion instead: the highest 100 m band with at least half of the peak share of trees. It needs no new data. Fire, grazing and lava also set that limit, so it has to be tested first. The owner supports the method (hub #65, 31 December 2026, 15:41Z): worked out for any site on demand, with the ground above all plants (rock, snow and ice) treated as its own belt, and steepness and aspect as possible factors.
- **The Global Ecosystems Atlas** (about 100 m; CC BY 4.0) is in beta, covers 77%, and can't be downloaded yet (planned for early 2027).
- **One Earth's list** is not used: its terms reserve all rights, and its ecoregions come from the same study as RESOLVE.
- **A tree line worked out from temperature** was tried at six mountains. It was close at two, and out by up to about 700 m at the others, so it isn't used.

### The rule on natural land

It is a filter inside sections 3 and 5, not a second system. Trees and low plants follow the same rule, through one function in `vegetation/`.

1. **The site's areas** are the botanical countries within 50 km of its edge, measured from the AOI's centre plus the AOI's own radius. Ranges are coarse, and plants don't stop at a border.
2. **The mix's row** is picked as before. Each entry is kept if the plant is native in one of the areas. An introduced plant is kept too, unless the map says the cell's `origin` is native.
3. **Models are added from the catalogue** where all four fit:
   - **range:** native in one of the areas; on grassland and cropland, introduced plants count too;
   - **climate:** WCVP's climate for the species suits the biome (table below). A species without one isn't added;
   - **habitat:** the cell's land is one of the model's `habitats`;
   - **shape:** for trees, as section 3 has it.
4. **Weights:** kept entries keep their weights. The added models share a quarter of the total equally, or all of it when no entry was kept.
5. **Stand-ins:** if nothing is left, an entry whose genus is native in the areas stands in for its relative (raupō for Europe's bulrush). If there is none, the row is used unfiltered.

**Why introduced plants are kept in step 2.** Global maps can't tell native from planted forest, so `origin` is mostly unknown. At Kaiapoi the row's pines, willows and eucalypts are all introduced, and they are most of what grows there. A natives-only rule would turn them into native bush. Where a national map says "native", the rule is strict.

| WCVP climate | RESOLVE biomes (an estimate) |
|---|---|
| wet tropical | 1, 3, 7, 9, 14 |
| seasonally dry tropical | 2, 3, 7, 9 |
| montane tropical | 1, 3, 10 |
| subtropical | 1, 2, 3, 4, 7, 8, 9, 12, 14 |
| temperate | 4, 5, 6, 8, 10, 12 |
| subalpine or subarctic | 5, 6, 10, 11 |
| desert or dry shrubland | 7, 8, 12, 13 |

The table is generous on purpose: range and habitat do most of the work.

### Where it doesn't apply

- **Towns:** street, garden and park trees, and built land, keep their order: a recorded species, then the city's mix, then the generic choice. The generic choice prefers models whose climate suits the biome.
- **Planted land** (`origin: planted`), orchards, and a style that names its plants.
- **Low plants on grassland of unknown origin** outside the grassland biomes: they still need a native origin (section 8).

### Grassland of unknown origin

This changes section 8. In the grassland biomes (7, 8 and 10), grassland whose origin the map doesn't know gets ground cover: grasses native to the area, or introduced pasture grasses where they are established. The owner agreed (hub #65, 13:40Z 31 December 2026): "Yes, I think this is a good approach for v1.0 and we can refine over time." Land mapped as park, lawn, pitch, farmland and the like is still left out (`KEPT_SHORT`).

### How ground cover does both (2 January 2027)

- **Parts, not cells.** Ground cover does not look up a zone for every plant: it cuts the site into parts, one for each RESOLVE ecoregion with at least 2% of the AOI, and plants each part from its own mixes. Ground in a smaller ecoregion, or in none, goes to the largest part. A site in one ecoregion is one part and keeps its zone keys, so nothing else about it moves.
- **The range filter on every low list,** asked as kind `low` and origin unknown, since low plants carry no origin of their own. Names that are not tuft models (shrubs, until #310) are listed in the QA and not placed.
- **Pasture is its own zone.** Grassland of unknown origin in a grassland biome is planted on 30% of its lattice (native grassland: 70%) and gives way to every other plant at the site's limit. The first build without this rule showed why: at Kaiapoi 22.5 ha of paddock took two thirds of the site's 60,000 plants, and the forest ferns fell from 7,939 to 3,599. With the rule they are 7,798, and the paddocks hold 28,966 plants.
- **Evidence.** Kaiapoi (all biome 8): grassland gains paspalum and wiwi by the filter; no pampas, no variant names. A 1.5 km box on the boundary west of Franz Josef township: two parts of 116 ha each, Westland temperate forests (180, biome 4) and South Island montane grasslands (194, biome 10), each with its own mixes (`ecoregion:180/…`, `ecoregion:194/…`); 6.4 ha of pasture in the montane part. There the forest alone reaches the site's limit, so the pasture gives way entirely (15,474 plants): the limit as a density, which the owner asked for on 1 January 2027, is the follow-up that lets it show. Validator 0 errors and 0 warnings at both.
- **Not done:** the gaps of a genus (`absent`) are not passed for low plants; the only gap today has no low-plant model.

### Records

- **No new product field.** `species_source` keeps its values.
- **QA** counts plants by route: in range, introduced, added from the catalogue, stand-in, and unfiltered. It gives the share on natural land kept as introduced, so a mostly exotic row shows up. It lists the entries dropped and the species left out for want of a climate, and names the site's areas.
- **The method string** of a stand-in says so.
- **Fingerprint:** the digests of the two files and the version of the rule join it, only with the switch on.
- **Credit:** WCVP and Natural Earth are listed in the library's sources. A product whose plants were chosen this way credits WCVP.

### Order of work

1. The two files, the script, `habitats` and their tests (flora).
2. The shared function and the tree stage (m12).
3. The ground cover stage, with the zone taken at each cell (procgen).
4. Pictures and counts for Kaiapoi, Zurich, Tucson and Tapajós, for the owner, before the switch goes on.

### Settled in the code (step 2, m12, 1 January 2027)

- **The function** is `vegetation/ranges.py` (`filter_entries`, `site_areas`). Trees call it with taxon names, and the ground cover stage with model names.
- **Stand-ins are per entry, not only for an empty row.** A species dropped for range, whose genus is native here, is kept as a stand-in at its own weight. This is how raupō stands in for Europe's bulrush when the row has other plants too, which the rule as first written did not allow. The row is used unfiltered only when nothing is left.
- **Two sets of areas.** Entries are judged by the botanical countries within 50 km (`near`). Added models must be native in one the AOI itself meets (`home`). At Wellington `near` is the North and South Islands and `home` is the North Island, so South Island plants are not added in the city.
- **Introduced plants added on open land are grasses only** (family Poaceae), the pasture the owner's answer meant. Without this, agapanthus and aloe were added to grassland at Kaiapoi, because they are introduced in New Zealand.
- **Names the checklist lacks** (garden hybrids, genera not yet in `ranges.json`) are kept unjudged (`no_range`).
- **What a trial at five places showed:**
  - **Large botanical countries let southern plants into their north.** Basel takes France, so lavender, rosemary, oleander, strawberry tree and Judas tree are added there. They share the quarter of the row's weight with up to 17 others, and WCVP calls most of them temperate, so the climate table cannot remove them. A finer source is needed to do better.
  - **The American mesquites are now *Neltuma*** in WCVP (Hughes et al. 2022), so the Nearctic rows' `Prosopis` is dropped at Tucson. flora is renaming them in the catalogue and the mixes.
- **The generic choice** (a tree with no species, in town or where no mix had its shape) keeps the archetype's models that grow in the region: native or introduced within 50 km, the species or its genus. Failing that, it keeps those whose climate suits the biome, or of which nothing is known; failing that, all of them. The genus counts because the checklist misses many planted trees: it doesn't list radiata pine as introduced in New Zealand. At Kaiapoi the round broadleaf choice is then oak, ash and tī kōuka, with no jacaranda. A drawn species is never overruled. Rule version 2.
- **Gaps:** `library/gaps.geojson` holds areas where a genus that the ranges and mixes would allow is naturally missing. Each is a polygon in CRS84 with `id`, `genera` and `source`. On natural land, a tree inside a gap has those genera's entries dropped, and none of their models added. A row left with nothing keeps its other entries. QA counts the trees affected per gap, and the file's digest joins the fingerprint. The first gap is flora's Westland beech gap (from the Taramakau to the Paringa, west of the Main Divide), which one list per ecoregion can't show.
- **Lists for two New Zealand ecoregions** (194, the Southern Alps, and 180, Westland), since the biome rows for Australasia didn't suit them: biome 10's names *Eucalyptus* and a New Guinea tree, but near Franz Josef the zone holds native forest up to about 1,200 m; biome 4's has tawa, which open records don't show in Westland. The plants and their heights come from GBIF records (CC0 and CC BY 4.0). The weights are estimates: records don't measure how common a plant is.

## Update, 1 January 2027: the town preference also without the land map

0.309.0 turned the plant library's trees on in `detailed` (ADR 0120 update), but the town preference above ran only with `species_from_land`, which stays off there. A tree with no species then chose among all its archetype's models, so `detailed` drew jacarandas and cabbage trees in Zurich (flora: of 14,597 trees, 2,214 cabbage trees and 1,367 jacarandas, in a build with library trees on and the land map off) and jacarandas in Kaiapoi.

The preference now runs wherever library trees are on. Without the land map there is no biome, so it uses biome 0: a model that grows in the region, or whose genus does, ranks first, and otherwise all are kept. For the round broadleaf set this gives oak and ash at Zurich, and oak, ash and cabbage tree at Kaiapoi, the same as with the biome. Builds with library trees and without the land map gain a `town_models` fingerprint entry (the rule and the range data), so they rebuild once. Builds without library trees are unchanged.
