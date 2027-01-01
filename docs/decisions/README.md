# Architecture decision records

An architecture decision record (ADR) states one decision, why it was made, what was measured and what follows from it. We write one where the [implementation plan](../IMPLEMENTATION-PLAN.md) leaves a choice open, where a test changes a decision, or where a QA threshold is relaxed. The plan stays the contract: an ADR that changes the output contract (plan §5.4 to §5.6) also amends the plan's text, and waits for the project owner's approval.

## Add an ADR

1. Take the next free number. Check the open pull requests as well as this folder, because they hold numbers too (see [Numbers not in this folder](#numbers-not-in-this-folder)).
2. Name the file `NNNN-short-title.md` and start it with `# ADR NNNN: title`.
3. Give the status (`proposed`, `accepted` or `superseded by ADR NNNN`, and who approved it) and the date. Then write the context, the decision, the results or evidence, and the limits.
4. To change an earlier decision, add a dated amendment to its file, or write a new ADR that names it. Mark the older file when a new ADR replaces it.
5. Add a row to this index. When the status changes, update the file and its row together.

## Read the tables

- **Status** is what the file says, with the date of the decision.
- **†** means that the file does not say `accepted`, but the work is merged on `main`.
- **Changed by** lists the later ADRs that amend, replace part of or extend the decision, and the file's own dated amendments. Read those too before you rely on the decision.

## Project, platform and process

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0001](0001-project-naming-and-monorepo.md) | Project naming and monorepo layout | accepted, 2026-12-09 | One repository, `3dgeo-tiles`, with the Python package `three_dgeo_tiles` and the plugin `eddie-3dgeo-tiles`. | — |
| [0002](0002-licence-agpl.md) | Licence AGPL-3.0-or-later | accepted, 2026-12-09 | All code is AGPL-3.0-or-later; GPL tools run only as subprocesses, and some packages (such as `triangle`) are never used. | — |
| [0003](0003-platform-and-environment.md) | Platform (WSL2 + Docker Engine) and environment (pixi) | accepted, 2026-12-09 | Develop in WSL2 on its own file system, with Docker Engine in WSL and one locked pixi environment. | — |
| [0004](0004-poc-scope.md) | POC scope and deferred work | accepted, 2026-12-09 | The first release covers terrain, LoD2 buildings, roads, water, trees, metadata and QA; everything else is deferred. | Several deferred items since built: 0022, 0025, 0039, 0086 |
| [0037](0037-local-ci-until-actions-reset.md) | Local CI until the GitHub Actions minutes reset | superseded by 0056, 2026-12-12 | Run the merge checks locally while the GitHub Actions minutes are used up. | Superseded by 0056 |
| [0056](0056-ci-on-pull-requests.md) | CI on pull requests again | accepted, 2026-12-17 | GitHub Actions CI on every pull request is the merge gate. | — |
| [0109](0109-street-level-realism.md) | Workstream H, street-level realism | accepted, 2026-12-23 | Workstream H adds street-level realism as opt-in detail, measured with fixed before and after views. | 0120 (size and frame-time limits) |
| [0114](0114-regional-building-styles.md) | Workstream I, regional building styles | accepted, 2026-12-23 | Workstream I surveys regional building styles, builds style packs from them and writes a landmark policy. | 0115 (pack format), 0130 (survey rules) |
| [0120](0120-opt-in-budget.md) | A budget for opt-in detail: 25% with every option on | accepted, 2026-12-25 | All opt-in detail together may add at most 25% to product size and to frame time. | — |
| [0130](0130-survey-method-answers.md) | Building-style survey, answers to the method questions | accepted, 2026-12-27 | Eight rules for the building-style survey, with new columns for the basis of shares and evidence. | — |

## Output format and metadata

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0006](0006-output-format.md) | Output format: own GLB writer, explicit quadtree, no POC optimisation | accepted, 2026-12-09 | Write GLB and tilesets with our own code, on an explicit quadtree with one external tileset per layer. | 0016 item 13 (no empty nodes), 0026 (compression) |
| [0008](0008-validation-and-viewer.md) | Validation (3d-tiles-validator) and viewer (CesiumJS + Playwright) | accepted, 2026-12-09 | Every product must pass 3d-tiles-validator with 0 errors, and a CesiumJS viewer is tested with Playwright. | Own note, 2026-12-14 |
| [0011](0011-metadata-schema-id.md) | Metadata schema id is `three_dgeo_tiles`, not `3dgeo_tiles` | accepted, 2026-12-09 | The metadata schema id is `three_dgeo_tiles`, because an id may not start with a digit. | — |
| [0012](0012-m2-tiling-and-viewer-details.md) | M2 details the plan leaves open (tiling, viewer, headless tests) | accepted, 2026-12-09 | Sets bounding volumes, feature-id types, viewer toggles and the headless test setup. | 0016 item 13 (replaces item 1) |
| [0021](0021-m10-lit-layer-textures-and-foliage.md) | Base-colour textures on lit layers (§5.4 amendment) and the foliage texture | accepted, 2026-12-11 | Lit layers may carry base-colour textures (plan §5.4), used first for foliage. | 0031 (roof textures) |
| [0025](0025-m10-giro3d-empty-nodes.md) | Empty tileset nodes in Giro3D (keep the collapse) | accepted, 2026-12-11 | Keep leaving out tileset nodes without content; both CesiumJS and Giro3D load the result. | — |
| [0026](0026-m10-glb-compression.md) | Compression in our GLB writer | accepted, 2026-12-11 | Compress GLBs with quantization and meshopt in our own writer, or with quantization alone if meshopt breaks. | — |
| [0041](0041-neutral-anchor-names.md) | Neutral names for the manifest anchor | accepted, 2026-12-13 | The manifest anchor uses neutral names (`projected`, `H`) in place of New Zealand ones. | — |
| [0046](0046-metadata-schema-1-2.md) | Metadata schema 1.2.0, `official` and `procedural` height sources | accepted, 2026-12-13 | Metadata schema 1.2.0 adds the height sources `official` and `procedural`. | 0095 (1.3.0), 0108 (1.4.0 and 1.5.0) |
| [0087](0087-3d-tiles-2-0-position.md) | 3D Tiles 2.0: stay on 1.1 output, guard the inputs, make the version a setting | accepted, 2026-12-20 | Keep writing 3D Tiles 1.1, refuse 2.0 inputs, and make the version a setting. | — |
| [0108](0108-height-source-model.md) | `height_source: model` for heights from modelled sources | accepted, 2026-12-22 | Heights from a modelled source say `height_source: model` (schema 1.4.0, or 1.5.0 when seasonal). | 0145 (set per feature on mixed sites) |

