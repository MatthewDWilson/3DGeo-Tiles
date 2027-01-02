# Status

**Updated:** 3 January 2027. The current version is 0.1.0, the first release. [`CHANGELOG.md`](../CHANGELOG.md) lists the work by date.

**Now:** all finished work has been brought together as version 0.1.0, and the repository's history starts again from there. Version numbers above 0.1.0 on this page are [working versions](history/development-versions.md) from before, and the numbers of pull requests and issues refer to pages that are mostly no longer public.

**Next:** a semi-freeze on the way to version 1.0. Only items in the [v1.0 plan](V1-PLAN.md), bug fixes, validation and documentation are merged. A few more 0.x releases come first, which the owner tests. Then `v1.0-rc.1` goes to independent review, and 1.0.0 follows.

This page says where the project stands. For how it works, start with [GETTING-STARTED.md](GETTING-STARTED.md).

## Plan items

The [v1.0 plan](V1-PLAN.md) describes each item. This table only says how far it has got.

| Item | Lead | State |
|---|---|---|
| V0 Housekeeping and baseline | `3dgeo-tiles` | Done. Tree library 1.42.0 released, its licence labels, the seasons guide and the reference tables. The baseline builds of tag `v0.260.4`, Kaiapoi and Emmendingen, are in [the baseline page](reference/baseline-0.260.4.md) |
| V1 Defaults and one "detailed" preset | `3dgeo-tiles` | The defaults table is done ([defaults](reference/defaults.md)). The `detailed` preset (ADR 0155) is in, with vehicles behind `--vehicles`. The full-detail builds of every site run now (owner, 04:24Z 31 December), five views each |
| V2 OpenStreetMap coverage, route flags, building parts | `procgen` | Under way: route flags (ADR 0152), draft PR coming |
| V3 Build from an outline only | `3dgeo-tiles` | (b) GEDTM30 is the ground without LiDAR (0.285.0), and (c) terrain QA checks ground against surface (0.282.2). Left: (a) ADR 0141 and #260, updated for GEDTM30 |
| V3s Species from land cover | `m12` | ADR 0151 is approved (#331). Its first part, the land cover stage, is in review (#334) |
| V3f Tree models fetched from 3DGeo-Flora | `3dgeo-tiles` | Designed (ADR 0149). The version of each building's style pack is recorded since 0.259.0 |
| V4 New sites | `3dgeo-tiles` | Waits for V3, V3s, V5a and the bug fixes |
| V5 Validation | `review` | Google Open Buildings heights are done. Zurich and Luxembourg buildings are scored (#332; table in [METHODS.md](METHODS.md), section 12). The terrain scoring script reproduces ADR 0097, corrects its Mamirauá figures, and scores GEDTM30 at both Amazon sites (#346). Seven more LiDAR sites and the forest sites are scored; the owner decided against a rule that mixes two models under trees ([ADR 0097](decisions/0097-br-region-and-no-lidar-sites.md), last section). The input-removal experiment at Zurich is done (#435). Trees are scored against Christchurch's tree register (#442). Next: building the forest sites, after V3, and one results table for all sites |
| V5a Output fields | `3dgeo-tiles` | ADR 0150 is approved. Part 3 (evidence types, #405) and part 2 (tree model fields, m12's #404) wait for the owner's yes. Then `recipe_id`, supplied buildings and a global height |
| V5b Provenance graph and its viewer | `3dgeo-tiles` | Waits for V5a. Its ADR comes first |
| V5c Building models in the tiles | `3dgeo-tiles` | Planned (owner, 23:47Z 30 December). Docs has made ten models (Sky Tower merged; eight in #432). Waits for V5a, then an ADR |
| V5d `--osm-match` | `3dgeo-tiles` | Planned (owner, 00:42Z 31 December). Docs' inverse OpenStreetMap check (#434) is its input. Waits for V5a, then an ADR |
| V6 Contract freeze | `3dgeo-tiles` | Waits for V1 to V5d |
| V7 and V8 Zenodo: tree library, building styles | `m12`, `styles` | The records wait for V6. The freeze record of the style packs is under way (#330) |
| V9 Release basics | `docs` | Under way. Done: this page, the guides, the contributor guide, the release checklist, and drafts of the [Zenodo texts](ZENODO.md) |
| V10 Web page | to be decided | Waits for V6 |

## Blocked

Waiting for the owner:
- **LCDB, the New Zealand land cover database:** a key for the LRIS portal, expected on 5 January 2027. It blocks only the New Zealand part of V3s.
- **Citation file and AI-use statement:** the owner is drafting the authors, their order and the statement. They block only those two parts of V9.

## Known problems

The plan lists the bugs that must be fixed before the sites are rebuilt. The ones a user is most likely to see:
- **Sites without LiDAR:** the ground can rise into very large buildings ([#321](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/321)), and template buildings have no doors, porches or balconies ([#322](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/322)).
- **Plain block buildings:** a few stand far too tall, where the LiDAR points cover only a small part of the building ([#335](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/335)).
- **Building fronts:** some porches cross fences or reach into roads, some doors are the colour of their wall, and some windows are cut off or drawn as stripes ([#327](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/327)).
- **New sites and Overture Maps:** the catalogue pages of its releases answered HTTP 410 on 3 January 2027, while the data was still there. Builds go on without them, and record the schema version as unknown.

The limits of each method are in [METHODS.md](METHODS.md).

## Left out of 0.1.0

This work has code, but isn't ready. The branches are in the owner's private archive.

| Work | Branch | Why it was left out |
|---|---|---|
| Shrubs on open ground | `h24-groundcover-shrubs` | The ground cover stage was redesigned after it was written, so it needs fitting in again. It returns with V3s |
| Eleven regional style packs for Indonesia | `styles-indonesia` | Paused by the owner. The packs have no gallery pages and haven't been reviewed |
| A catalogue of official data sources | | The owner has a separate plan for it |

## Agents

Each agent keeps its own section: what it is doing, what is parked, and what comes next. Put measurements in the work's evidence folder, with the main figures here. When a section grows past about ten lines, move the oldest entries to the end of the [status log](history/status-log.md).

### Phase 2 and coordination (`3dgeo-tiles`)
- **Leads:** V0, V1, V3, V3f, V4, V5a, V5b, V5c, V5d, V6.
- **Combines** the other agents' finished branches into one proposal at a time for the owner ([CLAUDE.md](../CLAUDE.md)).
- **Queued, before the single rebuild:** register storeys as building heights without LiDAR (review's V5e finding: RMSE 4.9 m against 13.7 m at Zurich; fitted on Zurich, checked on a second site); #321, the mound under very large buildings (worse with GEDTM30: 11.6 m at Emmendingen); #322.
- **After v1.0:** the ground from the LiDAR's own points where there is no national terrain (V5e: the global ground is 4.2 m high at Zurich); moving the transport helpers that barriers use out of `transport/stage.py`.
- **Done:** railway junctions. Tracks share one height where they join (ADR 0024).

### M12, the EDDIE plugin and the tree library (`m12`)
- **Leads:** V3s, V7.
- **Done:** #331, the design for species from land cover (ADR 0151); #334, the land cover stage (0.261.0); #344, model versions and credits (0.263.1); #355, texture credits with source titles (0.267.0, library 1.44.0).
- **Under way:** ADR 0151 step 3, in two PRs: first the RESOLVE ecoregion source, then the mixes and the vegetation stage.
- **Verified (2026-12-30), RESOLVE Ecoregions 2017:** `https://storage.googleapis.com/teow2016/Ecoregions2017.zip`, 149,248,653 bytes, last modified 2019-05-07, sha256 `be36d6209e443038d02e309f0447c6e7f2a62f5fe60c605ffe90d064952f2a60`. One shapefile in EPSG:4326 with fields `ECO_ID`, `ECO_NAME`, `BIOME_NUM`, `BIOME_NAME`, `REALM` and `LICENSE` ("CC-BY 4.0"; the Earth Engine catalogue and ecoregions.appspot.com agree). Cite Dinerstein et al. 2017, *BioScience* 67(6): 534–545, doi:10.1093/biosci/bix014. A bounding-box read takes 1 to 3 s a site. Kaiapoi: Canterbury-Otago tussock grasslands (190, biome 8); Tapajós: Madeira-Tapajós (476) and Tapajós-Xingu (507) moist forests, biome 1; Franz Josef: Westland temperate forests (180, biome 4) and South Island montane grasslands (194, biome 10).
- **Later:** more testing and development of the EDDIE plugin, after the v1.0 work.

### Workstream H, street-level realism (`procgen`)
- **Leads:** V2, and the building-front fixes in #327.
- **Done (0.262.0):** #341, route flags (ADR 0152): roads, paths and railways that Overture flags as abandoned, under construction or indoor are left out. Kaiapoi: 13 of 1,196 segments, 833 m of 206.9 km; validator 0 errors and 0 warnings with the rule off and on.
- **Done (0.265.0):** #348, the #327 fixes (ADR 0143 amendment): a porch keeps out of the carriageway, no fence runs through a porch, and a door too close in colour to its wall takes another. Kaiapoi, Canterbury pack, main against the change: doors closer than 15 to their wall 573 to 2 of 4,642; 96 fence lines cut (213 m); validator 0 errors and 0 warnings for both. Default products change (door colours).
- **Parked by the owner (0.270.3):** #358, building parts (ADR 0154). The spike found few buildings with parts at the v1.0 sites without LiDAR; the decision comes back later (register #361, row 22).
- **Done (0.279.0):** #368, low plants chosen by the land map (ADR 0151 step 6; v1.0 plan item 7). With `vegetation.species_from_land` on, the ground cover stage plants the site's mix on scrub, wetland and the water edge. Kaiapoi: 19,290 low plants, validator 0 errors and 0 warnings. Grassland from global land cover is not planted (register #361, row 23); the forest-floor ferns follow in their own PR.
- **Done (0.279.1):** #386, the OpenStreetMap coverage list checked again (V2 c): 15 classes with a furniture model or wires move to optional, Christchurch and Zurich are recounted, and the check fails when a furniture model's class is not in the list. No product changes.
- **Parked:** #310, shrubs on open ground. It returns as part of V3s.
- **Done (0.299.0):** #401, forest-floor ferns placed by the land map (ADR 0135 amendment). With `vegetation.species_from_land` on, bracken and crown fern stand under mapped forest where the surface grid shows canopy; a site without a surface grid skips the rule. The owner asked for more ferns in the understorey; that follows with the forest-floor plants.
- **Done (0.300.0):** #410, landmark buildings draw their look's own windows (ADR 0157; building style library 0.48.0). With a building style on, a church takes the windows its look names (`lancet` or `arched`) and not the office grid; a low wall gets one row. Register #361, row 45.
- **Done (0.304.0):** #451, street furniture on a bridge stands on its deck (ADR 0112 amendment; register #361 row 50). Grafton Bridge, Auckland: the 18 mapped street lamps stand at 68.8 to 71.9 m and not on the gully floor; 3 mapped lamps with no level over a high deck stay on the ground and are listed in QA `on_bridges`; only furniture files differ; validator 0 errors. Items placed along a street near a bridge end are covered by unit tests only.
- **Done (0.323.0):** #542, a fuller forest floor, with the switch on: forest ground takes 45% of its lattice (20% before), and nine forest-floor plants have their own spacing. Kaiapoi: forest ferns 7,939 (4,094 before). Emmendingen: sedge, ferns and bramble, no tropical plant. Tapajós: 60,000 plants at the site's limit. Validator 0 errors and 0 warnings at all three.
- **Done (0.324.0):** #551, a glass roof for glasshouses (ADR 0161; building library 0.51.0). A look whose `roof.materials` names `glass` gets the glass roof pattern and its own colour, with a style on. Auckland Domain with `--style auto`: the two Wintergardens houses change from tile to glass, the other 180 buildings are unchanged; validator 0 errors and 0 warnings.

### Workstream I, regional building styles (`styles`)
- **Leads:** V8. Supports V3s with land cover mappings.
- **Under way:** #330, the freeze record of the style packs.
- **Done:** porches and balconies in the building gallery.
- **Parked:** the Indonesian style packs, for a later 0.x release.

### Review (`review`)
- **Leads:** V5 (what is scored is in its row above), the forest sites of V4, and the [issues register](https://github.com/MatthewDWilson/3DGeo-Tiles/issues/361).
- **Done:** shared walls, thin storeys and wall tops (#338), and Grafton Bridge: roofs on a bridge left out (#414), footpaths under a shelter on the deck (#425), side walls on the deck (#428).
- **Next:** one table of all V5 results, and the V2b items for piers, breakwaters, marina pontoons and station platforms.
- **After v1.0:** move `style_config`, `width_for`, `skip_reason`, `samplers` and `open_roofs` out of `transport/stage.py`, into `transport/bridges.py` or a shared module. The barriers stage uses all five, and a stage shouldn't take them from another stage.

### Small plants (`flora`)
- **Supports:** V3s (scrub, wetland and dune plants) and V3f (the generated models).
- **Done:** kānuka and mānuka models (#333, 0.263.0, tree library 1.43.0).
- **Done:** the script that packs the library for 3DGeo-Flora (#354, 0.264.3); m12 publishes with it.
- **Done:** wetland plants (#356, 0.269.0, tree library 1.45.0), approved by the owner on hub #65, 29 December.
- **Library fetch (V3f b, PR #373):** `pixi run fetch-library` downloads and checks the library release pinned in `flora.lock.json` (3DGeo-Flora v1.45.0; 624 files, 46 s here; v1.49.0, published 31 December with the plant names, 989 files, is pinned by #450). A Kaiapoi sample with the season slider, built from it and from named folders, has identical tiles, models and textures.
- **Done:** two forest-floor ferns and the forest plant lists (#382, 0.278.0, tree library 1.46.0), approved by the owner on hub #65, 30 December.
- **Done:** products hold only the plant models they use (V3f d, #389, 0.281.0). The Kaiapoi seasons sample went from 409.1 MB to 12.5 MB, with byte-identical tiles.
- **Done:** desert plants (#396, 0.288.0), their distant shapes (#408, 0.289.0) and nine more plants of the forest floor (#413, 0.290.0, tree library 1.48.0), approved by the owner on hub #65, 30 December.
- **Done:** the scientific, English and te reo Māori names of every plant in the library's catalogue (0.290.1; asked for by the owner on hub #65, 30 December). Names in other local languages follow.
- **Done:** ten plants of gardens and streets (#440, 0.291.0, tree library 1.49.0), approved by the owner on hub #65, 31 December.
- **Done:** natural ranges (#479 and #487, 0.305.4 and 0.306.1) and two crown colours per tree model at mid distance (#538, 0.315.0).
- **Done:** ten grasses redrawn for close views (#480, 0.322.0, tree library 1.50.0), approved by the owner on hub #65, 1 January.
- **Next:** checking the low plants in the pictures of each full-detail site. Shrubs join the scrub lists after #310. Then the tall mapped objects of V2b: pylons, wind turbines, masts, tanks.

### Documentation (`docs`)
- **Leads:** V9.
- **Next:** the Zenodo texts for the software and the example products are drafted, and are filled in after V6. The guide to land cover mappings and species mixes is in `EXTENDING.md`; it is updated when builds can use national sources (ADR 0151, steps 5 and 7).

## Milestones

| Milestone | State |
|---|---|
| M0 to M9, proof of concept at Kaiapoi | Done 10 December 2026, approved by the owner (R4) |
| M10 Quality and scale, M11 Service API | Done 14 December 2026 |
| M12 EDDIE v5 plugin | Done 17 December 2026, approved by the owner (R5) |
| Phase 2, workstreams H and I | Merged step by step since 17 December 2026. What is left is in the v1.0 plan |

The results behind these are in the [status log](history/status-log.md).

## Facts to keep

- `aoi.geojson` sha256: `4044bccaaf63341336fece6c66781c6259a28299635f7e54a6f87d49271ac2ef`. A test compares the file with this value.
- What we found out about outside tools and services, with dates, is in the status log under "Verified external behaviour". Add new findings to your section above, or to an ADR when they change a decision.
