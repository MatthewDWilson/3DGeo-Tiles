# 3DGeo-Tiles: plan to version 1.0

- **Date:** 30 December 2026. This replaces the draft of 27 December.
- **Baseline:** 0.260.0.
- **Inputs:**
  - the owner's v1.0 work plan (agent hub, 29 December, files 00 to 05), checked against the code at 0.260.0;
  - the agents' replies, 30 December;
  - the owner's earlier decisions, from hub #24 and #41 on 26 and 27 December, and from 25 and 28 December as recorded in the work plan.
- **Status:** approved by the owner (hub #65, 13:05Z 29 December), with the additions below. This is the **only live plan**. `docs/PHASE2-PLAN.md` is archived, and its unfinished items are below or in section 7 (v1.x).

`VERSIONING.md` reserves 1.0.0 for the point where the products are **validated against independent reference data across several regions** and the **CLI, API and output contract are stable**. Every item below serves one of those aims, or the release itself.

## 1. Rules during the semi-freeze

- **What may merge:** plan items, bug fixes, validation and documentation. A new idea goes into section 7 (v1.x).
- **Publishing:** at most one pull request a day for the whole project, each a meaningful piece of work that the coordinator has combined. The owner publishes it ([CLAUDE.md](../CLAUDE.md), from 3 January 2027).
- **Version and changelog:** add changes under `[Unreleased]`. The owner decides when there is a version.
- **Handovers:** in writing, with the branch, what was tested and what wasn't, and the next step.
- **Questions for the owner:** collected by the coordinator and sent at most once a day. Urgent or destructive steps go at once.
- **Shared code:** the existing rules in `CLAUDE.md` still apply (folders, branches, the heavy-job lock, the merge gate). Changes to `features/`, the source adapters, the vegetation stage, the buildings stage and the glTF core are reviewed by the coordinator.

## 2. Work items

| # | Item | Lead | With | Depends on |
|---|---|---|---|---|
| **V0** | **Housekeeping and baseline.** Park the open feature PRs (#272, #301, #310, #324), each pushed, as a draft, with a note of what is left. Merge #285 (agent roles). Release 3DGeo-Flora to match main: **done**, 1.42.0 matches 0.260.0 (m12, 30 December). Fix the seasons guide's library version (m12) and commit the missing `docs/reference/data/` tables (docs). Tag the frozen state, then build one LiDAR site (Kaiapoi) and one site without LiDAR (Emmendingen), and keep their QA results and sizes as the baseline. | coordinator | m12, docs | — |
| **V1** | **Defaults review and one "detailed" preset.** A table of every setting's default, with the reason and evidence. Changes go in an ADR with a before-and-after build. Optional features stay off by default, but one supplied preset, `detailed`, turns on seasons, style packs (`--style auto`) and the street detail within the 25% size budget. | coordinator | procgen (preset size and speed, measured against V0) | V0 |
| **V2** | **OpenStreetMap coverage, route flags and building parts.** (a) Route flags: leave out abandoned, unbuilt (proposed, under construction) and indoor roads and railways. Draw disused railways as track, without markings, signals or wires. Count each in QA. Christchurch has 50 abandoned and 21 disused rail segments. (b) Building parts: a spike, then an ADR, because the parts are drawn in place of the outline, never both. *Done as a spike; ADR 0154 is parked for a later decision (owner, 30 December).* (c) Regenerate the coverage list, which still has counts from 0.140.0, and make its check fail when a model is added without updating it. | procgen | coordinator reviews `features/` and the adapter | — |
| **V2b** | **The missing OpenStreetMap items** (owner, hub #65, 02:07Z and 02:24Z 31 December): add all or most of the common tags with a physical form that we don't draw ([osm-tag-usage](reference/osm-tag-usage.md)), with test areas where our sites lack them. First one ADR for the new feature types (a `structure` type, with the Overture class as `class`; paving as new `road` classes; small things as `furniture`), with docs' counts as evidence, and OSM2World's supported tags compared with our coverage list (docs, before the ADR; pitch markings, helipads, runways and pylons are among them): tanks and masts on a mapped building start at its roof; heights come from LiDAR or defaults, as they are almost never mapped; turbines only with `generator:source=wind`; artwork by `artwork_type`; runway pieces joined before markings. Then one PR per item, each with a test site and pictures through the real viewer: **flora** tanks, silos, water towers, masts and towers, wind turbines, pylon models, plain statues and fountains; **procgen** measuring gates, hydrants, signals and minor lines for `detailed`, then the pylon wires, airfield paving, cycle-lane and turn markings, speed humps and doors at mapped entrances; **review** piers, breakwaters, marina pontoons and station platforms, with the rail heights (#301) first; **m12** golf courses (fairway, rough and trees) and mapped street trees where there is no LiDAR; **styles** looks for common building kinds (school, hospital, fire station, boathouse and others, library only); **coordinator** the ADR, sports pitches coloured by `surface` and `sport` (2.9 million uses, all drawn as grass today; 194 courts at Wellington; court lines then go to procgen after its markings), our own OpenStreetMap request for the tags Overture leaves out, building parts (V2(b), unparked), roof shapes without LiDAR, bus stations, and the stage changes styles asks for (round plans, open sides, raised floors). | coordinator | flora, procgen, review, m12, styles, docs | V5a for the ADR's evidence fields |
| **V3** | **Build from an outline only.** (a) Merge the source catalogue and `--official-sources` (ADR 0141, #260), updated for GEDTM30. (b) GEDTM30 v1.3.1 as the default terrain without LiDAR, with the corrected Copernicus model still selectable and old locks still building as they do now. (c) Height datums: each source states its datum and is converted through both geoid grids. The build stops if a grid is missing. Heights use the elevation source's datum unless the user sets another. | coordinator | review (scores), m12 (catalogue entries) | V0 |
| **V3s** | **Species from land cover.** First an ADR (the four land properties, the mapping and mix file formats, the fallback order, the evidence label), which the owner approves before any code. Then the global route (WorldCover, forest type, RESOLVE ecoregions, a mix per biome); New Zealand (LCDB v6.0 with mapping and ecoregion mixes, without a key falling back to global); OSM and inventory trees as recorded species (the old V3); and a helper that drafts a mapping for a new source. **Low plants are placed by land cover too, for v1.0** (owner, 13:05Z): the ground cover stage reads the same land map (procgen, with #310), flora supplies the low-plant mixes and models (kānuka, mānuka, raupō, rushes, sedges). | m12 | flora (NZ scrub, wetland and dune, low-plant mixes), procgen (ground cover stage), styles (mappings for the US, Canada, Luxembourg, then Brazil), coordinator reviews the vegetation stage | V5a (field) |
| **V3f** | **Models from 3DGeo-Flora** (ADR 0149 steps 2 to 4). (a) One release file per model, with version, digest, licence and credit, including the 127 generated models (flora prepares them, m12 publishes). (b) The lock records the library release and the build fetches and checks only the models it needs. (c) Each tree records its model version and digest. (d) Each product copies only the models it uses: the Kaiapoi seasons sample is 355 MB today, 352 MB of it the whole library. The generator code stays in 3DGeo-Tiles until after v1.0, with a test that the local result matches the published digest (this exists). | coordinator | m12, flora | V5a |
| **V4** | **New sites.** Carlisle, Hilo and Musina (section 3). Waipoua (4 × 4 km kauri forest), built once from LiDAR and once from global data. The forest sites (Danum Valley and Sepilok, H.J. Andrews, Sihlwald, Nordmarka) are scored first (V5). All are built in 3D for v1.0 (owner, 13:05Z: "we will ensure there is enough time"), each about 10 to 20 km², with new region profiles for Oregon, Malaysia and Norway that the coordinator reviews. | coordinator (profiles and builds) | review (forest sites, coverage check, disk estimate) | V3, V3s, V5a, bug fixes |
| **V5** | **Validation against independent data.** (a) Score built buildings against the official models at Zurich and Luxembourg: share found, height and roof error. (b) One terrain scoring script for any raster at any site, with the datum conversion, which first reproduces the ADR 0097 figures. Score GLO-30, the corrected model and GEDTM30 at Tapajós and Mamirauá (with held-out shares), the New Zealand, North American and Luxembourg sites, and the forest sites. Results go in `METHODS.md` and each GEDTM30 product states its expected error. (c) Google Open Buildings heights against LiDAR: **done** (Mayagüez: 11,815 buildings, MAE 1.17 m). (d) Tree positions against city inventories not used in the build. (e) **The input-removal experiment** at Zurich (`ch-zurich-roofer`): remove LiDAR, national terrain, imagery, inventory and styles one at a time, then use only the outline and global data. Score against the official buildings and the withheld LiDAR. One table and one figure, from a script anyone can re-run. (f) One results table across all sites. | review | coordinator, m12 (data) | V3 for (b) and (e) |
| **V5a** | **Output fields for v1.0, in one change** (ADR 0150): the licence, credits, version and commit on every product; tree model version, digest and species source; evidence types; `recipe_id`; supplied buildings; a global height. Each part lands as its own small PR. Sites are rebuilt once, when all are in. | coordinator | m12 (model fields), docs (wording) | — (ADR 0150 accepted) |
| **V5c** | **Building models in the tiles** (owner, hub #65, 23:47Z 30 December). (a) Our models (`three_dgeo_tiles.buildings.models`, ADR 0156) placed in place of the reconstructed building, opt-in per build and never on by default. Only records with no open points and a second check are placed. They are matched by their ids, else by overlap with the footprint computed from the model's own solids. Buildings under a model's overhang are capped. Each placed model is credited in the companion, the attribution and the manifest, with observed position and invented shape. (b) Users' own models: a local glTF file with a record of its licence and credit, placed the same way. The build refuses a model with no licence or credit, and a user's model stays in the user's own tiles. One ADR first. No Trimble 3D Warehouse models, and no automated downloads from Sketchfab (owner, 22:16Z). | coordinator | docs (the models and their records), styles (second checks), review (pictures) | V5a |
| **V5b** | **Provenance graph.** First an ADR (recipes, the W3C PROV file format, the viewer chain and filters, the queries), approved before code. Then the graph file; **a provenance graph viewer** in the viewer (owner, 13:05Z 29 December): select a feature as now and follow a link to its provenance graph drawn as a graph, and filter the scene by provenance, for example by choosing the evidence levels shown (the JavaScript graph library is chosen in the ADR); and a query command: which features use a source, and what share of each layer was observed, modelled or invented. Size and build time are measured at Christchurch. | coordinator | m12 (viewer test) | V5a |
| **V5d** | **`--osm-match`: only what the map shows** (owner, hub #65, 00:20Z and 00:42Z 31 December). A build switch that leaves out features placed by rule with no mapped object (the evidence type `invented` in position, ADR 0150 section 3): rule fences and hedges on plot lines, rule-placed lamps, parked cars in generated bays, low plants placed by seed, and so on. A bus shelter then appears only where OpenStreetMap maps a bus stop. LiDAR buildings and trees, and building facades, stay. First an ADR listing every rule-placed feature type and whether the switch removes it, then the switch, in the CLI and the API before V6. Its input is the inverse OpenStreetMap check below. **Inverse OpenStreetMap check** (owner, 00:42Z): OpenStreetMap's documented tags, with their usage, against what our code reads, so that categories missing only because our test areas lack them are found and ranked (docs, with procgen checking against V2(c)). | coordinator | procgen (rule-placed features), docs (the OSM check) | V5a, V2(c) |
| **V5g** | **Comparison with related projects** (owner, hub #65, 02:33Z 31 December; the related-projects review), **after the freeze, on the release:** Zurich built by us (with LiDAR, without it, and from global data only), by OSM2World, and taken from Re:Earth Buildings, all scored against the official buildings. Height above ground as well as roof level, roof shapes, and share found last (all three take most outlines from OpenStreetMap). The map date and each project's version fixed, and the script published. Needs a reader that splits any 3D Tiles set into buildings, OSM2World installed, and Re:Earth's terms checked before any download. The 0.260.2 figures (96.8% and 94.7% found) are scored again on the release. | review | coordinator | V6 |
| **V6** | **Contract freeze:** review the CLI, the API and the output contract. Anything still changing is settled or marked experimental, and a stability promise goes in `VERSIONING.md`. Check that the frozen API covers what the web page needs. | coordinator | m12 (EDDIE plugin) | V1–V5d, V2b |
| **V7** | **Zenodo: vegetation library.** The 3DGeo-Flora release, with the full description (species, form, size, seasons, regions, how each model is made, photo credits, the EZ-Tree notice, formats and limits). | m12 | flora | V3f, V6 |
| **V8** | **Zenodo: building styles.** Freeze the packs (a record of every pack version and lock digest), check a sample against photos (pass, adjust or drop), then the packs, catalogue, survey tables and documents under CC BY 4.0. | styles | coordinator | V6 |
| **V9** | **Release basics and the other Zenodo records.** A current `STATUS.md`, with the old log and history documents moved to `docs/history/`. A citation file. A contributor guide, including how to add a country and write a land cover mapping. A release checklist. A statement of how AI agents were used and reviewed. Zenodo texts for the software and the example products. `CLAUDE.md` points at this plan once it merges. | docs | everyone | V6 for the records |
| **V10** | **Web page,** built last, on the frozen API, in time for the paper. At 1.0, ask for listings in Geoscope (through its maintainer) and Roam Here, with a public page and live example scene, the summary, sources, formats, and the code and data licences. | to be decided | | V6 |

**Bug fixes before the single rebuild** (they change default products, so they merge before V4's builds):
- one PR for shared walls, thin storeys and wall tops (review; procgen also reviews it). In default products: no diagonal cuts on shared walls, and no stripes from storeys fitted too low. Only with a style pack: wall tops no longer cut window rows, behind the same switch as the gable rule (ADR 0146);
- #327 suggestions 2 and 3: porches through fences or into roads, and doors the colour of their wall (procgen);
- #321: the modelled ground keeps a mound under very large buildings (coordinator);
- #322: template buildings never get a door, so they get no porch or balcony either (coordinator with procgen);
- hillshade lit from the southern-hemisphere direction at northern sites (coordinator);
- a stated tolerance for roofer's run-to-run differences (coordinator, in `METHODS.md`);
- #301: railways not joining at junctions. A height step was ruled out, and the next suspect is the merging of tracks at junctions (coordinator, if time allows).

## 3. Test sites

| Site | Why | Elevation and canopy | Buildings | Particular points |
|---|---|---|---|---|
| **Carlisle, UK** (7 × 7 km centred on Carlisle Castle) | A new country | Environment Agency LiDAR (OGL) **[verify]** | OSM and Overture, LoD2 from LiDAR | A `gbr` region profile **[verify]**. The castle gets plain LoD2, plus the opt-in fortified look (ADR 0133). |
| **Hilo, Hawaiʻi** | Tropical vegetation with good LiDAR | USGS or NOAA LiDAR (public domain) **[verify]** | OSM and Microsoft US footprints (ODbL) | ʻōhiʻa is in the library. |
| **Musina, South Africa** | Africa, with no LiDAR at all | GEDTM30, with the canopy-height raster | Google Open Buildings with heights | Tests the outline-only route. |
| **Waipoua, New Zealand** (4 × 4 km at NZTM E 1647816, N 6059811) | Kauri forest, testing species from land cover | Northland LiDAR 2018–2020; point cloud coverage to check | none | Built twice: from LiDAR, and from global data. |
| **Wellington, New Zealand** (one 8 × 9 km box, V2b) | Most V2b items in one place | LINZ LiDAR | OSM and Overture | The whole airport (one runway, 81 taxiway lines, 10 aprons), 71 piers, 11 breakwaters, 59 tanks, 26 pylons, 25 platforms, 2 bus stations, 3 marinas and 3 golf courses, and three of our building models (docs' counts, Overture 2026-12-16.0). |
| **Manhattan, New York** (a small area, V2b) | Building parts where there is no LiDAR | Built without its LiDAR, then scored against the LiDAR build | OSM, with 2,593 buildings with parts, 98% of the parts with a height | Measures what mapped parts are worth. |
| **Tararua wind farm, New Zealand** (8 × 9 km, V2b) | Wind turbines | LINZ LiDAR **[verify]** | few | 120 turbines and 109 pylons. |
| **Forest sites:** Danum Valley and Sepilok, H.J. Andrews, Sihlwald, Nordmarka | Terrain error under different forests | National or survey LiDAR (see the GEDTM30 brief) | none | Scored first. Built in 3D if time allows. |

Each site report covers these settings: the defaults, the `detailed` preset, and static versus seasonal.

## 4. Licences

- **Products:** ODbL by default, because they include OpenStreetMap data. A product built with no ODbL data can carry another licence that its sources allow (ADR 0150).
- **Restricted sources:** FABDEM is not supported (CC BY-NC-SA), but users can add it, accept its licence, and get a product marked restricted. A product that mixes such terms with OpenStreetMap data is marked private use only, and `publish` refuses it.
- **Zenodo records:**
  - software: AGPL-3.0-or-later;
  - vegetation and building styles: CC BY 4.0, with each photo under its own licence and the EZ-Tree MIT notice kept;
  - example products: ODbL where they include OpenStreetMap data.
- **Non-commercial data** such as GlobalBuildingAtlas is not used, not even for evaluation.
- **Open question for the OpenStreetMap Foundation (OSMF) licensing group:** may a user's own non-commercial file (for example a city tree inventory under CC BY-NC 4.0) be combined with OpenStreetMap data in one product? Such a product is labelled `ODbL-1.0 AND CC-BY-NC-4.0`, but the label doesn't confirm that the combination is allowed, especially in the feature table (a derivative database). **Interim** (owner, hub #65, 04:19Z 30 December): we recommend adding only open data, or leaving out OpenStreetMap, which needs your own buildings, roads and water files (`docs/licences.md`, *Adding your own data*). The owner is considering a later design in which differently licensed parts are stored separately and merged on the fly (v1.x or v2, partly enabled by 3D Tiles 2); until then, provenance records which licence applies to what.
- **Second OSMF point** (related-projects review): Re:Earth Buildings calls its tiles a "Produced Work" under ODbL (credit, not share-alike). Our products are released under ODbL, and ship a feature table, which may be a database rather than a produced work. Ask which applies to the tiles and to the table separately.

## 5. Order of work

1. **Agree the design.** The owner approves this plan, ADR 0150 and the updated ADR 0141. V0 runs meanwhile.
2. **Work side by side:**
   - V2 (procgen);
   - V3 (coordinator);
   - V3s's ADR and global route (m12);
   - V3f (coordinator, m12, flora);
   - V5a, part by part (coordinator);
   - V5c, building models in the tiles (coordinator), after V5a;
   - V5d, `--osm-match` (coordinator), after V5a, with docs' inverse OpenStreetMap check first;
   - V2b, the missing OpenStreetMap items (coordinator, with flora, procgen, review, m12 and styles), its ADR first;
   - V5(a) building scoring (review), which needs nothing new;
   - V9's STATUS page (docs).
3. **Bug fixes,** then **rebuild once,** after V2b (the owner accepted the delay, 02:24Z 31 December). The full-detail builds of the `detailed` preset run before, as checks and as V2b's baseline:
   - the Amazon sites with GEDTM30;
   - the new sites;
   - the input-removal experiment;
   - the validation table.
4. **More 0.x releases:** the owner tests the products, then styles and vegetation work continues, including items from section 7 marked "later 0.x" (owner, hub #65, 12:17Z 29 December).
5. **Release candidate:**
   - V6;
   - V7, V8 and V9;
   - `v1.0-rc.1`, which goes for further independent review;
   - then 1.0.0, the web page and the paper.

## 6. Checkpoints

- **V1-R1,** after step 2: the defaults table, the preset and the output fields, all in one baseline build.
- **V1-R2,** after step 3: the site reports and the validation table.
- **V1-R3,** after V6: the contract freeze and `v1.0-rc.1`, which goes for independent review before 1.0.0 and the Zenodo records.

## 7. Later 0.x releases, and v1.x

These are parked. Items marked "later 0.x" come back after the owner's testing and before `v1.0-rc.1`. The rest are for after 1.0:
- later 0.x: Indonesian style packs (#324);
- later 0.x: the building gallery's porch and balcony renders (#272);
- the street backlog, including the shelter pad, objects on raised footpaths and #318;
- KTX2 texture compression test;
- crown detection that adapts to forest type;
- moving the plant generator code to 3DGeo-Flora;
- rebuilding only the sites that could use a new or changed plant model (ADR 0149 section 4: today a library change rebuilds the detailed trees of every site);
- more countries and ecoregion mixes;
- CityGML input;
- hardening the web service;
- in v2.0: buildings reconstructed from imagery, and building across many machines.

## 8. Owner's answers (hub #65, 13:05Z 29 December)
1. Plan approved, with a provenance graph viewer added (V5b).
2. ADR 0150: approved (13:34Z). The LRIS key for LCDB follows on 5 January.
3–6. Yes: the generator code stays here until after v1.0; species from land cover opt-in while tested, then on; one `detailed` preset; Waipoua first and **all** forest sites built.
7. Placing plants by land cover is needed for v1.0 (V3s).
8. The owner drafts the citation authors and the AI-use statement.
9. The Earthdata token is valid (expires 21 February 2027). WorldCover and the Copernicus forest type need no token. LCDB needs an LRIS key (see hub #65 for how to supply it).

**Owner's answers (hub #65, 04:19Z and 04:25Z 30 December)**
1. Upgrade roofer before the v1.0 rebuild, with a rule for crane spikes, and tighten back the tests loosened for roofer's run-to-run changes; move to the stable 1.1.0 when it's out.
2. Building parts (ADR 0154) are parked, on the issues register for a later decision; adding them later must not cause problems.
3. The opt-in GUTI script is removed (GUTI stays as a citation).
4. The OSMF question is asked, with the interim advice above (section 4).
5. Grassland is planted only where the land map says it is native: a source-data limit, on the issues register. A few forest-floor plants are welcome ("just a few").