## Pipeline, sources, licences and services

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0010](0010-sources-and-orchestration.md) | Sources, secrets and orchestration | accepted, 2026-12-09 | Pin Overture as the building source, run stages in one process, and take secrets only from the environment. | — |
| [0013](0013-m3-sources-lock-and-fixtures.md) | M3 details the plan leaves open (sources, lock, fixtures) | accepted, 2026-12-10 | Record imagery without downloading it, check coverage and checksums, and keep credentials out of the source lock. | 0045 (builds `lds_wfs`) |
| [0014](0014-m4-stage-runner-prepare-features.md) | M4 details the plan leaves open (stage runner, prepare, features) | accepted, 2026-12-10 | Stages write resumable, deterministic outputs keyed by a fingerprint of their inputs. | 0015 item 11 (replaces item 7) |
| [0019](0019-m9-style-qa-publish.md) | M9 style profile, companion, QA report, publish and LOD tuning | accepted, 2026-12-10 | Defines the style profile, companion layer, QA report, atomic publishing and level-of-detail settings. | — |
| [0050](0050-standalone-api.md) | The standalone service API (M11) | accepted, 2026-12-14 | A FastAPI job service wraps the same `run_build()` as the command line. | — |
| [0051](0051-tiles-stage-fingerprint.md) | The tiles stage fingerprints the lock entries it copies and the version | accepted, 2026-12-15 | The tiles stage fingerprints the lock entries and version it copies into the product. | — |
| [0053](0053-cityjson-citygml-export.md) | CityJSON and CityGML export (spike, issue 12) | proposed †, 2026-12-17 | Export the city model as CityJSON 2.0, with CityGML 3.0 by conversion, as an opt-in. | 0054 (the stage as built) |
| [0054](0054-citymodel-stage.md) | The `citymodel` stage (CityJSON phase 1) | implemented, opt-in †, 2026-12-17 | An opt-in `citymodel` stage writes one CityJSON file per level-1 tile. | 0115 (adds template buildings) |
| [0060](0060-eddie-plugin.md) | The EDDIE v5 plugin (M12) | accepted, 2026-12-17 | The EDDIE plugin runs the core as a subprocess in its own pixi environment. | — |
| [0105](0105-licence-gate.md) | The licence gate for restricted sources | accepted, 2026-12-22 | A build refuses sources with non-commercial, share-alike or no-derivatives terms until the user accepts the licence; ODbL is allowed. | — |
| [0131](0131-osm-tags-source.md) | OpenStreetMap tags read directly, joined to Overture records by id | accepted, 2026-12-27 | An optional source reads OpenStreetMap tags from Overpass at a pinned date and joins them to Overture records by id. | 0142 (adds boundaries) |

