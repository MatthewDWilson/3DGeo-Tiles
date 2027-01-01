# Changelog

All notable changes to 3DGeo-Tiles are recorded here. The format loosely follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions follow [Semantic Versioning](https://semver.org); see `VERSIONING.md` for the project's policy and why it starts at 0.1.0.

## [0.324.0] — 2027-01-02

### Added
- **A glass roof for glasshouses (ADR 0161; the owner's request on hub #65, 1 January 2027).** The building style library gains the roof material `glass` (library 0.51.0): pale panes 0.6 m wide between thin glazing bars that run down the slope, smoother than any other roof. A building whose look has `glass` as its largest roof share is drawn with it on every roof face, and takes its roof colour from the look, never from the aerial photo, which sees what stands under the glass. The generic `glasshouse` look (greenhouses, glasshouses and conservatories) now uses it. Only builds with `--style` can change, and only their glasshouses: at the Auckland Domain the two Wintergardens houses change and the other 180 buildings do not (11 of 117 product files differ). Validator 0 errors and 0 warnings. Limits: the glass is not transparent, and a glasshouse's walls still carry ordinary windows.

## [0.323.0] — 2027-01-02

### Changed
- **A denser forest understorey, and the other forest-floor plants placed by the land map (ADR 0135 amendment; follows #401).** With `vegetation.species_from_land` on, forest land now plants 45% of its lattice (20% before), as the owner asked for more ferns in the understorey, and the ground cover stage places the nine forest-floor plants of the plant library beside the two ferns, each with its own spacing: bilberry, bramble, cottongrass, woodland sedge and sword fern for temperate and boreal forest, and prayer plant, wild coffee, understorey palm and vegetable fern for tropical forest. Which plants a site gets is decided by its plant mix, so none of the nine appears at a New Zealand site. Kaiapoi: 7,939 forest ferns (4,094 before). Emmendingen: woodland sedge 322, crown fern 123, bracken 44, bramble 33, and no tropical plant. Tapajós: prayer plant 21,093, wild coffee 12,942, vegetable fern 7,225, understorey palm 3,621, and no temperate plant. Validator 0 errors and 0 warnings at the three sites. Limits: the budgets are unchanged, so a large forest is still planted thinly (Tapajós: 170,120 of 230,120 candidates dropped by the site limit of 60,000), and the canopy rule needs a surface model. With the switch off nothing changes.

## [0.322.0] — 2027-01-01

### Changed
- **Ten grasses and flaxes look right close up** (tree library 1.50.0; the owner's yes on hub #65, 1 January 2027): red and silver tussock, toetoe, harakeke, cocksfoot, marram, hard spinifex, pampas, little bluestem and cogongrass. They stood as brown or green stumps, because their leaf pictures were still placeholders. Triangle counts don't change. Harakeke and hard spinifex also have a new shape.
- Every grass keeps its height, width and brightness at a distance, where thin tips used to vanish or turn black.
- Sites with ground cover or library trees build their vegetation once more, because the library version changes.

## [0.321.0] — 2027-01-01

### Changed
- **Old churches get round-headed windows** (landmark library 0.50.0, #543; ADR 0157, now accepted). The generic `church` look and the Greek `church-greek` and Cycladic `church-cycladic` looks change from tall flat-headed windows to round-headed ones of the same size. In the open photographs we counted, round heads outnumber pointed ones 7 to 1 (13 churches, 5 with flat heads). `church-modern` keeps its tall flat-headed windows.
  - **Effect:** only styled builds (`--style`) with churches change, and only the churches' window pictures. Default builds don't change.

## [0.320.0] — 2027-01-01

### Fixed
- **Stairs up to a footbridge climb all the way** (register row 79, #361). Bridge heights are smoothed over 10 m, which took off the top and the bottom of a climb: nine long stairs at Auckland got 67 to 87% of it, and short ones almost none. Stairs that the survey marks as a bridge are no longer smoothed. A spot without marks counts only if the stairs could reach it from every marked one.
  - **Effect:** of the 25 stairs that the survey marks at Auckland, Zurich and Basel, 22 come closer to it, one stays the same and two get slightly worse (listed in #544).
  - **Not fixed:** stairs that the survey doesn't mark (register row 78).

## [0.319.0] — 2027-01-01

### Fixed
- **Short bridges under trees are no longer drawn up in the treetops** (register row 71, #361). Where the survey doesn't mark a bridge, its height comes from the highest thing above it. A bridge of at most 20 m that meets a road on the ground at both ends now starts and ends on the ground, and rises by at most 8% in between. Bridges that end at a building, stairs and railways are left out.
  - **Effect:** 84 bridges at 9 of 13 sites come down by more than 0.3 m, in the median by 5.0 m and at most by 29.7 m; none goes up. In a random sample of 28 such bridges, 23 were right, 2 wrong (now left out, because they lead into a building) and 3 unclear.
  - **Not fixed:** longer bridges under trees.
- **Setting:** `transport.bridges.crossing`. The transport QA lists every bridge that it lowered (`bridges.crossings`) (ADR 0020 amendment).

## [0.318.0] — 2027-01-01

### Fixed
- **Fences, walls and hedges made by the plot rule stop at streams** (register row 72, #361). Where the map gives a stream only as a line, the water stage draws it with a width, but the fence rule still used the bare line, which cut nothing. The rule now uses the same channel (`water.channel_width_m`), from the same function.
  - **Effect:** 48 such lines crossed a stream by more than 1 m (Catalina 24, Tucson 10, Emmendingen 9, Kaiapoi 5), and none does now. Basel, Burlington and Ottawa don't change.
  - **Not changed:** fences that the map itself draws over water.

## [0.317.0] — 2027-01-01

### Fixed
- **Bridge decks stay below the trees, wires and sails over them** (register row 69, #361). Where the survey marks the bridge points and they cover at least half of a deck, the deck's height now comes from those points, not from the highest thing above. Such a deck may be as steep as 12% (`transport.bridges.max_grade_marked`), because the points show the deck itself. Everywhere else the rule is as before.
  - **Effect:** 234 decks at 7 of the 13 sites move by more than 0.3 m. The mean error of the 621 marked decks against their own points falls from 0.48 to 0.11 m; three decks get worse by more than 0.5 m (listed in #493).
  - **Not fixed:** decks that the survey doesn't mark, such as those at Emmendingen (register row 71).
- **Setting:** `prepare.deck_classes` gives the survey's bridge classes for each source: 17, and 13 at Luxembourg (ADR 0020 amendment).

## [0.316.0] — 2027-01-01

### Fixed
- **Stairs on footbridges keep their slope** (register row 70, #361). A bridge deck may not be steeper than 8%, a limit made for roads. Stairs mapped as bridges had it too, so they lay almost flat near the ground. They may now be as steep as 80% (`transport.bridges.max_grade_stairs`). Stairs without a bridge flag keep the road limit, because many of them are inside buildings, where the surface model shows the roof.
  - **Effect:** 20 of the 62 stairs at the 13 sites change: 16 become right, one is unclear and three are still wrong (listed in #492).

## [0.315.1] — 2027-01-01

### Changed
- **Natural-range filter, rule 3** (ADR 0151). This affects only `vegetation.species_from_land` and ground cover when switched on; default products don't change.
  - A low plant's variants (`_flowering`, `_low`) are no longer added beside their base model. The stage that places the plant picks its variants itself, and before this their share was lost from the row.
  - Only grasses 0.6 m or shorter are added to grassland and cropland as introduced pasture, so pampas and alang-alang no longer are.

## [0.315.0] — 2027-01-01

### Changed
- **Beyond 150 m, each tree model is drawn in two crown colours instead of up to six** (#538, ADR 0101 amendment), a darker and a lighter one, chosen over the whole site so that the trees together stay as bright. At Kaiapoi a view needs 710 to 1,528 draw commands instead of 1,418 to 2,346, and a frame takes 60.3 ms instead of 66.6 ms on average. Trees nearer than 150 m keep all their colours. Sites with the mid-range level build their vegetation stage once more; that takes as long as before.

## [0.314.3] — 2027-01-01

### Fixed
- **The frame-time bench (`?bench=1`) timed the Kaiapoi views on any site without viewpoints of its own,** where they look at empty ground, and said nothing. It now shows a warning in its status line and results (`warning`), naming the site. Found by the docs agent.

## [0.314.2] — 2027-01-01

### Changed
- **The viewer's page is up to date** (`viewer/README.md`): how to start and use the viewer, every option in its web address (`time`, `season` and `sse` were missing), how to give a site its own viewpoints, and how to measure the speed. No code changes.

## [0.314.1] — 2027-01-01

### Added
- **Ten more models of landmark buildings in New Zealand:** the Old Government Building, the Antigua Boat Sheds and McLean's Mansion in Christchurch, Alberton and St Paul's Church in Auckland, St Mary's Basilica in Invercargill, the Criterion Hotel in Oamaru, the Landing Service Building in Timaru, St Gerard's Church and Monastery in Wellington, and Mansion House on Kawau Island. They are made from open LiDAR and photographs, each with a record of its sources and rights (ADR 0156). No build uses them yet, so no product changes.

## [0.314.0] — 2027-01-01

### Changed
- **Tanks, silos, water towers and glasshouses get their own look** (landmark library 0.49.0, #464). A `building=conservatory` now takes the glasshouse look, with glass walls. `man_made=silo` and `man_made=storage_tank` take the silo look, so tanks lose their band of windows and get plain walls. A new `water-tower` look (concrete panels, a flat roof, portrait windows) matches `man_made=water_tower` before the silo look. Only styled products change. Conservatory roofs keep their observed colour until a glass roof material exists.

## [0.313.2] — 2027-01-01

### Fixed
- **A test that failed at random in about 1 run in 10:** `test_a_dry_style_keeps_plot_lines_near_the_house` drew its random numbers from Python's `hash()`, which differs in every run, and sometimes had no fence to measure. The barrier tests now use fixed seeds. Only tests change, so builds are the same.

## [0.313.1] — 2027-01-01

### Fixed
- **The terrain anchor check failed where the anchor sits on sharp relief,** and stopped an Auckland Domain build from publishing (0.22 m against 0.15 m), although its terrain matched LiDAR ground with RMSE 0.078 m. The check now takes the median of mesh minus DEM within 20 m of the anchor, with the same 0.15 m limit: a datum error still moves it by its full size, and one steep spot doesn't. The terrain rebuilds once (ADR 0160).

## [0.313.0] — 2027-01-01

### Fixed
- **A water body with hardly any LiDAR water points takes the level of the water it touches** (register row 63, #361). It must touch at least two bodies with enough points, whose levels agree within 0.2 m; otherwise it keeps its own level and QA lists it. At Basel, the basin at the harbour mouth goes from 245.04 to 244.14 m, level with the Rhine. In the cached builds of all our sites, nothing else changes.
- **Setting:** `water.connected_level`, with `min_points_m2` and `agree_m`; null turns it off (ADR 0017, amendment).

## [0.312.0] — 2027-01-01

### Fixed
- **One river has one colour, read from the water and not from the trees over it** (register rows 58 and 61, #361). For builds with a measured water colour (ADR 0097, amendment):
  - Parts of a river that touch and have the same name share one colour.
  - Trees, boats and bridges over the water are left out, where there is a surface model.
  - A narrow river is measured closer to its banks, so that it no longer takes its colour from a few pixels under willows, as the Kaiapoi River did.
- **The shore colour no longer follows the line between two water bodies.** It starts at the banks of all the connected water. This changes default builds too, wherever two water bodies touch; only the water layer changes.

### Added
- **Style key `min_share`** for the measured water colour (optional, default 0.1): the smallest share of a water body that the colour may be read from.

## [0.311.0] — 2027-01-01

### Changed
- **The desert style draws no hedges from scrub, and no fences in open desert** (register row 64, #361). `styles/sonoran.json` 0.3.0: plot lines no longer become hedges because the photo shows green on them, and they stay within 15 m of a house, where the other styles have 30 m. At Catalina Foothills, hedges go from 19.5 km to 0 and all plot lines from 67.2 to 48.9 km; the walls between houses stay. Other styles give the same result as before.
  - **Trees and house details** in builds with this style are drawn again at random, because the style's version is part of every random draw. Nothing measured changes.

### Added
- **Style key `barrier.hedge_evidence`** (optional, default true): false keeps plot lines from becoming hedges from the photo. Hedges mapped in OpenStreetMap stay (ADR 0038, update).

## [0.310.0] — 2027-01-01

### Fixed
- **Towers that a survey cut off get their tops back** (register row 68, #361). Some LiDAR surveys put every point above a set height in the noise class, so a tower ended at 40 or 74 m. The prepare stage now finds building outlines whose noise points carry on from the building's own points, and gives those points the building class. The decision is made once for each building, over all its tiles. Points over another building's own footprint stay noise.
  - **Tucson:** Bank of America Plaza goes from 19.9 to 83.5 m, One South Church from 73.4 to 98.9 m, and the Pima County Legal Services Building from 74.4 to 79.0 m.
  - **Other sites:** none of the other 12 changes.
- **Setting:** `prepare.reclass.noise_tops` (ADR 0065 amendment).

## [0.309.6] — 2027-01-01

### Added
- **Models of ten more landmark buildings** in New Zealand, each with its record of sources and rights: Highwic and St Mary's Church, Parnell (Auckland), St Patrick's Basilica (Oamaru), St Joseph's Cathedral (Dunedin), Mona Vale homestead and Our City Ōtautahi (Christchurch), the Lyttelton Timeball Station, the Wharf Office and the Head Office and Bond Store (Wellington), and the former Government Buildings (Hokitika). They are opt-in, and no build places them yet. The page about building models compares each one with LiDAR and lists what is simplified (#522).

## [0.309.5] — 2027-01-01

### Added
- **A frame-time bench in the viewer** (`?bench=1`, `viewer/bench.js`): it times each viewpoint in the browser it runs in, with the median and 95th percentile per view and a mean, the graphics card's name, and the results as JSON to copy. This checks ADR 0120's 45 fps target outside WSL, whose graphics layer is in every figure measured so far. `viewer/README.md` gives the steps.

## [0.309.4] — 2027-01-01

### Fixed
- **The model of Parliament House in Wellington:** a block covered the flat roof of the east pavilion, 0.65 m too high. It is now a parapet along the front.

### Changed
- **[Our models of single buildings](docs/reference/building-models.md) says where its distances flatter a model.** They ran to the nearest surface, even one hidden inside the model. We measured 29 models again on outer surfaces only. For Parliament House and the Dunedin Law Courts, today's shape is closer to LiDAR over the whole building.

## [0.309.3] — 2027-01-01

### Documentation
- **The `detailed` preset with library trees:** what it costs in size and drawing time, the one-off download of 260 MB, and what the seasons add on top of it (`docs/detail.md` and the pages that mention it).
- **Corrected in METHODS, PRODUCTS and ADD-A-LOCATION:** the metadata schema is 1.6.0 with its newer columns; modelled ground is lowered under large buildings; the choice of tree models by region also runs without the land map; the `detailed` style has street furniture (#516).

## [0.309.2] — 2027-01-01

### Fixed
- **A build with library trees and no plant library stopped only at the trees,** after every stage before them (an hour or more on a large site). `build --style detailed`, `--detail`, or a config with instancing on now stop before the first stage with the same message `fetch-library` fixes, as `--season time-slider` already did (found by the docs agent).

## [0.309.1] — 2027-01-01

### Fixed
- **`detailed` drew jacarandas and cabbage trees in Zurich.** 0.309.0 turned library trees on, but the choice of models that grow in the region ran only with `species_from_land`. It now runs wherever library trees are on, using the botanical countries alone when there is no land map: a tree with no species takes oak or ash at Zurich, and oak, ash or cabbage tree at Kaiapoi. Builds with library trees rebuild their vegetation once (ADR 0151, update).

## [0.309.0] — 2027-01-01

### Changed
- **The `detailed` preset draws the plant library's trees** (owner, hub #65, 31 December 2026). Until now only `--season` turned them on, so `detailed` drew the plain tree forms. The style key `tree.library_models: true` turns instancing on, and `--detail` carries it to a regional style. A build with it needs `3dgeo-tiles fetch-library` once. At Kaiapoi it adds 29% to the detailed product (155.6 → 200.3 MB) and 73 s. The opt-in target is now 40% (ADR 0120, update). Ground cover follows after a test (ADR 0155, update). Against the plain build (144.1 MB) the preset with library trees is +39%, and a season build +50%: inside the targets of 40% and 55% (ADR 0120, update).

## [0.308.4] — 2027-01-01

### Fixed
- **A product with the season slider and street furniture drew nothing in the viewer.** The viewer's season shader reads each instanced tile's phenology set, and the furniture tiles had none, so the shader failed to compile and Cesium stopped drawing. In a season product, street furniture now carries the set, with code 0 (no seasons), as tree bark does. Products without the slider are unchanged. Season products with furniture built earlier must be rebuilt (ADR 0092, update). The viewer tests also stop waiting as soon as Cesium reports an error (#501).

## [0.308.3] — 2027-01-01
- **`vegetation.instancing.mid_range.close_split`** (default 1, as before): 0 puts the close level's full models in the middle quarter's own 128 m tile, split only over budget, so there are a quarter as many close tiles. At Kaiapoi the 1,132 close tiles of 64 m held 36.6 MB, 30.6 MB of it their JSON (flora). Without `close_distance_m`, nothing changes.

## [0.308.2] — 2027-01-01

### Added
- **Models of ten more landmark buildings** in New Zealand, each with its record of sources and rights: Olveston (Dunedin), the Water Tower (Invercargill), the Stone Store (Kerikeri), the National Tobacco Company Building (Napier), the Hokitika Clock Tower, the Basilica of the Sacred Heart (Timaru), the Bath House, now Rotorua Museum (Rotorua), Riccarton House (Christchurch), Old Government House and Pah Homestead (Auckland). They are opt-in, and no build places them yet. The page about building models compares each one with LiDAR and lists what is simplified (#498).

## [0.308.1] — 2027-01-01

### Added
- **Plant lists for two New Zealand zones** (ADR 0151): the Southern Alps (RESOLVE ecoregion 194) and Westland's lowland (180). They replace general Australasian lists that named *Eucalyptus*, tawa and a New Guinea tree there. The plants come from open GBIF records; the weights are estimates. m12 reviewed them.
- **The first natural gap** (`library/gaps.geojson`): southern beech is naturally missing from the West Coast between the Taramakau and the Paringa, so it isn't planted there on natural land.
- ***Dracophyllum*** in `taxa.json` and the natural ranges.

Nothing changes in a product unless `vegetation.species_from_land` is on (off by default).

## [0.308.0] — 2027-01-01

### Changed
- **A tree with no species takes a model that grows in its region** (ADR 0151 natural range, rule 2). This applies only with `vegetation.species_from_land` on, which is off by default, so default products don't change. Among its shape's models, such a tree now keeps those whose species or genus grows within 50 km (native or introduced). Failing that, it keeps those whose climate suits the biome. Failing that, it takes any. Kaiapoi's round broadleaf street trees are then oak, ash and tī kōuka, no longer jacaranda.

### Added
- **Genus gaps:** an optional `library/gaps.geojson` lists areas where a genus is naturally missing, such as the beech gap of central Westland. A natural-land tree inside one loses that genus from its species mix. The file is in the fingerprint. None ships yet: flora adds the first with the New Zealand ecoregion lists (#494).

## [0.307.0] — 2027-01-01
- **A building height that Microsoft or Google estimated says `model`, so its evidence is modelled** (found by review on row 65). Overture's building `height` often comes from Microsoft ML Buildings: all 1,682 given heights at Ottawa do, none from OpenStreetMap. Where such a height is used (no LiDAR or surface model), `height_source` now says `model` and `evidence_height` says `modelled`, not `overture` and `observed`, by the record's `sources` entry for `/properties/height`. A mapped height (OpenStreetMap, Esri Community Maps) keeps `overture`. Under `unobserved: {mode: procedural}` such a height gives way to the pack's storeys or neighbours, as heights measured on a modelled surface already do (ADR 0108, update); no cached site build uses one today (buildings algorithm 35).

## [0.306.1] — 2027-01-01

### Changed
- **Natural ranges cover every plant the mixes and `taxa.json` name** (ADR 0151 amendment): 1,173 species and 470 genera, from 1,140 and 274. Each genus also has `climates`, the climates that at least a fifth of its species grow in, for adding whole-genus models from the catalogue. Nothing changes in a product unless `vegetation.species_from_land` is on (off by default).
- **American mesquite is *Neltuma*** in the catalogue and in three American mix rows, as in the World Checklist of Vascular Plants. The model still answers to *Prosopis*, which tree inventories use.

### Fixed
- **Genera that the checklist has split or sunk keep their old places.** New Zealand's *Cyathea* tree ferns, for example, are now *Alsophila* and *Sphaeropteris*, so the range filter would have dropped them there. 37 old names take the ranges of the species that once had them, never of the whole new genus.

### Documentation
- **ADR 0151:** why the USGS World Ecological Land Units 2015 aren't used for height belts (compared on seven mountains), and the forest limit from WorldCover and ground heights as the method to test instead.

## [0.306.0] — 2027-01-01

### Added
- **Each plant's natural range chooses the species on natural land** (ADR 0151 amendment, step 2; the owner asked for it on hub #65 on 31 December 2026). This only applies with `vegetation.species_from_land` on, which is off by default, so default products don't change. A tree's mix row is filtered by the World Checklist of Vascular Plants (Kew, CC BY 4.0) before the draw:
  - **Kept:** entries native within 50 km of the AOI; introduced ones, unless the land map says the cell is native; and species whose genus is native here, as stand-ins.
  - **Added:** library models native where the AOI is, whose climate suits the biome and whose habitats include the land. On grassland and cropland, introduced grasses are added too. Together they take a quarter of the row's weight.
  - **Fallback:** if nothing fits, the row is used as it was.
- **New shared module:** `vegetation/ranges.py`, which the ground cover stage will also use.
- **Records:** `vegetation_qa.json` gains `species_from_land.natural_range`. A stand-in's `reconstruction_method` says so. The product credits WCVP.
- **Trial:**
  - **Kaiapoi:** keeps its 8 forest genera and adds 11 natives (kānuka, mānuka, kōwhai, nīkau and others).
  - **Wellington:** adds kauri and pōhutukawa.
- **Limits:**
  - **Basel:** because Kew counts France as one area, Basel also gets Mediterranean shrubs.
  - **Tucson:** drops `Prosopis` until the American mesquites become *Neltuma* in the mixes (#487).

## [0.305.5] — 2027-01-01
- **A close level for the instanced trees** (owner, hub #65, 31 December 2026: display speed). With `vegetation.instancing.mid_range.close_distance_m` set (for example 40), each 128 m quarter draws the trees' middle versions, and its own 64 m quarters (split to 32 m over budget) draw the full models from that distance. The library version gains `-middle<MIDDLE_VERSION>`, and a middle version is made only for the models a site uses. `middle_model` is a placeholder until flora's reduction lands (about 2,000 triangles a tree, against 6,300 to 26,500), so for now every model is drawn whole at both levels. Middle versions are kept between builds in `$THREEDGEO_DATA_DIR/cache/middle`, by a digest of the model, the textures and `MIDDLE_VERSION`. Without the setting, nothing changes.

## [0.305.4] — 2027-01-01

### Added
- **Each plant's natural range, as data** (ADR 0151, amendment; accepted by the owner). `library/ranges.json` holds the botanical areas where each of the library's species is native or introduced, from Kew's World Checklist of Vascular Plants (CC BY 4.0): 1,140 species and 274 genera. `library/areas.geojson` holds the outlines used to find a site's area, made from Natural Earth (public domain). `scripts/plant_ranges.py` rebuilds both.
- **Habitats on every library model** (`habitats` in `catalogue.json`), such as forest, scrub, grassland, wetland and desert. Garden forms have none.
- **The rules for using them** are in the amendment: how plants on natural land are chosen by range, zone and habitat, how one site can hold several ecological zones, and what grows on grassland of unknown origin in the grassland biomes. **No build uses them yet**, so no product changes.

### Fixed
- **Two misspelt names left the catalogue** ("Ginko", "Liriodendron tulipiferia"). Inventories that spell them that way still match.

## [0.305.3] — 2027-01-01

### Added
- **[docs/detail.md](docs/detail.md):** how to turn on street detail, the seasons and vehicles, what each costs, and how to add street detail to a regional style. The settings table says which options the `detailed` preset leaves out.

## [0.305.2] — 2027-01-01
- **A build whose style places building packs by OpenStreetMap boundaries stops at once without that source** (`--style auto`, `detailed`, `--detail`). Before, the build ran every stage up to the buildings and stopped there: at Christchurch on 1 January 2027 that lost 8,220 s, after a busy Overpass server had left the optional `osm.boundaries` out of the lock. The error now comes when the build starts and says how to acquire the source. **`acquire --detail`** fetches the sources that `--detail`'s building packs need, so `acquire --style styles/sonoran.json --detail` matches `build --style styles/sonoran.json --detail` (docs, #477). Natural Earth boundaries (`auto-naturalearth`) and plain styles are unaffected.

## [0.305.1] — 2027-01-01

### Added
- **25 more models of landmark buildings in New Zealand** (ADR 0156), each with a record of its sources, licences, rights and measured accuracy: six in Auckland, eight in Wellington, seven in Dunedin, three in Christchurch (two of them the cathedral, before and after the earthquakes) and one at Lake Tekapo. `docs/reference/building-models.md` lists them with pictures. The owner approved them and styles made the second checks. **No build uses them yet**, so no product changes. They will be opt-in, and a model is removed on request. The Beehive stays out of all builds until the owner has decided about it.
- **Records can say which state of a building a model shows** (`state`), used for ChristChurch Cathedral before 2011 (the default) and as surveyed in December 2024.

## [0.305.0] — 2027-01-01
- **`--detail` adds the `detailed` preset's street detail to any style** (register row 64, found by flora at Catalina). `--style detailed` replaced a site's regional style, so the Sonoran desert got 29 km of hedges and picket fences. `--style styles/sonoran.json --detail` keeps the regional style's own barriers, trees and colours and adds the furniture, kerbs, footpaths, ground detail, waves and building packs; its id is `sonoran-detailed`. `--style detailed` is unchanged (ADR 0155, update; the owner approved it).
- **ADR 0159, accepted:** the rules for V2b, the missing OpenStreetMap items. A new feature type, `structure` (piers, platforms, tanks, towers, masts, pylons, turbines), in an optional stage; statues, fountains and golf pins as furniture; airfield paving and bus stations as `road` classes; pitches by surface in the ground; and never drawing a thing twice. The owner approved the contract change; nothing is drawn yet.

## [0.304.0] — 2026-12-31

### Fixed
- **Street furniture on a bridge stands on its deck** (ADR 0112, amendment; register #361 row 50). Lamps, signs, signals, gates and kerbside cars follow their street's deck; a mapped item with a bridge level over a deck takes the deck's height. Mapped items without a level over a high deck stay on the ground and are listed in `furniture_qa.json` (`on_bridges`). Only builds with a `furniture` section change, such as `--style detailed`.
- **Kerbside cars record their street.** A parked car placed by rule now carries its street (`road_id`) in `style_choices`, at every site that draws them and also away from bridges. Their positions and heights do not change; the furniture rows of `features.parquet` do.

## [0.303.0] — 2027-01-01
- **Terrain says when its look is invented** (found by docs on #460). Each terrain tile now records `synthetic_appearance` 1, so `evidence_appearance` is `invented`, unless it is draped with the ortho. Before, every tile said 0 (`observed`), even where the ground is drawn from the land map (the default) or has no texture. Terrain tiles are rebuilt (terrain algorithm 11).

## [0.302.1] — 2026-12-31

### Changed
- **PRODUCTS.md:** describes the evidence columns, the species sources, the tree model fields and the state of schema 1.6.0 as the code writes them now. It says that the ground's look counts as invented unless the aerial photograph is laid on it, and that #461 brings the products into line.

## [0.302.0] — 2026-12-31
- **Modelled ground no longer rises through large buildings** (#321, register row 59, found again in the full-detail Emmendingen build). Where the ground is modelled (no LiDAR: GEDTM30 or the corrected Copernicus model), the prepare stage replaces it inside each mapped outline of at least 2,000 m², widened by 30 m (one GEDTM30 cell), with a plane fitted to the ground in a 20 m ring around it, lowering only (`prepare/ground.py`). At Emmendingen 5 outlines change, by up to 11.0 m; under the 19,014 m² hall the median ground falls from 210.9 m to 204.8 m, against 205.3 m around it. Sites on observed ground keep their prepare fingerprints and their products; at sites that mix the two, outlines on mostly observed ground are left alone. Counts are in the prepare output (`dem.ground_under_buildings`).

## [0.301.0] — 2026-12-31

### Changed
- **Trees from the canopy raster no longer merge into one wide crown** (register row 60; ADR 0100 amendment). At sites without LiDAR the smooth Meta/WRI canopy raster made one watershed crown of a row of street trees: at Emmendingen the median crown was 1.49 × as wide as tall, and the widest 39.7 m. Every shipped profile whose trees may come from a modelled point cloud (Emmendingen, Basel tripoint, the global-sources Zurich, with Tapajós and Mamirauá as before) now refills crowns wider than allometric from a jittered lattice: radius 0.3 × height, 5 m lattice, ±30% per tree (new `crown_fill.radius_spread`), calibrated against swissSURFACE3D trees at Basel (59 trees/ha against 55, median radius 2.8 m against 2.8 m). No crown is refilled inside the observed footprint (ADR 0145), where survey LiDAR resolves single crowns.
- **About 5× as many trees at Emmendingen** (8 to 45 per ha on its canopy raster; median width 0.60 × height, none over twice as wide as tall). **Their positions are invented, not observed:** a filled tree's `reconstruction_method` starts `rule: crown-fill lattice`, so its evidence is an invented position and shape and a modelled height. Tapajós and Mamirauá change in these two fields only (`CROWN_FILL_ALGORITHM` 5).

## [0.300.0] — 2026-12-31

### Changed
- **Landmark buildings draw their look's own windows (ADR 0157).** With a building style pack, a church, castle, mosque, temple or other landmark look now gets a facade texture made from its own `windows` block (bay, storey, width, height, sill, panes, shutters), so a church has tall, narrow windows on 8 m storeys and not the office windows of its facade group. Class looks keep their group's texture, and default products do not change. Building style library 0.48.0 adds two window shapes, `lancet` (pointed head) and `arched` (round head); no look uses them yet. Zurich (the styles agent's build): the Grossmünster's office grid is replaced by tall round-headed windows; ordinary buildings are unchanged.

## [0.299.0] — 2026-12-31

### Added
- **Forest-floor ferns placed by the land map (ADR 0135 amendment; follows #368 and #382).** With `vegetation.species_from_land` on, the ground cover stage now places the two ferns that the plant mixes name for temperate forest: bracken in drifts and crown fern in loose groups, on a fifth of the lattice. A forest plant stands only under or beside trees, where the surface model is at least 3 m above the ground or within 2 m of such a place, because the land map's forest cells also take in clearings and paddock edges; a site without a surface model keeps them all. QA counts the plants left out (`from_land.forest_off_canopy`). With the switch off nothing changes. Living streets and service roads are kept clear at their drawn width, for plants named by a style too. Kaiapoi with the switch on: 4,094 ferns, 2,392 left out as off the canopy, validator 0 errors and 0 warnings.

## [0.298.0] — 2026-12-31

### Added
- **Churches by the year they were built** (issues register row 47; building-styles library 0.47.0). The generic `church` look now covers churches built up to 1945, and a new `church-modern` look ("Post-war church or parish hall": smooth light render, standing-seam or concrete-tile roofs, plain portrait windows) covers those built from 1946, using the landmark `built_years` match (#417). A church with no known year keeps the `church` look. In Zurich central, 4 of 24 churches and chapels take the new look. Opt-in, as all styles (`--style`).

## [0.297.4] — 2026-12-31

### Added
- **A script for the validation results table** (v1.0 plan, V5f). `scripts/evaluate/results_table.py` collects each site's QA figures and each accuracy check from finished products, and writes `docs/reference/validation.{json,md}`. It refuses a product that failed QA, and a terrain score for a site that was not built from that terrain. The page itself is filled once, from the rebuild for v1.0.

## [0.297.3] — 2026-12-31
- **`fetch-library` gets tree library 1.49.0** ([3DGeo-Flora v1.49.0](https://github.com/MatthewDWilson/3DGeo-Flora/releases/tag/v1.49.0), lock sha256 `3943f8ac…6038a`: 469 models, 517 textures, 3 catalogue files). The checked-in `flora.lock.json` was still the 1.45.0 lock (#373), so a fetched library now matches main, with every plant's scientific, English and te reo Māori names and the town plants. No build output changes: a build uses the library version its code names.

## [0.297.2] — 2026-12-31

### Added
- OpenStreetMap tags by worldwide use: sports pitches, building parts, and golf courses, marinas and bus stations join the list of what to add. Pitches, golf courses and marinas now count as partly drawn, because they are only a ground colour.
- The coverage table says that `start_date` is used and that `man_made` is fetched for new locks (0.290.3).

## [0.297.1] — 2026-12-31

### Added
- **A test that no merge conflict marker is tracked.** Neither lint nor the tests read Markdown, so markers left in a file could reach main: it happened once, in `docs/STATUS.md`. `test_repo_hygiene.py` now fails on a tracked text file with such a line.

## [0.297.0] — 2026-12-31
- **Trees record their species source and library model** (ADR 0150 §2, V5a part 2). Every tree has `species_source` (`user`, `recorded`, `city`, `local_land_cover`, `global_land_cover` or `generic`); a tree drawn with a library model in the detail tiles also has `model_name`, `model_version` and `model_sha256`, from the 3DGeo-Flora release pinned in `flora.lock.json` (a model not yet released takes its version from `catalogue.json` and no digest). The companion carries all four; the tile property tables carry the first three but not the digest. The manifest's `models` lists each model used once, with its scientific name, version, digest, licence and credit, and a test checks that every (name, version) pair in the tiles is there exactly once.
- **Feature metadata schema 1.6.0 gains the three tree columns** (seasonal tiles 1.7.0); additions only, "" on other features. **Products with vegetation change**; the binary chunks of the pinned test files are unchanged.

## [0.296.0] — 2026-12-31
- **Evidence types on every feature** (ADR 0150 §3, V5a part 3). Four new properties, `evidence_position`, `evidence_shape`, `evidence_height` and `evidence_appearance`, each `observed`, `modelled` or `invented`, are in every tile's property table (so the viewer can filter by them) and in the companion layer. They are derived from fields every layer already writes, by one table in `three_dgeo_tiles/evidence.py`. Examples: a LiDAR roof is observed, a template roof invented, a building on a modelled point cloud modelled, a plot fence invented, a mapped bench observed in position with an invented shape. The QA report gives the share of each value per layer.
- **Feature metadata schema 1.6.0** (seasonal tiles 1.7.0). ADR 0150 named 1.5.0, which the seasonal schema already used, so it is renumbered. Every change is an addition. **All products change** (each GLB's property table), so every layer rebuilds once. Geometry doesn't change.
## [0.295.0] — 2026-12-31

### Fixed
- **Walls and fences on a bridge stand on its deck** (register row 49; approved by the owner on hub #65, 31 December 2026). We draped every mapped wall on the terrain, so the side walls of Grafton Bridge ran along the gully floor. A wall now stands on the deck where its source puts it at bridge level and at least half its length lies over a mapped deck: 76 at Auckland, 5 at Luxembourg, 3 at Zurich. QA lists them, and the ones left on the ground (`on_bridges`). Settings: `barriers.bridges`.

## [0.294.0] — 2026-12-31

### Fixed
- **Footpaths under a shelter on a bridge lie on the deck** (register row 48; approved by the owner on hub #65, 31 December 2026). Their height came from the LiDAR surface, which is the shelter's roof there, so they hung above Grafton Bridge as wavy ribbons. They now take the height of the deck beside them. QA counts them (`bridges.under_roof`).

## [0.293.0] — 2026-12-31

### Changed
- **Roofs that stand on a bridge are left out** (register row 42; approved by the owner on hub #65, 30 December 2026). OpenStreetMap maps the shelters on Grafton Bridge as roofs, and we drew every roof as a solid block down to the ground, so walls 283 m long stood in the gully. QA lists the roofs left out. They come back when we can draw a raised roof.

## [0.292.0] — 2026-12-31
- **CLAUDE.md:** procgen's data folder may use up to 70 GB (owner, hub #65, 04:24Z 31 December).
- **The `detailed` preset** (ADR 0155, V1 of the v1.0 plan). `build --style detailed` (or `acquire`) takes `styles/detailed.json`: the default style plus the street detail of workstream H, and building styles by region with boundaries from OpenStreetMap. That covers pavements, kerbs, crossings, street furniture, facade detail and the water surface. It changes no default product. Not in it: rule-placed street lamps, the land route for plants, seasons (a switch of their own; they alone make products about 50% larger) and **vehicles**, which are transitory (owner): **`build --vehicles`** adds parked cars to any style with street furniture, and the style's id then ends in `-vehicles`. At Kaiapoi, measured with parked cars before they were left out, it is 11% larger (157.0 against 141.5 MB) and its stages take 16% longer (482 against 416 s), with the same 3.3 GB peak memory. QA passes and the validator reports 0 errors for both.
- **Styles with building packs fetch the OpenStreetMap tags their landmark looks match.** `osm.way_tags` was in no shipped profile, so every styled build gave churches, castles and mosques ordinary looks (the owner saw the Grossmünster on hub #65, 30 December). `acquire --style` now adds it for `--style auto`, the preset, and any style file naming a pack. Under a pack by region it also adds the boundary source.
- A bare preset name works wherever a style path does (`style.PRESETS`).

## [0.291.0] — 2026-12-31

### Added
- **Ten plants of gardens and streets** (tree library 1.49.0; asked for and approved by the owner on hub #65, 30 and 31 December 2026): croton, ixora, rosemary, lantana, azalea, camellia, bird of paradise, sago cycad, snake plant and agapanthus. They have 210 to 1,066 triangles; the six shrubs also have a version of at most 298. Seven of them flower in season.
- A record of one of these plants in a plant inventory is drawn as its model. Camellias and azaleas keep the tree model of their genus.
### Known limits
- Very close to a camellia, its plain inner shape shows in places.

## [0.290.5] — 2026-12-31
- **V1-PLAN: V2b, the missing OpenStreetMap items** (owner, hub #65, 02:07Z and 02:24Z 31 December), with who does each, and three test areas (Wellington, a small Manhattan area, the Tararua wind farm). The single rebuild now waits for V2b. Also, from the related-projects review (owner, 02:33Z): V5g, a comparison with OSM2World and Re:Earth Buildings at Zurich after the freeze; OSM2World's tag list checked in V2b; a second OSMF point (produced work or database); and listings in Geoscope and Roam Here at 1.0.
## [0.290.4] — 2026-12-31

### Added
- **Trees scored against a city's tree register** (`scripts/evaluate/score_trees.py`; METHODS section 12). At Christchurch central, 86% of 17,750 registered trees stand under a crown we drew, 51% have a drawn tree of their own within 3 m (12% by chance), and 13% are not drawn, mostly trees up to 5 m tall. Other positions for the trunk were tested and none was better. No product changes.

## [0.290.3] — 2026-12-31
- **OpenStreetMap areas keep `start_date` and `man_made`** (register row 47, found by docs; and V2b's tank, silo and water-tower looks, which match a building's own `man_made`). Landmark looks with `built_years` (0.288.6) fall back to a building's OSM `start_date` when the register gives no year, but `osm.way_tags` never fetched that tag, so the fallback never applied. New locks fetch it. A lock made before keeps its own keys, and is fetched again exactly as locked, through `overpass.OLDER_AREA_KEYS`. No product changes until a style uses `built_years` (the church split, #422).
## [0.290.2] — 2026-12-31

### Added
- **What each input adds to a product** (`scripts/evaluate/input_removal.py`; METHODS section 12): Zurich built with everything, then without one input at a time, then from global data only, and scored against the official buildings and the LiDAR. Without LiDAR the median building is 5.1 m too short; without the national terrain, 5.9 m. The experiment has its own profile, `ch-zurich-global`. No product changes.

## [0.290.1] — 2026-12-31

### Added
- **The names of every plant in the tree library** (asked for by the owner on hub #65, 30 December 2026): the scientific name, English names, te reo Māori names for New Zealand's plants, the source of each, and links to Wikipedia and Wikidata. They are in the library's `catalogue.json`, in the [vegetation catalogue](docs/catalogue/vegetation.md) and, from the next 3DGeo-Flora release, in each model's `LICENCE.txt`. A check stops a plant from being added without a scientific name. No product changes.

## [0.290.0] — 2026-12-31

### Added
- **Nine plants of the forest floor** (tree library 1.48.0; asked for and approved by the owner on hub #65, 30 December 2026): woodland sedge, bilberry, cottongrass, sword fern, bramble, prayer plant, vegetable fern, understorey palm and wild coffee, of 88 to 120 triangles each. The low-plant lists of the forest biomes 1, 2, 4, 5, 6 and 12 and the tundra (11) name them.
### Changed
- **Sizes of four desert plants and the crown fern**, after a check against open sources: hedgehog cactus, tree euphorbia, ruschia, desert bunchgrass; crown fern fronds 17 cm wide.
- **The yucca keeps its leaves at 150 m.** Yucca and sotol have more and narrower leaves.
- **Sources of the 13 desert plants and bracken** are CC BY 4.0, CC0 or public domain works, each with its licence on record.
### Known limits
- The ground cover stage doesn't place the nine new plants yet; that follows in a pull request of its own.

## [0.289.4] — 2026-12-31

### Added
- **OpenStreetMap tags by worldwide use** (`docs/reference/osm-tag-usage.md`): every tag with 10,000 uses or more, what a build does with it, and a ranked list of what to add next. It is generated from `osm-coverage.json` and a dated copy of taginfo's counts.

## [0.289.3] — 2026-12-31
- **Plan:** V1-PLAN gains V5c, building models in the tiles: our own models placed opt-in, and users' own models with a licence and credit record (owner, hub #65, 23:47Z 30 December), and V5d, `--osm-match`: a switch that leaves out features placed by rule with no mapped object, with an inverse OpenStreetMap tag check first (owner, 00:42Z 31 December).
## [0.289.2] — 2026-12-31

### Fixed
- **A site without aerial imagery can be built when it has fences or hedges to place.** The barriers stage stopped with `KeyError: 'ortho'`. Without a photo it now finds no evidence of hedges, and the lines keep the type the rules give them. Found by the input-removal experiment at Zurich, whose build without imagery now finishes and passes QA. Products with imagery don't change.

## [0.289.1] — 2026-12-31

### Changed
- **Plant sources may be under any version of CC BY** (ADR 0158 note; the owner, hub #65, 31 December: CC BY 2.0, 2.5 and 3.0 are fine). `reference_licences.json` `allowed` gains `CC-BY-2.0`, `CC-BY-2.5`, `CC-BY-3.0` and `CC-BY-3.0-NZ` (version 1.1.0). Share-alike and non-commercial licences stay outside. No product changes.

## [0.289.0] — 2026-12-31

### Changed
- **The organ pipe cactus, soaptree yucca and cholla keep their shape at a distance.** From 150 m to about 1 km they were drawn as a round crown or a plain block. Each now has a distant shape of its own (120 to 364 triangles), with its own light. A model's module can supply one in `MID_TWINS` (ADR 0101 amended). All other models and their distant shapes are unchanged. Sites with individual trees rebuild their vegetation once.

## [0.288.8] — 2026-12-31

### Fixed
- **Bracken keeps its stalks from a few metres away** (tree library 1.47.1). The thin stalks faded out of the leaf texture with distance, so the fronds seemed to float. They are now solid geometry (98 triangles, was 72). No current site plants bracken yet.

## [0.288.7] — 2026-12-31

### Changed
- **No unit test is skipped in CI for a missing height grid any more.** The unit-test job also fetches the US, Canadian and Norwegian grids (109 MB for all five, cached). One shared check, `need_grid` in the tests' `conftest.py`, replaces the separate ones in six test files: without the grid a test skips on a workstation and fails in CI. No build output changes.

## [0.288.6] — 2026-12-31
- **Landmark looks can be limited by the year a building was built** (register row 47). A landmark entry may carry `built_years: [from, to]`. A footprint whose built year is known, from the building register or OSM `start_date`, then skips an entry whose range excludes it and tries the next. Without a known year, or without the field, matching is as before. No shipped entry uses it yet: the styles agent splits the church look next (old to 1945, modern from 1946), so that a 1959 parish hall or a 1980 church in Zurich stops taking tall arched windows. A building chosen this way records `landmark_built_year` in its style choices.
## [0.288.5] — 2026-12-31

### Fixed
- **The vertical-datum tests (ADR 0145) no longer fail now and then.** GDAL keeps a coordinate conversion from its first use, so two of the tests failed when another test in the same process had already made theirs without the height grids. Each now runs its check in a process of its own.
### Changed
- **CI runs these tests, with the real grids.** They were skipped there. The unit-test job now fetches the Swiss LN02 and EGM2008 grids (81 MB, cached), and a missing grid fails the job. Tests for other regions that use the same grids run too: 13 more in all. No build output changes.

## [0.288.4] — 2026-12-31
- **The desert biome's mix has plants for bare ground** (biome 13; for the ground cover stage's desert rule, owner hub #65, 30 December 2026). The rows have no trees. Their low plants are cacti, bunchgrass, brittlebush, sagebrush and sotol in North America; ruschia, cushion euphorbia, bunchgrass and calotropis in Africa; spinifex in Australia; and bunchgrass, sagebrush and calotropis elsewhere. Only the grasses are placed until shrubs on open ground come in (#310). **No current product changes:** none of the sites is a desert coast. Desert coasts gain plants on bare ground within 500 m of the sea.

## [0.288.3] — 2026-12-31

### Changed
- **Adding a site without LiDAR:** the guide describes GEDTM30 as the ground, with its accuracy, the check when data is fetched, the credits, and how to keep the earlier ground model. It warns to pick an area inside one tile of each dataset. The picture of the example town is new.

## [0.288.2] — 2026-12-31

### Changed
- **The landmark policy follows ADR 0156 and the owner's decisions:** only CC BY, CC0 and public domain models, none that is share-alike or non-commercial, and none made from share-alike photographs. A building qualifies if it matters for recognising its place. New sections cover models we make ourselves and where to search for open ones first.

## [0.288.1] — 2026-12-31
- **The plant library records the licence of each source** (ADR 0158; the owner, hub #65: sources only under CC BY 4.0, CC0 or in the public domain). `vegetation/library/reference_licences.json`, with a schema, gives a licence per host or per item, the judgement calls for models with no open source, and the references from before the rule as `unchecked` (1,530 in 444 models). A Wikipedia page may be cited only beside an open source. `test_reference_licences.py` makes new models and references follow the rule. No product changes.

## [0.288.0] — 2026-12-31

### Added
- **Desert plants: 13 generated models** (tree library 1.47.0; asked for and approved by the owner on hub #65, 30 December 2026): barrel, hedgehog and organ pipe cactus, tree and cushion euphorbia, yucca, sotol, tamarisk, sagebrush, brittlebush, ruschia, calotropis and a desert bunchgrass. Four shrubs have low versions. The desert's plant mix (biome 13) names the low ones.
### Changed
- Records of *Stenocereus*, *Tamarix*, *Yucca*, *Atriplex*, *Encelia* and five tree *Euphorbia* species are drawn with the new models.
### Known limits
- Desert ground planted from the land map gets only the bunchgrass until shrubs can be placed (#310). From a few hundred metres the organ pipe cactus is drawn as a round crown.

## [0.287.0] — 2026-12-31

### Fixed
- **Buildings under a high bridge no longer become towers** (#381, ADR 0016). LiDAR points on a bridge deck were taken for the roof of a building below it: 72 m tall under the Grande-Duchesse Charlotte bridge at Luxembourg. When the source maps a building below a bridge and its points jump across an empty gap to the deck, the points at the deck are left out and the roof is made again (`buildings.deck_check`). Of 574 buildings near a bridge at five sites it changes three, all at Luxembourg. The buildings stage goes to version 33, so buildings are rebuilt at every site.

## [0.286.0] — 2026-12-31

### Added
- **A model of the Sky Tower, made by the project** (ADR 0156): the first in `three_dgeo_tiles.buildings.models`, built in code from the open 2024 Auckland LiDAR, with CC0 and public domain photographs for the colours and bands. Its record gives every source and the rights checks. **No build uses it yet.**
- **Rules for models of single buildings** (ADR 0156): what they may be made from, what the record must hold, and no share-alike models.

## [0.285.0] — 2026-12-31
- **GEDTM30 is the ground of sites without LiDAR** (ADR 0153 §2 and its amendment, V3b). New builds of Tapajós, Mamirauá and Emmendingen take their terrain from GEDTM30 v1.2. The modelled surface and point cloud are built on it, so each product has one ground. New sources `model.<site>_g30_{dtm,dsm,points}` (adapter `modelled_terrain` with `ground_url`) are named by the three profiles. The old corrected-model sources stay, so **products built from existing locks don't change**. A profile that names no ground source takes `opengeohub.gedtm30_v1_2`.
- **At the modelled sites the ground is checked against GLO-30 before the surface is built on it** (ADR 0153 §1): the same two-sided limits, so GEDTM30 read with its scale tag stops the acquire (review agent, #403).
- **A product says how far its ground may be off** (ADR 0153 §5). The QA report gains `expected_ground_error` for a GEDTM30 ground: median and RMSE by land class, against LiDAR on 30 m blocks, from `terrain/expected_error.yml`. METHODS has the same table.

## [0.284.0] — 2026-12-31
- **Landmark looks are found again when walls are drawn** (ADR 0133, 0136; the owner on hub #65, 30 December: the Grossmünster drew office windows). `buildings.stage._look_of` found only a pack's class looks, so a church, castle or mosque with a landmark look lost its look's eaves and could never use its windows. It now finds the pack's own and the library's generic landmark looks by their recorded source and index, and a new `look_windows` gives the look's `windows` block for the facade code (procgen's half draws them). Only styled builds with a pack change: landmark buildings take their look's eaves. The buildings fingerprint carries `look_of` with a pack, so default products don't change.
## [0.283.0] — 2026-12-31

### Added
- **Plant mixes for the five missing biomes** (V1 plan, V3s; ADR 0151; with flora). Every one of RESOLVE's 14 biomes now has a mix, by realm: tropical dry broadleaf forest (biome 2), tropical conifer forest (3), flooded grassland (9), mountain grassland (10) and tundra (11). m12 wrote the tree rows and flora the low plant lists. Rows without a native conifer or broadleaf say so in `shapes_missing`, so no lone species takes every tree of a shape. Six genera join `taxa.json` with existing forms: *Polylepis*, *Hagenia*, *Hyphaene*, *Borassus*, *Copernicia* and *Papuacedrus*. Tundra wetlands and Kinabalu's summit zone have no wetland plants yet, because the library's shortest is 1.1 m. METHODS notes that the New Zealand plant names stand for their genus elsewhere (`raupo` for any *Typha*, `kuawa` for any *Schoenoplectus*).

### Fixed
- **No *Podocarpus* in South American savanna:** biome 7's Neotropic rows had the same lone-conifer flaw that 0.281.1 fixed in biome 1. Its weight goes to *Handroanthus*.

Products change only with `species_from_land` on.
## [0.282.2] — 2026-12-31
- **The terrain QA checks the ground model against the surface model** (ADR 0153 §1, V3b). The terrain stage result gains `ground_vs_surface`: the medians of the ground (DEM) and surface (DSM) models inside the AOI, and the ground's height above the surface. The QA report fails a ground model whose median lies more than 10 m above the surface's, or more than 30 m below it. A GEDTM30 extract read with its wrong scale tag would lie about 90 m low at Tapajós; one read ten times too high would be far above. Sites without a surface model are not checked. Tiles don't change.

## [0.282.1] — 2026-12-31

### Changed
- **US building styles (west) checked against photographs** (building-styles library 0.46.5; #395). 231 Wikimedia Commons photographs of the Mountain West, Southwest, California, Pacific Northwest, Alaska and Hawaii (about 190 usable houses) changed 59 wall and roof palettes in the six western `usa-*` packs (0.1.1 → 0.1.2):
  - Mountain West: sided walls whiter, brick red-led;
  - Southwest: block walls white-led, roofs light and blue-grey;
  - California: pink stucco, grey-led roofs, pastel Spanish revival;
  - Pacific Northwest: more blue and a cream-yellow;
  - Alaska and Hawaii: roofs only.
  The national file and every look's weights, materials and roof forms are unchanged. It only affects builds with `--style`. Notes and provenance are in `docs/reference/building-styles/photos/`.

## [0.282.0] — 2026-12-31

### Fixed
- **Trees credit the sources that decided their species or leaf habit** (ADR 0151 §9, ADR 0104; found by docs while testing #393). A tree's `licence_refs` named only the LiDAR and the DEM, even when another source chose its species. Those sources were credited only for the product as a whole. Now a tree also lists:
  - a tree list (`tree_points`: `osm.trees`, which is ODbL, or a user's file), when it took its species from a matched point;
  - the land cover sources that gave its cell's land, its origin where known, and its leaf type where the mix row asks for one, and the ecoregions where they picked the mix, when a land-cover mix chose its species;
  - the Copernicus forest type, in a seasonal build, where it gave the tree's deciduous share;
  - a user's species areas, **now only on the trees whose species or leaf habit the area decided**. Before, every tree inside an area listed it.

  A tree that kept today's choice lists none of these. The land map records which source gave each cell's values (bands 5 to 8 of `landcover_map.tif`; the landcover stage's algorithm version goes from 3 to 4). There is one fixture test per source.
- **Default products don't change:** the Kaiapoi small fixture gives the same vegetation fingerprint, the same companion (`licence_refs` and `style_choices`) and the same GLB bytes as 0.281.1. Products change only with `species_from_land` on, with a season and a forest type, or with species areas.
## [0.281.2] — 2026-12-31

### Changed
- **Docs: a list of named trees, and low plants from the land map** (V1 plan, V9; PR #393). `ADD-A-LOCATION.md` explains how to give the build your own list of trees with their species. `EXTENDING.md`, `METHODS.md` and the settings page say that low plants are now chosen by the land map. The `build --until` help text lists the `landcover` stage.

## [0.281.1] — 2026-12-31

### Fixed
- **No *Podocarpus* in tropical lowland forest** (V1 plan, V3s; ADR 0151). The biome 1 mixes (tropical moist broadleaf forest) gave *Podocarpus*, a montane conifer, to the Neotropic, Afrotropic, Indomalayan and no-realm rows. It took every conifer-shaped tree, because a sole candidate of a shape takes all trees of that shape. It is removed: its weight goes to *Mauritia* in the Neotropic, *Khaya* in the Afrotropic, *Agathis* in the Indomalayan rows, and *Terminalia* and *Syzygium* where there is no realm. Those rows say `shapes_missing: {conifer: ...}`, so conifer-shaped trees keep the generic draw. Tapajós check (species from land cover on): *Podocarpus* falls from 16,426 trees to none, and generic trees rise from 6,380 to 22,806. With `species_from_land` off nothing changes. ADR 0151 also notes that `landcover.drafts: true` allows draft mixes, for testing.
## [0.281.0] — 2026-12-31

### Changed
- **Products with detailed trees hold only the plant models they use** (ADR 0149 section 4, V3f d; PR #389), not the whole library. The Kaiapoi seasons sample went from 409.1 MB to 12.5 MB, and its library from 1,302 files to 29. The tiles are byte-identical. What you will see in such a product:
  - `layers/vegetation/assets/trees/<version>/` has only the models and textures its tiles link to, and `library.json` lists only those;
  - `ATTRIBUTION.md` and `attribution.json` credit only the photo textures the product holds;
  - the library's `sha256` in the vegetation QA report is that of the product's own `library.json`.
- **Shared libraries** (`library.mode: shared`) stay whole. Default products don't change.
- **QA** now reports a detail tile whose texture file is missing, as it already did for models.

## [0.280.1] — 2026-12-31
- **US building styles (east) checked against photographs (V1 plan, regional photo checks; PR #387).** Building style library 0.46.3 → 0.46.4. Wall and roof palettes only, in the six eastern `usa-*` packs (0.1.1 → 0.1.2) and 10 national USA looks, from 240 Wikimedia Commons photographs. Sided houses are whiter, with light grey and barn red; roofs are lighter and greyer, with less brown (brown 14% of about 140 roofs), and the brick-ranch and brick-two-storey roofs are grey-led. Southeast houses gain metal roofs; Florida gains coral render and more red tile; Mid-Atlantic porch rows gain formstone grey. Roof forms were confirmed, not changed. Affects only builds with `--style`; the western packs inherit the national changes and are checked next. Notes: `docs/reference/building-styles/photos/USA-*.md`.

## [0.280.0] — 2026-12-31

### Added
- **Species from named tree points** (V1 plan, V3s; ADR 0151 §9). With `vegetation.species_from_land` on, a tree without species from a user's file is matched to a named point, from OpenStreetMap (`osm.trees`, `natural=tree` with a species, genus or taxon) or an inventory file: within max(crown radius, 1.5 m), one to one, nearest first, ties by feature id then point id (ADR 0091 §2). A matched point's taxon sets the species and the shape, ahead of the land-cover mixes; its source is `recorded`. `vegetation/recorded.py` reads and matches the points. `vegetation_qa.json` gains the points read per source, the number named and matched, and the most common names that resolve to no taxon. The stage now locks the `tree_points` sources only with the switch on, through a new runner hook (`lock_roles_for`), so with the switch off nothing changes, fingerprints included (tested). Checked on Kaiapoi with a synthetic inventory of 35 points: 30 matched, 24 resolved to a taxon, giving 24 recorded trees. METHODS (plants from land cover, step 4) describes the step.
## [0.279.2] — 2026-12-31
- **The v1.0 baseline recorded** (V0): `docs/reference/baseline-0.260.4.md` gives the two baseline builds of tag `v0.260.4` (Kaiapoi: 144.2 MB, 505 tiles, 4,642 buildings, 412 s; Emmendingen: 17.4 MB, 93 tiles, 801 buildings, 96 s), with size by layer, time by stage and the known changes since. V0 is done.
- **Every setting and its default, on one page** (v1.0 plan, V1). `docs/reference/defaults.md` lists each of the 201 settings and sections in `config/pipeline.yml` with its default and the reason the file gives (its ADR or plan section), and a table of the optional features: what each one is, how it is turned on and why it is off. `scripts/defaults_table.py` writes the page, and a unit test fails when a setting is added or changed without it. No product changes.
## [0.279.1] — 2026-12-31

### Changed
- **OpenStreetMap coverage list, checked again (V1 plan, V2 c).** The list (`docs/reference/osm-coverage.json` and its page) is checked with 0.276.0 in place of 0.140.0. Fifteen Overture classes that gained a furniture model or wires since then move from "received, not drawn" to "optional, off by default": gates, barrier arms, blocks and cycle barriers; post boxes, hydrants, cabinets, charging stations, drinking fountains, recycling and waste containers, vending machines and information boards; and power lines. The measured features of Christchurch and Zurich are counted again from Overture release 2026-12-16.0 (`scripts/catalogue/osm_coverage.py --recount`, which reproduces every earlier count of the unchanged classes): optional goes from 9% to 12% in Christchurch and from 15% to 22% in Zurich. The check now fails when the furniture library has a model whose class the list does not give as drawn or optional, and when a tag's status differs from its class's without a reason. No product changes.

## [0.279.0] — 2026-12-31

### Added
- **Low plants chosen by the land map (ADR 0151 step 6; ADR 0135 amendment).** With `vegetation.species_from_land` on and a style that names no ground cover plants of its own, the ground cover stage plants the `low` list of the site's plant mix on the land map's scrub and wetland, on grassland the map calls native, on bare land within 500 m of mapped sea, and along the water edge (raupō and kuawa only in a 2 m margin of water at least 5 m wide; nothing beside drains, ditches, pools, fountains and wastewater ponds, nor along the sea). Mapped lawns and fields are not planted. A style that names its plants wins. With the switch off nothing changes: a ground cover style of grasses keeps its fingerprint inputs (the wetland models' code has its own input, `generators_more`, only where it is used). Kaiapoi with the switch on: 19,290 low plants, validator 0 errors and 0 warnings. Grassland from global land cover alone is not planted (register #361, row 23); forest has no low plants yet.

## [0.278.1] — 2026-12-31

- Docs: how to write a land cover mapping and a species mix (#384, v1.0 plan V9, ADR 0151), in `EXTENDING.md`. The `landcover` stage is now described in `METHODS.md` (section 17) and `ARCHITECTURE.md`.

## [0.278.0] — 2026-12-31

### Added
- **Two ferns for the forest floor** (tree library 1.46.0; V3s, ADR 0151 section 5; PR #382): a crown fern (piupiu, *Lomaria discolor*; 0.6 m, 108 triangles), which stands in for male fern in northern woods, and bracken (*Pteridium*; 1.1 m, 72 triangles). Both are drawn in code. The owner approved the pictures on 30 December.
- **Ferns in the forest plant lists** (`vegetation/mixes`): temperate forest, New Zealand's tussock-country forest and Australia's Mediterranean-climate forest. Bracken also joins New Zealand scrub. Tropical and boreal forest stay without low plants, because neither fern is typical there. Trees are unchanged.
- Default products don't change. The lists take effect when ground cover plants by the land map (PR #368).

## [0.277.0] — 2026-12-31
- **GEDTM30 v1.2, the global ground model, as an optional source** (ADR 0153 §1, V3b). `opengeohub.gedtm30_v1_2` (role `dem`, `url_cog`, CC BY 4.0): a window of OpenGeoHub's 30 m global COG, heights EGM2008. It is in no profile yet; the default for sites without LiDAR follows in the next PR, with the terrain QA check. The file is tagged with a scale of 0.1 although its values are metres. So `url_cog` gains `params.expect`: before a download, acquire reads the remote file's data type, nodata and scale tag and stops if any differs from the recorded value. The extract keeps the raw values (tested).
- **The NAD83 step for global-geoid heights** (ADR 0153 §4). PROJ treats NAD83 and WGS 84 as one ellipsoid, so an EGM2008 (or EGM96) height converted into a NAD83 region comes out too low by the NAD83 step. Prepare adds the step at the AOI's centre to such a source's valid cells, and records it as `ellipsoid_step_m` under the source's `converted` entry. Other sources and regions are unchanged.

## [0.276.0] — 2026-12-30

### Changed
- **Newer roofer: 1.0.0 → 1.1.0-beta.2** (PR #372; study #363; the owner approved the upgrade and the pictures on 30 December 2026). It gives the same result on every run, and fewer buildings fall back to a plain block. Zurich built without the official models: 229 blocks → 62, roof error 1.54 → 1.43 m with the rule below. **Run `pixi run install-roofer` after updating.** The stable 1.1.0 replaces the pre-release when it is out.
- **The repeat-build tests are exact again:** two builds of the fixture must be byte-identical, buildings and the feature table included.
- The buildings stage's algorithm version is 32, so buildings are rebuilt at every site that uses roofer.

### Fixed
- **Cranes no longer become towers on roofs.** A model that stands more than 5 m above the surface model is looked at again: if at most half of its LiDAR points are that high, roofer runs again without them (`buildings.surface_check`). `buildings_qa.json` lists the buildings the rule touched, and `reconstruction_params.points_left_out` counts the points. Cranes that the surface model shows as well, and thin blades beside a taller neighbour, remain (#375).

## [0.275.0] — 2026-12-30

### Added
- **`osm.trees`: OpenStreetMap trees that name their species (ADR 0151 step 2, part a; PR #379).** A new source role, `tree_points`, for trees that name their species or genus, and a new optional source `osm.trees`. It uses the `overpass` adapter, is ODbL with the OpenStreetMap credit, and is in no shipped profile.
  - **What it fetches:** one dated query for `natural=tree` nodes with a `species`, `genus`, `taxon` or `species:wikidata` tag. It keeps each node's id, version and position, and an allow-list of tags: the names, `leaf_type`, `leaf_cycle`, `height` and `diameter_crown`. No contributor details are kept. An area with no named trees is not an error.
  - **Unchanged:** the existing roads, areas and boundaries queries.
  - **Live check:** Zurich central has 235 named trees (213 with a species), Porirua 115 and Christchurch central 2, each answered in under 2 s.
  - **No product changes:** no stage reads the role yet. Part b matches the points to the LiDAR trees in the vegetation stage, behind `species_from_land`.

## [0.274.2] — 2026-12-30
- **CI: the viewer job may take 45 minutes, not 30** (ADR 0056). In ten recent runs its test step took 11 to 22 minutes. On #372 a slow runner spent 16 minutes downloading system packages, and the job was cancelled at 30 minutes with 7 of 25 tests done, all passed. The tests themselves are unchanged.

## [0.274.1] — 2026-12-30
- **Docs: ADR 0153, the global ground without LiDAR and height datums** (v1.0 plan V3b, V3c). GEDTM30 v1.2 becomes the default ground where there is no LiDAR or national model, with three checks on its wrong scale tag; the corrected Copernicus model stays selectable; no mixed rule under forest (owner); the NAD83 step (done in 0.274.0); expected errors by land class in the QA report.

## [0.274.0] — 2026-12-30
- **North American products sit at their true place on the globe** (ADR 0153 §4; #347; the owner approved the fix on 29 December 2026). GEOID18 and CGG2013n83 give heights above the NAD83 ellipsoid, which PROJ treats as the same as WGS 84. NAD83's ellipsoid is not centred on the Earth, so products were about 1 m too high: 1.13 m at Burlington, 0.92 m at Tucson, 0.40 m in Oregon, 1.11 m at Ottawa. The anchor now takes off PROJ's NAD83(2011) to ITRF2014 step at epoch 2010.0, which moves each product's root transform; nothing inside a tile changes (below 0.2 mm across a kilometre). The manifest's `anchor` gains `ellipsoid_step_m` where the step applies. Other regions have no step and don't change.
- The step and the EGM2008-to-region height offset move from `scripts/evaluate/score_terrain.py` into `crs.py` (`ellipsoid_step`, `height_offset`, `EGM2008_GRID`), for the GEDTM30 ground (V3) to use; the script imports them.

## [0.273.0] — 2026-12-30

### Added
- **Species from land cover: the mix tables and vegetation steps 5 and 6 (ADR 0151 step 3, part 2; PR #376).** Everything runs behind `vegetation.species_from_land`, which stays off by default.
  - **Mix tables** (`vegetation/mixes/`): one YAML file per ecoregion, country or biome. Each row covers one land class and origin (native or planted), with an optional leaf type and realm, and gives tree genera with weights and a `low` list of low plants. Lookup goes ecoregion, then country, then biome, with mangrove land falling back to biome 14. Shipped: biomes 1, 4, 5, 6, 7, 8, 12, 13 and 14, as reviewed estimates. The low-plant lists are flora's. Grassland lists apply only where the origin is native, and closed forest in biomes 8 and 12 has none yet. Biomes 4 and 8 Australasia lean on New Zealand until the New Zealand ecoregion files arrive with LCDB.
  - **Land-map reader** (`landcover/reader.py`): the land properties, ecoregion and biome at a point, and an ecoregion's realm.
  - **`landcover` stage** (algorithm 3): it also writes the site record `landcover_site.json` (the map's and ecoregions' sha256 and the country). Vegetation reads it as a side table (ADR 0134).
  - **`vegetation` stage, switch on:** a tree with no user weights draws its taxon from the mix for its land and origin. Water counts as wetland and cropland as grassland. Street, garden and park trees, and trees on land with no mix, keep the style's weights or the generic draw. QA gains `species_from_land`: the source shares, the mixes used, `no_shape_match` and the country, or a `skipped` note when there is no land map.
  - **ADR 0151 §8** records the details settled in the code.
- **What re-runs:** `landcover` runs once on each site's next build and, with the switch off, still reads and writes nothing. With the switch off, every content stage's fingerprint is unchanged (checked at Kaiapoi against main), so nothing downstream rebuilds and product ids don't change.
- **Checks:** Kaiapoi with the switch on passed QA, and 114 of its 291 trees (39%) took species from land cover: Kunzea, Leptospermum, Salix, Pinus, Podocarpus and Eucalyptus.

## [0.272.1] — 2026-12-30
- **Docs: the v1.0 plan records the owner's answers of 30 December** (hub #65): the open question for the OpenStreetMap Foundation with the interim advice (§4), building parts parked (V2b), and the five answers in §8.

## [0.272.0] — 2026-12-30

### Added
- **`pixi run fetch-library`** (ADR 0149, V3f b; PR #373): one command downloads the plant library that builds with detailed trees or the season slider need, from the 3DGeo-Flora release pinned in `flora.lock.json` (1.45.0), and checks every file. No zip to unpack and no config to edit. `models_dir` and `textures_dir` still work for your own folders.

### Changed
- **Builds with detailed trees** and no `models_dir` in the config use the fetched library, and stop with the command to run if it is missing or damaged. They draw the library's photo textures for grass tufts too. Default products don't change.
- **Photo credits** in those products use each source's own full wording.

## [0.271.0] — 2026-12-30

### Added
- **The ecoregion source, RESOLVE Ecoregions 2017 (ADR 0151 step 3, part 1 of 2; PR #366).** The species mixes that come next are keyed by ecoregion, then country, then biome.
  - **Source:** `resolve.ecoregions_2017` (`config/sources/defaults.yml`), with a new role `ecoregion`: 846 ecoregions in 14 biomes, CC BY 4.0 (Dinerstein et al. 2017, *BioScience* 67(6), doi:10.1093/biosci/bix014). One 149 MB zip, fetched over `http_file` and cached. It is `required: false` and in no profile yet.
  - **Credit:** the role is credited with the vegetation layer, and `licences.py` has the short credit "RESOLVE Ecoregions 2017 (Dinerstein et al.)".
  - **The `landcover` stage**, when `vegetation.species_from_land` is on and the source is locked: it reads the ecoregions meeting the AOI by bounding box, clips them to the frame and merges each one's parts. It writes them to `landcover_ecoregions.geojson` and lists them in `landcover_qa.json`, each with its biome and share of the frame. Without the source, QA notes "mixes by country only". New module `landcover/ecoregion.py`.
  - **[verify] done:** the URL, size, date, sha256, CRS and fields are recorded in `docs/STATUS.md` (M12), and ADR 0151's [verify] sentence is replaced.
- **What re-runs:** the `landcover` stage's algorithm version goes from 1 to 2, so it re-runs once on each site's next build. With the switch off, as at every site today, that run reads and writes nothing. No stage has `landcover` upstream yet, so nothing downstream rebuilds, and product ids don't change. The only visible difference is the new `landcover` fingerprint in each product's `qa/stages.json`. Output format unchanged.
- **Checks:** a Kaiapoi sample with the switch on passed QA. It found ecoregion 190 (Canterbury-Otago tussock grasslands, biome 8) at share 1.0, and its `ATTRIBUTION.md` credits RESOLVE. Bounding-box reads gave Tapajós 476 and 507 (biome 1) and Franz Josef 180 (biome 4) and 194 (biome 10).

## [0.270.6] — 2026-12-30

### Changed
- **The automatic tests run in two jobs side by side (ADR 0056 amendment; PR #369).** No product changes.
  - The single job ran lint, unit tests and integration tests one after the other. It took 17 to 30 minutes, and one run was cancelled at the old 30-minute limit.
  - They are now `lint + unit tests (ubuntu-latest)` and `integration tests + doctor (ubuntu-latest)`, which took 10 and 8 minutes in the first run. No test is dropped, and each job has a 45-minute limit.
  - The merge gate is still every check green. With the viewer suite that is three checks.

## [0.270.5] — 2026-12-30

- Docs: interim advice on your own data files (#371), at the owner's request. Until the OSM Foundation answers, add only open data, or leave out OpenStreetMap; `licences.md` says how, with the steps tested on the Kaiapoi sample.

## [0.270.4] — 2026-12-30

### Removed
- **The GUTI add-in** (#370; the owner, hub #65). `scripts/guti_species_areas.py`, `vegetation/guti.py` and their test are gone. They read a GUTI spreadsheet that a user downloaded, and no default build, profile or config used them. ADR 0105 §5 is amended with the reason: the open species priors (ADR 0113) do the same job from openly licensed inventories. GUTI stays cited as a paper, since its source lists gave the 480 city names behind the GBIF, OSM and TreeGOER layers. No part of the pipeline reads GUTI's data. The licence gate for a user's own non-commercial file is unchanged. No output changes.

## [0.270.3] — 2026-12-30

### Changed
- **Documentation only: ADR 0154, building parts, parked** (#358, v1.0 plan item V2 b). The spike's counts at every built site and at Musina, why reading Overture's `building_part` records would change little at the v1.0 sites, and the condition for adding them later: parts are extra geometry inside the same building feature. The owner parked the decision (hub #65, 30 December 2026). No code or product changes.

## [0.270.2] — 2026-12-30
- **Draft land-cover mappings for the United States and Canada (ADR 0151, V1 plan V3s; PR #353).** `usgs.nlcd_2021.yml` (NLCD 2021, all 20 classes) and `nrcan.land_cover_2020.yml` (NRCan 2020 Land Cover of Canada, all 15 classes), both `status: draft`, so they are read only with `--landcover-drafts`; no build changes. Only what a class's definition states is set: NLCD forests set the leaf habit, Canada's needleleaf and broadleaf forests the leaf type; `origin` is native for NLCD 71 and 72 and planted for 81, and unknown elsewhere. A new test loads every shipped mapping and pins the NLCD origin values.

## [0.270.1] — 2026-12-30
- **The stored validator report is short:** `qa/validator-report.json` keeps every error and warning with its full tree, and replaces the info-only branches with a count of each info message (`infoMessages`). The validator repeats each info per tile, so the report was 2.8 MB at Kaiapoi and 27 MB with seasons; it is now under 1 KB there. The error, warning and info totals are unchanged, and the QA report reads only those.
- **Zero-area triangles get a defined normal in quantized tiles:** their normal (NaN) is written as 0 explicitly. It was written as 0 before by an undefined cast, which logged `invalid value encountered in cast`; the bytes are unchanged.

## [0.270.0] — 2026-12-30

### Changed
- **Detailed roofs no longer rejected for rounding (ADR 0016 amendment; #359, PR #360).** Default products change at sites with LiDAR, mostly for large city buildings, which were drawn as one flat block (LoD1.2).
  - The check that a roof surface's triangles match its area to 1% took the area from full map coordinates, where rounding is a few cm². It now takes it near the surface itself. The 1% limit is unchanged.
  - Of the models the check had rejected, those that now pass are Auckland 573 of 665, Zurich 56 of 100 (built without the official models), Christchurch 26 of 44, Tucson 18 of 38 and Basel tripoint 3 of 7. The rest have a real mismatch and stay blocks.
  - In a Zurich test build without the official models, the 65 buildings that went from a block to a detailed roof have a mean roof error of 1.19 m, down from 4.03 m.
  - The buildings stage's algorithm version is 31, so its cached results are rebuilt.

## [0.269.0] — 2026-12-30

### Added
- **Wetland plants for New Zealand** (v1.0 plan, V3s; ADR 0151 section 5; PR #356): raupō, with and without its brown spikes, kuawa, pūrei, wīwī and oioi, in tree library 1.45.0. The owner approved them on hub #65 (29 December 2026). Nothing places them yet, so products are unchanged until the land-cover mixes use them.

## [0.268.1] — 2026-12-30
- **CI: the "lint + tests" job may run for 45 minutes** (was 30). On pull requests it took 28 min 34 s (#345), 29 min 34 s (#355) and 30 min 2 s (#365, cancelled at the limit after every step had passed); on `main` it takes 20 to 22 minutes. The viewer job keeps 30 minutes.

## [0.268.0] — 2026-12-30

### Changed
- **Plain block buildings no taller than their footprint supports (ADR 0016 amendment; #335, PR #350).** Default products change at sites with LiDAR, for buildings drawn as a plain block (LoD1).
  - Where less than 30% of the footprint reaches the height of the LiDAR's building points, the block takes its height from the whole footprint: the building points, and the surface model where there are none. Such a height is recorded as `dsm`.
  - It keeps the old height where the new one would be under 2 m, because such a building is probably newer than the LiDAR.
  - Against the official models (test builds without them), the mean height error of plain blocks falls from 3.94 to 2.96 m at Zurich and from 2.01 to 1.11 m at Luxembourg. Among the blocks with a height from LiDAR points, weighted by area, Zurich's error rises from 3.40 to 3.78 m, because of four building sites (without them it falls from 2.93 to 2.05 m).
  - `buildings_qa.json` gains the block `lod1_reach`. The buildings stage's algorithm version is 30, so its cached results are rebuilt.

## [0.267.1] — 2026-12-30

- **Zenodo draft texts, and the ground error without LiDAR** (documentation only). `docs/ZENODO.md` has draft texts for the software and example-product records of version 1.0 (V9), with placeholders for the authors, the statement on the use of AI and the DOIs. `docs/ADD-A-LOCATION.md` gives the ground error under forest from ten sites, in place of two, and points to the shipped Emmendingen profile.

## [0.267.0] — 2026-12-30

- **Texture credits with the source's title and its own wording** (ADR 0150 part 1; tree library 1.44.0): each product's `attribution.json` asset entries gain `title` and `credit`, and `ATTRIBUTION.md` credits each photo or print texture as "title (link), credit, licence". CC BY 2.0 and 3.0, the licences of about a hundred of the textures, ask for the work's title where one is given; products gave only the author's short name and the link. Credits are now as the source words them, e.g. iNaturalist's "(c) Name, some rights reserved (CC BY)", or a herbarium's line with its specimen number.
  - `scripts/spike_instancing/make_textures.py` writes `title` and `credit` into `textures.json`. The texture images are byte-identical, so `library.lock` changes only its version.
  - Every vegetation product rebuilds, because `textures.json` is in the vegetation and groundcover fingerprints. The new keys are additive and the credits are free text, so the output format is otherwise unchanged.
  - Until the next 3DGeo-Flora release, a 1.42.0 download still builds, with the old credit lines.

## [0.266.1] — 2026-12-30

- **Terrain without LiDAR scored at ten forests and five cities (v1.0 plan, V5b; PR #351).** Scripts, region files and documentation only; no product changes.
  - `scripts/evaluate/score_terrain.py` leaves buildings out, reads compound coordinate systems, and includes the height step between NAD83 and the global system. `forest_terrain_rules.py` is the script behind the forest comparison.
  - New regions for three forest sites: `no-utm32` (Nordmarka), `us-utm10` (H.J. Andrews) and `my-utm50` (Sabah).
  - ADR 0097 records the owner's decision that the ground without LiDAR comes from one source: the rule that took the lower of two models under tall trees is not adopted. METHODS keeps the comparison as evidence.

## [0.266.0] — 2026-12-30

### Changed
- **Windows on shared walls, and storeys fitted too low (ADR 0078 and ADR 0146 amendments; PR #338).** Default products change where buildings have facade textures.
  - **Shared walls:** the part of a wall that a neighbour covers has no windows, in whole window bays. Before, each wall triangle was judged by its centre, so windows were cut on the diagonal, and a neighbour's corner could remove a window.
  - **Thin storeys:** a low step or wall no longer sets the storey height of the whole building, which drew its windows as stripes.
  - **Wall tops, only with a style pack (`gable_plain`):** a window that the top of a wall would cut is fitted to the wall, or left out where there is no room.
  - The buildings stage's fingerprint gains `WALLS_VERSION`, and `buildings_qa.json` gains the block `plain_walls`. Nothing changes in the feature table.

## [0.265.0] — 2026-12-30

### Changed
- **Porches, fences and door colours (ADR 0143 amendment; review on #327).** A porch keeps out of the carriageway as well as other buildings (`PORCH_VERSION` 7). The buildings stage writes the footprints of the porches it draws to `_porches.parquet` (only when it draws one; not part of the product), and the barriers stage leaves out the piece of each fence, hedge or wall line inside a footprint, with the QA block `porch_gaps`; a product without porches keeps its barriers. A door less than 15 (CIE76) from its wall as drawn takes the next clear colour of its own palette, with no random draw (`DOOR_VERSION` 6); this changes about 14% of door colours in the default style too. Kaiapoi, Canterbury pack: doors close to their wall 573 to 2 of 4,642; 96 fence lines cut, 213 m; 4 porches that stood in a road are left out.

## [0.264.4] — 2026-12-30

- **Licence pages** (V9 of the v1.0 plan; documentation only). `docs/licences.md` explains the overall licence that every product now states, and what it lets you do. `docs/PRODUCTS.md` describes the new licence, version and commit fields. The Global Urban Tree Inventory is cited as a paper that helped to find sources; the credit goes to the city tree inventories used. The pages on product IDs say that a new commit gives a new ID.

## [0.264.3] — 2026-12-30

### Added
- **Release files for 3DGeo-Flora** (ADR 0149 section 1, with an amendment; v1.0 plan, V3f; PR #354): `scripts/library_release.py` packs the plant library as one zip per model, one file per texture, `library-lock.json` and `ATTRIBUTION.md`, for exported and generated models alike. With `--previous` it packs only what changed, and fails if a model changed but its version didn't. `--check` compares the generated models here with a published lock. Products are unchanged.

## [0.264.2] — 2026-12-30
- **Fix: `product_id` in the root `tileset.json`** named the stage's temporary folder (`.partial-<id>`), not the product (found by the docs agent). It now matches the product folder and `latest.json`; an integration test checks it. **Fix: the one-line `credits`** named a user file by its ID prefix ("user"); it now uses the file's title, as `ATTRIBUTION.md` does.

## [0.264.1] — 2026-12-30

- **Contributor guide and release checklist** (V9 of the v1.0 plan; documentation only). `CONTRIBUTING.md` covers setting up, the checks to run, what a pull request needs, and the licence your contribution comes under. `docs/RELEASING.md` lists the steps of a release. `EXTENDING.md` links to the guide for the general rules, and `VERSIONING.md` says that every version gets a GitHub release.

## [0.264.0] — 2026-12-30
- **Every product states its licence, credits, software version and commit** (ADR 0150 part 1, V5a; output contract, owner approved 29 December 2026). The root `tileset.json` `asset.extras` gains `licence`, `credits`, `software_version`, `software_commit` and `product_id`. The manifest gains `licence` (with the source IDs that set it), `software_version` and `software_commit`. `attribution.json` and `ATTRIBUTION.md` state the licence.
  - **The licence is worked out from the sources used:** `ODbL-1.0` when any is OpenStreetMap or Overture; the least permissive of CC0, public domain and CC BY 4.0 when all are among those; otherwise `LicenseRef-see-sources`.
  - **A restricted source (ADR 0105) with ODbL data:** share-alike or no-derivatives terms make the product `LicenseRef-private-use-only`. Non-commercial terms are stated beside ODbL, for example `ODbL-1.0 AND CC-BY-NC-4.0`; how the two combine for the feature table is still to be confirmed with the OSMF Licensing Working Group. Until now the documentation said such a product could be shared on non-commercial terms.
  - **The commit** comes from git, or from `$THREEDGEO_SOFTWARE_COMMIT` for packaged installs. It is in the tiles stage's fingerprint, so every new commit gives a new product ID; only that last, sub-second stage re-runs.

## [0.263.1] — 2026-12-30

- **Model versions and credits in the tree catalogue** (V1 plan, ADR 0149): every entry in `vegetation/library/catalogue.json` (419 models) now has `version`, the model's own SemVer (1.0.0 for all to start), and `credit`, who to credit. EZ-Tree models read "3DGeo-Flora contributors; geometry generated with EZ-Tree (MIT); notice kept", generated models "3DGeo-Flora contributors", and the jacaranda credits Poly Haven (Rico Cilliers, CC0). A unit test checks that every entry has both.
  - No change to the models, the lock or the output format.

## [0.263.0] — 2026-12-30

- **Kānuka and mānuka** (V1 plan, V3s): three generated tree models for New Zealand's native scrub, tree library 1.43.0. The owner approved them on hub #65 (29 December 2026), with flowers at most 1.5 times life size.
  - `kanuka` for *Kunzea* from 6.5 m, `kanuka_young` below that, and `manuka` for *Leptospermum scoparium*, which also stands in for the other tea trees instead of the generic multistem.
  - White flowers in season with the season slider: phenology profiles 1.9.0 add `kunzea` and `leptospermum`, dated from flowering observations in New Zealand on iNaturalist.
  - No change to the output format.

## [0.262.1] — 2026-12-30

### Added
- **One digest for each library model** (ADR 0149 section 1, with an amendment; v1.0 plan, V3f; PR #343): `model_sha256` in `vegetation/library_digest.py` covers a model's files, the textures it draws with and its catalogue fields that change what is drawn. `write_generated` writes a model made in code in the layout of the exported ones, so that both kinds can be released and checked the same way. Nothing uses it yet, so products are unchanged.

## [0.262.0] — 2026-12-30

### Changed
- **Route flags (ADR 0152; v1.0 plan, gap 4; PR #341).** Roads, paths and railways that Overture flags as abandoned, under construction or indoor are left out in the features stage, so every later stage sees the same roads. A segment flagged at one end keeps its built part under the same feature ID; one flagged only in its middle is kept whole and counted; a disused railway is drawn and counted. New setting `features.leave_out_route_flags` (an empty list draws everything) and QA block `route_flags` in the features stage result. The features stage's algorithm version is 8, so every site rebuilds from features once. Kaiapoi: 13 of 1,196 segments touched, 833 m of 206.9 km left out. The OpenStreetMap coverage list's entries for these tags are updated.

## [0.261.6] — 2026-12-30
- **Luxembourg building styles checked against photographs** (V1 plan, styles; building style library 0.46.3): the three Luxembourg regional packs and the national looks they share were checked against 120 Wikimedia Commons photos, 40 a region. Render adds yellow ochre and pink or salmon across the country, the Minett's rows add coral, tan and oxblood, brick reads more orange and sandstone yellower. Slate roofs are unchanged. Palettes only; notes in `docs/reference/building-styles/photos/LUX-*.md`, and the freeze record shows the three packs as checked.

## [0.261.5] — 2026-12-30

- **Terrain from global data scored against LiDAR** (V1 plan, validation): `scripts/evaluate/score_terrain.py` scores any terrain raster against LiDAR ground, by land cover and slope. Products are unchanged.
  - **Correction:** the published Mamirauá error was measured against canopy, because the LiDAR file's ground class is not ground. The corrected figure under forest is +4.89 m median and 6.07 m RMSE (ADR 0097, METHODS.md section 12).
  - **GEDTM30** is scored at Tapajós and Mamirauá.

## [0.261.4] — 2026-12-30

- Fix: supplied buildings read from 3D Tiles with ellipsoidal heights came out with infinite heights, because the height conversion was given projected coordinates instead of longitude and latitude. A conversion that fails now stops the build with an error. No current product used this path: Zurich and Luxembourg record sea-level heights.

## [0.261.3] — 2026-12-30
- **Emmendingen is a baseline site** (V1 plan, V0): its profile `de-emmendingen`, the four sources it uses (terrain, surface and points modelled from GLO-30 and the Meta/WRI canopy height, and one Sentinel-2 true-colour scene) and its AOI (`aois/emmendingen.geojson`) are in the repository, so later releases can repeat the build without LiDAR. The baseline at 0.260.5: 801 buildings, QA pass, validator 0 errors, 17 MB. Config only; no product changes.

## [0.261.2] — 2026-12-30
- **Swiss building styles checked against photographs** (V1 plan, styles; building style library 0.46.2): the seven Swiss regional packs and the national Swiss looks they share were checked against 280 Wikimedia Commons photos, 40 a region. Clay-tile roofs now lean to weathered brown, render adds yellow ochre, peach and pink (most strongly in Ticino, the Jura and Romandie), and old timber is lighter on its sunlit side in the Alps. Palettes only; notes in `docs/reference/building-styles/photos/CHE-*.md`, and the freeze record (`docs/reference/building-styles/freeze/`) shows the seven packs as checked.

## [0.261.1] — 2026-12-29

- Documentation: `CLAUDE.md` and the README point to the v1.0 plan, `docs/V1-PLAN.md`. The two older plans say at the top which parts are still current.

## [0.261.0] — 2026-12-30
- **A `landcover` stage: the land map for choosing plants** (ADR 0151, PR 1). It runs only with `vegetation.species_from_land`, which is off by default, so products are unchanged apart from a row in `qa/stages.json`.
  - **The map:** a 10 m, four-band GeoTIFF (land, origin, leaf type, leaf habit), with a QA file and a preview.
  - **The mappings:** reviewed mapping files for ESA WorldCover 2021 (land) and the CGLS-LC100 forest type (leaf type and habit, in forest cells only).
  - **Readers:** no stage reads the map yet.
  - **Checked** on Northland rural and Franz Josef: about 2 s per site, and deterministic.

## [0.260.9] — 2026-12-30

- **Building scores (V5a of the v1.0 plan):** `scripts/evaluate/score_buildings.py` compares a product's buildings with an official 3D building model that the product did not use: share found, extra buildings, height and roof error, by size and by how each was made. First results, without the official buildings: 96.8% found at Zurich and 94.7% at Luxembourg, with median height differences of +0.10 m and +0.34 m (`docs/METHODS.md` section 12). No change to the pipeline or to any product.

## [0.260.8] — 2026-12-30
- **ADR 0151 (accepted): plant species from land cover** (V3s). It sets out:
  - one land map per site, from its own `landcover` stage, with four properties (land, origin, leaf type, leaf habit), filled from a national source, mapped land use, the Copernicus forest type and WorldCover in that order;
  - species mixes by ecoregion, then country, then biome;
  - six steps for each tree, recorded as `species_source`;
  - low plants from the same map;
  - the switch `vegetation.species_from_land`, off until tested.

  Approved by the owner on 29 December. No code yet.

## [0.260.7] — 2026-12-30

- Docs: `CLAUDE.md` records the review, flora and docs agents, which the owner approved on 28 December (hub #65): their folders, data limits, work, labels and how replies reach them. No change to the pipeline or to any product.

## [0.260.6] — 2026-12-30
- **Building style freeze record** (V1 plan, styles): `docs/reference/building-styles/freeze/` lists every one of the 262 style packs with its version, confidence, look counts, lock digest and the photo colour checks that cover it, written by `scripts/catalogue/building_freeze.py` and kept in step with the library by a unit test. All 128 country packs have been photo-checked; 22 of the 134 regional packs have (China, India, New Zealand, the South Aegean). The README sets out what the freeze allows and proposes the order of the regional photo checks, Switzerland first. No pack changes.

## [0.260.5] — 2026-12-29

- Documentation: `docs/STATUS.md` is a short, current page again: plan items, questions waiting for the owner, known problems and a section per agent. The old log and three finished documents are in `docs/history/`.

## [0.260.4] — 2026-12-30

- Docs: the v1.0 plan (`docs/V1-PLAN.md`), rewritten from the owner's v1.0 work plan and the agents' replies, and approved by the owner (hub #65, 29 December): build from an outline (GEDTM30, datums, the source catalogue), species and low plants from land cover, models fetched from 3DGeo-Flora, one combined change to the output fields, a provenance graph with a viewer, validation (building and terrain scoring, forest sites, the input-removal experiment), then more 0.x releases and `v1.0-rc.1`. ADR 0150 (accepted): the v1.0 output fields in one change.

## [0.260.3] — 2026-12-30
- **Tree catalogue licences:** the 288 exported EZ-Tree models are now labelled `CC-BY-4.0`, with the credit "geometry generated with EZ-Tree (MIT); notice kept", matching their 3DGeo-Flora release. They were labelled `MIT`, which is the generator's licence. The licence text inside built products follows with the ADR 0149 credits.

## [0.260.2] — 2026-12-29

- Documentation: the country and 3D building tables that four reference pages link to are now in the repository (`docs/reference/data/`). They had been left out, because git ignored every `data/` folder.

## [0.260.1] — 2026-12-30
- **Seasons guide:** points to the 3DGeo-Flora 1.42.0 download (241 MB, 381 MB unzipped), which matches this version's tree library. Re-checked on the Kaiapoi sample: the library check gives 0 errors, and the time-slider build passes QA in 70 seconds. The product is about 390 MB.

## [0.260.0] — 2026-12-29
- **Tree library 1.42.0, batch E:** 12 new models for six of the most-tagged tree genera without one: oriental arborvitae (*Platycladus*), incense cedar (*Calocedrus*), katsura (*Cercidiphyllum*), Kentucky coffeetree (*Gymnocladus*), Russian olive (*Elaeagnus*) and Japanese cedar (*Cryptomeria*, with a bushy 'Elegans' small model). Leaf cards are CC0 herbarium sheets (and one CC BY 4.0), barks CC BY 4.0; taxa 1.31.0 adds 21 synonym and spelling fixes.

## [0.259.1] — 2026-12-29

- Documentation: how building style packs work, from choosing a pack to the details drawn on a building (`docs/METHODS.md` section 5.8b); the steps for a site with no LiDAR, tested on a small town; and a vegetation catalogue that lists every model of the tree library in one table, generated from files in the repository.

## [0.259.0] — 2026-12-29

- Each building's `style_choices` records `pack_version` next to `pack`: the version of the style pack it was drawn from, so a tile can be traced to the exact pack (ADR 0149, approved by the owner on hub #65). Buildings `algorithm_version` 27.

## [0.258.1] — 2026-12-29

- Docs: ADR 0149, the plant library in 3DGeo-Flora and model provenance in the product (accepted; the owner approved the output-contract fields and the early release on 28 December). Exported tree models and their textures are released from MatthewDWilson/3DGeo-Flora under CC BY 4.0. The lock records the library release and its digest, and each tree is to record its model's version and digest. No code changes yet.

## [0.258.0] — 2026-12-29

- **Tree library 1.41.0, part 1: batch D,** 12 new models for persimmon, Norfolk Island hibiscus, ipê and pink poui, paper mulberry, *Angophora* and Chinese toon. The persimmon has autumn colour and fruit, and the ipê a dry-season bare spell. Taxa 1.30.0 adds 41 synonym fixes, and phenology profiles go to 1.9.0.
- **Tree library 1.41.0, part 2: the batch A rework.** Zelkova, pagoda tree, golden rain tree, Lawson cypress, camphor laurel and avocado get fuller crowns, with new herbarium leaf cards (CC0) drawn at most 50% over true size, within the same budgets. Cover rises to 0.86–0.93 on nine of those models, and to 0.76–0.80 on the zelkova, camphor and avocado mediums.
- `library_build.py` applies `foliage_normals` as the stage does. The exported models' default licence string now points to the texture credits.

## [0.257.0] — 2026-12-29

- Garden shrubs change with the seasons and look fuller on their own (tree library 1.40.0):
  - The two roses, the two hydrangeas and the guelder rose take autumn colours and drop to bare twigs in the season slider.
  - Fourteen shrubs no longer show a smooth dark core when they stand alone. They cost 100 to 306 triangles more each, up to 1,278.
  - In the slider, a shrub's leaves fall in pieces of about 6 cm, not a tree's 25 cm (`leaf_piece_m` in the plant's profile; phenology profiles 1.8.0). Trees are drawn as before.
  - No product places shrubs yet. Seasonal products list the new autumn dates in their table of profiles.

## [0.256.1] — 2026-12-29

- Building style library 0.46.1: the South-East Türkiye pack (`tur-southeast` 0.1.1) now includes the Diyarbakır basalt courtyard house that 0.251.0 named but left out.

## [0.256.0] — 2026-12-29

- Street objects in the wrong place (ADR 0112 amendment; the review agent's issue #305; opt-in keys only): give-way and stop signs and traffic signals never stand in a carriageway (they move back along their own road, else outwards, and are left out when no place is clear); a rule lamp moves to the road side of a footpath; a bus shelter across the edge of a raised footpath moves off it when a clear place is within 3 m; kerbside cars and parking strips keep 6 m clear of joining streets and bus stops (`corner_clear_m`, `stop_clear_m`, `stop_reach_m`, `corner_skip_classes`). Kaiapoi: signs and signals in a road 21 to 0, lamps in the middle third of a footpath 46 to 2, 828 m of 6,256 m of parking strip kept clear. Default products are unchanged.

## [0.255.0] — 2026-12-29

- Gable ends without window rows above the eaves (workstream H, ADR 0146; asked for by the Phase 2 agent after the Basel test): with a style pack, the wall above the eaves of a gable end is plain in the textured near tiles, so a large gable no longer reads as a stepped pyramid and a house's gable no longer shows a piece of window in its apex. Each wall face has its own eaves, and no window row reaches above them; a steep gable that is more than half the wall's height keeps its windows (the owner's direction). Drawing only; default products are unchanged. Builds with a pack rebuild the buildings stage once.

## [0.254.0] — 2026-12-29

- Plinth band, follow-up (ADR 0148 amendment; the review agent's points, asked for as its own change by the owner on hub #65): the band stops at the door as it is drawn on its wall (its real place and width, a glass double door included) and runs up to 8 cm from it, instead of leaving 0.5 m each side of the mapped door edge; a door on a wall without window bays gets its gap too. Only builds with a style pack whose looks have a base change (their buildings rebuild once). (To get its own version at merge, after the doors change.)

## [0.253.0] — 2026-12-29

- Doors and porches, the owner's corrections (ADR 0143 amendment, hub #65): in textured near tiles the door is drawn on its wall face instead of the mapped footprint edge, in the middle of a window bay, and takes that window's place: on a punched front the bay's ground storey is plain wall, and on a glazed (commercial or office) front the door is a glass double door in the glazing's tones. A canopy, porch or veranda is centred on its door, and a porch or veranda stands on an even number of evenly spaced posts, so the door is in the exact middle of the centre gap. A canopy or porch has its underside at most 0.9 m above the door's head, measured from the door's own foot, never above the ground storey's head. **The door change reaches every product, the default style included:** the buildings stage rebuilds once and near building tiles change. Stage QA gains `doors`.

## [0.252.0] — 2026-12-29

- Fix: at sites without LiDAR, building heights no longer come from noise. A 30 m surface model and canopy heights can't show a building, but whatever they held counted as a measured height, and those heights then fed the neighbours' heights: at a no-LiDAR site, most buildings were under 2.5 m (docs: Emmendingen, median 1.8 m; Basel auto, 51% of the French and German side). With `unobserved: {mode: procedural}`, a building measured only on a modelled surface is now rebuilt like an unobserved one, from LiDAR neighbours, the pack's storeys or the 6 m default, and modelled heights are never used as neighbours. Under `mode: drop` the measured value is kept rather than losing the building. QA gains `heights` (median and the share under 2.5 m). Buildings `algorithm_version` 27.

## [0.251.0] — 2026-12-29

- Nine Turkish regional building style packs (workstream I). Building style library 0.46.0:
  - All 81 provinces in nine packs along the NUTS-1 regions, 269 new looks, from the `tur-country` looks recoloured and reweighted per region plus the regions' own looks (Ottoman timber houses, Cumalıkızık, Bodrum, Cappadocia, Safranbolu, the eastern Black Sea's stone-and-timber houses and serender granaries, earth-roofed plateau houses, Kars, Mardin and Diyarbakır).
  - House storeys and apartment heights from TÜİK's 2021 Building and Dwelling Characteristics Survey province tables; wall and roof materials, roof forms and colours are judgement from planning rules and literature, not yet checked against photographs.
  - `--style auto` now picks them by ISO 3166-2 province. Packs stay opt-in; builds change only with `--style auto` or one of these packs.

## [0.250.0] — 2026-12-29
- Fix: trees no longer stand in living streets. The vegetation stage's street surface left out `living_street`, like the layout's (ADR 0035), so 22 Kaiapoi trees stood 0.5 to 2.5 m inside one (review, #305). `street_surfaces` gains `also`, a set of minor classes to include, and the vegetation stage includes living streets at their own width. Vegetation `algorithm_version` 21.

## [0.249.0] — 2026-12-29

- Seven Mexican regional building style packs (workstream I). Building style library 0.45.0:
  - All 32 states in seven packs, 223 new looks, weighted from each region's 2020 census microdata (dwelling class, wall and roof materials), plus the regions' own looks.
  - The detached/row-house split, storeys, roof forms and most colours are judgement, not yet checked against photographs.
  - `--style auto` now picks them by state. Packs stay opt-in; builds change only with `--style auto` or one of these packs.

## [0.248.1] — 2026-12-29

- Documentation: where to download the tree models that the season slider needs, and how to check them (`docs/seasons.md`). With them, anyone can now also lock the tree library after adding a model (`docs/EXTENDING.md`). No code or output changes.

## [0.248.0] — 2026-12-29

- Eight Japanese regional building style packs (workstream I). Building style library 0.44.0:
  - All 47 prefectures in eight packs, 258 new looks, from the `jpn-country` looks recoloured, re-roofed and reweighted per region plus the regions' own looks.
  - Storeys, structure and age from the 2023 Housing and Land Survey; stock roof and wall materials and colours are judgement, not yet checked against photographs.
  - `--style auto` now picks them by prefecture. Packs stay opt-in; builds change only with `--style auto` or one of these packs.

## [0.247.1] — 2026-12-29

- Fix: the season slider shows long flowering seasons in full. It could not hold a window that starts or ends more than 127 days from the solstice, so pampas, toetoe, marram, little bluestem and several of the new shrubs lost their flowers or seed heads too early. Only the viewer changes: existing products need no rebuild.

## [0.247.0] — 2026-12-29

- Fix: thin dark dashes no longer float above the first fifteen grass tufts in the viewer (tree library 1.39.0). Only their texture coordinates change. A product shows the fix once it is rebuilt.

## [0.246.1] — 2026-12-29

- Documentation, second batch. New pages: what is in a product (`docs/PRODUCTS.md`), how the pipeline works (`docs/ARCHITECTURE.md`), and how to add a data source, tree, small plant or street furniture (`docs/EXTENDING.md`). Rewritten: building your own area (`docs/ADD-A-LOCATION.md`), with steps for no LiDAR and partial LiDAR. Corrected: `docs/METHODS.md`, with new sections on context, street furniture and ground cover, the style pack guide and eight smaller pages. No code or output changes.

## [0.246.0] — 2026-12-29

- Fourteen Italian regional building style packs (workstream I). Building style library 0.43.0:
  - All twenty regions in fourteen packs, 439 new looks, from the `ita-country` looks recoloured and reweighted per region plus the regions' own looks.
  - Storeys, structure and age from the Istat 2011 census for each region; finishes, roofs and colours are judgement, not yet checked against photographs.
  - `--style auto` now picks them by ISO 3166-2 region. Packs stay opt-in; builds change only with `--style auto` or one of these packs.

## [0.245.0] — 2026-12-29

- Tree library 1.38.0, the first small plants beyond the grass tufts (ADR 0132, second amendment; owner, hub #65): 7 grass models (pīngao, spinifex, deergrass, kikuyu, paspalum), 22 garden shrubs, hedge plants and succulents, and 18 low versions of the larger shrubs. All are generated in code, at real sizes, with flowers and seed heads shown only in season. No shrub appears in a product until a placement asks for it. An inventory record of one of the new grasses is now drawn as its tuft (taxa 1.29.0). The existing models are unchanged.

## [0.244.1] — 2026-12-29

- Documentation: a getting started guide (`docs/GETTING-STARTED.md`), run from start to finish on the Kaiapoi sample, with a source profile that reads the sample files; and an index of the decision records by topic (`docs/decisions/README.md`). No code changes.

## [0.244.0] — 2026-12-29

- Nine French regional building style packs (workstream I). Building style library 0.42.0:
  - `fra-brittany`, `fra-normandy`, `fra-ile-de-france`, `fra-hauts-de-france`, `fra-grand-est`, `fra-auvergne-rhone-alpes`, `fra-provence`, `fra-occitanie` and `fra-nouvelle-aquitaine`, 225 new looks, each built from the `fra-country` looks with regional walls, roofs, colours and template shapes.
  - `--style auto` now picks them by ISO 3166-2 region; `fra-country` still serves the other regions. Packs stay opt-in.
  - Survey: FRA.md "Regional packs" and the FRA tables (Insee census 2023 per region; 115 new sources). Material shares and most colours are judgement, not yet checked against photographs.
  - Builds in France change only with `--style auto` or one of these packs.

## [0.243.1] — 2026-12-29

- Documentation: ADR 0138 (plain parapets on class looks) marked accepted and shipped, with the trial pack's values and the Basel trial build. No code or output changes.

## [0.243.0] — 2026-12-29

- Fix: a style version bump now rebuilds the stages that hash only their own style sections (barriers, furniture, groundcover). Their fingerprint left out the profile's `id`, `version` and `global_seed`, which every seeded draw and the recorded `style_profile` use, so a bump left them "up to date" with the old `style_profile` in their rows (found and reproduced by the docs agent). `Style.section_sha256` includes the three for every section-hashed stage except the terrain (`style_seeded = False`: it is seeded by `ground.seed` and records no style profile, so a version bump keeps it). Barriers, furniture and groundcover rebuild once. Also: `doctor` reports a missing or stopped Docker as WARN, not FAIL, since builds don't use it.

## [0.242.0] — 2026-12-29

- Kinds of library model (ADR 0132 amendment; owner, hub #65): each model in `models.json` may say it is a shrub, a grass or a ground cover, and a tree record is drawn as one of those only where the new `plants` table in `taxa.json` (1.28.0) names it. Groundwork for the small-plant models: every name resolves as before, and no product changes. The library check rejects a `plants` entry with a missing, tree or unlisted model. No library model changes.

## [0.241.0] — 2026-12-29

- Tree library 1.37.0 (taxa 1.27.0): genus fixes for 25 common names, misspellings and segregate genera that OpenStreetMap trees carry as their `genus` (Mango, Birch, Linden, Ash, Elm, *Thuya*, *Hedlundia* and others), so about 3,900 tagged trees that resolved to nothing get their genus's model or crown form. No model changes.

## [0.240.0] — 2026-12-29

- Fix: a DEM or DSM made from several source tiles kept only the first tile (a regression in 0.233.0, partial LiDAR). `gdalwarp -of VRT` reads only its first source, so a full Kaiapoi build stopped with 73.75% nodata, and a site whose first tile covered almost all the AOI would have kept a strip of nodata. The tiles are now mosaicked (`gdal.BuildVRT`) before the warp. The prepare stage's algorithm version goes to 4, so a prepare made by 0.233.0–0.238.0 is not reused. Found by the workstream H agent.

## [0.239.0] — 2026-12-29

- Soffit and fascia under a template roof's overhang (workstream H, ADR 0147; with the Phase 2 agent's overhang, ADR 0115 amendment): in textured near tiles each overhang is closed from below by a raked soffit and gets a 0.18 m fascia, or a bargeboard on a verge, in the trim tone. Basel: 561 of 2,013 buildings, 11,528 triangles, buildings layer +3.4%. Drawing only; default products have no templates and are unchanged. Builds with a style pack rebuild the buildings stage once.

## [0.238.0] — 2026-12-29

- Tree library 1.36.0: models for six more of the 100 genera most tagged on OpenStreetMap trees (batch C): brush box (*Lophostemon*), southern beech (*Nothofagus*, evergreen and deciduous), arrayán (*Luma*), maitén (*Maytenus*), Persian ironwood (*Parrotia*) and quillay (*Quillaja*), each with a medium and a small model and its own leaf and bark (owner, hub #41). Taxa 1.26.0 adds their name fixes (and the she-oaks', whose models wait for the fine-needle form) and the deciduous southern beeches.

## [0.237.0] — 2026-12-28

- Roof overhangs on template buildings (ADR 0115 amendment; owner, hub #65, 28 Dec 12:02Z). A template building's roof now reaches past its walls by its look's `roof.eaves_m`, at most a third of the building's depth, drawn as roof-plane strips at the eaves and verges. There is none at a party wall (an edge whose middle half comes within 0.5 m of another footprint) and none on flat or sawtooth roofs. `reconstruction_params.template` records `overhang_m` and each edge's kind (eaves, verge, party, none). Drawing only: the city model is unchanged. Builds with a style pack rebuild the buildings stage once (template version 3). Basel (`--style auto`): 1,115 templates, median overhang 0.3 m.

## [0.236.0] — 2026-12-29

- Plinth band (workstream H, ADR 0148; asked for by the workstream I agent): a style look's `base` is now drawn, as a band of its own colour along the foot of each wall, under the windows, stopping at the door and skipping party walls. The colour is recorded per building in `style_choices` (`base`), drawn from the look's palette on its own stream. Drawing only, in textured near tiles; default products are unchanged. Builds with a style pack rebuild the buildings stage once.

## [0.235.0] — 2026-12-29

- Plain parapets, first trial pack (workstream I; ADR 0138 step 3). Building style library 0.41.0:
  - `nzl-canterbury` 0.4.0 gives a share of six shop and apartment looks' template buildings a plain parapet: brick shops 90%, rendered shops 80%, precast retail boxes 70%, block shops 60%, rendered blocks 50%, brick walk-ups 40%, 0.6–1.2 m high.
  - Set on the pack's `use` entries, so national and shared looks and other packs are unchanged.
  - Only builds with this pack change, and only buildings without LiDAR.

## [0.234.0] — 2026-12-29

- Plain parapets on class looks (ADR 0138 step 2; owner, hub #65, 28 Dec 11:59Z). Building style library 0.40.0: a look's `parapet.form` may be `plain`, a low wall above a flat roof's edge with a 5 cm coping in the look's trim tone (procgen's renderer, 0.229.0); `parapet.share` (0–1) gives the share of buildings with the look that get one, drawn from a new `<feature_id>/pack-parapet` stream, and a `use` entry may override the shared look's parapet key by key. Plain parapets are drawn on template buildings only, never on LiDAR-measured roofs or official 3D buildings, whose measured height already includes any parapet. No pack uses them yet (styles' trial is #281), so no product changes.

## [0.233.0] — 2026-12-29

- Partial LiDAR (ADR 0145): a profile may list an observed national source and the modelled global fallback for the same height role. The prepare stage converts the national source's height system with PROJ's grid (probed in every worker), blends the two DEMs and DSMs across a 50 m strip at the seam, and stops the build when the median step is over 5 m (a datum error). The national LiDAR is reprojected; the modelled points are used only outside the observed footprint. Buildings, trees and canopy are labelled measured or modelled (`height_source`) by where they stand. Basel tripoint now uses swisstopo's LiDAR, terrain and surface over the global sources: 1,847 buildings with measured roof shapes, where it had none. Same-datum sources are now warped to the horizontal CRS only, so turning the grids on can no longer shift them by the geoid height. Street widths are measured only where every ground model is fine enough. Other sites build as before.

## [0.232.0] — 2026-12-29

- Steep farmhouse roofs and complete eaves (workstream I; hub #65). Building style library 0.39.0:
  - **Roof height:** Black Forest (`deu-southwest`) and Bernese and Emmental (`che-mittelland`) farm buildings may rise 10 m and 9 m above the eaves before their pitch is lowered, and Black Forest houses 8 m, so their 42–50° roofs survive on deep footprints;
  - **Eaves:** the last five looks without an overhang value get one;
  - **Docs:** `docs/ADD-A-STYLE-PACK.md` explains both fields.

  Only buildings without LiDAR, built with these packs, change.

## [0.231.0] — 2026-12-28

- Test: the exporter's crown-normal check (`test_crown_normals_export.py`) now also asserts that its rule equals `needles.crown_normals` on the shared sphere fixture (blend 1, 0.5 and 0), so the EZ-Tree export path and the generated forms cannot drift apart. No output changes.

## [0.230.0] — 2026-12-28

- Needle forms, steps 1 and 2 (owner, hub #65, 28 Dec 03:42Z). The generated tree forms get the building blocks for fine needles: `needles.strands` (two-triangle strands along a shoot, v from base to tip, for m12's strand textures), `needles.cross_cluster` (crossed cards) and `needles.crown_normals` (leaf normals turned out from the crown centre, so a crown shades as one volume). A `models.json` entry may set `foliage_normals` (`{"mode": "crown", "blend": b}`): the build applies it to a generated model, and for an exported one checks that the export already applied the same mode and blend (the 0.228.0 exporter records it), so it is never applied twice. `build_model` now loads every library model for the vegetation stage and the gallery alike. No model sets the field yet: no output changes.

## [0.229.0] — 2026-12-28

- Parapet renderer: the plain form of ADR 0138 (workstream H). A look's `parapet.form: plain` draws every level wall top as a full-height upstand with a coping, a 5 cm slab standing 5 cm out past each face; the coping's triangles come last so the stage can colour them as trim. Over the triangle cap the copings go first, then the shortest runs. Crenellated parapets are unchanged. Nothing draws the plain form until the stage accepts it (the Phase 2 agent's step 2), so no product's content changes; builds with a style pack rebuild the buildings stage once (`PARAPET_VERSION` 2).

## [0.228.0] — 2026-12-28

- Crown-centred leaf normals in the EZ-Tree exporter (the fine-needle form; owner, hub #65). An overrides file may ask for `_foliage_normals` (`"crown"` or `{"mode": "crown", "blend": b}`), and the exporter then writes leaf normals turned towards the unit vector from the leaf-vertex centroid, the same rule as the generated forms' `needles.crown_normals`, so a crown shades as one volume instead of as flat cards. The export meta records `foliage_normals` with `applied: true`, so the library build does not apply it twice. Without the key, the output is byte-identical (checked on `larix_medium`). A shared sphere-fixture test runs the exporter's `crown_normals.mjs` against the rule at 1e-6; it is skipped where node is not installed. No library model changes.

## [0.227.0] — 2026-12-28

- Style library 0.38.0: optional `no_lidar.<class>.max_ridge_rise_m` raises the ridge cap for a class whose deep buildings keep steep roofs, such as Black Forest and Emmental farmhouses (ADR 0115 ridge cap; workstream I fills it from the survey).
- `--style auto` builds now carry the balcony and parapet renderers in the buildings fingerprint, as they do the porch one (ADR 0144): any pack may be chosen, so a change to either now rebuilds them.

## [0.226.0] — 2026-12-28

- Tree library 1.35.0: models for six more of the 100 genera most tagged on OpenStreetMap trees (batch B): *Larix* (larch), *Metasequoia* (dawn redwood), *Paulownia*, *Pterocarya* (wingnut), *Azadirachta* (neem) and *Tipuana* (tipu tree), each with a medium and a small model and its own leaf and bark (owner, hub #41). Taxa 1.25.0 adds their name fixes.

## [0.225.0] — 2026-12-28

- A Greek islands building style pack (workstream I; the owner asked on hub #41 and #65). Building style library 0.37.0:
  - **New pack `grc-south-aegean`** (GR-L, the Cyclades and the Dodecanese). Whitewashed flat-roofed houses with coloured joinery, stone houses, the colour-washed Dodecanese towns, white shops and rooms-to-let, and a white church with a blue dome.
  - **Survey:** a new region, from ELSTAT 2021 census rows: flat roofs on 87% of buildings against 39% nationally, and white limewash required by the 1989 decree.
  - **Greece pack:** its church becomes the mainland Byzantine look.
  - **Selection:** `--style auto` gives island buildings the island pack.

  Opt-in, so products without a pack don't change.

## [0.224.0] — 2026-12-28

- Porches at the door (ADR 0143): where a style pack's look names a canopy, porch, veranda or arcade, buildings get one on the door face in the textured near tiles, made smaller where a neighbour is in the way. A canopy or porch keeps to the entrance area (at most 4.5 m wide and 60% of its face) and a veranda to 12 m, whatever share the look asks for; only an arcade runs the whole face (the owner's direction, hub #65). Only with a pack that has such a look; no shipped default changes. The gallery's trim colour helpers move to `buildings/looks_colour.py` so the product uses the same rule.

## [0.223.0] — 2026-12-28

- Parked cars reshaped (workstream H, ADR 0140, furniture library 0.7.0; the owner asked for less boxy, still generic cars on hub #41 on 27 December 2026): the 30 car models gain a sloped bonnet, a chamfered nose, tail and roof edge, windows between painted pillars, and eight-sided wheels in dark arches. Sizes, colours and the two materials are unchanged; 182 or 186 triangles a car, from 70. Products with furniture rebuild the furniture stage.

## [0.222.0] — 2026-12-28

- Balconies on the street front (workstream H, ADR 0139; the second part of facade detail): a building whose look has a `balcony.share` draws, on its own stream, whether it has balconies, and they are drawn on the door's wall face, one to a window bay on each upper storey (one over the door on a house), open or enclosed. Near textured tiles only; the mesh, the companion table and the city model are unchanged. The buildings fingerprint gains `balcony` only for a pack with such a look, so products that name a pack rebuild once; no shipped style names one.

## [0.221.0] — 2026-12-28

- Crenellated parapets (workstream H, ADR 0137; the first part of facade detail): a landmark look's `parapet` (ADR 0133) is drawn as battlements along the level outer wall tops of flat roof parts, in the near building tiles, in the wall colour. At most 4,000 extra triangles a building. Drawing only: the building's mesh, height, companion row and city model are unchanged. The buildings fingerprint changes only for a pack whose landmark looks have a parapet; no shipped style names a pack.

## [0.220.0] — 2026-12-28

- Pack templates on deep footprints keep their form with a lower pitch: the roof rises at most 6 m above the eaves, a fitted pitch under 5° becomes a flat roof (farm buildings keep 5°), and `roof_pitch_fitted` records it (ADR 0115 amendment; found in the Basel `--style auto` test, agreed with workstream I).

## [0.219.0] — 2026-12-28

- `--style auto` and `--style auto-naturalearth`: each building takes the style pack of the country, region or county it stands in, by OpenStreetMap boundaries (ADR 0142) or Natural Earth admin-1 (new public-domain source `naturalearth.admin1_10m`); the choice and its codes are recorded per building, and acquire adds the boundary source (P2-57, ADR 0144; owner, hub #41). New global-sources test site where Switzerland, France and Germany meet: region `ch-utm32`, profile `ch-basel-tripoint`.

## [0.218.0] — 2026-12-28

- Country, subdivision and county codes of an area from OpenStreetMap, for choosing a regional style where none is named (ADR 0142; asked for by the owner on hub #41, P2-57). A new optional source `osm.boundaries` (role `osm_boundaries`, the `overpass` adapter, in no shipped profile) fetches only the boundary lines inside the area at the lock's pinned date, cuts the area into cells, and asks Overpass which country and subdivision each cell lies in (that answer is as at the fetch: Overpass does not date it). The features stage writes `osm_boundaries.parquet` (`piece_id`, `iso3166_1`, `iso3166_2`, `iso3166_2_local`, `gss`, geometry). Nothing changes in a build without the source. Checked live on Basel (three countries, four pieces), an Italian enclave in Switzerland, the England and Scotland border and Christchurch.

## [0.217.0] — 2026-12-28

- Tree library 1.34.0: models for six more of the 100 genera most tagged on OpenStreetMap trees (batch A): *Styphnolobium* (pagoda tree), *Cinnamomum* (camphor laurel), *Zelkova*, *Chamaecyparis* (Lawson cypress), *Koelreuteria* (golden rain tree) and *Persea* (avocado), each with a medium and a small model and its own leaf and bark (owner, hub #41). Taxa 1.24.0 adds their name fixes.

## [0.216.0] — 2026-12-28

- Tree library 1.33.0 (taxa 1.23.0): *Agathis* now draws kauri rather than pines, *Vachellia* draws the umbrella thorns (the American sweet acacia keeps the desert models), and *Hesperocyparis* gets a genus entry, completing the genus-model step of 0.210.0. No model changes.

## [0.215.0] — 2026-12-28

- Where each building style pack applies, for `--style auto` (workstream I; P2-57, the owner's go on hub #41). Building style library 0.36.0 adds `geography.json`, generated from the survey tables by `scripts/catalogue/building_geography.py`:
  - regional packs list their ISO 3166-2 subdivisions;
  - England's five packs list the GSS codes of their regions and of every county and district authority in them (ONS lookups, Open Government Licence v3; `ref:gss` in OSM);
  - country packs list their ISO 3166-1 code;
  - `aus-arid-interior` is reached only by name.

  The library check rejects a subdivision or country claimed by two packs. Nothing reads the file yet: the selection in the buildings stage is impl's part of P2-57. Products are unchanged, and pack hashes are unchanged.

## [0.214.0] — 2026-12-28

- Docs: ADR 0131 records the look at QLever that the owner asked for (an analysis tool, not a build source, because its public copy has no dated query); `docs/STATUS.md` records the merges of the mapped lanes (0.207.0) and the parked cars at the kerb (0.208.0). No product changes.

## [0.213.0] — 2026-12-28

- How to add or improve a building style pack (workstream I; asked for by the owner on hub #41): `docs/ADD-A-STYLE-PACK.md` covers using a pack through a style, improving one, a new region by ISO 3166-2 codes, a new country, landmark looks, the checks and the lock, the palette sheet and gallery, sources and licence, and sending a pull request. The library README no longer says that nothing reads it, and `docs/ADD-A-LOCATION.md` links the guide. Documentation only.

## [0.212.0] — 2026-12-28

- Sources: when a new lock is made (`acquire` without `--lock`, and API jobs), an optional source that resolves but then fails to download, such as with an HTTP 504 or a timeout, is left out of the lock with a warning and listed as skipped, as a source that fails to resolve already was. Before, it stopped the whole run and no lock was written (found by the workstream H agent on a new Auckland area, with `demuzere.lcz_v3`). A required source still stops the run, and acquiring an existing lock stays strict, because the lock pins the product.

## [0.211.0] — 2026-12-28

- Tree library 1.32.0: tree leaf cards stand the right way up in CesiumJS and other glTF viewers (texture v = 0 is the image's top row). 35 generated models (the Phase 2 agent's card, spray, frond and fan-blade builders) and all 229 exported models (the EZ-Tree exporter and the jacaranda converter, by the M12 agent) change only their leaf UVs. Grass was fixed in 1.28.0.

## [0.210.0] — 2026-12-28

- Tree species: a tree tagged with a bare genus, or with an unmodelled species of a modelled genus, now takes that genus's modelled species when its crown archetype matches (ADR 0091 amendment; asked for by the owner on hub #41 after the OSM tree-tag survey). Where the genus form's own model list names some of those models, only they are used, so a bare *Metrosideros* stays pōhutukawa. 29 genera take the new step, 21 of them with different models: for example, *Fraxinus* now draws the ash rather than oak, ash or jacaranda (about 118,000 OSM trees), and *Populus* draws the broad black poplar. Products that draw tree models rebuild once (`taxa_resolve: 2` in the vegetation fingerprint).

## [0.209.0] — 2026-12-28

- More landmark looks (workstream I, ADR 0136 amendment; asked for by the owner on hub #41), building style library 0.35.0:
  - **Generic:** a Japanese castle look (castle_type shiro) and a chateau or mansion look.
  - **Regional, in the country packs** (each wins over the generic look in its pack):
    - temples: East Asian, Theravada, South Asian and Himalayan;
    - mosques: Ottoman, tiered-roof (tajug) and Sahel earth;
    - a Greek church in the Greece pack.
  - 38 packs gain landmark looks. Temple and mosque colours come from the regional Commons readings; the other four looks are judgement.
  - Only with a style pack; no product without a pack changes.

## [0.208.0] — 2026-12-27

- Parked cars at the kerb (workstream H, ADR 0134; asked for by the owner): the style key `furniture.parked_cars.kerbside` gives the share of the bays in the kerbside parking strips that hold a car, parallel to the kerb and facing the way traffic on that side runs. The transport stage writes the strips' bays to a side table that is not part of the product, and the furniture stage reads it, so a car always stands in a drawn strip. Opt-in: in no shipped style; without the key the furniture layer and both stages' fingerprints are unchanged.
- **Pipeline runner:** a stage may name optional side tables of an upstream stage (`optional_upstream_outputs`). Their checksum enters its fingerprint only where the table exists and the stage says it wants it.

## [0.207.0] — 2026-12-27

- Roads read mapped lanes and kerbside parking (workstream H, ADR 0131, second part; asked for by the owner): where the style has parking strips on and the lock has the OpenStreetMap tags source, a road takes its mapped `lanes` count in place of the two-lane assumption, and `parking:left`, `parking:right` and `parking:both` decide each side's strip. A lane count that would need lanes narrower than 2.5 m is set aside and counted. A road that read a tag credits `osm.way_tags`. Products without strips, or from a lock without the source, are unchanged.

## [0.206.0] — 2026-12-27

- Refactor: `buildings.walls.fitted_wall_spans` returns the wall faces, bays and storeys that the facade fitting of ADR 0078 uses, so that balconies can be placed on the window bays (workstream H, facade detail). `fitted_wall_uv` is built on it and gives the same texture coordinates as before (tested bit for bit). No product change.

## [0.205.0] — 2026-12-28

- Tree library 1.31.0 (taxa 1.22.0): crown forms for 21 more genera and genus fixes for synonyms and common names, from a survey of OpenStreetMap tree tags (owner, hub #41). Tags that resolve to nothing fall from 2.9% to 1.5% of species tags and from 2.5% to 0.9% of genus tags. No model changes.

## [0.204.0] — 2026-12-28

- Generic landmark looks (workstream I, ADR 0136; asked for by the owner on hub #41): the building style library 0.34.0 adds `landmarks.json`, one look per type of building, the same in every country, chosen by OpenStreetMap tag after a pack's own landmark looks: castle (castles and fortified gates, not ruins, mottes or country houses; with the crenellated parapet), church, mosque, temple, stadium, glasshouse, silo and hangar. `gbr-northern-england` 0.2.1 also matches `historic=city_gate`, for Carlisle Castle's gatehouses. Only with a style pack, and nothing matches without the OSM tags source in the lock; only the look changes, never the LiDAR geometry. Colours: seven of the eight looks photo-checked against 299 Commons photos and applied at half share; the castle is judgement. Every pack's hash in `library.lock` changes; no product without a pack changes.

## [0.203.0] — 2026-12-27

- Docs: the grass tuft evidence redone with the even card lighting of library 1.29.0 (0.198.0). The three sites were rebuilt and the views re-rendered; ADR 0135, the street-realism findings and STATUS now say the dark tufts are fixed. No code or product change.

## [0.202.0] — 2026-12-28

- Landmark looks reach the buildings inside a castle (ADR 0133 amendment): a building way tagged only `building=yes` takes `historic`, `castle_type` and `ruins` from the smallest area around it that has them. At Carlisle the castle is the curtain-wall ring, and its keep and gatehouses are separate building ways, so before this none took the castle look. Its own tags win, `building` is never inherited, and buildings of a named kind keep their own tags. Only builds with a style pack (`--style`).

## [0.201.0] — 2026-12-28

- Flowering grass tufts show their heads in the viewer (ADR 0135): the vegetation layer's phenology table carries `flower_flag` when the style gives grass tufts a flowering share above 0 (`groundcover.tufts.flowering_share`), as it already does when a near tree has flowers. No shipped style sets that key, so no product changes.

## [0.200.0] — 2026-12-28

- ʻōhiʻa (*Metrosideros polymorpha*) for the Hilo test site (owner, hub #24, 03:45 UTC 27 December 2026): a generated tree form after the M12 agent's sourced form report (`nz_models.ohia`), with a narrow, open, tufted crown on stiff, ascending, much-forked limbs, mostly one upright trunk, and light aerial roots on about a quarter of trees. A new lehua phenology profile (`metrosideros-polymorpha`, phenology 1.6.0), orange-red, at half the pōhutukawa's strength, mid-March to June, counted from the summer solstice so it works in the tropics. Taxa 1.21.0 sends *M. polymorpha* to `ohia` instead of the pōhutukawa dome. Tree library 1.30.0 (the M12 agent: models, catalogue, relock).

## [0.199.0] — 2026-12-28

- Generic landmark looks, the loader (ADR 0136, the owner's request on hub #41): an optional library file `buildings/library/landmarks.json` (schema `landmarks.schema.json`, which reuses `pack.schema.json`'s entry by reference; up to 32 entries), checked like a pack's own landmark looks and tried after them. A matched building records `landmark_source` (`pack` or `generic`). The file joins `library.lock` and every pack's hash, so a build with a pack rebuilds when it changes. Only with `--style`, and the library has no such file yet: no product changes.

## [0.198.0] — 2026-12-28

- Grass tufts lit evenly (library 1.29.0; the owner's lighting choice (b), hub #47, 27 December 2026): each grass leaf card has a back twin 2 cm behind it, both with normals leaning up, and the grass leaf materials are single-sided. Before, the viewer lit the back of each double-sided card as facing away from the light, so about half the cards of a tuft read nearly black. Heads and flowers are unchanged. No product places grass until the groundcover layer (ADR 0135), so nothing else changes. Library relock by the M12 agent: only the 15 grass models' buffers change.

## [0.197.0] — 2026-12-27

- OpenStreetMap tags source (workstream H, ADR 0131; asked for by the owner): the optional source `osm.way_tags` (adapter `overpass`, role `osm_tags`) fetches the allow-listed tags of roads and of buildings and landmark areas from the Overpass API at a date pinned in the lock. The features stage writes them as `osm_tags.parquet` and `osm_areas.parquet`, joined to Overture records by the OpenStreetMap id each record names. Only cleaned content is cached, without contributor details. In no shipped profile; a lock without the source builds as before, with the same features fingerprint.

## [0.196.0] — 2026-12-27

- Kerbside parking strips (workstream H, ADR 0129; asked for by the owner): the style key `road.markings.parking` marks a parking strip on each side of a street that was measured kerb to kerb and is 10.5 m or wider, with bay marks on tertiary and busier streets. A rule, not an observation; mapped parking on the road record wins where a source gives it. Opt-in: in no shipped style, and the transport layer is unchanged without the key.
- **For every site on a LiDAR ground model:** the terrain stage cache is invalidated once (measuring version 2), and `street_widths.parquet` gains `left_m` and `right_m`, the measured gutter offsets either side of the mapped centreline. Widths are unchanged.

## [0.195.0] — 2026-12-27

- Grass tufts on open ground (workstream H, ADR 0135): a new opt-in `groundcover` stage and layer place the tree library's grass, tussock and flax tufts in the land classes a style lists (`groundcover.tufts.by_land`) and beside water, clear of buildings, roads, paths and water. Each model's share of flowering tufts is set in the style. Hard budgets (400 tufts and 12,000 triangles in a tile, 60,000 tufts in a site) thin evenly. A level-3 tile holds the tall clumps and a tenth of the rest, and tiles two levels finer hold the others, so the full density loads only from near. No shipped style has the section, and products without it are unchanged.

## [0.194.0] — 2026-12-27

- Grass tufts stand upright (library 1.28.0): the grass cards' texture coordinates ran the wrong way for glTF, which reads v = 0 from the image's top row, so the tufts drew upside down in the viewer (found by the workstream H agent's first placed tufts). The cards and strap leaves now run v from 1 at the base to 0 at the tip. No product places grass yet, so no product changes. Library relock by the M12 agent: only the 15 grass models' buffers change.

## [0.193.0] — 2026-12-27

- Landmark looks (ADR 0133) follow-ups for the OpenStreetMap tags source (ADR 0131): of several OSM records a footprint's sources name, the first that is in the `osm_areas` table supplies its tags (a record can name a relation before its way), and a building whose look the tags chose lists the `osm_tags` source in its `licence_refs`. No product changes: no build has the table yet.

## [0.192.0] — 2026-12-27

- Building gallery (workstream I): `scripts/catalogue/building_palettes.py` draws a palette sheet per style pack. Each look, including landmark looks, gets a row with three bars, wall, roof fallback and door, whose segments are as wide as each colour's share. The contact sheets show only each look's two heaviest wall colours, so changes that keep those on top, such as the half-share photo corrections, show only here. It needs no browser or GPU, takes about a minute for all 214 packs, and `--library` draws an older copy for a before and after. Unit tests added; no product change.

## [0.191.0] — 2026-12-27

- Building styles (workstream I): the first landmark look (ADR 0133). `gbr-northern-england` gains `fortified-masonry`, the opt-in castle look the owner chose for Carlisle Castle (hub #24): red sandstone with buff and grey stone, few small windows, and a crenellated parapet on flat roof parts. It is given by OSM tag `building=castle` or `historic=castle`, never to ruins, mounds or country houses. It is inert today: nothing matches until the OSM areas table exists, and the parapet stays undrawn until workstream H's renderer lands. The same pack's ordinary stone looks gain red sandstone at 0.12 for Carlisle and the Eden Valley (style library 0.33.0). Packs stay opt-in.

## [0.190.0] — 2026-12-27

- Landmark looks by OpenStreetMap tag (ADR 0133; owner's choice for Carlisle Castle, hub #24): a style pack may list `landmark_looks`. A footprint whose OSM tags match an entry (any listed value of a `match` key, none of `exclude`; first entry wins) takes that entry's look before the class draw and with no random draw. Only the palette, materials and an optional `parapet` change, never the LiDAR geometry. `parapet` is a new optional look field (crenellated; height, thickness, merlon, gap, maximum roof slope, with ranges), rendered later by the facade code with a cap of 4,000 triangles per building. Tags come from the features stage's optional `osm_areas` table (OSM source, ADR 0131), by the OSM id a footprint's sources name, else the smallest containing area. Choices record `look_by: landmark` and the entry. No shipped pack lists entries yet, so products are unchanged.

## [0.189.0] — 2026-12-27

- Generated tree forms are bit-stable across CPUs: `vegetation/vecmath.py` (`norm`, `dot`, `rowdot`, `matmul`) replaces `np.linalg.norm`, `np.dot`, `@` and `np.einsum` in the generators and the fallback-texture code. Those reduce through BLAS or SIMD kernels whose last bit depends on the CPU, and a CI runner had rebuilt the marram tuft to bytes other than the lock's (#223). The new helpers add in a fixed order with elementwise operations only. Every generated model and texture rebuilds to the same bytes as before, so the tree-library lock is unchanged and products are unchanged.

## [0.188.0] — 2026-12-27

- Landmark policy (workstream I): following the owner's direction (hub #24), freedom-of-panorama questions are decided by the Wikimedia Commons table's Buildings column, which counts only exceptions that allow commercial use. Our statute readings stay as background. Venue photography and drone terms do not apply where the project takes no photographs and flies no drones. Carlisle Castle is added as a worked example: plain LoD2, plus an opt-in fortified-masonry look (ADR 0133, proposed). Documentation only.

## [0.187.0] — 2026-12-27

- Grass and tussock tufts for close views (owner, hub #47, 26 Dec 2026; ADR 0132; tree library 1.27.0; phenology profiles 1.5.0): 15 library models, 6–54 triangles each, from `vegetation/grass_models.py`. Ten species: red and silver tussock, toetoe, harakeke, rough verge grass, marram, *Triodia*, pampas, little bluestem and alang-alang. Five `_flowering` variants carry heads on a share of clumps. Leaves are drawn cards that take the instance tint. Seasonal heads sit on flower nodes, with eight solstice-anchored `grass-<id>` windows (up to 300 days). All-year heads are untinted. The m12 agent supplied photo head cards: toetoe and pampas plumes, the black kōrari and bright red harakeke flowers. New optional `models.json` keys: `variant_of` and `size: "tall"`. Tufts use `desert_shrub` as their far stand-in and are never chosen by shape. Taxa listed on the tufts, such as *Phormium* and *Cortaderia*, now resolve to them in tree inventories. Placement is procgen's opt-in follow-up. Adding profiles shifts the profile code order of seasonal products.

## [0.186.0] — 2026-12-27

- Building styles (workstream I): the eight India regional packs are photo-checked against 315 Wikimedia Commons photographs (owner-approved, hub #41). Cell-grid readings go in at half share, and all eight packs change (style library 0.32.0). The largest change is blue, teal and green limewash in central India. Packs stay opt-in, so default products are unchanged.

## [0.185.0] — 2026-12-27

- Pōhutukawa as a generated form (hub #47: the owner found the old model did not read as the species): `nz_models.pohutukawa_dome`, a broad dome about 1.6 times as wide as tall on three to five outward-leaning trunks, with low sweeping limbs and hanging aerial roots (about 10k triangles; form checked against sources by the M12 agent: Bergin & Hosking 2006, Allan 1961, NZPCN). Tree library 1.16.0: *Metrosideros excelsa* and *M. robusta* draw it (taxa 1.13.0); the exported `pohutukawa` (an oak preset) is retired. Products with trees get new fingerprints.

## [0.184.0] — 2026-12-27

- Building styles (workstream I): the seven China regional packs are photo-checked against 280 Wikimedia Commons photographs (owner-approved, hub #41). Cell-grid readings go in at half share, and six packs change (style library 0.31.0). Packs stay opt-in, so default products are unchanged.

## [0.183.0] — 2026-12-26

- Overhead wires (workstream H, ADR 0123): the style key `furniture.wires` draws three sagging wires between mapped power poles, wherever two consecutive points of a mapped minor line both lie on a drawn pole; those poles turn so that the cross-arm lies across the line. The wires are a plain mesh in the furniture tile (a new `plain=` argument of the instanced tile writer; tiles without wires are byte-identical), and each span is a furniture feature. No shipped style sets the key, so products are unchanged without it. With it: Porirua gains 153 spans and 0.68 MB (+0.5%).

## [0.182.0] — 2026-12-27

- Dry-season leaf-off (hub #47 iconic species; ADR 0092 amendment; phenology profiles 1.3.0): a profile may carry a `dry` window, in days from the summer solstice, during which leaf cover ramps down to its `cover` and back. It also applies at tropical sites with no autumn peak. Profiles: the baobabs (A. digitata, with the Sahel window inferred; grandidieri and its fallbacks; perrieri; gregorii) leafless; Ceiba to 0.15; Dinizia thinned to 0.7 (weak source); Swietenia macrophylla to 0.3 for 3–6 weeks (length is judgement). Sources come from the m12 agent's form reports. A tree drawn non-deciduous gets a phenology code if its profile has a dry window. The viewer's profile texture gains two rows. At sites with no peak, blossom cards now follow the blossom weight; before, they showed all year. Adding profiles shifts the profile indices, so seasonal products' codes change, as with every profile addition.
- Blossom `card_strength`: the card share of a crown in full flower, 0.8 for horse chestnut and black locust (judgement, after the m12 agent's card render); the distant tint keeps `strength`. African dry windows for marula, mopane, leadwood, fever tree (unsourced) and sausage tree.

## [0.181.0] — 2026-12-26

- Openings at mapped gates (ADR 0126): the style key `barrier.gate_gap_m` cuts a mapped fence, wall or hedge at each mapped gate within 1 m of it, by one width or by a width for each gate class, with a narrower one for gates on foot ways. No shipped style sets the key, so products are unchanged without it. With it: 59, 2 and 7 openings on the three test sites.

## [0.180.0] — 2026-12-26

- Gates across the way (workstream H, ADR 0125; furniture library 0.6.0): the style key `furniture.gates` puts a mapped gate, barrier arm, block or cycle barrier on the centreline of the way it is mapped on, lying across it. Five new generated models: a pedestrian gate, a vehicle gate (used on ways for vehicles), a lowered barrier arm, a concrete block and a staggered cycle barrier. No shipped style sets the key, so products are unchanged without it. With it: 43 to 97 KB a product on the three test sites. A fence drawn through a gate is not opened yet.

## [0.179.0] — 2026-12-26

- Small street objects (workstream H, ADR 0124; furniture library 0.5.0): 13 new generated models, so that a style can name nine more mapped classes in `furniture.classes`: fire hydrant, post box, drinking water, vending machine, information board, recycling, waste disposal, charging station and street cabinet (and `utility_pole` with the existing power pole). A general model gives way to the model for the country of the build's region (`furniture/library/countries.json`): a hydrant is a yellow cover plate in New Zealand, Britain, Ireland and Australia and a red pillar elsewhere; a post box is a red box on a post by default, a blue box on legs in the United States, a red pillar in Britain and a yellow box in 12 countries. No shipped style names the new classes, so products are unchanged without them. With them: 27 to 154 KB a product on the three test sites.

## [0.178.0] — 2026-12-26

- Traffic signals (workstream H, ADR 0122; furniture library 0.4.0): the style key `furniture.signals` places a signal pole for each approach of a mapped signal, beside the road on the side drivers keep to, facing them. The model follows the country of the build's region (`furniture/library/signals.json`): a generic post by default, a mast arm with yellow heads for the United States (mirrored where traffic keeps left), a backboard with a repeater head for France; a style may override it with `furniture.signals.model`. No shipped style sets the key, so products are unchanged without it. With it: 32 to 46 KB a product on the three test sites.

## [0.177.0] — 2026-12-27

- Building-style survey (workstream I): ADR 0130 answers the survey's eight method questions. The class tables gain three columns, `stock_basis`, `evidence_detail` and `wall_basis`, which the join script checks, filled row by row from each note (1,170, 296 and 171 of 1,498 rows). FINDINGS.md marks the regional packs, step 3 and the method questions done. Documentation and survey tables only.

## [0.176.0] — 2026-12-26

- Tree library 1.25.0: a Malaysian rainforest batch of five generated forms (owner, hub #47), from the M12 agent's sourced form report: red meranti and seraya (Shorea), kapur (Dryobalanops), chengal (Neobalanocarpus) and a Hopea subcanopy tree; Anisoptera joins keruing. Taxa 1.19.0.

## [0.175.0] — 2026-12-27

- Building styles (workstream I, library 0.30.0): every pack's `no_lidar` gains an `outbuilding` entry, so the ADR 0115 step 3 templates (#219) also cover unobserved sheds, garages and stores when a style names a pack. One storey (a tenth two) of 2.6 m, with the roof forms of the pack's farm buildings and hip counted as gable. This is judgement, and each pack note says so. Products unchanged unless a style names a pack.

## [0.174.0] — 2026-12-27

- Tree library 1.24.0: seventeen generated iconic forms (owner's second iconic list, hub #47), each chosen by its taxon: kauri (mature and ricker), nīkau, quiver tree, sausage tree, umbrella thorns, wax palm, ombú, silk floss tree, tualang, keruing, bristlecone pines, Montezuma cypress, dragon blood tree and pandanus; taxa 1.18.0. The mature kauri was reworked to the owner's review: a stout, clean 6–7 m trunk that divides smoothly into limbs at 40–45°, with a continuous bushy crown from just above the limbs upwards.

## [0.173.0] — 2026-12-27

- ADR 0115 step 3, part 2: template buildings for unobserved footprints. With a pack in the style and `buildings.unobserved.mode: procedural`, a footprint the LiDAR does not confirm becomes its pack's typical building: a pitched LoD2 template (shed, gable or hip) on the footprint's rectangle, scaled to its area. It stays a flat LoD1 block, at the pack's height, when the form drawn is flat, the footprint has holes or more than one part, it fills less than 0.85 of its rectangle, or the rectangle would stand more than 0.08 outside it. Neighbours' median height still wins; the city model writes each template as a closed LoD2 Solid (val3dity-checked on the fixture). Without a pack, products are unchanged.

## [0.172.0] — 2026-12-27

- Building styles (workstream I, library 0.29.0): eight regional packs for India (Himalaya, north, Ganges plain, east, north-east, west, centre, south), from a new regional survey (`docs/reference/building-styles/IND-REGIONAL.md`). It rests on the census 2011 state shares already recorded, because no new state table could be read. Opt-in; `ind-country` stays. Products unchanged unless a style names one of these packs.

## [0.171.0] — 2026-12-27

- Building styles (workstream I, library 0.28.0): seven regional packs for China (north-east, north, north-west, Yangtze, south coast, south-west, Tibet), from a new regional survey (`docs/reference/building-styles/CHN-REGIONAL.md`, the 2010 census by province). The owner approved regional packs for China and India only. Opt-in; `chn-country` stays. Products unchanged unless a style names one of these packs.

## [0.170.0] — 2026-12-26

- **Street widths measured from the ground model (workstream H, ADR 0128; the owner's direction on hub #41).** On a site whose ground model has a grid of 1 m or finer, each street without a mapped width is measured kerb to kerb, and every layer uses that width in place of the class width where both gutters show. On by default; `road.measured_width: false` in a style switches it off. **This changes the products of LiDAR sites:** 15% to 31% of street length is measured at the three evidence sites, and those streets are drawn a median 1.0 to 5.0 m wider. New: `native_res_m` on ground model sources and lock entries, and `layers/terrain/street_widths.parquet` in the product.

## [0.169.0] — 2026-12-27

- ADR 0115 step 3, part 1 (workstream I): template functions for unobserved buildings in `buildings/templates.py`. They fit the footprint's rectangle and give its rectangularity and overhang, draw storeys, roof form and pitch from a pack's `no_lidar` entry, set the eaves height (neighbours first), and place a closed flat, shed, gable or hip solid on the footprint. The ADR gains a step-3 amendment. Nothing calls them yet; the Phase 2 agent wires them in next. Products unchanged.

## [0.168.0] — 2026-12-27

- Building styles (workstream I): `FINDINGS.md` brought up to date. The dry-stone house, the rendered trano gasy and the second photo pass are marked done, and the regional-packs item is marked as waiting for the owner. Documentation only.

## [0.167.0] — 2026-12-27

- Building styles (workstream I, library 0.27.0): measured balcony colours for Malta's closed timber balconies (the first use of the balcony fields), and Sana'a's facade colour with its gypsum tracery for Yemen. Products unchanged.

## [0.166.0] — 2026-12-27

- Building style library 0.26.0: optional `balcony.form` (`open`, the default, or `enclosed`) and `balcony.palette` in the look schemas, for the balcony renderer to come (ADR 0115 amendment). No look uses them and nothing draws balconies yet, so products are unchanged.

## [0.165.0] — 2026-12-27

- Building styles (workstream I, library 0.25.0): two new looks, a white-rendered Merina house for Madagascar and a Minsk brick tower for Belarus, and a dry-stone shepherds' winter station for Kyrgyzstan. Products unchanged unless a style names one of these packs.

## [0.164.0] — 2026-12-27

- Building styles (workstream I, library 0.24.0): the second photo pass for the Pacific and Sahel packs and four thin New Zealand areas, with half-share colour corrections. Products unchanged unless a style names one of these packs.

## [0.163.0] — 2026-12-26

- Documentation (workstream H): `docs/STREET-REALISM-FINDINGS.md`, the findings and limitations of street-level realism in one place, with a checklist for the review at the end. Asked for by the owner. Products unchanged. The OpenStreetMap coverage list now shows `highway=traffic_signals` as optional, and notes that street lamps can also be placed by rule.

## [0.162.0] — 2026-12-26

- OpenStreetMap coverage list and page (`docs/reference/osm-coverage.md` and `.json`, generated by `scripts/catalogue/osm_coverage.py`, the owner's patch from hub #41): which OSM tags the pipeline draws, receives, or leaves out. Docs and a script; products unchanged.

## [0.161.0] — 2026-12-27

- Building styles (workstream I, library 0.23.0): a second photo pass for nine countries whose first pass was too thin (Côte d'Ivoire, Kuwait, Ethiopia, Zimbabwe, Lebanon, Oman, Tajikistan, Afghanistan, Malawi), with half-share colour corrections. Products unchanged unless a style names one of these packs.

## [0.160.0] — 2026-12-27

- Building style packs reach the buildings stage (ADR 0115 step 2): a style may name a pack (`building.pack: {"id": ..., "min_confidence": ...}`); a building whose archetype or facade group the pack covers gets a look, which sets its facade, door and unobserved roof fallback colours (after the orthophoto and a calibrated profile's palette), and `style_choices` records `pack`, `look` and `wall_material`. The pack's content hash enters the buildings fingerprint only when a pack is named. Styles that name no pack give unchanged output (pinned by tests). Opt-in: no shipped style names a pack.

## [0.159.0] — 2026-12-27

- Building styles (workstream I): `docs/reference/building-styles/FINDINGS.md`, the workstream's findings, the limits of its evidence and of what renders today, and the open items for the end-of-work review. Docs only.

## [0.158.0] — 2026-12-26

- Documentation (workstream H): a research note with a figure. Street cross-sections from ground LiDAR points and from the 1 m ground model show that the modelled streets, drawn at their class width, are too narrow in central Christchurch (about 13 m kerb to kerb against 6 to 8 m) and on unclassified streets (about 10 m against 6 m), and about right on residential streets (8 m against 7 m). Products unchanged.

## [0.157.0] — 2026-12-26

- Documentation (workstream H, ADR 0127): a spike of orthophoto detail on paved and bare ground is recorded as tried and not adopted, with its numbers and pictures. Products unchanged.

## [0.156.0] — 2026-12-27

- Building styles (workstream I, library 0.22.0): measured plinth-band colours as base palettes for Guatemala, the Dominican Republic and El Salvador; the China survey's note on a re-read census table corrected (the re-read returned garbled text, so the figures were not re-confirmed). Products unchanged.

## [0.154.0] — 2026-12-26

- Building style library 0.21.0: an optional `base.palette` in the look schemas, for painted plinth bands that vary from house to house along a street (ADR 0115 amendment). Precedence `colour` > `palette` > `lightness`; `colour` and `palette` together are refused. No look uses it and nothing draws `base` yet, so products are unchanged.

## [0.153.0] — 2026-12-26

- Building styles (workstream I, library 0.20.0): five New Zealand regional packs revised from the New Zealand survey; all six regional packs are now surveyed and photo-checked. Products unchanged.

## [0.152.0] — 2026-12-26

- Building styles (workstream I, library 0.19.0): wall and roof colours of the six New Zealand regional packs checked against Wikimedia Commons photographs and corrected where the evidence allows. Products unchanged.

## [0.151.0] — 2026-12-26

- Building styles (workstream I, library 0.18.0): a measured precast-panel mid-grey added to two shared looks. Products unchanged.

## [0.150.0] — 2026-12-26

- Building styles (workstream I, library 0.17.0): wall and roof colours of the last 14 country packs (Fiji, Papua New Guinea, Solomon Islands, Vanuatu, Samoa, Tonga, Burkina Faso, DR Congo, Libya, Mali, Sudan, Yemen, the United Arab Emirates, Belarus) checked against Wikimedia Commons photographs and corrected where the evidence allows. All 128 country packs are now photo-checked. Products unchanged.

## [0.149.0] — 2026-12-26

- Building styles (workstream I, library 0.16.0): wall and roof colours of 12 more country packs (Taiwan, Singapore, Myanmar, Mongolia, Uzbekistan, Kyrgyzstan, Iceland, Cyprus, Malta, Moldova, Tajikistan, Afghanistan) checked against Wikimedia Commons photographs and corrected where the evidence allows. 114 of the 128 country packs are now checked. Products unchanged.

## [0.148.0] — 2026-12-26

- Building styles (workstream I, library 0.15.0): wall and roof colours of 12 more country packs (Costa Rica, Panama, Honduras, El Salvador, Nicaragua, Cuba, Paraguay, Jamaica, Haiti, Nepal, Cambodia, Laos) checked against Wikimedia Commons photographs and corrected where the evidence allows. 102 of the 128 country packs are now checked. Products unchanged.

## [0.147.0] — 2026-12-26

- Building styles (workstream I, library 0.14.0): wall and roof colours of 12 more country packs (Angola, Namibia, Botswana, Rwanda, Malawi, Madagascar, Jordan, Lebanon, Iraq, Kuwait, Qatar, Oman) checked against Wikimedia Commons photographs and corrected where the evidence allows. 90 of the 128 country packs are now checked. Products unchanged.

## [0.146.0] — 2026-12-26

- Building styles (workstream I, library 0.13.0): wall and roof colours of 12 more country packs (Israel, Tunisia, Ghana, Tanzania, Uganda, Ethiopia, Senegal, Côte d'Ivoire, Cameroon, Mozambique, Zambia, Zimbabwe) checked against Wikimedia Commons photographs and corrected where the evidence allows. 78 of the 128 country packs are now checked. Products unchanged.

## [0.145.0] — 2026-12-26

- Building styles (workstream I, library 0.12.0): wall and roof colours of 12 more country packs (Estonia, Latvia, Lithuania, Slovenia, Bosnia and Herzegovina, Albania, Georgia, Armenia, Azerbaijan, Kazakhstan, North Macedonia, Montenegro) checked against Wikimedia Commons photographs and corrected. 66 of the 128 country packs are now checked. Products unchanged.

## [0.144.0] — 2026-12-26

- Building styles (workstream I, library 0.11.0): wall and roof colours of 12 more country packs (Venezuela, Ecuador, Bolivia, Uruguay, Guatemala, the Dominican Republic, Ireland, Denmark, Slovakia, Croatia, Serbia, Bulgaria) checked against Wikimedia Commons photographs and corrected. 54 of the 128 country packs are now checked. Products unchanged.

## [0.143.0] — 2026-12-26

- Building styles (workstream I, library 0.10.0): wall and roof colours of 12 more country packs (Argentina, Chile, Colombia, Peru, South Africa, Kenya, Morocco, Algeria, Iran, Saudi Arabia, Malaysia, Sri Lanka) checked against Wikimedia Commons photographs and corrected. 42 of the 128 country packs are now checked. Products unchanged.

## [0.142.0] — 2026-12-26

- Building styles (workstream I, library 0.9.0): wall and roof colours of 12 more country packs (Russia, Ukraine, Romania, Czechia, Greece, Portugal, Austria, Belgium, Sweden, Norway, Finland, Hungary) checked against Wikimedia Commons photographs and corrected; corrections also extended to 28 looks of the same class that shared the corrected palette. 30 of the 128 country packs are now checked. Notes and provenance in `docs/reference/building-styles/photos/`. Products unchanged.

## [0.141.0] — 2026-12-26

- Seasonal flower node (plan §5.4 amendment, ADR 0092 amendment): flowers that hang or stand clear of the leaves are their own instanced node in seasonal near tiles (`flower_<kind>` parts, `flower_flag` 2^23), shown through the profile's blossom window, also at tropical sites. Its material is alpha-cut, double-sided, untinted and self-lit at 0.6. First user: the golden shower tree's 380 hanging racemes (the m12 agent's library 1.23.0), with Cassia's blossom strength 1.0. Products change only where Cassia fistula is placed in a seasonal product.

## [0.140.0] — 2026-12-25

- Give-way and stop signs and bicycle stands (workstream H, ADR 0121; furniture library 0.3.0): four new generated models (`give_way_sign`, `stop_sign`, `bike_stand`, `bike_rack`). With the style key `furniture.signs`, mapped sign points become a sign beside the road, on the side drivers keep to, facing the drivers it is for. Bicycle parking is placed through `furniture.classes`, with the new variant `single` for a capacity of 1 or 2.
- Off in every shipped style, so default products are unchanged; plan §5.4 is unchanged. Cost with the options on: at most +0.7% of product size, frame time unchanged.

## [0.139.0] — 2026-12-26

- Building styles (workstream I, library 0.8.0): wall and roof colours of 15 more country packs (Italy, Poland, the Netherlands, India, China, Indonesia, Türkiye, Egypt, Nigeria, Viet Nam, Thailand, the Philippines, Pakistan, Bangladesh, South Korea) checked against Wikimedia Commons photographs and corrected; notes and provenance in `docs/reference/building-styles/photos/`. Products unchanged.

## [0.138.0] — 2026-12-26

- Fruit at the twig tips: breadfruit and the golden shower tree's dark pods, and Cassia's flowering season (library 1.22.0; PR #170; the owner's approval on hub #47). New fruit windows (solstice-anchored, from the M12 agent's sourced notes): breadfruit's main crop −30..+120 (an estimate from maturation times), Cassia's dark pods +163..+101 (Dec–Sep in India); Cassia's blossom −75..−10 (Apr–Jun), gold from afar. Fruit kinds breadfruit and cassia_pod. Cassia's close-up flower card is off until its hanging racemes come with the flower node. Fix: a blossom window counted from the solstice now works at sites with no autumn peak (the tropics); the viewer had drawn flower cards there all year, and the Python side had never drawn the bloom (no shipped product affected: only the eastern-ontario style is seasonal). Fix: the durian, fig and jackfruit fruit now ship their photo textures (0.129.0 shipped the generated stand-ins); a new test guards it. Products change where breadfruit or Cassia are placed, and in seasonal builds' phenology table.

## [0.137.0] — 2026-12-25

- Roof relief as an optional style key (workstream H, ADR 0118 amended; the owner's request on hub #41): `building.roof_texture.relief` gives each listed roof pattern a normal map of its ribs, courses, seams or stones, and `relief_px` sets how sharp it is from very close. Off in every shipped style, so default products are unchanged. Plan §5.4 gains one bullet for it.
- Cost with the key on: product +1.3% to +3.4% at the default heights and +3.5% to +7.0% at the strong setting; frame time unchanged.
- ADR 0120: the workstream H options measured together against the 25% opt-in budget: size +6.2% to +14.2%, frame time +8.0% to +11.1%.

## [0.136.0] — 2026-12-26

- Building styles (workstream I, library 0.7.0): wall and roof colours of the France, Mexico and Japan country packs checked against 97 Wikimedia Commons photographs and corrected; notes and photo provenance in `docs/reference/building-styles/photos/`. Nothing in a build uses the library yet, so products are unchanged.

## [0.135.0] — 2026-12-26

- Water colour from the imagery in the default style (ADR 0097 amendment; PR #171; owner's approval on hub #24). `styles/default.json` 1.17.0 turns on `water.observed_colour` with the Amazon style's settings and render samples (its water block is identical; renders checked within 5 per channel at Christchurch and Northland rural). Christchurch: the Avon renders (76, 88, 66) against an observed (42, 53, 41), was (112, 137, 147); Victoria Lake (93, 105, 99) against (90, 102, 92). Northland rural: the Hokianga Harbour grey-green, closer to the imagery than blue. Limits: one colour per body (the open harbour darker than the milky imagery), narrow rivers render lighter, line channels and small bodies keep the style colour. Products change: every default-style product (the style version is in every seed, so facade colours, window variants and tree jitter re-roll).

## [0.134.0] — 2026-12-26

- Contact sheets label looks in DejaVu Sans, so accented names such as "Münsterland" are drawn properly instead of as a box. The two Rhine-Ruhr sheets, the only committed ones with an accented name, are re-rendered. Products unchanged.

## [0.133.0] — 2026-12-26

- Building-style survey, country-wide, completed (workstream I, library 0.6.0): survey pages for the last 38 countries, so all 128 country-wide style packs now rest on a survey (896 rows, 3,001 sources, 658 of them statistics). 25 packs are at medium confidence and 103 at low; colours and windows remain judgement.
- Nothing in a build uses the library yet, so products are unchanged.

## [0.132.0] — 2026-12-25

- Mapped pedestrian crossings as road markings (workstream H, ADR 0119): with the style key `road.markings.crossings`, crossings that the map tags as zebra or as two lines (signal crossings) are painted on the road, and the road's other lines stop there. Off in every shipped style, so default products are unchanged; plan §5.4 is unchanged (the marks are part of the road feature, as its other lines are).
- Cost with the key on (Porirua, Christchurch 500 m, Kaiapoi): transport layer +0.1% to +0.3%, product under +0.1%, frame time unchanged.
- Evidence: roof relief seen from about 10 m up (ADR 0118), for the owner's question on hub #41.
- Fix: two older headings in this file (0.94.0 and 0.87.0) had been renumbered by mistake in 0.125.0 and 0.126.0; they are restored.

## [0.131.0] — 2026-12-26

- Building gallery contact sheets (workstream I): the crop no longer treats pale walls and roofs below the horizon as sky, so large low buildings (retail sheds, warehouses, factories) are drawn whole instead of as a thin strip. The 20 committed sheets in `docs/evidence/building-gallery/` are re-rendered.
- Products are unchanged.

## [0.130.0] — 2026-12-26

- Building-style survey, country-wide (workstream I, library 0.5.0): survey pages and tables for 90 countries, each as one region `<iso3>-country` (630 rows, 2,388 sources, 499 of them statistics), in `docs/reference/building-styles/`.
- Their 90 country-wide style packs are revised from the surveys (pack version 0.2.0): weights between looks follow census and register figures where they exist. 22 packs are at medium confidence and 68 at low. No photograph could be viewed, so colours and windows remain judgement.
- USA survey: the RECS 2020 shares were recomputed from a copy the owner downloaded, and match (decision P2-36).
- Nothing in a build uses the library yet, so products are unchanged.

## [0.129.0] — 2026-12-26

- Fruit on trees, library side (owner, hub #47: "Yes to fruit - these are a key feature of those species", 24 Dec 2026).
  - Jackfruit, durian (village and orchard) and sycamore fig carry a separate `fruit_<kind>` part, which the near tiles' fruit node (#162) shows only in each species' fruiting window.
  - The fruit hangs on the trunk and inner main limbs, placed from the sourced specs.
  - The durians carry twice the fruit at the owner's request (25 Dec).
- `eztree_export.mjs`: an optional `_fruit` object places the fruit from branch frames captured during generation. Without it, the output is byte-identical.
- Fruit-skin textures: CC0, CC BY 4.0 and public domain. `skin` textures gain an opt-in `mean_colour` and separable tiling.
- `docs/evidence/tree-library/fruit-jackfruit.jpg` and `fruit-fig.jpg`: renders in and out of season.

## [0.128.0] — 2026-12-25

- Water waves, as a style option (workstream H, ADR 0117): with `water.waves` (`relief_m`, optional `roughness`) the water material gains a normal map of its own ripple pattern and tangents, so the surface shows wave relief and glints. About 23 KB a water tile (+0.2% to +0.5% of a product at the three test sites); frame time unchanged in software rendering. No shipped style sets the key, so default products are unchanged. Plan §5.4 is amended.

## [0.127.0] — 2026-12-25

- Country-wide building style packs (workstream I, library 0.4.0): 128 packs `<iso3>-country` (6,028 looks) for countries the survey does not cover yet, across Europe, Asia, the Pacific, Latin America and the Caribbean, Africa and the Middle East, at the owner's request (hub #41, 2026-12-23 21:51 UTC). They are first drafts from general knowledge with no sources consulted: confidence is low, and each pack's note in `docs/reference/building-styles/packs/` says which regions would need their own pack. The library now holds 199 packs.
- Contact sheets: a strip is cropped to its buildings without the sky.
- The library's catalogue is split: each pack's entries are in `catalogue/<pack_id>.json` (`packs.load_catalogue()`), because the single file passed the 2 MB limit on tracked files.
- Nothing in a build uses the library yet, so products are unchanged.

## [0.126.0] — 2026-12-25

- Parked cars, as a style option (workstream H, ADR 0116): a `parked_cars` key in the style's `furniture` section puts generated cars in car-park bays, the same bays the ground texture paints (mapped parking spaces, and optionally generated rows in paved car parks). `occupancy` sets the share of bays filled, and `shapes` and `colours` the mix. Furniture library 0.2.0 adds 30 car models (hatchback, sedan, SUV, ute and van in six colours, 70 triangles each); the eight earlier models are byte-identical. Cars have `class` `parked_car`, ids `furniture:rule:car:...` and `synthetic_appearance` true. No shipped style has the key, and without it stage fingerprints and output are unchanged. Measured with 55% occupancy: Porirua 3,346 cars, product +3.4%; Christchurch 500 m 28 cars, +2.5%; Kaiapoi 905 cars, +1.0%.

## [0.125.0] — 2026-12-25

- Raised footpaths as a style option (workstream H, ADR 0112; the owner's answer to P2-34). No style file sets `road.footpath`, so default products are unchanged: on the fixture every stage fingerprint equals the release before.
  - With `road.footpath`, mapped paved footpaths of the listed classes are lifted `raise_m`, to kerb height, with a face around their outer edge.
  - No new feature, tile, metadata field or extension. Plan §5.4 says so.
  - Measured at Porirua, Christchurch and Kaiapoi: +0.3% to +1.2% product size, validator 0 errors and 0 warnings. With furniture and kerbs as well, Christchurch 500 m is 0.2 points over the H2 size budget (+5.2% against +5%). That is inside the opt-in budget set since (ADR 0120, 25%). Approved by the owner on hub #57 (P2-37).

## [0.124.0] — 2026-12-26

- Tree library 1.20.0 and 1.21.0: iconic species, second list (3): 17 models of 14 species.
  - Leadwood, tembusu and narra.
  - Notro, golden shower tree, pau-brasil and macadamia, each with a flower card.
  - Mangosteen, which also covers the other *Garcinia*.
  - Jackfruit, breadfruit, sycamore fig, African mahogany and sal.
  - Japanese black pine, with an upright variant at each size, so the pines don't all lean (owner, #47).
- The macadamia and African mahogany use leafy-shoot spray cards, so their crowns read dense (owner, #47).
- `make_textures.py`: opt-in `rotate`, `hole_max` and `min_area` keys. Every other texture is unchanged.
- Tree gallery: model labels are drawn 6 m nearer the eye, so low shoots no longer cut through them.
- `docs/evidence/tree-library/batch15-contact.jpg`: the batch's models.

## [0.123.0] — 2026-12-25

- ADR 0120: a budget for opt-in detail (the owner's decision, hub #41, 23 December 2026). With every opt-in option on, detailed vegetation included, a product may be up to 25% larger, and its mean frame time up to 25% longer, than the same style with the option keys removed. Default products are unchanged. Each option PR reports its own cost and the running total. Replaces the 5% and 10% of ADR 0109. Plan §5.8 gains one bullet. Documentation only.

## [0.122.0] — 2026-12-26

- Tree library 1.19.0: iconic species, second list (2). The models are giant sequoia (grove and young spire), cork oak, teak (natural and plantation), marula, mopane (cathedral and woodland) and durian (village and orchard), each tuned to a sourced form report. Marula, mopane and teak stay evergreen in `taxa.json`, and their dry-season leaf drop comes from the dry-season profiles.
- `docs/evidence/tree-library/batch14-contact.jpg`: the batch's models.

## [0.121.0] — 2026-12-26

- Tree library 1.18.0: iconic species, second list (1) (owner, hub #47, 24 Dec 2026). The models are rimu, alerce, mountain ash (old growth and regrowth), rainbow eucalyptus, sacred fig and fever tree, each tuned to a sourced form report. Rimu and alerce were drawn as a generic pine until now. "Acacia xanthophloea" now maps to the fever tree.
- `docs/evidence/tree-library/batch13-contact.jpg`: the batch's models.

## [0.120.0] — 2026-12-26

- Tree library 1.17.0: flower cards on 21 models (blossom level 2; the owner's §5.4 approval on hub #47, 24 Dec 2026, and #153). In their flowering window, real flower photos replace part of the leaf cards on `prunus_serrulata`, `prunus_cerasifera`, `magnolia_small`, `jacaranda` and `pohutukawa`, and on the `_medium` and `_small` models of `pyrus`, `malus`, `cornus`, `aesculus`, `sorbus`, `robinia`, `crataegus` and `sophora`. The photos are CC0, CC BY or public domain, credited in `library.json`.

## [0.119.0] — 2026-12-25

- Tree library batch 11, the first iconic list (library 1.16.0; PRs #154 and #155; owner's approval on hub #47, 03:02 UTC 25 Dec). Generated forms from the M12 agent's sourced form reports: Ceiba, Dinizia and Dipteryx emergents (plank buttresses, tiered or domed crowns), Socratea and Iriartea stilt-root palms, and three baobabs (A. digitata, A. grandidieri, A. gregorii); plus the M12 agent's mahogany, rubber tree and andiroba exports. Species bark and leaf materials (bark_ceiba, leaves_ceiba, bark_dinizia, bark_dipteryx, leaves_dipteryx, bark_adansonia, bark_grandidieri, leaves_adansonia, bark_stiltpalm), with fallbacks; baobab foliage as small spray cards; registration in models.json, taxa and the catalogue. Products change where these species are placed (the Amazon and dry-tropics styles).

## [0.118.0] — 2026-12-25

- Seasonal fruit on near trees (plan §5.4 amendment, approved by the owner on hub #47; ADR 0092 amendment; PR #162). A `models.json` entry may carry `"fruit": {"part": "fruit_<kind>", "profile": "<id>"}`; the export's `fruit_*` part loads with the tree (normalised by branches and leaves only) and is drawn only in seasonal near tiles, as one more instanced node `<label>_fruit` with codes + FRUIT_FLAG (2^22), shown by the shader inside the profile's `fruit` window. Never in the tree's own node, mid twins, leaf-off trees, static builds or triangle budgets. Fruit windows (solstice-anchored, estimates from published months): jackfruit Mar–Sep north, durian Jun–Aug north (a compromise near the equator), sycamore fig Jul–Dec south. Fruit materials `fruit_<kind>`, opaque, with generated fallbacks. Products change: time-slider builds' `extras.phenology` gains three profile rows and `fruit_flag`; tree content unchanged until the M12 agent's fruit models are added.

## [0.117.0] — 2026-12-25

- Mamirauá's water from ESA WorldCover 2021 (10 m), opt-in `features.worldcover_water` (ADR 0097 amendment; PR #160, replacing #142). WorldCover water touching the mapped water extends it out to WorldCover's bank (at most 500 m; mapped islands stay land), WorldCover water clear of it becomes lakes (at least 2,500 m²), land within 30 m of water gets a new `wet_bank` ground (Amazon style 0.3.0), the terrain is lowered under each extension with a 2-cell ramp, and the observed Sentinel-2 colour applies to the new water (two darker calibration samples). Mamirauá: river 2.74 → 3.29 km², an oxbow lake of 180,608 m², 313,969 m² of wet bank; validator 0 errors, terrain QA RMSE 0.052 m. Products change: Mamirauá (opt-in); Tapajós gets new terrain and water fingerprints from the style change.

## [0.116.0] — 2026-12-25

- Generated models build to the same bytes on every CPU: the winding check (0.115.0) no longer flips zero-area triangles, whose cross product is rounding noise. Main's CI had failed on prickly pear's locked bytes; its hash is updated in the library 1.15.0 lock (nothing visible changes).

## [0.115.0] — 2026-12-25

- Generated tree bark no longer renders near black: every generated form (and the mid-range twin of every model) was wound against its normals, so the viewer culled the lit outside; `Builder.add` now orients each triangle to its normals. Leaf lobes also tile their texture every metre (`LEAF_TILE_M`), so lobe crowns no longer draw leaves metres across. Library 1.15.0 lock rebuilt (generated models only). PR #159.

## [0.114.0] — 2026-12-25

- Flower cards, blossom level 2 (hub #47; owner approved the §5.4 change, 24 December): a model with `blossom_card` in models.json gets a third instanced node in the near detail tiles, flower photos on its leaf geometry, codes flagged with blossom_flag (2^20) and the carded leaf with card_flag (2^21); cards replace leaves in the flowering window and are never tinted. Card photos' flower pixels are scaled to the profile's sourced colour at load (leaves, buds and twigs in the card keep theirs; the m12 agent's mask rule), and transparent pixels take the colour so mip levels don't darken distant cards. Generated flower texture as a fallback. Plan §5.4 amendment; ADR 0092 amendment; docs/seasons.md.

## [0.113.0] — 2026-12-25

- Spring blossom, level 1 (hub #47): flowering dates and colours in the phenology profiles (1.2.0) for cherries (Yoshino, Kanzan type, cherry plum), magnolia, Callery pear, apple, dogwood, horse chestnut, rowan, black locust, jacaranda and hawthorn, and the evergreens pōhutukawa (Christmas) and kōwhai (September). Only the large trees (horse chestnut, black locust, jacaranda, pōhutukawa) tint their crowns, and only from 300 to 600 m away (owner: a tint looks wrong up close); the others wait for flower cards (ADR 0092 amendment; docs/seasons.md). Viewer URL bloom=<day>, bloomnear=<m>, bloomfar=<m>. Products built with the slider get new fingerprints.

## [0.112.0] — 2026-12-25

- Modelled terrain algorithm 6 (sites without LiDAR): ground = GLO-30 minus 0.85 × canopy height, fitted on the Tapajós and Mamirauá LiDAR comparisons. Under forest, the ground error falls from 12.9 m to 5.4 m RMSE at Tapajós and from 8.4 m to 7.6 m at Mamirauá. Locks resolved earlier keep the open fill. ADR 0097 amendment; hub #24.

## [0.111.0] — 2026-12-25

- Water colour from the imagery (water stage algorithm 12): opt-in style option `water.observed_colour` tints each water body towards its median Sentinel-2 colour, calibrated by measured render samples; on in `styles/amazon.json` (0.2.0). Mamirauá's river renders brown, (123, 107, 89) against the observed (123, 109, 82). ADR 0097 amendment; hub #24 item 3.

## [0.110.0] — 2026-12-25

- Tree library 1.15.0, batch 10 (hub #47): impl's eight generated forms (0.105.0, #146) registered as library models, so the right trees draw them: `norfolk_pine` (Norfolk and Cook pine, off the generic araucaria), `terminalia` (tropical almond), `banyan` (Indian banyan, Moreton Bay fig), `mangrove` (red mangrove, with stilt roots; grey mangrove, *Avicennia*, keeps the plain mangrove shape), `bamboo` (with a new generated culm texture), `cholla`, `coconut_palm` and `frangipani`. The library zip `trees-1.15.0.zip` is attached to the release.
- `vegetation/instancing.py`: `FORM_MODULES` lists the generated form modules; their factories join `GENERATED_MODELS`, and their materials and textures are merged after the built-in ones, only where a model uses them (agreed with impl).
- `taxa.json` 1.12.0: the Norfolk pine, tiered broadleaf, banyan, coconut palm, frangipani and cholla forms draw these models; *Ficus benghalensis* and *F. macrophylla* go to the banyan form; *Plumeria obtusa* is evergreen.
- `docs/evidence/tree-library/batch10-contact.jpg`: the batch's eight models.

## [0.109.0] — 2026-12-25

- Tree library 1.14.0, batch 9 of the models (hub #22, #47): species that look clearly different inside genera the library already draws, and the oaks:
  - **Oaks:** `quercus_medium` and `quercus_small` (English oak, *Q. robur*, 329k inventory trees, and the other deciduous broad oaks; off the generic `oak_medium`); `quercus_palustris` (pin oak); `quercus_ilex` and `quercus_ilex_small` (holm oak and the other evergreen oaks, cork oak among them); `quercus_virginiana` (live oak and coast live oak, a crown about twice as wide as tall).
  - **Magnolia:** `magnolia_medium` (southern magnolia, evergreen) and `magnolia_small` (saucer and star magnolias, deciduous), off the generic `multistem`.
  - **Willows:** `salix_medium`, `salix_small` and `salix_babylonica` (weeping willow, whose curtains hang to about 5% of its height, with `"base": "trunk"` from 0.106.0).
  - **Cherries:** `prunus_serrulata` (Japanese flowering cherry) and `prunus_cerasifera` (cherry plum, purple crown), off `prunus_small`; **Japanese maple** `acer_palmatum`, off `acer_small`.

  Textures come from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). The library zip `trees-1.14.0.zip` is attached to the release.
- `taxa.json` 1.11.0: leaf habit for the evergreen oaks and the deciduous magnolias; Michelia → Magnolia; *Q. × warei* goes to the column form; 'Tortuosa' no longer counts as weeping; 58 more `species_fixes`.
- `docs/evidence/tree-library/batch9-contact.jpg`: the batch's 14 models.

## [0.108.0] — 2026-12-25

- Tree library 1.13.0, batch 8 of the genus models (hub #22, #47), the next trees by frequency across the city inventories, OSM and GBIF:
  - **Genus models** in a medium and a small size (one size group each, chosen by tree height): Abies (fir), Sequoia (coast redwood; giant sequoia uses it too), Grevillea (silky oak), Banksia, Syzygium (lilly pilly), Eugenia, Myrcia, Umbellularia (California bay), Erythrina (coral tree), Delonix (flame tree, which leaves the generic `raintree` model), Syringa (tree lilac), Sambucus (elder), Mangifera (mango) and Tecoma (yellow bells).
  - **Black pine** (`pinus_nigra`, `pinus_nigra_small`) and **blue spruce** (`picea_pungens`, a species model), with crown colours from `crown_palette` (0.104.0).

  Textures come from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Chosen by species input only. The library zip `trees-1.13.0.zip` is attached to the release.
- `taxa.json` 1.10.0: Eugenia, Erythrina, Mangifera and Myrcia join the genera; Tecomaria → Tecoma; 62 more `species_fixes`, among them the inventory "Eugenia" that are Syzygium and the current names *Acmena smithii* and *Waterhousea floribunda* → Syzygium.
- `scripts/phenology/build_profiles.py` writes version 1.1.0, so regenerating from the table reproduces `phenology_profiles.json` (impl's ginkgo colours, #139).
- `docs/evidence/tree-library/batch8-contact.jpg`: the batch's 31 models.

## [0.107.0] — 2026-12-24

- Water layer always loads, like the terrain (ADR 0015 amendment; water algorithm 11): far water tiles were dropped beyond about 2 km, leaving tile-shaped dark steps on wide rivers (Mamirauá, hub #24). Water products get new fingerprints.

## [0.106.0] — 2026-12-24

- Tree library: optional models.json key `base` for exported models; `"trunk"` keeps the trunk base as the origin and lays geometry below it on the ground, so weeping curtains can hang low without lifting the tree (m12, batch 9). No model uses it yet; no product change.

## [0.105.0] — 2026-12-24

- Tree library gallery: a model's own `crown_palette` and `crown_gain` now colour it, as in the products (blue spruce, yew).
- Tree library generators for eight new forms (hub #47): Norfolk Island pine and tropical almond (tiered whorls), banyan and mangrove (aerial and stilt roots), bamboo and cholla, coconut palm and frangipani; a procedural bamboo culm texture. Code only: m12 registers and builds them into the library later. Instanced products get new fingerprints once, because the generator files are part of them (ADR 0090).

## [0.104.0] — 2026-12-24

- Tree library: optional per-model `crown_palette` (`[{colour, weight}]`), drawn instead of the style's crown palette for a hue the style can't give (blue spruce, m12 batch 8). The vegetation fingerprint of species-drawing products now hashes every model's crown gain and palette (ADR 0111 amendment).

## [0.103.0] — 2026-12-24

- Tree library follow-up to batch 5 (#126): the stone-pine form draws the `pinus_pinea` models; a new `columnar_conifer` form (Italian and Leyland cypress, *Calocedrus*, *Libocedrus*) draws `cupressus_sempervirens`, while broadleaf fastigiate cultivars keep `columnar`, which now also draws the Lombardy poplar model `populus_nigra` (so *Populus nigra* 'Italica' reaches it, and so do the unquoted spellings "var. italica", "Italica" and "cv. Italica": `taxa.parse` now offers the word after the epithet to the cultivar rules only); Ginkgo's autumn colours are a uniform golden yellow (phenology profiles 1.1.0); yew crowns are 30% darker through a new model field `crown_gain` (taxa 1.9.0). Changes the trees where styles draw these taxa (Canterbury, eastern Ontario).

## [0.102.0] — 2026-12-24

- Tree library 1.12.0, batch 7 of the genus models (hub #22, #47; the owner's look: "5, 6 and 7 OK"), the next trees by frequency across the city inventories, OSM and GBIF:
  - **Genus models** in a medium and a small size (one size group each, chosen by tree height): Cercis (redbud), Melia (chinaberry), Citrus, Ligustrum (tree privet), Amelanchier (serviceberry), Castanea (sweet chestnut), Bauhinia, Brachychiton (kurrajong), Ostrya (hop-hornbeam), Catalpa, Arbutus (madrone, strawberry tree) and Pseudotsuga (Douglas fir), plus Scots pine (`pinus_sylvestris`, `pinus_sylvestris_small`).
  - **Species models** (no group, every height), where a genus has two forms: the weeping pepper tree (`schinus_medium`, *S. molle*, now off the generic `weeping` model) and Brazilian pepper (`schinus_small`); Turkish hazel (`corylus_medium`, a cone) and common hazel (`corylus_small`, a clump); the bottle tree (`brachychiton_rupestris`); and the broad black poplars and cottonwood (`populus_nigra_broad`). Bare *Populus nigra* now resolves to the broad form; the Lombardy column keeps its Lombardy names.
  - **After the owner's look:** smaller leaf cards on Catalpa and Arbutus, and shorter, slimmer main limbs on the weeping pepper tree (hub #47).

  Textures come from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). The Ostrya leaf is an 1812 Michaux plate that Commons marks "No known copyright restrictions" (Flickr Commons); it is recorded as public domain by age. Chosen by species input only. The library zip `trees-1.12.0.zip` is attached to the release.
- `taxa.json` 1.8.0: 54 more `species_fixes` (misspellings and synonyms in the 15 genera, plus *Citrus citrinus* → *Melaleuca citrina*).
- `docs/evidence/tree-library/batch7-contact.jpg`: the batch's 34 views, including autumn serviceberry and chestnut.

## [0.101.0] — 2026-12-24

- Tree library 1.11.0, batch 6 of the genus models (hub #22, #47; the owner's look: "5, 6 and 7 OK"), the next items by frequency across the city inventories, OSM and GBIF:
  - **Genus models** in a medium and a small size (one size group each, chosen by tree height): Ailanthus, Ilex (holly), Lagerstroemia (crape myrtle), Acacia, Albizia, Cornus (dogwood), Ficus (street figs), Morus (mulberry), Tsuga (hemlock), Thuja, Juniperus, Araucaria, Carya (hickory, pecan) and Melaleuca (paperbark; the small size also serves the bottlebrushes, *Callistemon*).
  - **Species models** (no group, every height): `acer_negundo` (box elder), `populus_nigra` (Lombardy poplar, chosen by its Lombardy names only) and `ficus_small` (common fig, chosen for *Ficus carica* only).

  Textures come from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Chosen by species input only. The library zip `trees-1.11.0.zip` is attached to the release.
- `taxa.json` 1.7.0: about 70 more `species_fixes` (misspellings, and synonyms such as *Acacia karroo* → *Vachellia*, *Thuja orientalis* → *Platycladus* and the bottlebrushes → *Melaleuca*).
- `docs/evidence/tree-library/batch6-contact.jpg`: the batch's views, including autumn dogwood and a winter Lombardy poplar.

## [0.100.0] — 2026-12-24

- Tree library 1.10.0, batch 5 of the genus models (hub #22, #47; the owner's look: "5, 6 and 7 OK"), ranked by frequency across the city inventories, OSM and GBIF:
  - **New Zealand natives:** tōtara (Podocarpus), kahikatea (Dacrycarpus), Pittosporum, lancewood (Pseudopanax; its small size is the juvenile), ribbonwood (Plagianthus), lacebark (Hoheria) and kōwhai (Sophora).
  - **Conifers:** macrocarpa (Cupressus), yew (Taxus) and Cedrus.
  - **Broadleaves:** sweetgum (Liquidambar), walnut (Juglans), tulip tree (Liriodendron), olive (Olea) and Ginkgo.
  - **Species models:** `cupressus_sempervirens` (Italian cypress, a column) and `pinus_pinea` with `pinus_pinea_small` (stone pine).

  Each genus is a medium and a small EZ-Tree model in one size group, with its own Wikimedia Commons leaf and bark textures (CC BY, CC0 or public domain; credited in `library.json`). Chosen by species input only.
- `taxa.json` 1.6.0: eight more `species_fixes` (impl's notes on #125); bare "Sophora" maps to kōwhai again.
- `docs/evidence/tree-library/batch5-contact.jpg`: the batch's 35 views, including autumn ginkgo and sweetgum.

## [0.99.0] — 2026-12-24

- Vegetation lattice without rows (ADR 0100 amendment; the owner, hub #24): the crown-fill and shrub lattice now has independent x and y jitter (SplitMix64) over the middle 70% of each cell, instead of tied jitters that put every filled tree on one of four diagonal lines per cell. Cell-seam duplicate trees are dropped and counted (`seam_duplicates_dropped`). Changes the trees at the Amazon sites (Tapajós: 50,555 → 50,439 trees); other sites are unchanged.

## [0.98.0] — 2026-12-24

- Mamirauá várzea site (ADR 0097; plan M14 item 5, the owner's option (a), hub #24): profile `br-mamiraua` and AOI `mamiraua-eba-1012`, about 8.7 km² on the north bank of the Rio Solimões around km 6–10 of INPE's EBA LiDAR transect 1012. It is built like Tapajós from Copernicus GLO-30, the Meta/WRI 1 m canopy height, Sentinel-2 (20MKB, 2024-08-18) and Overture, in region `br-utm20`. Two fixes it needed: an Overture record that spans the globe no longer reaches GEOS with infinite coordinates (its far parts are dropped in the region's projection), and a roadless AOI gets an empty transport layer, as an AOI without water already gets an empty water layer. The modelled terrain (algorithm 5) no longer takes GLO-30's flattened water as ground (it is the water surface, with a nominal bed 1 m below and modelled water returns at it): at Mamirauá the river had pulled the várzea floor down (ground under forest against the EBA LiDAR: −8.2 m before, −5.0 m after). `scripts/evaluate/mamiraua_lidar.py` measures it. Existing sites are unchanged.

## [0.97.0] — 2026-12-24

- Building style packs for every region of the survey (workstream I): 71 packs and 3,425 looks across New Zealand, Australia, Brazil, Canada, Switzerland, Germany, Spain, the United Kingdom, Luxembourg and the United States. Confidence is low for most: weights are judgement from the survey.
- National looks: `library/national/<iso3>.json` holds the looks used in more than one region of a country (321 in all). A pack takes one like a shared look, with `{"use": id, "weight": w}`, and may now also override `roof` (`materials`, `fallback_palette`, `eaves_m`). The 3,425 looks come from 1,126 definitions.
- Three wall materials: `timber_log`, `timber_shingle_wall`, `render_pebbledash`.
- Gallery preview, from the owner's look (hub #41, 2026-12-23 21:01 UTC): walls above the line where the roof slope begins are plain (no windows cut by a roof), the wall is carried up where wide eaves would cut the top windows, and the bay a front door stands in has no ground-floor window.
- Nothing in a build uses the library yet, so products are unchanged.

## [0.96.0] — 2026-12-24

- Building style library 0.2.0 (ADR 0115; workstream I): ten style packs with 446 looks, one region for each pilot country of the survey (Canterbury, New South Wales, South East and East England, Rhine-Ruhr, Swiss Mittelland, Luxembourg, Mediterranean Spain, Southeast Brazil, Ontario, US Midwest). Each class has five to seven looks (three to seven for towers), at the owner's request.
- Shared looks: `library/shared.json` holds 27 buildings that are the same in many countries (curtain-wall tower, precast office, steel portal shed and others). A pack takes one with `{"use": id, "weight": w}` and may override `typical` and `wall_palette`; 116 of the 446 looks are taken this way.
- Pack format additions, all optional: `typical.plan` (rect, L, T, U) and `typical.wing_m`, `porch`, `door.kind`, `door.width_m`, `door.height_m`; roof forms half_hip, gambrel, mansard and sawtooth; seven wall and five roof materials.
- Gallery preview: doors with frame, leaf, glass and step; porches, verandas, canopies, arcades and balconies; eaves overhang; non-rectangular plans; each look in two colours; a row view. `scripts/catalogue/building_gallery_shots.py --sheets` writes contact sheets (`docs/evidence/building-gallery/`).
- The owner looked at the contact sheets and approved the merge (hub #41, 2026-12-23 21:01 UTC). Nothing in a build uses the library yet, so products are unchanged.

## [0.95.0] — 2026-12-24

- ADR 0118 (workstream H): roof relief by normal maps was tried and is not adopted. It cost 1.3% to 3.0% of a product and changed nothing visible from street level. Documentation only; products are unchanged.

## [0.94.0] — 2026-12-24

- Building style library 0.1.0 (ADR 0115, step 1; workstream I): `buildings/library/` holds the material list (12 wall and 12 roof materials), the pack schema, a lock file, and the first style pack, `nzl-canterbury` (25 looks over 8 building classes, with `no_lidar` templates for 7 classes). House wall and roof shares follow the survey in `docs/reference/building-styles/`. Packs are CC BY 4.0 and ship no image files.
- `buildings/templates.py` (flat, shed, gable and hip template shapes) and `buildings/packs.py` (load and check packs; `python -m three_dgeo_tiles.buildings.packs --write-lock`).
- Building gallery: `scripts/catalogue/building_gallery.py` writes a static CesiumJS page (`viewer/building-gallery/`) with every look of a pack on a grid, a region switch and a 1.8 m figure. Walls are a plain preview until the facade renderer draws them. `docs/catalogue/building-gallery.md`; screenshots in `docs/evidence/building-gallery/`.
- The owner looked at the gallery and approved the merge (hub #41, 2026-12-23 17:01 UTC). Nothing in a build uses the library yet, so products are unchanged.

## [0.93.0] — 2026-12-23

- Species priors (ADR 0113): `3dgeo-tiles species-priors --aoi A --out F` writes the nearest open-inventory city's genus and species mix as a species-area file for `vegetation.species_areas`, and prints the config block with each source's licence and credit. The layers are kept apart: `inventory` (default; 74 cities, attribution-only licences; notable-tree and arboretum samples are left out) and `gbif` (CC0/CC BY occurrences, a weaker fallback). It is opt-in, so products are unchanged unless a config uses it.

## [0.92.0] — 2026-12-23

- Region `br-utm20` (ADR 0097): SIRGAS 2000 / UTM 20S with EGM2008 heights and its tiling grid `br-utm20s-q`, for the Mamirauá várzea site (plan M14). The EGM2008 separation is +2.26 m at the check point, the middle of INPE EBA transect 1012. Config only; no site uses it yet.

## [0.91.0] — 2026-12-23

- ADR 0097 amendment: the Tapajós site (TAP_A03) lies wholly outside the Floresta Nacional do Tapajós, 2.85 km from its boundary (ICMBio federal UC limits, December 2026; the FLONA was reduced by Lei 12.678 in 2012). Docs only; products are unchanged.

## [0.90.0] — 2026-12-23

- Memory: `surfaces.interior_samples` tests grid points as coordinates (`shapely.contains_xy`), one band of rows at a time. Before, it built a grid over the polygon's whole bounding box and one shapely Point for every node. On Franz Josef (100 km², ADR 0080), the water stage's peak RSS falls from 11.8 GB to 4.1 GB in the same time (1,034 s against 1,051 s). Output is unchanged: every water file is identical apart from the package version string. Part 2 of fitting 100 km² blocks in memory (backlog, hub #41).

## [0.89.0] — 2026-12-23

- Tree library 1.9.0, batch 4 of the genus models (hub #47; the owner's look: "1-4 OK"): Gleditsia, Crataegus, Alnus, Corymbia and Fagus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group, chosen by tree height, with its own leaf and bark texture from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Corymbia is evergreen. Chosen by species input only (`by_shape` false). The library zip `trees-1.9.0.zip` is attached to the release. With batches 1–4 the library has a medium and a small model for 20 genera.
- `taxa.json` 1.5.0: five pear misspellings move from `pyrus_medium`'s list to `species_fixes` (impl's note on #123). *Crataegus crus-galli* is listed again, now that hyphenated epithets parse (0.76.0).
- `docs/evidence/tree-library/batch4-contact.jpg`: the batch's ten models.

## [0.88.0] — 2026-12-23

- Building-style survey (workstream I, part 1): `docs/reference/building-styles/` with the method, ten pilot countries (NZL, AUS, USA, CAN, CHE, LUX, DEU, GBR, ESP, BRA; 71 regions, 497 region-and-class rows, 521 sources) and measured statistics from 12 of our own products. A first pass by desk research: no row has high confidence, and roof forms, colours and the non-residential classes are judgement almost everywhere. `scripts/catalogue/building_styles_join.py` joins and checks the tables; `scripts/catalogue/building_style_stats.py` reads the measured statistics from built products. No product changes.

## [0.87.0] — 2026-12-23

- Tree library 1.8.0, batch 3 of the genus models (hub #47; the owner's look: "1-4 OK"): Pyrus, Aesculus, Celtis, Robinia and Sorbus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group, chosen by tree height, with its own leaf and bark texture from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Chosen by species input only (`by_shape` false). The library zip `trees-1.8.0.zip` is attached to the release.
- `taxa.json` 1.4.0: the Pyrus genus form changes from `small_round` to `broad_round` (Callery pear is a 10–15 m tree); the pear names found in the inventories (Callery pear spellings and cultivars) are listed on the pear models; `species_fixes` gains three misspellings (Carpinus caroliana, Carpinus turczaninovii, Picea omorica), which leave the model lists.
- `docs/evidence/tree-library/batch3-contact.jpg`: the batch's ten models.

## [0.86.0] — 2026-12-23

- `docs/reference/landmark-policy.md`: a draft policy for the owner on replacing famous buildings with third-party 3D models (workstream I, part 3). It sets out the rights in a building and in a model of it (copyright term, freedom of panorama in 43 countries, heritage laws, trademarks, provenance) and the checks a model must pass. "Safe if the building is old" is half right. Not legal advice; documentation only.

## [0.85.0] — 2026-12-23

- Memory: `TerrainSampler` keeps at most 64 leaf meshes loaded (least recently used), not every mesh it has read. Each costs about 20 MB with its triangle finder. Heights are unchanged (byte-identical), so products and fingerprints are unchanged. On Franz Josef's 28 water features (1,640 leaf meshes), replaying the stage's terrain sampling peaked at 4.83 GB unbounded and 1.7–3.7 GB bounded. The water, transport, vegetation, furniture and barriers stages all use the sampler. This is part 1 of tiling the water stage for blocks over 100 km² (backlog, hub #41; ADR 0080).

## [0.84.0] — 2026-12-23

- ADR 0115: the format of regional building style packs (workstream I, agreed with the Phase 2 and workstream H agents). A library folder like the tree library's; per archetype three to five weighted "looks" (wall material and colours, windows, roof materials); values for sites without LiDAR; one opt-in style key, `building.pack`. Documentation only: nothing reads a pack yet, and the steps that change products each need the owner's approval.

## [0.83.0] — 2026-12-23

- Tree library 1.7.0, batch 2 of the genus models (hub #47; the owner's look: "1-4 OK"): Eucalyptus, Betula, Picea (a conifer with needle cards), Carpinus and Malus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group, chosen by tree height, with its own leaf and bark texture from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Chosen by species input only (`by_shape` false). The library zip `trees-1.7.0.zip` is attached to the release.
- Platanus × hispanica moves to `platanus_medium`; `platanus_small` lists no species and is drawn through its size group (0.82.0). `test_tables_are_consistent` counts a model reachable through its size group.
- `docs/evidence/tree-library/`: gallery screenshots of batches 1 and 2.

## [0.82.0] — 2026-12-23

- Tree library rule: a model in a size group may list no species of its own (a young form of one species, say). It is drawn for its group partners' names, chosen by height. This is for library batch 5 (hub #47).
- Taxon resolver: species synonyms (`species_fixes` in `taxa.json`, 1.3.0) are applied before any lookup. The first is *Sophora japonica* → *Styphnolobium japonicum*: European pagoda trees (18,674 in the priors) no longer take a kōwhai model listed under the bare genus *Sophora*.
- Tests: the pinned tree-output test uses only the built-in leaf and bark kinds, so library batches that add kinds no longer move its `library.json` hash.

## [0.81.0] — 2026-12-23

- Workstream I, regional building styles (ADR 0114; decision P2-35): a fourth agent, `styles`, surveys building styles by country and region, makes style packs and a building gallery, and writes the landmark policy. `docs/PHASE2-PLAN.md` gains section I, and CLAUDE.md the fourth agent's rows. Documentation only.

## [0.80.0] — 2026-12-23

- Tree library 1.6.0, batch 1 of the genus models (hub #47; the owner's look: "1-4 OK"): Acer, Platanus, Prunus, Tilia and Ulmus, each as a `<genus>_medium` and a `<genus>_small` EZ-Tree model in one size group, chosen by tree height, with its own leaf and bark texture from Wikimedia Commons (CC BY, CC0 or public domain; each credited in `library.json`). Chosen by species input only (`by_shape` false), so products without species input draw the same models as before. The library zip `trees-1.6.0.zip` is attached to the release.
- `scripts/spike_instancing/make_textures.py`: a `contrast` option for leaf textures, and a guard against an empty cutout.

## [0.79.0] — 2026-12-23

- Seasons: `docs/seasons.md` documents driving the season time slider from live weather (for EDDIE's `eddie_weather` module): the viewer hook `window.ThreeDGeoSeason.daySource`, which takes a day or `{day, peak, spring}`, and how to compute the dates from observations with the build's own rule (`phenology.peak_day`, `spring_day`). Weather stays outside the tiles. ADR 0092 updated: the hook is built in the viewer. Documentation only.

## [0.78.0] — 2026-12-23

- Species priors README, OpenStreetMap layer: corrected. All 429 geocoded cities were queried (404 have mapped trees within 5 km, 25 small towns have none). The 14 cities listed as failed in 0.74.0 had in fact succeeded on a later retry; stale failure markers had been counted. Documentation only.

## [0.77.0] — 2026-12-23

- Kerbs as a style option (workstream H, ADR 0112). No style file sets `road.kerb`, so default products are unchanged: on the fixture every stage fingerprint equals the release before.
  - With `road.kerb`, paved roads of the listed classes gain a raised strip just inside their edge (`transport/kerbs.py`). It is open at junctions, driveways, footpaths and the area boundary.
  - A kerb is geometry of its road: no new feature, tile, metadata field or extension. Plan §5.4 says so.
  - Measured at Porirua, Christchurch and Kaiapoi: 7 to 82 km of kerb, +0.7% to +1.2% product size, +1.1% to +4.1% frame time in software rendering, validator 0 errors and 0 warnings.

## [0.76.0] — 2026-12-23

- Taxon names: hyphenated species epithets (`Crataegus crus-galli`, `Arctostaphylos uva-ursi`) are read as epithets. Before, they fell back to the bare genus. This is for the tree library batches (hub #47).

## [0.75.0] — 2026-12-23

- Furniture layer as a style option (workstream H, ADR 0112, decision P2-32). **Plan §5.3 and §5.5 are amended.** No style file has the new `furniture` section, so products are unchanged: on the fixture every stage fingerprint equals main's.
  - `furniture` stage and layer: mapped street furniture (Overture `base/infrastructure` points: lamps, power poles, benches, bollards, bins, bus stops) and lamps placed by rule along streets with none mapped, as instances of the furniture library's models (`EXT_mesh_gpu_instancing`).
  - Each object's `reconstruction_method` starts with `mapped` or `rule`. The metadata schema is unchanged.
  - Runner: a stage may name `optional_upstream` stages, which enter its fingerprint only when they wrote a tileset. The tiles stage lists furniture that way.
  - `layout.at_grade_parts`: a public wrapper, no behaviour change.
  - Measured at Porirua, Christchurch and Kaiapoi: 182 to 1,130 objects, the layer +0.6% to +2.7% of the product, frame time −0.7% to +4.7% in software rendering (`docs/evidence/street-realism/furniture/`).

## [0.74.0] — 2026-12-23

- Species priors, OpenStreetMap layer (`docs/reference/species-priors/osm/`, ODbL 1.0, © OpenStreetMap contributors): the run is complete. It covers 404 of the 429 geocoded cities (was 220), with 2,553,096 `natural=tree` trees, 577,908 identified to genus; 227 cities have any, 36 have 1,000 or more. 14 cities failed after retries and 11 were not reached. Still a separate ODbL table, never merged into the CC BY tables. Documentation only; products are unchanged.

## [0.73.0] — 2026-12-23

- Tapajós comparison (P2-22 item 4, M14): `scripts/evaluate/tapajos_lidar.py` measures the no-LiDAR TAP_A03 build against the 2018 airborne LiDAR (ORNL DAAC) and GEDI L2A. The modelled ground is about 8 m high, and the canopy about 6 m low under forest. The results are in the ADR 0097 amendment. Reported, not gated.

## [0.72.0] — 2026-12-23

- `doctor` reports whether `EARTHDATA_TOKEN` is set (the name only, never the value; P2-21), with the other source keys. `EARTHDATA_TOKEN` is a known secret name, so it is redacted from logs.

## [0.71.0] — 2026-12-23

- Tree library gallery (step 3 of the vegetation library work, hub #47; `docs/catalogue/vegetation-gallery.md`): `scripts/catalogue/library_gallery.py` turns a built library into a static CesiumJS page (`viewer/gallery/`) with every model on a grid. It has a grouping switch (region → genus, family → genus), a model list that flies to each model, leaf-on, leaf-off and autumn toggles, a near/mid-twin toggle, a 1.8 m figure and a pole banded every metre beside each model, and a panel with each model's catalogue record, triangles, licence and texture credits. The trees are written with the products' own instancing code (`vegetation/gallery.py`), so they look as they do in products. New models appear with no code change. The page is static and can go on any static host. Products are unchanged.

## [0.70.0] — 2026-12-23

- Tree library: a `group` in `models.json` puts the sizes of one genus together. A tree whose taxon names one of them may be drawn as any of them, chosen by the tree's height (`taxa.size_groups`, ADR 0111), so a 6 m plane tree gets the small model. Models without a group are unchanged.

## [0.69.0] — 2026-12-22

- Tree library: leaf and bark kinds named only in `models.json` get their materials and generated fallback textures without code (`instancing.data_kinds`, ADR 0111), for the model batches. Library 1.5.0 is unchanged (rebuilt: 60 files, 0 errors against `library.lock`).

## [0.68.0] — 2026-12-23

- Tree library catalogue: `vegetation/library/catalogue.json` now has an entry for each of the 38 models in library 1.5.0 (ADR 0111). Each entry gives the genus, species, family (GBIF Backbone), crown form, size, regions, seasons, source and recipe with seed, licence (CC BY 4.0 for generated models, MIT for EZ-Tree, CC0 for the Poly Haven jacaranda), textures, references and `added_in` (1.0.0–1.4.0). The snag and the stump have no genus (state models). `scripts/library_build.py` rebuilds 1.5.0 with 0 errors against `library.lock`, so the models are unchanged. Budget warnings remain for models made before 1.5.0, which are not enforced: jacaranda (26,471 triangles), creosote, mesquite, palo verde, multi-stem and weeping. The gallery and the model batches read this catalogue.

## [0.67.0] — 2026-12-22

- Tree library 1.5.0: models and textures made by this project's generators are licensed CC BY 4.0 (credit "3DGeo-Tiles tree library"), as the owner decided on hub #47 (ADR 0111). The model bytes are unchanged and `library.lock` is refreshed. Products with instanced trees rebuild their vegetation once, for the new library version.

## [0.66.0] — 2026-12-23

- Catalogue: vegetation model coverage (`docs/catalogue/vegetation-coverage.md`, the full table in `vegetation-coverage.csv`), the first step of the vegetation model library work (owner decisions, hub #47). For each of the 803 genera in the open species priors (8,796,918 genus-identified inventory trees in 77 cities), it gives the share of trees, the number of cities, the regions where the genus is common, the GBIF Backbone family, and how the library draws it: its own model (32 genera, 22.8% of trees), a stand-in through its crown form (269 genera, 76.4%), a form with no archetype (2) or unmapped (500 genera, 0.8%). Families are cached in `vegetation-genus-family.csv` (GBIF Backbone Taxonomy, CC BY 4.0). Regenerate with `scripts/catalogue/vegetation_coverage.py` (reads `vegetation/library/models.json` and `taxa.json`). Docs only; products are unchanged.

## [0.65.0] — 2026-12-23

- Furniture library 0.1.0 (workstream H, ADR 0112, decision P2-32 answered A): eight street-furniture models generated in code (`furniture/models.py`) and their folder `furniture/library/` (version, models, catalogue, lock, licence). The built models are CC BY 4.0. No stage reads them yet, so products are unchanged.

## [0.64.0] — 2026-12-23

- Tree-instancing code: two optional parameters, so that another model library can use it (workstream H, ADR 0112; agreed with the Phase 2 agent). Tree output is byte-identical, pinned by a test.
  - `instanced_glb(..., materials=None)`: a materials table in place of the trees'. An entry with no texture gets a flat colour, and its parts are written without `TEXCOORD_0`.
  - `write_library` and `store_library(..., library_id=None)`: a library with its own id, only the textures it is given, and no tree-only fields in `library.json`.

## [0.63.0] — 2026-12-23

- ADR 0112 (proposed): street furniture as an instanced layer, off unless the style asks, and kerbs (workstream H, milestone H2). Documentation only; decision P2-32 is open.

## [0.62.0] — 2026-12-22

- The tree library (`trees` 1.4.0) has its own folder, `vegetation/library/` (ADR 0111). It holds `VERSION`, `models.json` and `taxa.json` (moved, unchanged), a new `catalogue.json` and `library.lock` (sha256 of every built file; a unit test rebuilds the generated models against it), README, CHANGELOG and licence notes. Triangle budgets per model size are set. No output changes.

## [0.61.0] — 2026-12-23

- Ground and road detail as style options (workstream H, ADR 0110, decision P2-30). **Plan §5.4 is amended.** No style file sets the new keys, so products are unchanged.
  - `ground.detail`: the terrain is written lit, with a small generated normal map that repeats (`KHR_texture_transform`), level normals, tangents, and a self-lit share (`emissiveFactor` and the base-colour texture as `emissiveTexture`) that keeps the tone of unlit terrain.
  - `road.detail`: paved roads get a repeating normal map and grey speckle, on a material named with the suffix `-detail`.
  - glTF writer: `MaterialSpec.self_lit` (opt-in; output is byte-identical without it).
  - The terrain and transport fingerprints include the detail and contact-shadow code versions only where a style switches them on.
  - Measured with these and contact shadows on, at Porirua, Christchurch and Kaiapoi: product size +1.6% to +4.8%, frame time +3.4% to +8.0% in software rendering (`docs/evidence/street-realism/`).

## [0.60.0] — 2026-12-23

- Ground: contact shadows can be baked into the generated terrain texture (workstream H, ADR 0110). The new style key `ground.contact_shadow` (`strength`, optional `radii_m` and `min_height_m`) darkens the ground at the foot of walls and under tree crowns, from the surface model's height above the ground. No style file sets it, so products are unchanged. Measured with strength 0.4 at Porirua, Christchurch and Kaiapoi: product size −0.3% to +1.3%, frame time 0% to +2.2% (`docs/evidence/street-realism/`). ADR 0110 also records the owner's approval of P2-30 (lit terrain with a tiling normal map as a style option; not built yet).

## [0.59.0] — 2026-12-23

- glTF writer: opt-in normal and occlusion texture slots on materials (`TextureSlot`: UV set 0 or 1, an optional `KHR_texture_transform` scale, strength), a second UV set (`TEXCOORD_1`) and tangents (`TANGENT`) on primitives (workstream H, ADR 0109). No stage uses them yet: default output is byte-identical (pinned by SHA-256 in the writer tests), and products are unchanged.

## [0.58.0] — 2026-12-23

- Workstream H, street-level realism, starts (ADR 0109; approved by the owner, P2-29): the plan entry (`docs/PHASE2-PLAN.md` section H), three agents in CLAUDE.md, and an evidence harness. `scripts/evaluate/street_views.py` renders fixed ground-level views at Porirua, Christchurch (a 500 m sub-area, `aois/christchurch-square.geojson`) and Kaiapoi, at 1.7 m and 20 m eye height with the fixed sun; the "before" set at 0.56.0 is in `docs/evidence/street-realism/`. Docs and tests only: products are unchanged.

## [0.57.0] — 2026-12-22

- The 3DCityDB round-trip check (`scripts/citydb_roundtrip.sh`) now removes its container's anonymous volume when it cleans up (`docker rm -fv`). Before, each run left a PostgreSQL data volume behind: 12 of them, about 17 GB, by 22 December.

## [0.56.0] — 2026-12-22

- Tapajós (TAP_A03), the first no-LiDAR site (M14 items 1–2): region br-utm21, Copernicus GLO-30 terrain, the Meta/WRI canopy heights, Sentinel-2 colour, Overture/OSM; regrowth patch outlines smoothed (ADR 0106) and drawn as instanced shrubs up close (ADR 0107); `height_source: model` for heights measured on modelled sources, metadata schema 1.4.0 / seasonal 1.5.0 (P2-23, ADR 0108).

## [0.55.0] — 2026-12-22

- Species priors, OpenStreetMap layer (ODbL): 220 of 429 cities (was 37), 520,028 trees identified to genus, 144 cities with any and 27 with 1,000 or more (`docs/reference/species-priors/osm/`). Docs and data only.

## [0.54.0] — 2026-12-22

- EDDIE plugin kept in step with the pipeline: the plugin images rebuilt from 0.53.0, and the plugin's fixture seed script sets region `nz` (the core has no default region since ADR 0079), which the live EDDIE test needs. Plugin tests 45 passed in the rebuilt image; live EDDIE test 9/9 (fixture build on the EDDIE worker in 30 s, QA pass, validator 0 errors). Test-only change.

## [0.53.0] — 2026-12-22

- EDDIE plugin: restricted licences (ADR 0105, after #84). `accept_licences` is accepted in `POST /3dgeo-tiles/jobs` and as an optional repeatable WPS input (up to 16 licence IDs) and passed to the core, which refuses a build needing a licence not accepted ("licence not accepted: ..."). The Terria catalogue item of a restricted product shows the `output_licence` notice and a Licence entry; the job result carries `output_licence` unchanged. Products without a restricted licence are unchanged.

## [0.52.0] — 2026-12-22

- Licence gate (ADR 0105, P2-27): a source or user file with a non-commercial, share-alike (other than ODbL) or no-derivatives licence stops the build until the user accepts it (typed on a terminal, `--accept-licence <id>`, or `accept_licences` in a service request). An accepted product carries `output_licence` in attribution.json, manifest.json, QA, the build result and the viewer's attribution panel, and an Output licence section in ATTRIBUTION.md; QA blocks an unmarked restricted source. Descriptors may declare `licence_terms` for free-text licences. GUTI add-in (`scripts/guti_species_areas.py`, CC BY-NC 4.0, off by default): a species-area file for an AOI from its GUTI city. Existing products are unchanged.

## [0.51.0] — 2026-12-22

- Roof tone no longer turns white roofs yellow (owner, hub #32). The roof tone (HLS lightness × 0.6, saturation × 1.2) kept the high HLS saturation of near-white roofs while darkening them, so white roofs rendered khaki, yellow or lime (North City, Porirua: ortho (245, 242, 234) → #bfa560). The toned chroma is now capped at the measured chroma × saturation; it binds only above HLS lightness 0.625, so darker roofs are unchanged. Roofs whose colour changes (observed in the ortho; textured official roofs are not toned): Auckland 18,732, Christchurch 6,915, Kaiapoi 2,641, Tucson 2,244, Luxembourg 60 (of its non-official roofs), Catalina Foothills 1,019, Porirua 877, Franz Josef 315, Ottawa 210, Burlington 184, Northland rural 129, Zurich 112. Products change at every site.

## [0.50.0] — 2026-12-22

- Species priors: a stable city key. `shares_by_city.csv` is keyed by `city_slug`; `city_sources.csv` is the city table (`city_slug, city, country, lat, lon`, sources and licences, `centre_source`), so a reader can pick the nearest city to an AOI without matching names. Centres from the GBIF city list or GeoNames cities500 (CC BY 4.0); council areas use a named representative town. Docs and data only.

## [0.49.0] — 2026-12-22

- Open urban-tree species priors (owner, hub #22; docs and data only): `docs/reference/species-priors/`, genus and species shares per city from 82 open city tree inventories (8.80 M trees, 17 countries; CC0, CC BY, public domain and attribution-only government licences, each checked on the publisher's page and credited in ATTRIBUTION.md), a registry of all 244 datasets checked with the reason for each decision, and separate GBIF (derived dataset DOI 10.15468/dd.m3dvkv), OpenStreetMap (ODbL) and TreeGOER/CHELSA layers. GUTI was used only to find sources; no GUTI data is included. No code or product change.

## [0.48.0] — 2026-12-22

- Deciduous or evergreen from Copernicus land cover and user species areas (ADR 0104, P2-25). Each tree's leaf habit comes from its species, else a user species area (a GeoJSON of polygons with species weights or a deciduous share, `vegetation.species_areas`, credited as a source), else the CGLS forest type for trees of its leaf type, else the style. QA counts each source. Tree fuchsia (*Fuchsia excorticata*) is now deciduous (`tree_taxa.json` 1.1.0).

## [0.47.0] — 2026-12-22

- Seasons for the far trees (ADR 0095; owner, hub #24): in a seasonal product every merged vegetation vertex (merged trees and the mid-canopy L1/L2 surfaces) carries a season code, the same code as the tree's instanced model, so the far canopy colours, thins and goes bare with the close-up trees, and colour and phase match across the switch. The per-vertex set points to a small phenology property table (schema 1.3.0, seasonal tiles only), because CesiumJS 1.148 does not load a per-vertex feature-ID set without one once a custom shader is set. Softer autumn colours: the instanced leaves take the style's tree roughness, and tree.season.autumn_value scales the autumn tones in the viewer (URL autumn=); eastern-ontario 0.2.0 sets roughness 1.0 and autumn_value 0.7. Products without seasons are unchanged.

## [0.46.0] — 2026-12-22

- Vegetation detail distance (ADR 0101): individual trees out to about 1 km. The setting is `vegetation.instancing.detail_distance_m` (default 1000). From 150 m there is a mid-range form: each tree as a low-poly twin of 16–58 triangles in the same place, size and colour. Detailed crowns are brightened to match. Frame rate stays at about 60 fps at 300 m, 700 m and 1.2 km in Ottawa and Tapajós.

## [0.45.0] — 2026-12-21

- Car-park bays on curves never overlap (owner, hub #32). A mapped one-bay `parking_space` whose drawn rectangle overlaps a neighbour's by more than 2 cm is drawn as a rectangle of its narrowest mapped width, anchored on the inner curve and clipped to the mapped polygon: neighbours meet on the inner curve and leave triangular gaps on the outer side. Straight rows and angled (parallelogram) bays are unchanged. Products change only where mapped bays overlapped: Auckland 1,197 of 5,658 mapped bays, Porirua 440 of 5,257, Tucson 49 of 596, Christchurch 38 of 493, Zurich 5 of 57; no other site.

## [0.44.0] — 2026-12-21

- Porirua as a standard test site (owner, hub #32): aois/porirua.geojson, the source profile nz-porirua and four Porirua source descriptors (Porirua 2023 LiDAR from OpenTopography, the LINZ 2023 1 m DEM and DSM, the 2025 0.075 m urban imagery; CC BY 4.0, anonymous), viewpoints, and a worked example in ADD-A-LOCATION. Default build: QA pass, validator 0 errors, 88 MB; with detailed vegetation, 131 MB. Roadmap: an "Install generalisation" line under the Phase 2 plan's continuing milestones. No change to other products.

## [0.43.0] — 2026-12-21

- `build --season time-slider` (ADR 0103): the season slider from one switch. It turns on the detailed trees, sets the style's season mode, and finds the site's monthly temperatures, using the first that exists: the profile, a cache, a bundled ERA5 table of the test sites, one Open-Meteo fetch (cached), or latitude. The viewer's hint and `docs/seasons.md` name the switch.

## [0.39.0] — 2026-12-21

- Hedges as foliage (ADR 0102): cut-out fine-leaved cards over an inset box core, so up close a hedge reads as a leafy mass, not a green wall (`barriers.hedge_cards`, on by default; barriers algorithm 5). The measuring harness can aim at hedges (`--hedges`).

## [0.35.1] — 2026-12-21

- Viewer: a product without seasonal data shows the Season panel disabled, with a one-line hint on how to build with it (the owner on hub #32); docs/seasons.md, how to build a product with the seasons time slider.

## [0.35.0] — 2026-12-21

- **The first Amazon model batch (ADR 0096):** 17 generated tree models in 8 forms (canopy fillers under 600 triangles; the Brazil nut alive, dying and dead; the umbrella emergent with buttress fins; *Euterpe*, *Oenocarpus*, *Attalea*, babaçu, açaí and buriti palms; *Cecropia*; snag and stump), chosen by species or by the new `state` field only, so existing products keep their trees. Tree library 1.4.0.

## [0.33.0] — 2026-12-21

- Autumn spike, second site (ADR 0094): Burlington, Vermont, New North End (3.5 km²), and a new region, us-utm18 (NAD83(2011) / UTM 18N, NAVD88 heights through GEOID18). Sources, all public domain and without keys: USGS 3DEP LiDAR VT_Statewide_1_A23 (QL1, April 2023, EPT on AWS), the 3DEP 1 m DEM and NAIP 2023 (0.3 m, RGBN). ERA5 1991-2020 normals in the profile: peak colour 14 Oct, leaf-out 12 May. Built with the eastern-ontario style. Acquire: a re-run after an interrupted first acquire reuses complete files instead of downloading them again.

## [0.32.0] — 2026-12-21

- Autumn spike, main site (ADR 0093): Ottawa, Rockcliffe Park and New Edinburgh (3.9 km²), the first Canadian site. A new region, ca-utm18 (NAD83(CSRS) / UTM 18N, CGVD2013 heights through the CGG2013 grid). Sources, all without keys: City of Ottawa LiDAR on NRCan CanElevation (http_bulk_tiles now reads national indexes: index_crs, filter, suffix), NRCan HRDEM 1 m DTM and DSM through a new cog_window adapter, and Ontario DRAPE 2024 16 cm imagery through a new arcgis_image adapter. Prepare warps a DEM in another map projection with its own CRS and nodata (existing sites unchanged). A new style, eastern-ontario 0.1.0: species weights from the City of Ottawa inventory (303,049 trees; species_weights.py keeps species whose autumn colour differs from their genus's) and the seasons time slider. Six viewpoints. Build: QA pass, validator 0/0, 23,682 trees, 15,929 coded for autumn, peak 11 October.

## [0.31.0] — 2026-12-21

- Autumn phenology and the seasons time slider (ADR 0092, a spike; opt-in): a new style mode, tree.season.mode time_slider, writes one seasonal tileset whose instanced detail trees the viewer colours and thins by date. Site dates from ERA5 1991-2020 monthly normals (vegetation.phenology; a temperature-threshold rule that depends on latitude, with a latitude-only fallback), 32 genus profiles as data (phenology_profiles.json 1.0.0), and a per-tree jitter. Leaves and bark are separate instanced nodes; a second feature-ID set (_FEATURE_ID_1, label phenology) carries each tree's code, and the vegetation layer's extras.phenology carries the site and profiles. Viewer: a Season panel (slider, follow clock), season=MM-DD|clock|off, peak= and spring= overrides, and a hook for a future weather-driven view. Christchurch: peak 1 May, bare by late June, 44,247 trees coded; validator 0/0; GPU cost about 6% (median 78.3 against 83.1 fps). Other products are unchanged. Vegetation algorithm 18.

## [0.30.0] — 2026-12-21

- Deciduous in every season (follow-up to ADR 0091 §1): a tree's deciduousness is drawn in every season, so its detail model is the same leaf-on and leaf-off and only its leaves change (Christchurch: 0 of 68,001 trees change model, against 10,340 before). Where a taxon is drawn from the style's species weights, its leaf habit (`tree_taxa.json` D/E) decides: oaks, maples, planes and birches are bare in a leaf-off build; pittosporum and eucalyptus never are. Leaf-off builds without species weights are unchanged. Vegetation algorithm 17. Catalogue: Christchurch detail views from a build with species weights; seasons pairs from the new builds.

## [0.29.1] — 2026-12-21

- Documentation: a data availability reference, docs/reference/, to serve as a reference and to invite corrections through GitHub issues. Country data availability (countries.md): routes, LiDAR, imagery, 3D buildings and licences for 87 countries and territories, one page per country, and the global fallback datasets. 3D building reference (3d-buildings.md, 3d-buildings-landmarks.md): 88 existing 3D building datasets and 396 landmark models, with licences and whether derived 3D Tiles may be published. Metadata only (CSV files in docs/reference/data/); checked on 19–20 December 2026 and not yet verified by a person. Linked from the README and the buildings catalogue. No code or product change.

## [0.29.0] — 2026-12-21

- Species input, step 2 (ADR 0091): style species weights. A style's tree.species_weights (genus or species → weight) draws a taxon per tree within its archetype, from its own seeded stream, and the detail model is chosen among that taxon's models; style_choices.taxon_drawn records the draw. canterbury 0.15.0 carries Christchurch City Council tree counts and sonoran 0.2.0 City of Tempe counts (scripts/evaluate/species_weights.py). In Tucson, cabbage trees and pōhutukawa disappear and feather palms appear; in Christchurch, pōhutukawa falls from 11.9% to 0.5% of trees. Vegetation algorithm 16.

## [0.28.0] — 2026-12-21

- Species input for detail trees, step 1 (ADR 0091, a plan in three steps): a taxon resolver, vegetation/taxa.py with tree_taxa.json 1.0.0, that turns a recorded tree name into a crown form, archetype and model (species → form → model), from data only; built from the M12 tree scan, plus 13 subtropical genera. A coverage report on five open inventories (docs/assessments/taxa-coverage.md). Silver birch is no longer listed as weeping. No product change.

## [0.27.0] — 2026-12-21

- Instanced detail trees: the approved model batch (ADR 0090), still opt-in. EZ-Tree presets for a pōhutukawa spreading dome, a small multi-stem tree, a weeping tree and a rain tree umbrella; one palm generator (fan, feather, crownshaft) and a tree fern in code. tree_models.json entries may say "by_shape": false (weeping, rain tree, crownshaft palm, tree fern): in the library, chosen only by species input later. Palms are now instanced. Fixes: frond leaflets that vanished in small mip levels (tested); the tree-library fingerprint now includes the generator code. Tree library 1.3.0. The vegetation catalogue shows every new model (species-only ones from showcase builds).

## [0.26.0] — 2026-12-20

- Instanced detail trees, phase 1 part A3 (ADR 0089), still opt-in: desert plants for Tucson as detail models (a generated saguaro with ribs and arms, prickly pear and ocotillo; palo verde, mesquite and creosote from EZ-Tree with committed presets; the saguaro is never stretched to the CHM crown); photo textures from anywhere (saguaro skin, prickly pear pad, mesquite bark and leaflets, oak, aspen and ash leaves; CC0, CC BY or public domain, credited in each product's attribution); one leaf texture per broadleaf model; denser fine leaves. Tree library 1.2.0. The vegetation catalogue shows the new models and textures.

## [0.25.0] — 2026-12-20

- Instanced detail trees, phase 1 part A2 (ADR 0088), still opt-in: a mature Monterey pine beside the narrow one; photo textures from NZ open images (pine needles from an Auckland Museum herbarium scan; pine, tī kōuka and broadleaf bark; CC BY 4.0 or public domain), credited in each product's ATTRIBUTION.md; detail models as data (vegetation/tree_models.json: shapes, species, leaf and bark kinds, optional height range); tī kōuka rebuilt (branching trunk, rounded tufts, dead-leaf skirt); tree library 1.1.0. Fix: with instancing on, the vegetation fingerprint now includes the tree library's inputs, so a new library no longer reuses old detail tiles. Vegetation catalogue: textures, seasons (each deciduous model shown as one tree drawn bare, from the same camera in the leaf-on and leaf-off builds; `catalogue_renders.py --where`).

## [0.24.1] — 2026-12-20

- Buildings catalogue (`docs/catalogue/buildings.md`, index `docs/catalogue/README.md`). It lists everything the buildings layer can contain, each entry with an example render and links to METHODS and the ADRs:
  - reconstruction levels and their shares at ten products;
  - roof forms, from roofer's attributes;
  - facade groups, archetypes, wall fitting and the Sonoran set;
  - measured and generated colours;
  - official buildings (Luxembourg against reconstructed, Zurich);
  - limits.
- The index also links the vegetation catalogue and says how to keep the catalogues current as new sites are built.
- New scripts:
  - `scripts/catalogue/render_buildings.py`, fixed-camera renders, reusing the E3 renderer (ADR 0085);
  - `scripts/catalogue/building_stats.py`, the share tables.
- Documentation only; products are unchanged.

## [0.24.0] — 2026-12-20

- Instanced detail trees, phase 1 part A1 (ADR 0086; still opt-in). A versioned tree library (`trees` 1.0.0, sha256 per file, written once), bundled in the product or shared beside the products (`libraries` in the manifest, `/libraries/` in `serve`); per-tree tint from the style palette on neutral leaf textures, seasonal palettes and leaf-off included; models chosen by crown shape; at most 2 M triangles per detail tile (quarter splits); every L3 cell (`cells: []`). Archetypes without a model (mangrove, palm, arid forms) stay merged in detail tiles. `style_choices.detail_model` records the model drawn. Vegetation algorithm version 15. New vegetation catalogue `docs/catalogue/vegetation.md` with renders (`scripts/evaluate/catalogue_renders.py`, `vegetation_catalogue.py`).

## [0.23.0] — 2026-12-20

- 3D Tiles 2.0 readiness (ADR 0087; hub #20). Output stays 3D Tiles 1.1, now the setting `tiles.version` (default "1.1", only 1.1 accepted; fingerprinted by every stage that writes a tileset when not the default, so default products and IDs are unchanged). Input guard for official 3D Tiles: tileset `asset.version` 1.0 or 1.1 only; a 2.0 tileset, a glTF entry document, implicit tiling, or a leaf of a type not read (`.gltf`, `.pnts`, ...) is a clear `CoverageError` instead of a silent gap; 1.1 multiple `contents` and URIs with query strings are now read. GLB container version must be 2 (a 64-bit glTF 2.1 GLB fails clearly). Tests and scripts read the version from the code instead of a hard-coded "1.1".

## [0.22.1] — 2026-12-19

- P2-R3 evidence (`docs/evidence/p2-r3/`): default against regional style for Kaiapoi, Christchurch, Zurich, Luxembourg and Tucson with E1–E3. Fixed: the E3 summary counted missing fallback reasons and unstyled official buildings as fallbacks; `render_compare.py --report-only` recomputes the summaries without rendering.

## [0.22.0] — 2026-12-20

- Instanced detail trees, phase 0 spike (ADR 0082, accepted): opt-in `vegetation.instancing` splits listed L3 vegetation cells into 128 m detail tiles of `EXT_mesh_gpu_instancing` trees (EZ-Tree, a CC0 Poly Haven jacaranda, a generated cabbage tree) from a shared library. QA reads GLBs with external buffers. Measurement scripts for headless Chromium and for Windows Edge on the GPU. Default products are unchanged. Phase 2 plan: the instancing phase 1 and own-flown-data (deferred) roadmap entries.

## [0.21.0] — 2026-12-19

- Render comparisons per context (ADR 0085, plan E3): `scripts/evaluate/render_compare.py` renders two products from the same per-context cameras under the viewer's fixed sun, writes a contact sheet per context, and reports per-context style variants, fallbacks, product size and build time (`stylecal.review`).

## [0.20.0] — 2026-12-19

- Structural distributions by context (ADR 0084, plan E2): new `3dgeo-tiles evaluate-structure` compares context-conditioned and generic distributions of observed building and tree attributes with held-out blocks (Wasserstein and Jensen-Shannon distances, block-bootstrap intervals, sparse contexts as `unknown`, unobserved attributes listed and not scored).

## [0.19.0] — 2026-12-19

- Calibration v2 (ADR 0083, plan E1): `style-calibrate` splits calibration and held-out samples by spatial block (street block, else context cell, else 250 m grid), reports held-out ΔE per context with block-bootstrap 95% intervals, pools sparse contexts as `unknown`, and scores a context-fitted palette alongside. The colour sampler bounds its windows (4 M pixels per feature, 100 m per road), which takes Christchurch from about 20 GB to 2.8 GB.

## [0.18.0] — 2026-12-19

- Seasonal tree palette (ADR 0081, plan D3): opt-in `tree.season` draws deciduous trees leaf-off by the imagery's capture date (calendar by hemisphere) or by a fixed mode; Canterbury 0.14.0 opts in. Sentinel-2 greenness tested and rejected (`scripts/spike_season_s2.py`).

## [0.17.0] — 2026-12-19

- Franz Josef 10 × 10 km scale test for national planning (ADR 0080): new AOI `aois/franz-josef.geojson`, profile `nz-franz-josef`, West Coast descriptors, and viewpoints. `http_bulk_tiles` gains `url_field` for tiles in sub-folders. The QA report no longer counts the canopy twice: it gives the leaf patch area and the canopy-surface area per level. Measured: 45.5 s/km², 31.8 MB/km² of product, peak RSS 14.0 GB.

## [0.16.0] — 2026-12-19

- No silent NZ default (ADR 0079): every source profile names its `region:` (a profile without one is refused), `crs.region()` has no default, `fetch-geoid --region` is required, and `acquire`/`build` require `--aoi` and `--profile` (`build --request` is unchanged). New `--aoi-id` on `acquire`, `sources`, `build`, `analyze-context` and `style-calibrate` names an AOI's work and product folders. New guide `docs/ADD-A-LOCATION.md`. Old NZ locks without `region` still build (read as `nz`, with a warning). No tile output changes.

## [0.15.0] — 2026-12-19

- Facades fitted to the walls (ADR 0078, plan C3): on the near-LOD textured tiles, every wall face holds whole bays, every building whole storeys to its eaves, and party walls (shared with another footprint) have no openings. New module `buildings/walls.py`, config `buildings.walls`. Only wall texture coordinates change. Buildings stage algorithm version 26.

## [0.14.0] — 2026-12-19

- Facade groups from the archetype, opt-in per style (ADR 0077, the C2 follow-up): `building.facade_group_from_archetype` (`map` and `min_confidence`) gives buildings without a mapped class (group `other`) the facade group of their archetype. Enabled in the Swiss (0.4.0) and Canterbury (0.13.0) styles; the default style is unchanged. The roof-pattern section now matches context rules on the archetype too. Buildings stage algorithm version 25.

## [0.13.0] — 2026-12-18

- The Swiss building register (GWR) as archetype evidence (ADR 0076, plan C4): new `http_file` adapter and `building_register` role; source `bfs.gwr_zh` (optional) in the `ch-zurich` profile. The register's class ranks first (evidence `register`, 0.95), its storeys replace the height-derived floors, and each building records `register_egid`, `register_class`, `register_storeys`, `built_period` and `built_year`. Buildings stage algorithm version 24.

## [0.12.0] — 2026-12-18

- Building archetypes (Phase 2 C2, part 1; ADR 0075). Every building gets one of eleven archetypes (detached or attached house, apartment block, shop/office low-rise, commercial mid-rise, tower, industrial shed, farm building, civic, outbuilding, unknown) from its mapped class, the land use under it, its context label and its form (area, LiDAR height, floors, shared walls), with a confidence and the evidence used, recorded in `style_choices`. Building `context_rules` can match on `when.archetype`. Colours are unchanged. Products change: buildings is algorithm version 23; parameters in `buildings.archetypes`.

## [0.11.0] — 2026-12-18

- Context-conditioned tree styles (Phase 2 D1, part 2; ADR 0074). A style's optional `tree.context_rules` select archetype weights, crown palettes and shape rules by vegetation context and context label; the merged section is validated and the rule is recorded as `context_rule` (counted in `vegetation_qa.json`). Styles without rules are unchanged. The Canterbury profile (0.12.0) gets the first rule, `shelterbelt-conifers`: Kaiapoi's 343 shelterbelt trees become conifers and columnar trees. Products change: vegetation is algorithm version 13, and Canterbury's new version redraws its features.

## [0.10.0] — 2026-12-18

- Vegetation contexts (Phase 2 D1, part 1; ADR 0073). Every tree gets one context (mangrove, wetland, riparian, park, woodland, street tree, shelterbelt, garden or other) from mapped land use, water, carriageways, the context label and LiDAR crown rows (long, narrow, locally straight and tall), recorded as `vegetation_context` in `style_choices` and counted in `vegetation_qa.json`. Appearance is unchanged; styles that use the context come next. The vegetation layer now credits land use and cover, water, transport and the context grids. Products change: vegetation is algorithm version 12, with transport, water and context upstream.

## [0.9.0] — 2026-12-18

- Context-conditioned building styles (Phase 2 C1, part 2; ADR 0072). The context stage now runs in every build, before buildings, and each building records its context label (street block, else 100 m cell) in `style_choices`. A style's optional `context_rules` override the building section (facade palettes, jitter, door, roof fallback, roof tone, roof-pattern weights) for given labels and facade groups; the merged section is validated, and the rule is recorded as `context_rule`. Styles without rules give the same colours as before. The Sonoran profile gets the first rule, `compact-adobe` (222 Tucson buildings). Products whose lock has WorldCover, LCZ or CGLS forest type now credit them on the buildings layer. Products change: buildings is algorithm version 22 and context version 9 (it kept overwriting its own output names with counts).

## [0.8.2] — 2026-12-18

- The context layer runs before buildings (Phase 2 C1, part 1; ADR 0071). It reads the features' footprints with heights from the nDSM (95th percentile, within 0.16 m median of the built heights), and no longer reads the buildings or vegetation outputs, so their styles can depend on it next. Labels are 96–100% unchanged in NZ and the US; Zurich (84%) and Luxembourg (88%) shift because their official heights were measured from the lowest base point. Agreement with the LCZ map improves there. Tree-count and LoD metrics are dropped (no label used them). The context stage is algorithm version 8. Analysis only: products do not change. Also records the decisions from the US review (#40): facades are good enough for now; styles stay opt-in.

## [0.8.1] — 2026-12-18

- Screenshots of every viewpoint of both US AOIs at 0.8.0 with the Sonoran style, for the US review checkpoint (`docs/evidence/us-checkpoint/`). Docs only: products do not change.

## [0.8.0] — 2026-12-18

- Sonoran facades (Phase 2 step 4, workstream C; ADR 0070): stucco, adobe and brick colours, set by hand (OSM tags too few facades in Tucson to measure: 30 of 4,442), fewer and smaller windows, and more tile on pitched roofs. The profile's scope is now `["US", "US-AZ"]`, so US builds no longer warn that the style excludes the AOI. Products built with `--style styles/sonoran.json` change; the default style's do not.

## [0.7.1] — 2026-12-18

- A `scrub_bare` context label (Phase 2 step 4; ADR 0069). It covers open desert scrub, bare ground and mapped scrub; before, these fell into `agricultural` through a fallback (Tucson: 80 cells). Tidal mangroves on mapped mud stay `water`. LCZ B, C and F accept the new label. The context stage is algorithm version 7. Analysis only: products do not change.

## [0.7.0] — 2026-12-18

- Arid vegetation (Phase 2 step 4, plan D2; asked for on #29; ADR 0068). The LiDAR class-1 fallback now drops wires and bridge decks (suspended points) and poles and masts (hollow crowns). In Tucson most "trees" taller than 20 m were wires and towers. Four arid archetypes (palm, desert broadleaf, desert shrub, columnar succulent), and `tree.shape_rules` in the style schema to choose an archetype from the measured shape. A provisional `styles/sonoran.json`: roof, road and crown colours measured from NAIP over Tucson; arid tree bands and a palm rule; desert yards with block and low walls (hedges only from evidence). Use it with `--style styles/sonoran.json`. Products change: the vegetation stage is algorithm version 11 at every site; only class-1 fallback sites (the US AOIs) change content.

## [0.6.0] — 2026-12-18

- Sentinel-2 water evidence (asked for on #29 and #33; ADR 0067): a `stac_series` adapter and a `satellite_series` role lock one clear 2023 Sentinel-2 L2A scene per date from Earth Search (no keys), and the water stage computes a 10 m water frequency. Where there is no NIR imagery, it can keep a feature wet, or (with the intermittent tag) make it dry; no water seen is never dry on its own. Each decision also records what Sentinel-2 alone and with the LiDAR would decide; `water_qa.json` gains a `sentinel2_check` table. Against NAIP and LiDAR: 84–89% agreement at Tucson and 92–93% in the Catalina Foothills, the errors almost all dry channels left wet. The US profiles opt in. The water layer now credits the imagery and the satellite series. Products change: the water stage is algorithm version 10 at every site; only one Tucson feature changes state.

## [0.5.0] — 2026-12-17

- Dry channels (Phase 2 step 4, asked for on #29; ADR 0066): every water feature is judged wet or dry from the imagery (NDWI, when the profile names the green and NIR bands) and the LiDAR (first-return density against the surroundings, class-9 share). A dry feature is drawn as an opaque bed draped on the terrain and coloured from the ortho, with `level_source = dry_bed` (a new value; Decisions batch 2, P2-15). Prepare writes `ndwi.tif` for the US profiles. Products change: the water stage is now algorithm version 9 at every site; the wet features keep their geometry and fields.

## [0.4.7] — 2026-12-18

- Catalina Foothills, Tucson (Phase 2, second US AOI, asked for on #29): the AOI (7.3 km², La Paloma Golf Club, hillside houses with pools, desert washes), its source profile, six viewpoints and the baseline evidence (ADR 0065, new section). No code change; no change to the products of the existing sites.

## [0.4.6] — 2026-12-17

- EDDIE plugin image: install `ca-certificates`. DuckDB's `httpfs` needs a system CA bundle for live Overture reads, and the EDDIE runtime image has none. Found by the R5 user-AOI check (#21); there is a test in the image.
- Sources: Southland (the `NZ21_South` point cloud; LINZ Southland 1 m DEM and DSM 2020-2024; rural imagery 2023-24 at 0.25 m) and the profile `nz-southland`.
- `scripts/eddie_user_aoi.py`: a user-supplied AOI end to end through EDDIE's `/wps`, then the same request again to measure the cache. `scripts/eddie_terria_screenshot.py`: an optional close-up, and one folder per product.
- Evidence: `docs/evidence/m12/mataura/`, a 5 km × 5 km AOI at Mataura: built in 943 s, and in 40 s from the cache.

## [0.4.5] — 2026-12-17

- Tucson review (#29): six more close-up viewpoints (downtown towers, the courthouse blocks, Barrio Viejo at street level, Menlo Park houses, and the Santa Cruz River at Congress Street and south of Cushing Street). The tree close-up test turns the camera until it is clear of the ground and picks trees at least 150 m inside the AOI, so its views no longer see through a hillside or past the edge of the product. Viewer and tests only; no change to the products.

## [0.4.4] — 2026-12-17

- Tucson, Arizona (Phase 2 F1, ADR 0065): the `us-utm12` region (NAD83(2011) / UTM 12N, NAVD88, GEOID18), the `ept` and `tnm` source adapters (USGS 3DEP LiDAR and 1 m DEM), NAIP imagery via the Planetary Computer, and the Tucson AOI and viewpoints. The vegetation fallback of plan §6.8 for LiDAR without vegetation classes, filtered by NAIP NDVI; a DSM from the LiDAR when no DSM source is locked. Fix: the attribution QA check no longer requires the context layer's analysis-only sources, which blocked publishing. No change to the products of the existing sites.

## [0.4.3] — 2026-12-17

- STATUS: M12 is done (PR #17, `m12-done`); its R5 review checkpoint is #21. Documentation only.

## [0.4.2] — 2026-12-17

- Tests: offline (mocked) tests for the grid_tiles and zenodo_cog adapters (ADR 0057, 0058), including reproducible window extracts; zenodo_cog's extract also reads a local file (for tests). No behaviour change.

## [0.4.1] — 2026-12-17

- Context layer (Phase 2 B1, ADR 0055): `3dgeo-tiles analyze-context`, analysis only. 100 m cells and street blocks with metrics, a 12-label context mixture and a confidence; GeoParquet, GeoPackage, a report and a contact sheet. The CityStack/citypy spike (B3, ADR 0059): concepts only, no dependency. ESA WorldCover 2021 as an optional land-cover source (B2, ADR 0057): a `grid_tiles` adapter, role `land_cover_grid`, and `acquire --only` to add a source to an existing lock. Context layer: the Global LCZ map v3.0.0 (an independent check on the labels) and the CGLS-LC100 forest-type layer as optional sources, read as AOI windows from Zenodo (`zenodo_cog` adapter; ADR 0058). No product changes.

## [0.4.0] — 2026-12-17

- CityJSON city model, phase 1 (ADR 0053, accepted in Decisions batch 1, P2-1; ADR 0054): an opt-in `citymodel` stage (`build --citymodel [--citymodel-xml]`) writes one CityJSON 2.0 file per level-1 tile (and optionally CityGML 3.0) with official or roofer buildings (LoD1.2 + LoD2.2), roof and wall colours as materials (optional palette), water bodies and terrain TINs, `lod22_valid`/`lod12_valid` validity attributes from val3dity, a CityJSON Extension served from GitHub Pages, QA with val3dity, cjval and the CityGML schema, a pinned tool installer, a doctor check and a 3DCityDB round-trip script. Additive output contract change (plan §5.6): the `citymodel/` folder and manifest block exist only when enabled. The product budget excludes the city model (reported as `citymodel_bytes`). Results for five sites in ADR 0054.

## [0.3.5] — 2026-12-17

- .claude/settings.json: remove the two Write(...) deny rules that never match (Edit rules cover every file-editing tool); add Edit(**/.env) and Read/Edit deny rules for the EDDIE key files beside the M12 worktree (Decisions batch 1, P2-13).

## [0.3.4] — 2026-12-17

- docs/PHASE2-PLAN.md: the Phase 2 development plan (Decisions batch 1, P2-2); docs/.nojekyll so GitHub Pages serves docs/ as plain files (P2-10). Documentation only.

## [0.3.3] — 2026-12-17

- CI on pull requests and pushes to main again (ADR 0056, superseding ADR 0037; Decisions batch 1, P2-11). CLAUDE.md: CI is the merge gate again.

## [0.3.0] — 2026-12-17

- M12: the EDDIE v5 plugin `eddie-3dgeo-tiles` (`packages/eddie-plugin/`, ADR 0060): a Celery task on EDDIE's worker, routes under `/3dgeo-tiles` (products with MIME types, ETag and Range; jobs), the WPS process `3dgeo_tiles.build`, and a Terria catalogue group. The core runs in its own pixi environment in the EDDIE images, as a subprocess; `docker/compose.eddie.yml` is the compose overlay. Tested against EDDIE `v5-integration` `ac5fd0b` and the `v5.0.0-rc1` tag.
- Core: `3dgeo-tiles build --request <json> --job-dir <dir>` runs a service build request in a named job directory (the M11 job files). No output changes.
- Viewer tests: Chromium starts without `DISPLAY`/`WAYLAND_DISPLAY`. With `DISPLAY` set, ANGLE's Vulkan back end needs the X server, and in WSL WebGL failed whenever WSLg's X server was not up (every viewer test timed out in setup).

## [0.2.2] — 2026-12-17

- CLAUDE.md: two agents in parallel (Phase 2 and M12, at the human's request), the heavy-job lock, watcher routing and decision batches. Documentation only.

## [0.2.1] — 2026-12-16

- Fix: `local_file` assets expand their path templates (`~`, `${THREEDGEO_DATA_DIR}`, `${PROJ_GRID_DIR}`) wherever a file is opened (the runner's asset lookup, jobs and the GDAL environment), not only at resolve. No output changes.

## [0.2.0] — 2026-12-15

- Transport uses every roughness in the style (issue 5 option A, ADR 0052): one material and primitive per distinct roughness, so rail tracks (0.6), bridge structures and sleepers (0.9) are no longer drawn at the road default (0.95). Default transport output changes; other layers are unchanged.

## [0.1.7] — 2026-12-15

- Documentation: STATUS records the six sites rebuilt at 0.1.6 (all QA pass, validator 0 errors). No output changes.

## [0.1.6] — 2026-12-15

- Documentation: docstrings say processing CRS, not NZTM, where the code is region-aware (ADR 0039); the synthetic walking skeleton is documented as NZ-only. No output changes.

## [0.1.5] — 2026-12-15

- Fix (ADR 0051): the tiles stage now fingerprints the lock entries it copies into the product (attribution, lock copy) and the software version it records as the manifest `generator`, so a build after a release records that release. Product IDs change; layer content does not.

## [0.1.4] — 2026-12-15

- Fix: the `tiles3d` adapter cached tilesets without `asset.tilesetVersion` (swissBUILDINGS3D) under a folder named `None`; it now uses `url-` and a short hash of the tileset URL. No output changes.

## [0.1.3] — 2026-12-15

- Documentation: backlog entry (plan M13) for a coastal NZ site using LINZ coastal bathymetric LiDAR, to test depth attributes for rendering (issue 1), with the source spike. No output changes.

## [0.1.2] — 2026-12-15

- Documentation: the project moved to this repository; CLAUDE.md names the working clone and the development record (`3DGeo-Tiles-dev`). No output changes.

## [0.1.1] — 2026-12-15

- The rural NZ test site is renamed "Northland rural": AOI `aois/northland-rural.geojson`, profile `nz-northland-rural`, AOI ID `northland-rural`. The coordinates and the products of the other sites are unchanged.

## [0.1.0] — 2026-12-14

The first public release.

- **Pipeline:** source resolution and a checksummed source lock; prepare; canonical features; terrain with a procedural ground texture; LoD2.2 buildings with roofer (LoD1 fallbacks) or official 3D buildings; transport with bridges, rail, markings and car parks; water; vegetation (trees and canopy patches from the LiDAR, with mid-level canopy surfaces at L1–L2, ADR 0049); barriers; tiles, QA and publishing. Every stage is a pure function of its inputs and config, cached by fingerprint.
- **Licence provenance:** every feature's `licence_refs` lists the lock sources it came from; QA blocks publication otherwise (dev issue 62).
- **Output:** OGC 3D Tiles 1.1 with glTF 2.0 GLBs (meshopt, quantised), per-feature metadata (`EXT_structural_metadata`, schema 1.2.0), a companion GeoParquet feature layer, a QA report and validator report, attribution generated from the source lock.
- **Regions:** New Zealand (NZTM, NZVD2016), Switzerland (LV95, LN02) and Luxembourg (LUREF, NG95) region profiles; sites Kaiapoi, Christchurch, Auckland, Northland rural, Zurich and Luxembourg.
- **Interfaces:** the `3dgeo-tiles` CLI, the standalone service API (`3dgeo-tiles api`, ADR 0050) and a CesiumJS viewer.
- **Licence:** AGPL-3.0-or-later; every source file carries an SPDX identifier.
- **Documentation:** `docs/METHODS.md` (methods and the code that implements them), ADRs 0001–0050.

## Development history (before 0.1.0)

3DGeo-Tiles was built milestone by milestone before formal versioning began; no version numbers are retrofitted to that period (`VERSIONING.md`). In outline:

- **M0–M2:** environment (pixi, pinned tools), coordinate and geoid guards, a walking skeleton through the CesiumJS viewer.
- **M3–M5:** source adapters with a checksummed lock and the `kaiapoi_small` fixture; prepare and canonical features; terrain meshes with measured geometric error.
- **M6–M9:** buildings with roofer LoD2.2 and LoD1 fallbacks; transport and water; vegetation from the canopy height model; style profiles, the companion layer and QA; proof-of-concept acceptance at Kaiapoi.
- **M10:** quality and scale (bridges, textures, facades, rail, compression, regional styles, larger areas, procedural roofs and ground, road markings, car parks, barriers), then the Europe work (Zurich, Luxembourg, official 3D buildings) and a rural site (Northland rural).
- **M11:** the standalone service API.

The detailed milestone log follows; tags `m1-done` … `m11-done` mark the milestone merges.

## Development log (milestones M1–M11)

### Review answers: large-vehicle bays and stadium facades (dev PR 63, dev PR 28, dev PR 43)
- Car-park spaces tagged for buses, coaches or lorries are no longer split into car bays. Stadium stands keep horizontal lines only (no windows). Terrain algorithm 10, buildings 20.

### Mid-level canopy, standard (ADR 0049, dev issue 52)
- `vegetation.mid_canopy.enabled` (on by default, the human on dev issue 52): a coarse 3D canopy surface at L1–L2 that the L3 trees replace (REPLACE refinement). At Northland rural it adds 10% to the vegetation layer and 5% to the product. The surface takes the trees' own crown colours (crown-area-weighted, 3×3 grid cells), darkened by `shade` 0.8 for the crowns' self-shadowing. Coarse surfaces skip 2 m blocks inside building footprints. Vegetation algorithm 9.

### Standalone service API (M11, 2026-12-14, ADR 0050)
- `three_dgeo_tiles.jobs.run_build`: one build request (inline AOI, registered profile and style, a fixed option list) to a published product.
- FastAPI app (`3dgeo-tiles api`): submit, status, cancel, environments with ranged product files, sources, styles, health; bearer token, 127.0.0.1, 25 km² and 1 MB limits; one job at a time in a process pool, state on disk.

### Zurich with swissBUILDINGS3D 3.0 (2026-12-14, ADR 0044, dev PR 48)
- **Source** `swisstopo.swissbuildings3d` (`tiles3d`, role `buildings_3d`; Draco decoding with DracoPy 2.2.0). Roofs take their colour from the orthophoto, walls from the Swiss style.
- **Default** (the human, dev PR 48): profile `ch-zurich` puts swissBUILDINGS3D first; `ch-zurich-roofer` keeps Overture footprints and roofer for comparison.
- Buildings algorithm 19.

### Northland rural, a non-urban site (2026-12-14, ADR 0047, dev issue 52)
- **Site:** AOI `northland-rural` (35 km², Hokianga), profile `nz-northland-rural` (Northland LiDAR 2018–2020, rural imagery, Overture, optional LINZ parcels), six viewpoints.
- **Distant bush:** ground material option `canopy_shade` shades woodland by the DSM hillshade. Canopy patches follow ground + CHM (`vegetation.canopy_relief`).
- **Mangroves:** new tree archetype `mangrove` for trees in `wetland=mangrove` polygons.
- **Water:** optional `far_colour`/`far_gradient_m` and a river-mouth `sediment` tint.
- **Attribution:** sources of empty layers are credited.
- Styles `default@1.16.0`, `canterbury@0.11.0`, `switzerland@0.3.0`; algorithms terrain 9, vegetation 7, water 7, tiles 8.

### Metadata schema 1.2.0 (2026-12-14, ADR 0046, dev PR 54)
- `height_source` gains `official` (official 3D-building sources) and `procedural` (opt-in procedural blocks). GLB-writing stages fingerprint the schema version, so layers rebuild when it changes.

### Europe: Luxembourg with the official 3D buildings (2026-12-13, ADR 0042, dev issue 51)
- **Region `lu`** (LUREF, NG95 via EGM2008 [verify]), grid `lu-luref-q`, AOI `luxembourg-central`, profile `lu-luxembourg`.
- **New adapters:** `udata` (data.public.lu: tile indexes, single resources, publisher checksums) and `tiles3d` (leaf tiles of a 3D Tiles tileset).
- **Building sources:** sources with role `buildings_3d` come first, in priority order; Overture footprints mostly under them are left out (`buildings.official.replace_min_share`). Official buildings keep their triangles and textures, packed into one atlas per tile.
- **Prepare:** several LiDAR tiles per zip; single-codestream JPEG 2000 orthophotos read in windows (`prepare.ortho.window_m`, `window_workers`).
- **QA:** the LoD2.2 roof-vs-DSM check also covers official roofs, reported by source.
- **Dependency:** `libgdal-jp2openjpeg` 3.13.3.

### Terrain QA option B (2026-12-13, ADR 0043, dev issue 49)
- The terrain RMSE and P95 limits apply to LiDAR ground points within 1 m of the L3 mesh; the share beyond it has its own limit (1%, QA row `terrain.outliers`). All-points figures stay in `terrain_qa.json`. Zurich passes (RMSE 0.106 m, 0.52% beyond 1 m); NZ products change by at most 2.4 mm.

### Manifest anchor names (2026-12-13, ADR 0041)
- `manifest.json` `anchor` uses `projected`, `projected_crs`, `H` and `vertical_crs` in place of `nztm` and `H_nzvd2016` (approved on dev PR 48). Breaking for readers of those two fields.

### Europe: Zurich PoC (2026-12-13)
- **Region profiles** (dev PR 47, ADR 0039): CRS, height system, geoid grid and tile grid from `config/regions/<id>.yml`; NZ unchanged.
- **New adapter `stac_api`**, swisstopo sources (swissSURFACE3D 2024 COPC, swissALTI3D, swissSURFACE3D Raster, SWISSIMAGE 10 cm, CHGeo2004), region `ch`, grid `ch-lv95-q`, AOI `zurich-central`, profile `ch-zurich`.
- **Style:** `switzerland@0.1.0` (provisional; roofs and roads measured, facades and boundaries set by hand).
- **Fixes:** URL query strings kept by the HTTP client; grid-aware tile IDs in the companion check; zipped LAS and COPC LiDAR in `prepare`.
- ADR 0040; plan §5.2 amended (waits for the human's approval).

### M10 fences, hedges and walls (2026-12-12)
- **New stage and layer `barriers`** (L3, ADD, root error 20 m; feature type `barrier`): OSM barriers from `overture.infrastructure`, plus rule lines (front, side, edge) from plots that divide residential blocks among their houses. Rule lines become hedges where the photo is green and the nDSM is 0.6–3.5 m (`barriers.evidence`). One primitive per material (fence boards, masonry, foliage, rails) with procedural textures.
- **Tiles (algorithm 4):** optional layers without a tileset are skipped; the manifest lists only the included layers.
- **Companion:** `length_m`, `barrier_role`, `hedge_evidence_share`.
- **Style:** `default@1.14.0`, `canterbury@0.9.0` (`barrier`).
- **Plan:** §5.3 and §5.5 amended (ADR 0038, approved by the human on dev issue 31).

### M10 car parks (2026-12-12)
- **Source:** `overture.infrastructure` (`base/infrastructure`), ODbL, optional in all three profiles; added to the locks with `sources add`.
- **Features (algorithm 5):** ground-level `parking` and `parking_space` in `land.parquet`; loose surfaces become `parking_unpaved`; multi-storey, underground, rooftop and carport car parks are left out.
- **Terrain (algorithm 4):** a new `asphalt` ground material; bay lines (mapped `parking_space` outlines, or procedural rows) painted into terrain textures of at most 0.25 m per pixel (`ground.parking`).
- **Style:** `default@1.13.0`, `canterbury@0.8.0`.
- ADR 0036.

### CI: manual only until the Actions minutes reset (2026-12-12, dev PR 44)
- `ci.yml` runs only on `workflow_dispatch`; `scripts/ci_local.sh` is the merge gate. ADR 0037.

### M10.14: procedural ground texture (2026-12-12)
- **Sources:** `overture.land_use` (`base/land_use`) and `overture.land_cover` (`base/land`), ODbL, optional in all three profiles; `3dgeo-tiles sources add` adds sources to an existing lock.
- **Features (algorithm 4):** `land.parquet` (internal input of the terrain texture).
- **Terrain (algorithm 3):** procedural ground texture (`terrain.texture: procedural`, default; `ortho` restores the old one), classified from OSM and coloured from masked, blurred ortho evidence with world-space noise. The terrain fingerprint hashes only the style's `ground` section. QA `texture {mode, evidence_share, classified_share}`.
- **Tiles (algorithm 3):** the terrain layer's attribution includes the land sources.
- **Style:** `default@1.9.0`, `canterbury@0.4.0` (`ground`).
- **Plan:** §3 sources, §6.2 and §6.4 step 5 amended (ADR 0033; waits for the human's approval).

### M10.13: road markings (2026-12-12)
- **Transport (algorithm 7):** centre, lane and edge lines draped on paved roads, as part of each road's feature; schemes by class in `road.markings`. QA `markings {features, area_m2, triangles}`.
- **Style:** `default@1.8.0`, `canterbury@0.3.0`.
- ADR 0032.

### M10.12: building variety (2026-12-12)
- **Buildings (algorithm 4):** facade colours are jittered per building in HLS (`building.facade_jitter`), and facade textures come in weighted variants per group (`facade_texture.variants`, `by_group.<group>.variants`) with window sizes including the new `window_h`. Recorded as `style_choices.facade_palette_colour`, `facade_colour` and `facade_variant`.
- **Style:** `default@1.7.0` (residential palette 14 colours, commercial 8; variants), `canterbury@0.2.0`.
- ADR 0034.

### M10.11: procedural roofs; the ortho is colour evidence only (2026-12-12)
- **Buildings (algorithm 3):** the per-tile roof atlas is removed. Roofs carry shared procedural tiling textures (`corrugated`, `tile`, `membrane`, `gravel`) with REPEAT wrap and metric UVs; the pattern comes from `building.roof_texture` by slope and group, seeded per building, and is recorded in `style_choices.roof_pattern`. A reddish pitched roof triples the tile weight.
- **Colour evidence:** from 20 m height the ortho roof colour is used only when its luminance IQR is at most 0.12 (`style_choices.roof_colour_rejected` otherwise).
- **Style:** `default@1.6.0` (`building.roof_texture`).
- **Plan:** §5.4 roofs line amended (ADR 0031; waits for the human's approval).
### M10: LiDAR noise no longer lifts buildings (2026-12-12)
- **Buildings (algorithm 3):** LOD1 heights ignore class-6 points more than 3 m above the DSM maximum around the footprint. A 234 m spike in Christchurch (reported on dev issue 31) is now a 1 m structure.
- **Test:** `test_lod1_drops_lidar_noise_above_the_dsm`.

### M10: fixed sun time in the viewer (2026-12-12)
- **Viewer:** the sun that lights buildings, roads and trees is fixed at 11:00 local solar time on the March equinox, at the tileset's longitude; `?time=<ISO 8601>` overrides it. Before, Cesium's clock followed the wall clock, so lit layers looked darker at dawn and black at night, and screenshots depended on when they were taken.
- **Test:** `test_sun_time_is_fixed`.

### M10.9: larger AOIs, Christchurch central and Auckland central (2026-12-11)
- **Sources and AOIs:**
  - Christchurch 2020–21 (20 km², profile `nz-christchurch`);
  - Auckland 2024 (48 km², profile `nz-auckland`).
- **Build:** the source profile's `aoi_id` selects the default lock.
- **prepare (algorithm 2):**
  - each LiDAR tile gets only the footprints near it;
  - PDAL runs in streaming mode, with a peak of 0.4 GB per worker instead of 3.6 GB.
- **roofer:** the batch timeout grows with the largest footprint.
- **Surfaces:**
  - a drape fallback for triangulations matplotlib rejects;
  - GEOS's constrained Delaunay is retried piece by piece.
- **transport (algorithm 5):** the lift pass also probes the clearance grid.
- **QA:** the area-dependent §5.8 budgets scale with the AOI's area.
- **Viewer:** viewpoints per AOI (`viewer/viewpoints/`). The viewer tests no longer assume Kaiapoi's anchor.
- ADR 0028, including the partitioning assessment.

### M10.10: coarse terrain lowered under roads and water (2026-12-11)
- **Terrain (algorithm 2):** L0–L2 meshes are lowered to the DEM inside road and water corridors (`terrain.under_surfaces`), so a coarse tile never covers surfaces draped on the leaf.
- **Upstream:** terrain now depends on `features`.
- **QA:** `lowered_max_m` and `lowered_tiles` per level.
- ADR 0030.
### M10.5: railway (2026-12-11)
- **IDs:** rail segments are built as `rail:overture:<GERS id>` (§5.5 amendment, ADR 0024).
- **Geometry:** a ballast bed through the road pipeline on a grade-limited rail profile from the LiDAR ground (dips such as the river and underpasses spanned, 1 % grade limit; rail decks follow it, not the DSM), with sleepers and two rails.
- **Style:** `default@1.5.0` (rail classes, `road.rail_track`, `road.rail_sleeper`).
- **Config:** `transport.rail`.

### M10.3b: facades by building class (2026-12-11)
- **Patterns:** `textures.facade` gains `pattern`: punched (unchanged), glazed and cladding.
- **Style:** `building.facade_texture.by_group`; `default@1.4.0` sets commercial to glazed and industrial to cladding.
- **Buildings:** one wall material per facade group used in a tile.
- ADR 0029.

### M10.8: provisional Canterbury style profile (2026-12-11)
- **Command:** `3dgeo-tiles style-calibrate` (`three_dgeo_tiles.stylecal`). It measures roof, road, crown and water colours from the ortho, with a held-out split, and writes a contact sheet.
- **Schema:** the style schema gains an optional `evidence` block.
- **Profile:** `styles/canterbury.json` 0.1.0, provisional.
- ADR 0027.

### M10.6: Giro3D empty-node check (2026-12-11)
- Giro3D (3d-tiles-renderer) renders the strict building tree correctly; the collapse is kept (ADR 0025).
- Reproduction scripts are in `tools/spikes/giro3d-empty-nodes/`.

### M10.4: water channels (2026-12-11)
- **Channels:** water lines become narrow channels, buffered by class width (`water.channel_width_m`) and draped on the terrain.
- **Companion:** `level_source = dem_drape`.
- **QA:** `channels` and `channel_area_m2`.
- ADR 0023.

### M10.7: compression in our GLB writer (2026-12-11)
- **Writer:** `GltfEncoding(quantize, meshopt)`: `KHR_mesh_quantization` and `EXT_meshopt_compression` (meshoptimizer 1.3 via ctypes), set by the new `gltf` section of `pipeline.yml` and fingerprinted for every GLB-writing stage.
- **Reader:** decodes meshopt views and applies the node transform.
- **POC:** product 262.3 → 165.2 MB.
- ADR 0026 (proposed).

### M10.3: building and roof textures (2026-12-11)
- **Roofs:** a per-tile ortho atlas (`buildings/atlas.py`), stored relative to a per-roof ceiling colour that becomes COLOR_0.
- **Walls:** a procedural facade texture (`textures.facade`) and the style key `building.facade_texture` (`default@1.3.0`).
- **Config:** `buildings.roof_atlas` in `pipeline.yml`, plus `roof_atlas` statistics in the buildings QA.
- ADR 0022.

### M10.2: vegetation texture (2026-12-11)
- **§5.4 amended:** base-colour textures on lit layers, over COLOR_0, which stays the fallback (approved on dev issue 16).
- **Writer:** per-material `TextureSpec` with REPEAT or CLAMP samplers.
- **Foliage:** a procedural foliage texture (`three_dgeo_tiles.textures`) and the style key `tree.foliage_texture` (`default@1.2.0`).
- **UVs:** seamless metric UVs for trees and canopy patches. Untextured output is unchanged.
- ADR 0021.

### M10.1: bridges (2026-12-11)
- **Fix:** road segments with an Overture level or bridge *range* are no longer dropped whole. The features stage writes `linear_ranges`, and transport cuts segments into ground, deck and tunnel parts.
- **Bridge decks:**
  - the profile comes from the LiDAR DSM, with a grade limit; ends are pinned to the DEM or extended to the abutment;
  - each deck has a skirt and underside;
  - deck and ground overlap are handled separately.
- **Records:** companion `structure`, `deck_*`, `deck_parts` and `tunnel_skipped_m`; transport QA `bridges`.
- **Style:** `default@1.1.0` with `road.bridge_structure`.
- **Tests and decisions:** viewer `test_bridge_closeups`; ADR 0020.

### M9: style, companion, QA report, POC acceptance (2026-12-10)
- **Style profile** (`styles/schema.json`, `styles/default.json`, §5.10):
  - validated, with deterministic per-feature seeds;
  - wired through buildings (facades and roof fallback), roads, water and trees;
  - `style_profile` on every generated feature;
  - only the stages that use the style re-run when it changes.
- **Companion layer:** `metadata/FIELDS.md` field dictionary, optional `--gpkg`, and a product-wide 1:1 join and integrity check.
- **QA report** (`qa/qa-report.json`, `.md`; `3dgeo-tiles qa`):
  - design §16.5/§18.5 metrics, §6 thresholds and the terrain area against the AOI;
  - §5.8 budgets and attribution;
  - the validator summary.
- **Atomic publish:** `build/<aoi>/<fp16>/` plus `latest.json`, moved only when QA has no blockers.
- **`build` options:** `--profile`, `--style`, `--output`, `--gpkg`, `--no-validate`.
- **Viewer:** `?sse=`; SSE stays 16 after a screenshot sweep.
- `docs/POC-REPORT.md`, ADR 0019.

### M8: vegetation (2026-12-10)
- **`vegetation` stage** (§6.8):
  - Classes 3–5 to a 0.5 m CHM, Gaussian-smoothed.
  - Tree tops with a height-dependent window; watershed crowns.
  - Trees with crowns of 4 m² or more; canopy patches of 10 m² or more at their P90 height, rounded.
- **Archetypes generated in code:** round broadleaf, conifer and columnar, at two detail levels. Choices and colours use the §5.10 seed.
- **Layer `vegetation`** at L3 with ADD refinement: trees merged per tile, one `_FEATURE_ID_0` per tree.
- **Companion rows:** trunk points and patch polygons.
- **Tests:** synthetic recall ≥ 0.9, deterministic IDs, archetype meshes, fixture checks; viewer tree picks and close-ups.
- ADR 0018.

### M7: transport and water (2026-12-10)
- **`transport` stage** (§6.7): road and path surfaces at L2, with ADD refinement.
  - Flat-cap buffers by class width, made non-overlapping by (class priority, feature_id).
  - Constrained Delaunay triangulation with a 3 m Steiner grid.
  - Draped at max(DEM, rendered L3 terrain) + 0.15 m.
  - Segments with a non-zero level, bridges, tunnels and rail are skipped and listed in QA.
- **`water` stage** (§6.7): Overture water polygons clipped to the AOI, at L2.
  - The level is the class-9 median, falling back to the DEM P5.
  - The surface is max(level, terrain) + 0.05 m, with level normals and alpha blending.
  - QA records gaps: water lines and class-9 points.
- **Shared `surfaces` module:** non-overlap, exact cell split, Steiner-grid triangulation, windowed DEM sampler, L3 terrain sampler, surface GLB writer.
- **Companion rows** for roads and water, one per feature, with `tile_ids`. Feature IDs repeat across tile splits.
- **Viewer tests:** road and water picks; street-level and river close-ups.
- ADR 0017.

### M6 follow-up after R3 (2026-12-10)
- Footprints with no building in the LiDAR (LOD1, DSM height under 1 m) are now dropped by default, and each one is listed in the buildings QA. Setting `buildings.unobserved.mode: flag` keeps them with `height_source=not_observed` instead (ADR 0016 item 14).
- Metadata schema 1.1.0: `height_source` gains `not_observed`.
- ADR 0016 item 13: the empty-node collapse is recorded as an accepted limitation to revisit, with a check of Giro3D first.

### M6: buildings LOD1 + LOD2 with roofer (2026-12-10)
- roofer 1.0.0 pinned as a sha256-verified release binary (`scripts/install_roofer.sh`, `pixi run install-roofer`). CI installs it, and `doctor` requires it at the pinned version.
- `buildings` stage:
  - LOD1 baseline (§6.5);
  - roofer batches per L2 cell;
  - CityJSONSeq converter (Newell plane, earcut, semantics);
  - fallback chain LoD2.2 → LoD1.2 → LOD1;
  - roof colour from the ortho;
  - wall base meets the L3 terrain;
  - QA for the LoD2.2 share, roof vs DSM and base gap.
- Buildings layer: L1 LoD1.2 blocks and L3 LoD2.2, REPLACE refinement.
- Product companion layer `metadata/features.parquet` (§5.6).
- GLB reader exposes feature IDs, vertex colours and the property table.
- Viewer tests: building picks check LOD and roof height; base close-up screenshots.
- ADR 0016.

### M5: terrain (2026-12-10, tag `m5-done`)
- `terrain`: RTIN tiles at L0–L3 from the 1 m DEM: measured geometric error, exact AOI clip, outward skirts on cell edges, ortho texture, one feature per tile. QA against LiDAR ground points, plus an anchor height check.
- `tiles`: product directory with the root tileset and the terrain layer.
- `3dgeo-tiles build` now runs prepare, features, terrain and tiles.
- Ortho-on-terrain alignment check (`terrain.align`) and `scripts/evidence_terrain.py`.
- Viewer tests accept a real product (`THREEDGEO_VIEWER_PRODUCT`) and add a terrain anchor pick, a crack check and a guard against blank viewpoints.
- Workers die with their parent. ADR 0015.

### M4: prepare and canonical features (2026-12-10, tag `m4-done`)
- `pipeline`: stage runner with §5.8 fingerprints, cached stage directories with `_stage.json`, resumable steps; `3dgeo-tiles build --aoi --lock [--until]`.
- `prepare`: aligned 1 m DEM/DSM COGs tagged NZVD2016 with a nodata check; 0.16 m RGB ortho mosaic from COG overviews (bytes read logged); per-tile LiDAR crop, height above ground and reclassification of elevated class-1 points on footprints, with class histograms.
- `features`: canonical GeoParquet for buildings, transport and water from Overture (EPSG:2193, schema-checked, stable `feature_id`s, repair and drops).
- ADR 0014.

### M3: sources, acquisition, lock, fixtures (2026-12-10, tag `m3-done`)
- `config/sources`: plan §3 descriptors, `nz-poc` profile, user overrides, JSON Schemas generated from the models.
- `sources`: adapters `http_bulk_tiles` (OpenTopography LAZ), `stac_static` (LINZ elevation and imagery, capture-area coverage gate), `overture` (DuckDB bbox extract of a pinned release), `local_file`; HTTP client with retries, 4 per host, Range resume, size and sha256 checks, request-time credentials; `source_lock.json` and `coverage.md`.
- CLI: `sources check|resolve`, `acquire [--lock]`; a `--lock` rerun downloads nothing.
- CLI output, `doctor` and logs show `$HOME` as `~`.
- `docs/evidence/kaiapoi-sources.md` with a footprint–LiDAR overlay; fixtures `kaiapoi_small/` (real data, 1.95 MB, CC BY 4.0 + ODbL) and `synthetic/`.
- ADR 0013.

### M2: walking skeleton (2026-12-09, tag `m2-done`)
- `gltf`: GLB writer on pygltflib with `EXT_mesh_features` and `EXT_structural_metadata` (STRING/FLOAT32/UINT32/UINT8 columns, 8-byte aligned exact-length views, UINT16 feature ids with stride 4, optional unlit JPEG texture, deterministic).
- `tiles`: NZTM quadtree grid, ENU boxes and root regions, layer tilesets with an explicit quadtree, root tileset with external layer tilesets.
- `3dgeo-tiles skeleton`: 20 synthetic boxes in the AOI as a full §5.6 product (companion GeoParquet, manifest, attribution, `latest.json`). Validator: 0 errors, 0 warnings.
- `3dgeo-tiles serve`: viewer plus product, explicit MIME types, CORS, single-range 206.
- CesiumJS 1.148.1 viewer (no ion token): layer toggles, pick panel, attribution, viewpoints, `?test=1` hook.
- Playwright viewer tests (load, pick-by-projection, screenshots, layer toggle), also run in CI.
- 8 candidate viewpoints from Overture 2026-11-18.0 (`viewer/viewpoints.json`, `docs/evidence/m2/`).
- ADR 0011 (schema id `three_dgeo_tiles`), ADR 0012 (M2 details, headless WebGL start-up stall).

### M1: scaffold, environment, CI (2026-12-09, tag `m1-done`)
- pixi environment (`pixi.toml`, `pixi.lock`): Python 3.12, GDAL 3.13.3, PDAL 2.10.2, PROJ 9.9.0, Node 22 and the plan's dependencies; no `triangle`.
- Core package `three_dgeo_tiles` (AGPL-3.0-or-later) with the `3dgeo-tiles` CLI: `sources check|resolve`, `acquire`, `build`, `serve`, `qa` (stubs naming their milestone), `validate`, `doctor`, `fetch-geoid`.
- `crs`: NZTM + NZVD2016 (EPSG:7839) → ENU pipeline, column-major ENU→ECEF root transform, `(E, U, −N)` glTF axes and the mandatory NZGeoid2016 guard.
- `validate`: wraps 3d-tiles-validator 0.6.1 and fails on `numErrors > 0` (the validator itself exits 0).
- Secret presence checks and log redaction.
- Pinned Node tools: 3d-tiles-validator 0.6.1, @gltf-transform/cli 4.5.1.
- GitHub Actions CI (setup-pixi, cached geoid grid, lint, unit and integration tests, doctor) and Dependabot for Actions.
- ADRs 0001–0010; config for the tiling grid and pipeline parameters; CLAUDE.md now carries every plan §8 rule.

- Repository initialised: implementation plan, original design and review, AOI, research spikes, licence (AGPL-3.0-or-later), agent instructions.