## Regions, sites and scale

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0009](0009-coordinates-and-geoid.md) | Coordinate pipeline and mandatory geoid guard | accepted, 2026-12-09 | Process in one projected CRS with geoid heights, write local east-north-up tiles, and stop if the geoid grid is missing. | 0039 (CRS per region), 0079, 0145 (height conversion) |
| [0028](0028-m10-larger-aois.md) | Larger AOIs: Christchurch central and Auckland central, and partitioning | accepted; partitioning step 3 proposed, 2026-12-11 | Adds Christchurch and Auckland, streams the LiDAR, scales budgets with area and defers partitioning. | 0080 (measured at 100 km²) |
| [0039](0039-region-profiles.md) | Region profiles for the processing CRS (Europe plan E0 and E1) | accepted, 2026-12-13 | A region profile holds the CRS, height system, geoid and tiling grid. | 0079 (removes the default region) |
| [0040](0040-zurich-poc.md) | Zurich PoC from swisstopo (Europe plan E2 and E3) | accepted, 2026-12-13 | Zurich is the first site outside New Zealand, built from swisstopo data. | 0041, 0043, 0044 |
| [0042](0042-luxembourg-official-buildings.md) | Luxembourg with the official 3D buildings; building sources | accepted for the PoC, 2026-12-13 | Luxembourg uses the official 3D buildings, which take priority over reconstruction. | 0046 (height sources), 0048 (style) |
| [0065](0065-us-region-and-tucson.md) | The us-utm12 region and the Tucson sources | accepted, 2026-12-17 | Adds the `us-utm12` region for Tucson, with US LiDAR and NAIP imagery. | 0066 (dry rivers), 0068 (vegetation) |
| [0079](0079-no-default-region.md) | No default region; `--aoi-id` in the CLI; a guide to adding a location | accepted, 2026-12-19 | A build must name its region; there is no New Zealand default. | 0097 (sites without LiDAR now supported) |
| [0080](0080-franz-josef-scale-test.md) | Franz Josef 10 × 10 km scale test | accepted, 2026-12-19 | A 100 km² build at Franz Josef was measured; national builds need partitioning. | Own amendment, 2026-12-23 |
| [0093](0093-ca-region-and-ottawa.md) | The ca-utm18 region and the Ottawa sources | proposed †, 2026-12-21 | Adds the `ca-utm18` region and the Ottawa test site. | — |
| [0094](0094-us-utm18-and-burlington.md) | The us-utm18 region and Burlington, Vermont | proposed †, 2026-12-21 | Adds the `us-utm18` region and the Burlington, Vermont, test site. | — |
| [0097](0097-br-region-and-no-lidar-sites.md) | The br-utm21 region and sites without LiDAR (Tapajós) | proposed †, 2026-12-21 | Sites without LiDAR get a point cloud modelled from global terrain and canopy heights, first at Tapajós. | Own amendments, 2026-12-21 to 25; 0108, 0145 |
| [0145](0145-partial-lidar-mosaic.md) | Partial LiDAR, a national source where it covers and the global fallback elsewhere | proposed †, 2026-12-28 | Use national LiDAR where it covers, a global model elsewhere, and convert all heights to one vertical datum. | — |

## Terrain and ground

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0007](0007-terrain.md) | Terrain as textured GLB content meshed with pymartini | accepted, 2026-12-09 | Terrain is textured, unlit GLB meshed with pymartini, and its error is the measured deviation. | 0015, 0030, 0033 (texture), 0110 (lit option) |
| [0015](0015-m5-terrain.md) | M5 terrain details and deviations | accepted, 2026-12-10 | Sets terrain errors, skirts, exact clipping to the area, texturing and QA methods. | 0030, 0033 (texture), 0043 (QA); own amendment, 2026-12-24 |
| [0030](0030-m10-terrain-under-roads.md) | Coarse terrain is lowered under roads and water | accepted, 2026-12-11 | Lower the coarse terrain under roads and water so that it does not poke through them. | 0128 (wider strip under wide streets) |
| [0033](0033-m10-procedural-ground.md) | Procedural ground texture; the orthophoto is colour evidence only | proposed †, 2026-12-12 | Generate the ground texture from mapped land use; the orthophoto gives only its colour. | 0036, 0047, 0097 (wet banks), 0110; own note |
| [0036](0036-m10-car-parks.md) | Car parks as an asphalt ground material with bay lines | accepted, 2026-12-12 | Draw car parks as asphalt with painted bay lines. | 0045 (bay shapes), 0116 (cars) |
| [0043](0043-terrain-qa-outliers.md) | Terrain QA counts points more than 1 m off the mesh apart (option B, dev issue 49) | accepted, 2026-12-13 | Terrain QA measures points within 1 m of the mesh and limits the share of outliers separately. | — |
| [0110](0110-ground-detail-lit-terrain.md) | Close-up ground detail: baked contact shadows; lit terrain with a normal map as a style option | accepted, 2026-12-23 | Bake contact shadows into the ground, and offer lit terrain with a normal map as a style option. | — |
| [0127](0127-ortho-detail-not-adopted.md) | Orthophoto detail on paved and bare ground: tried, not adopted | accepted, 2026-12-26 | Orthophoto detail on paved ground was tried and not adopted. | — |

## Building geometry

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0005](0005-buildings-roofer.md) | Buildings: roofer for LOD2, own LOD1 baseline, no 3dfier | accepted, 2026-12-09 | Reconstruct LoD2 buildings with roofer, and extrude our own LoD1 blocks where it fails. | 0016, 0042 and 0044 (official buildings first) |
| [0016](0016-m6-buildings-roofer.md) | M6 buildings: roofer pin, verified CLI, fallbacks and deviations | accepted, 2026-12-10 | Pins roofer (1.1.0-beta.2 since 30 December 2026) and sets the fallback chain. Amended: repeat builds are exact, and a surface check keeps cranes off roofs. | 0028 (time limit), 0042 (unobserved footprints), 0045 (newer footprints) |
| [0035](0035-m10-streets-guide-layout.md) | Public streets guide the layout of buildings and trees | accepted, 2026-12-12 | Drop a building that lies 25% or more on a public street, and move trees off streets. | — |
| [0044](0044-swissbuildings3d-source.md) | swissBUILDINGS3D 3.0 as a building source for Zurich | accepted, 2026-12-13 | Zurich uses swissBUILDINGS3D 3.0 as its default building source. | — |

## Building appearance and style packs

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0022](0022-m10-building-and-roof-textures.md) | Building facade texture and per-tile roof atlas | proposed †, 2026-12-11 | Facades get a generated texture; roofs get an orthophoto atlas per tile. | 0031 (replaces the roof atlas), 0029, 0034, 0078 |
| [0029](0029-m10-facades-by-class.md) | Facade textures by building class | accepted, 2026-12-11 | Choose the facade pattern (punched, glazed or cladding) by the kind of building. | 0034, 0045 (stadium), 0077, 0078 |
| [0031](0031-m10-procedural-roofs.md) | Procedural roofs; the orthophoto is colour evidence only | proposed †, 2026-12-12 | Roofs use shared generated patterns; the orthophoto gives only the colour. | 0118 (optional relief) |
| [0034](0034-m10-building-variety.md) | Building variety from the style, with per-building random variation | accepted for the code; palettes are proposals, 2026-12-12 | Vary colours and windows from building to building, with settings in the style. | — |
| [0070](0070-sonoran-facades.md) | Sonoran facades: stucco, adobe and brick, set by hand | accepted, 2026-12-19 | Sonoran facades use stucco, adobe and brick colours set by hand. | — |
| [0075](0075-building-archetypes.md) | Building archetypes | accepted, 2026-12-19 | Classify buildings into eleven archetypes, each with a confidence from its evidence. | 0076 (Swiss register), 0077 |
| [0076](0076-swiss-building-register.md) | The Swiss building register (GWR) as archetype evidence | accepted, 2026-12-19 | The Swiss building register is the first direct evidence for archetypes. | — |
| [0077](0077-archetype-facade-groups.md) | Facade groups from the archetype (opt-in per style) | accepted, 2026-12-19 | A style may choose the facade group from the archetype. | — |
| [0078](0078-wall-fitting.md) | Facades fitted to the walls, with plain party walls | accepted, 2026-12-19 | Fit facades to whole window bays and storeys, and leave party walls plain. | — |
| [0115](0115-building-style-packs.md) | Building style packs: the format | accepted as a format, 2026-12-23 | Defines building style packs: weighted looks per archetype, used only when a style names a pack. | Seven own amendments, 2026-12-26 to 28; 0133, 0144 |
| [0118](0118-roof-relief-not-adopted.md) | Roof relief by normal maps: tried, not adopted (H3) | accepted, amended, 2026-12-23 | Roof relief by normal maps was not adopted at first, then kept as an optional style key that is off by default. | Own amendment, 2026-12-25 (reverses the decision) |
| [0133](0133-landmark-looks.md) | Landmark looks by OpenStreetMap tag | accepted, 2026-12-27 | A pack may give a building a look by its OpenStreetMap tags, such as a castle. | 0136 (generic list), 0137 (draws parapets), 0156 (models of single buildings are a separate thing); own amendment, 2026-12-28 |
| [0136](0136-generic-landmark-looks.md) | Generic landmark looks for the whole library | proposed †, 2026-12-27 | One generic landmark look per building type applies in every country, after the pack's own. | 0156 (models of single buildings are a separate thing); own amendment, 2026-12-28 |
| [0156](0156-models-of-single-buildings.md) | Models of single buildings | accepted, 2026-12-31 | Models of well-known buildings, built in code from open LiDAR and openly licensed photographs, each with a record of its sources and rights. No build uses them yet. The Sky Tower is the pilot. | |
| [0137](0137-crenellated-parapets.md) | Crenellated parapets on flat roof parts | accepted, 2026-12-27 | Draw battlements along the outer edges of flat roof parts where a landmark look asks for them. | — |
| [0138](0138-plain-parapets-on-class-looks.md) | Plain parapets on class looks | accepted, 2026-12-27 | A pack's ordinary looks may have a plain parapet, drawn only on template buildings, whose height isn't measured. | — |
| [0139](0139-balconies-on-the-street-front.md) | Balconies on the street front | accepted, 2026-12-27 | Draw balconies on the street front of buildings whose look has them. | — |
| [0142](0142-osm-boundaries-for-style-choice.md) | Country, subdivision and region codes from OpenStreetMap | proposed †, 2026-12-28 | An optional source gives the country, subdivision and county codes for each part of the area. | 0144 (style name in place of a `--boundaries` option) |
| [0143](0143-porches-at-the-door.md) | Porches, verandas, canopies and arcades at the door | accepted, 2026-12-28 | Draw porches, verandas, canopies and arcades at the door, kept to the entrance area. | — |
| [0144](0144-style-auto.md) | `--style auto`, a building style pack per building by where it stands | proposed †, 2026-12-28 | `--style auto` gives each building the style pack of the place it stands in. | 0115 (ridge cap fixes the Basel roof fault), 0145 (LiDAR at Basel) |
| [0147](0147-eaves-soffit-and-fascia.md) | Soffit and fascia under a template roof's overhang | proposed †, 2026-12-28 | Close the underside and edge of the roof overhang on estimated buildings. | — |
| [0148](0148-plinth-band.md) | The plinth band, a look's `base` at the foot of the walls | proposed †, 2026-12-28 | Draw a look's base as a coloured band along the foot of the walls. | — |
| [0157](0157-landmark-look-windows.md) | A landmark look's own windows on the walls | proposed, 2026-12-31 | A landmark look's `windows` block becomes a facade texture of its own, so a church has tall, narrow windows and not its group's; two new window shapes, `lancet` and `arched`. | — |

## Context layer and calibration

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0027](0027-m10-canterbury-style.md) | A provisional Canterbury style profile with an evidence sample | accepted; profile provisional, 2026-12-11 | Calibrate a regional style from open data and record the evidence in the profile; Canterbury is the first. | 0083; profile also changed by 0034 and 0074 |
| [0048](0048-luxembourg-style.md) | A provisional Luxembourg style profile | accepted, 2026-12-14 | Luxembourg gets a provisional style measured from its orthophoto. | — |
| [0055](0055-context-layer.md) | The context layer (analysis only) | accepted for development, 2026-12-17 | Label 100 m cells and street blocks with a mixture of urban contexts. | 0057, 0058, 0069, 0071, 0072 (no longer analysis only) |
| [0057](0057-worldcover-land-cover.md) | Global land cover for the context layer (ESA WorldCover) | accepted, 2026-12-17 | Use ESA WorldCover as land cover for the context layer. | 0069, 0072 (now credited in products) |
| [0058](0058-lcz-and-forest-type.md) | Local Climate Zones and forest type for the context layer | accepted, 2026-12-17 | Use Local Climate Zones as a check and Copernicus data for forest type. | 0072 (now credited in products) |
| [0059](0059-citystack-spike.md) | CityStack/citypy spike: adopt concepts only | accepted, 2026-12-17 | Do not depend on CityStack or citypy; adopt their concepts only. | — |
| [0069](0069-scrub-bare-context.md) | A `scrub_bare` context label for desert scrub and bare ground | accepted, 2026-12-19 | Adds the context label `scrub_bare` for desert scrub and bare ground. | 0072 (labels now affect styles) |
| [0071](0071-context-before-buildings.md) | The context layer runs before buildings, from footprints and nDSM heights | accepted, 2026-12-19 | Run the context stage before buildings, from footprints and height data. | 0072 (no longer analysis only) |
| [0072](0072-context-rules.md) | Context-conditioned building styles (`context_rules`) | accepted, 2026-12-19 | `context_rules` in a style change building styles by urban context. | 0075 and 0077 (archetypes) |
| [0083](0083-calibration-v2-blocked-holdouts.md) | Calibration v2: spatially blocked holdouts and per-context scores (E1) | accepted, 2026-12-19 | Calibrate with spatially separate holdouts and report scores per context. | — |
| [0084](0084-structural-distributions-by-context.md) | Structural distributions by context against held-out evidence (E2) | accepted, 2026-12-20 | Use a separate distribution for a context only where held-out evidence shows that it fits better. | — |
| [0085](0085-render-comparisons-per-context.md) | Fixed-camera, fixed-sun render comparisons per context (E3) | accepted, 2026-12-20 | Compare renders per context with a fixed camera and a fixed sun. | — |

## Roads, rail and streets

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0017](0017-m7-transport-water.md) | M7 transport and water: drape against the rendered terrain, skips and gaps | accepted, 2026-12-10 | Drape roads and water on the rendered terrain, and leave out bridges, rail and water lines. | 0019, 0020 (bridges), 0023 (water lines), 0024 (rail), 0066 |
| [0020](0020-m10-delivery-and-bridges.md) | M10 delivery, and bridge decks from Overture ranges and the LiDAR DSM | accepted, 2026-12-10 | Cut roads along Overture's ranges and build bridge decks from the LiDAR surface. | 0024 (rail decks), 0045 (deck ends) |
| [0024](0024-m10-railway.md) | Railway | proposed †, 2026-12-11 | Draw railways with ballast, sleepers and rails on a profile of at most 1% grade. | 0045 (tunnels) |
| [0032](0032-m10-road-markings.md) | Road markings | accepted, 2026-12-12 | Draw road markings as thin geometry, by road class. | 0119 (crossings), 0129 (parking strips); own note, 2026-12-14 |
| [0045](0045-review-fixes-from-50.md) | Review fixes from dev issue 50 (vegetation, latest source, car parks, fences and parcels, bridges, rail, stadiums, water) | accepted, 2026-12-13 | Fixes from one review: plants in buildings, newer footprints, parking bays, fences, bridge ends, tunnels and shores. | — |
| [0052](0052-transport-roughness.md) | Transport uses every roughness in the style | accepted, 2026-12-15 | The transport layer has one material for each roughness in the style. | — |
| [0119](0119-mapped-crossings.md) | Mapped pedestrian crossings as road markings, as a style option (H3) | accepted, 2026-12-25 | Draw mapped zebra and two-line crossings, as a style option. | — |
| [0128](0128-measured-street-widths.md) | Street widths measured from the ground model | accepted, 2026-12-26 | Measure street widths from the ground model, on by default where its grid is 1 m or finer. | 0129 (records each side) |
| [0129](0129-kerbside-parking-strips.md) | Kerbside parking strips on measured streets | accepted, 2026-12-26 | Draw kerbside parking strips on streets measured wide enough, as a style option. | 0131 (mapped tags win), 0134 (cars) |

## Street furniture, barriers and parked cars

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0038](0038-m10-fences-hedges-walls.md) | Fences, hedges and walls by rules, from OSM and the aerial photo | accepted, 2026-12-12 | Draw mapped fences, hedges and walls, and add others by rule. | 0045, 0102 (hedge leaves), 0126 (gate openings) |
| [0102](0102-hedge-leaf-cards.md) | Hedges as foliage: leaf cards over an inset core | accepted, 2026-12-21 | Draw hedges as leaf cards over a solid core. | — |
| [0112](0112-street-furniture-and-kerbs.md) | Street furniture as an instanced layer, and kerbs (H2) | accepted, 2026-12-23 | Adds an opt-in layer of instanced street furniture, with kerbs and raised footpaths as road options. | 0120 (budget), 0116, 0121, 0122, 0123, 0124, 0125 (more objects) |
| [0116](0116-parked-cars.md) | Parked cars in car-park bays, as a style option (H3) | accepted, 2026-12-23 | Put parked cars in car-park bays, as a style option. | 0134 (kerbside cars), 0140 (new models) |
| [0121](0121-signs-and-bike-stands.md) | Give-way and stop signs and bicycle stands, as furniture options (H3) | accepted, 2026-12-25 | Put give-way and stop signs beside the road facing their drivers, and add bicycle stands. | 0122 (adds signals) |
| [0122](0122-traffic-signals.md) | Traffic signals, with the model chosen by country (H3) | accepted, 2026-12-26 | Place traffic signals by approach, with the model chosen by country. | — |
| [0123](0123-overhead-wires.md) | Overhead wires between mapped poles (H3) | accepted, 2026-12-26 | Hang wires only between two mapped poles that are drawn. | — |
| [0124](0124-small-street-objects.md) | Small street objects, with country models (H3) | accepted, 2026-12-26 | Adds thirteen small street objects, some with a model per country. | 0125 (adds gates) |
| [0125](0125-gates-across-the-way.md) | Gates, barrier arms, blocks and cycle barriers across the way (H3) | accepted, 2026-12-26 | Place gates, barrier arms, blocks and cycle barriers across the way they close. | 0126 (opens the fence) |
| [0126](0126-gate-gaps-in-barriers.md) | An opening in a mapped barrier at a mapped gate | accepted, 2026-12-26 | Cut an opening in a mapped barrier at a mapped gate, as a style option. | — |
| [0134](0134-kerbside-parked-cars.md) | Parked cars in kerbside parking strips | proposed †, 2026-12-27 | Put parked cars in the kerbside parking strips, as a style option. | — |
| [0140](0140-parked-cars-reshaped.md) | Parked cars reshaped | accepted, 2026-12-28 | Rebuild the parked cars with sloped bonnets, pillars and round wheels, still generic. | — |

## Water

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0023](0023-m10-water-channels.md) | Water lines as narrow channels | accepted, 2026-12-11 | Draw mapped water lines as narrow channels as wide as their class. | 0066 (dry channels) |
| [0066](0066-dry-channels.md) | Wet or dry water features, and dry beds | accepted, 2026-12-18 | Decide from imagery and LiDAR whether each water feature is wet, and draw the dry ones as dry beds. | 0067 (more evidence) |
| [0067](0067-sentinel2-water-evidence.md) | Sentinel-2 water evidence for the wet-or-dry decision | accepted, 2026-12-19 | Use Sentinel-2 water frequency for that decision where aerial evidence is missing. | — |
| [0117](0117-water-waves.md) | Water waves, a normal map of the ripple pattern, as a style option (H3) | accepted, 2026-12-23 | Add a normal map of the ripples to water, as a style option. | — |

## Vegetation: detection, forms and distance

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0018](0018-m8-vegetation.md) | M8 vegetation: detection details, ownership, archetypes and seeds | accepted, 2026-12-10 | Find trees as canopy-height peaks, add canopy patches, and draw three generated tree forms. | 0019, 0047, 0065 (unclassified points), 0068, 0086 (instancing) |
| [0047](0047-northland-rural-appearance.md) | Northland rural, a non-urban site: distant bush, mangroves, open water and river mouths | accepted, 2026-12-13 | Improve distant bush, mangroves, open water and river colours for a rural site. | 0049 (canopy surface) |
| [0049](0049-mid-canopy-option.md) | Mid-level canopy surface (standard) | accepted, 2026-12-14 | Show a canopy surface at the middle levels, on by default. | — |
| [0068](0068-arid-vegetation.md) | Arid vegetation (wires and poles out of the fallback, desert tree forms, a Sonoran style) | accepted, 2026-12-19 | Keep wires and poles out of the vegetation, and add desert tree forms and a Sonoran style. | 0070 (facades) |
| [0073](0073-vegetation-contexts.md) | Vegetation contexts | accepted, 2026-12-19 | Give each tree a vegetation context, which is recorded only. | 0074 (used in styles) |
| [0074](0074-tree-context-rules.md) | Context-conditioned tree styles (`tree.context_rules`) | accepted, 2026-12-19 | `tree.context_rules` in a style change trees by context, first for Canterbury shelterbelts. | — |
| [0098](0098-amazon-style.md) | An opt-in Amazon terra firme style | proposed †, 2026-12-21 | Adds an opt-in style for Amazon terra firme forest. | 0097 (ground and water colour) |
| [0099](0099-closed-canopy.md) | Closed canopy, a surface with emergents (spike) | proposed (spike), amended †, 2026-12-21 | Try a closed canopy surface with only the tallest trees standing out. | 0100 (trees close up), 0101 (distance switch) |
| [0100](0100-allometric-crown-fill.md) | Allometric crown fill for closed forest | proposed †, 2026-12-21 | Fill oversized crowns in closed forest with trees on a jittered lattice. | Own amendments, 2026-12-24 and 2026-12-31 (every site without LiDAR) |
| [0101](0101-vegetation-detail-distance.md) | Vegetation detail distance, a user setting with a mid-range form | accepted, 2026-12-21 | Detailed trees reach a distance the user sets, with a simpler form in the middle range. | 0107 (shrub patches) |
| [0106](0106-patch-outline-smoothing.md) | Smoothed outlines for low vegetation patches (opt-in) | proposed †, 2026-12-22 | Smooth the stepped outlines of low vegetation patches, as an option. | 0107 (close up) |
| [0107](0107-patch-shrubs-near.md) | Low vegetation patches as instanced shrubs close up (opt-in) | proposed †, 2026-12-22 | Draw low vegetation patches as instanced shrubs close up, as an option. | 0100 (lattice jitter) |
| [0132](0132-grass-tufts.md) | Grass and tussock tufts as library models | accepted, 2026-12-27 | Adds fifteen grass and tussock tufts to the tree library. | 0135 (places them) |
| [0135](0135-grass-tufts-on-open-ground.md) | Grass tufts on open ground (the groundcover layer) | accepted, 2026-12-27 | An opt-in `groundcover` layer places tufts on open ground, in tiles as fine as level 5. | — |

## Vegetation: tree library, species and seasons

| ADR | Title | Status | Decision | Changed by |
|---|---|---|---|---|
| [0081](0081-seasonal-tree-palette.md) | Seasonal tree palette (`tree.season`) | accepted, 2026-12-19 | A style may colour trees by season, from the date the imagery was captured. | 0091, 0092, 0103, 0104 |
| [0082](0082-instanced-detail-trees-spike.md) | Instanced detail trees: phase 0 spike | accepted, 2026-12-20 | A spike showed that instanced detail trees work, so they go ahead. | 0086 (built) |
| [0086](0086-instancing-phase1-library-tint.md) | Instanced detail trees, phase 1 (part A1): shared library, tint, crown-shape variants, budget | accepted, 2026-12-20 | Adds a shared, versioned library of instanced detail trees with a triangle budget. | 0088, 0091 (choice by species), 0101, 0111 (own folder), 0149 (own repository) |
| [0088](0088-tree-library-a2-pine-and-photo-textures.md) | Instanced detail trees, phase 1 (part A2): retuned pine, photo textures from NZ open images, models as data | accepted, 2026-12-21 | Improves the pine, adds credited photo textures and keeps the model list as data. | 0090 (fingerprint), 0111 (own folder) |
| [0089](0089-tree-library-a3-desert-plants-and-textures-from-anywhere.md) | Instanced detail trees, phase 1 (part A3): desert plants for Tucson, photo textures from anywhere | accepted, 2026-12-20 | Adds desert plant models, with photo textures allowed from any country. | — |
| [0090](0090-tree-library-model-batch.md) | Instanced detail trees: the approved model batch (palms, tree fern, pōhutukawa, multi-stem, weeping, rain tree) | accepted, 2026-12-20 | Adds the approved batch of palms, tree fern, pōhutukawa and others. | 0091 (choice by species) |
| [0091](0091-species-points-and-style-species-weights.md) | Species-point input and style species weights for detail trees (plan) | accepted, 2026-12-20 | Choose tree models by species, from species points or from weights in the style. | 0111 (files moved); own amendment, 2026-12-28 |
| [0092](0092-autumn-phenology-time-slider.md) | Autumn phenology and the seasons time slider | accepted, 2026-12-21 | One tileset holds all seasons, and the viewer's time slider colours it. | 0095 (far trees), 0103 (switch); own amendments, 2026-12-24 and 25 |
| [0095](0095-far-tree-seasons.md) | Seasons for the far trees | accepted, 2026-12-21 | Far trees carry season codes per vertex, so that they change with the slider. | 0108 (schema 1.5.0) |
| [0096](0096-amazon-model-batch.md) | The first Amazon model batch | accepted, 2026-12-21 | Adds seventeen generated Amazon tree models, chosen only by species. | — |
| [0103](0103-season-slider-switch.md) | The season time slider from one switch, with site temperatures found automatically | accepted, 2026-12-21 | `--season time-slider` turns seasons on and finds the site's temperatures by itself. | 0104 (leaf habit) |
| [0104](0104-leaf-habit-land-cover-and-species-areas.md) | Deciduous or evergreen from land cover, and user species areas | accepted, 2026-12-22 | Decide whether a tree is deciduous from its species, a user's file, forest-type data or the style, in that order. | — |
| [0111](0111-tree-library-folder.md) | The tree library as a sub-product in its own folder | accepted, 2026-12-22 | The tree library has its own folder, version, lock file, catalogue and triangle budgets. | Own amendment, 2026-12-24; 0149 (models fetched from 3DGeo-Flora) |
| [0149](0149-flora-library-and-model-provenance.md) | The plant library in its own repository, and each model's version, hash and credit in the product | accepted, 2026-12-29 | The models move to 3DGeo-Flora releases, pinned by a lock and fetched by `acquire`, and each tree, manifest and ATTRIBUTION records its model's version, digest and credit. | |
| [0150](0150-v1-output-fields.md) | One combined change to the output fields for v1.0 | accepted, 2026-12-30 | Licence, credits, version and commit on every product; tree model version, digest and species source; four evidence-type columns; `recipe_id`; supplied buildings; a global height. One approval and one rebuild. | |
| [0153](0153-global-ground-and-height-datums.md) | The global ground without LiDAR, and height datums (V3b, V3c) | accepted, 2026-12-31 | GEDTM30 v1.2 (30 m; its scale tag ignored) as the default ground without LiDAR, the corrected Copernicus model selectable; no mixed ground under forest (owner); the NAD83 ellipsoid step, and North American placement (#347, owner approved); each product states its expected ground error. | |
| [0155](0155-detailed-preset.md) | The `detailed` preset (V1) | accepted, 2026-12-31 | `--style detailed`: the default style plus workstream H's street detail and building styles by region; no seasons. +11% size, +16% time at Kaiapoi. Styles with packs fetch `osm.way_tags` for landmark looks. | |
| [0158](0158-reference-licences.md) | The licences of the plant library's sources | accepted, 2026-12-31 | `reference_licences.json`: a licence per host or per item; only CC BY (any version from 31 December), CC0 or public domain (owner); a Wikipedia page only beside an open source; judgement calls recorded; old references `unchecked` and checked in batches; a test enforces new entries. | |
| [0159](0159-v2b-structures.md) | Structures and the other missing OpenStreetMap items (V2b) | accepted, 2026-12-31 | A new `structure` type (piers, platforms, tanks, towers, masts, pylons, turbines) in an optional stage; statues, fountains and golf pins as furniture; airfield paving and bus stations as `road`; pitches by surface in the ground; never drawn twice (building share rules); heights from tags, then LiDAR, then defaults; evidence per ADR 0150; our own OSM request for the tags Overture lacks. | |
| [0160](0160-anchor-check-over-a-disc.md) | The terrain anchor check reads the vertical chain over a disc | accepted, 2027-01-01 | `vertical.anchor` tests the median of mesh minus DEM within 20 m of the anchor, not one point, with the same 0.15 m limit: a datum error moves it fully, one steep spot does not (Auckland Domain: 0.22 m at the point, −0.014 m over the disc, LiDAR RMSE 0.078 m). | |
| [0161](0161-glass-roof.md) | A glass roof for glasshouses | accepted, 2027-01-01 | A roof material `glass` that only a look gives: the `glasshouse` look's roofs are drawn as glazed panes in the look's own colour, never the aerial photo's (Auckland Wintergardens: two houses change, 180 buildings do not). | |
| [0113](0113-species-priors.md) | Species priors from open city tree inventories | accepted, 2026-12-23 | A command writes the species mix of the nearest city's tree inventory for a site. | — |

## Numbers not in this folder

- **0061 to 0064** were reserved for the EDDIE plugin work and never used.
- **0141** (official-sources catalogue) and **0146** (gable ends without window rows) are in open pull requests: #260 and #275.
