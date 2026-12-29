# Status

**Current milestone:** release preparation for 0.1.0 (the human, dev issue 62: repository and history check, methods documentation, versioning after FloodA5), then M12 (needs the human's EDDIE instance). M11 done (dev PR 64).
**Last updated:** 2026-12-14 (M10 exit)

## Milestones

| Milestone | State | Review checkpoint |
|---|---|---|
| M0 Machine bootstrap | Done 2026-12-09 | R1 (with M1) |
| M1 Scaffold, environment, CI | Done 2026-12-09 (dev issue 2, tag `m1-done`) | R1: approved 2026-12-09 (dev issue 3) |
| M2 Walking skeleton (Cesium) | Done 2026-12-09 (dev issue 5, tag `m2-done`) | R2: approved 2026-12-10 (dev issue 6) |
| M3 Sources, acquisition, lock, fixtures | Done 2026-12-10 (dev issue 7, tag `m3-done`) | |
| M4 Prepare + canonical features | Done 2026-12-10 (dev issue 8, tag `m4-done`) | |
| M5 Terrain | Done 2026-12-10 (dev PR 9, tag `m5-done`) | |
| M6 Buildings LOD1 + LOD2 | Done 2026-12-10 (dev PR 10, tag `m6-done`) | R3: approved (dev issue 11; follow-up dev PR 12) |
| M7 Transport + water | Done 2026-12-10 (dev PR 13, tag `m7-done`) | |
| M8 Vegetation | Done 2026-12-10 (dev PR 14, tag `m8-done`) | |
| M9 Style, companion, QA, POC acceptance | Done 2026-12-10 (dev PR 15, tag `m9-done`) | R4: approved 2026-12-10 (dev issue 16) |
| M10 Quality and scale | Exit 2026-12-14 (tag `m10-done`): items 1–15 merged; sites Kaiapoi, Christchurch, Auckland, Zurich, Luxembourg, Northland rural | M10 checkpoint: approved 2026-12-14 (dev issue 62) |
| M11 Standalone API | Done 2026-12-14 (dev PR 64, tag `m11-done`, ADR 0050) | |
| M12 EDDIE v5 plugin | Done 2026-12-17 (PR #17, tag `m12-done`, 0.3.0, ADR 0060; M12 agent, in parallel with Phase 2). R5 open: #21 | R5 |

## Phase 2 (session `impl`; started 2026-12-17)
- The human approved Phase 2 and a second agent for M12 on 2026-12-17. The two run in parallel; CLAUDE.md "Two agents in parallel" has the rules (0.2.2). M12 writes its own section.
- **Partial LiDAR (ADR 0145, PR #270, 0.228.0; owner, hub #65, 2026-12-28 01:45Z):** an observed national source over the modelled global fallback, per height role. Basel tripoint, measured:
  - **Conversion:** swisstopo LN02 to EGM2008, −0.506 m at the AOI centre; the probe checks each process (GDAL and PDAL drop the step unless the grids are on PROJ's path).
  - **Seam:** terrain 64% from swissALTI3D; median step 1.42 m, p95 4.20 m. The limit is 5 m: the first run stopped at 47.97 m (GLO-30 read as ellipsoidal once the grids were on; fixed by warping same-datum sources horizontally only).
  - **Coverage:** Swiss data covers 100% of the Swiss part, 70% of the French and 82% of the German part of the AOI.
  - **Products:** 1,847 roofer LoD2.2 buildings (none before); `height_source` measured for 1,169 buildings, modelled 784, procedural 60; trees 3,897 measured and 1,420 modelled; roof DSM p90 0.36 m; QA pass.
  - **Interim limit:** no street widths on a site with mixed ground models.
- **Tree library folder (ADR 0111, 0.62.0; hub #47, owner decision 2026-12-22):** m12 leads a vegetation model library expansion (the 25 commonest genera first), and this session owns the integration.
  - `vegetation/library/` holds `VERSION`, `models.json` and `taxa.json` (moved, unchanged), a new `catalogue.json` and `library.lock`, plus README, CHANGELOG and LICENCE.
  - Budgets: 20k / 12k / 8k triangles per model size, and 700 for mid twins.
  - No output changes. A unit test rebuilds the 25 generated models against the lock.
  - **Species priors (ADR 0113, 2026-12-23):** `3dgeo-tiles species-priors` writes the nearest open-inventory city's genus and species mix as species areas (inventory layer by default, GBIF as fallback). Christchurch central: 149 taxa. Opt-in; products are unchanged unless a config uses it.
  - **Mamirauá (ADR 0097 amendment, 2026-12-24; PR #132, draft; M14 item 5, the owner's option (a)):** 8.7 km² on the north bank of the Rio Solimões around km 6–10 of EBA transect 1012, two thirds in the Mamirauá reserve. Build: 76,369 trees, 876 canopy patches, the river (2.74 km², level from modelled water returns), 1 building, no roads; validator 0/0, QA pass, 264 s stage time, peak 1.8 GB, 178 MB. Fixes: globe-spanning Overture records; roadless AOIs; GLO-30's flattened water is not ground, with a nominal bed 1 m below it (`modelled_terrain` algorithm 5). Against the EBA LiDAR (reported, not gated): ground under forest −5.0 m (median; −8.2 m before the water fix), canopy height +0.2 m. Raw GLO-30 is +8.5 m under forest, as at Tapajós. The canopy-share ground correction is asked as a P2 decision on hub #24. The oxbow lake is not in Overture.
  - **FLONA check (ADR 0097 amendment, 2026-12-24):** TAP_A03 lies wholly outside the Floresta Nacional do Tapajós, 2.85 km from its boundary (ICMBio federal UC limits, December 2026). The AOI note's "National Forest" wording is to be fixed with the next Tapajós rebuild.
  - **Water memory (ADR 0080 amendment, 2026-12-23):** Franz Josef `water` peak 11.77 → 4.08 GB (bounded terrain-mesh cache #121; banded `interior_samples` #127). Output unchanged.
  - Library 1.5.0: models made here are CC BY 4.0 (the owner, hub #47); the model bytes are unchanged. A full rebuild of 1.4.0 from the local models and textures folders matched `library.lock` byte for byte.
  - Next: EZ-Tree recipes, texture sources and a `library build` command in the folder.
- Order: CLAUDE.md PR (0.2.2), Decisions batch 1, CityJSON phase 1 (ADR 0053) and the context layer (plan workstream B).
- **Decisions batch 1 (#16), answered 2026-12-17:** all as recommended (P2-1 to P2-13). Köppen–Geiger is left out until the authors confirm the licence (P2-12; the human emails them).
  - Merged: PR 22 (CI on PRs again, ADR 0056, 0.3.3), PR 15 (`docs/PHASE2-PLAN.md`, 0.3.4) and PR 19 (deny rules, 0.3.5).
  - GitHub Pages serves `main` `/docs`.
- **CityJSON phase 1 (PR 18; ADR 0053 accepted, ADR 0054):** an opt-in `citymodel` stage.
  - Merged 2026-12-17 as **0.4.0** (release v0.4.0), on the human's approval (#23, P2-14). It is an additive change to plan §5.6.
  - The CityJSON Extension resolves on Pages.
  - Review checkpoint **P2-R1 is #24**.

  | Site | Files | Buildings | CityJSON | Invalid buildings | Stage |
  |---|---|---|---|---|---|
  | Kaiapoi | 12 | 4,642 | 34 MB | 1.8% | 25 s |
  | Christchurch | 30 | 22,209 | 134 MB | 2.9% | 82 s |
  | Auckland | 63 | 52,485 | 553 MB | 4.0% | 272 s |
  | Luxembourg | 9 | 5,455 | 114 MB | 0.07% | 117 s |
  | Zurich | 9 | 5,121 | 219 MB | 0.47% | 130 s |

  - All five sites pass QA, with every file cjval-valid and CityGML schema-valid.
  - The 3DCityDB round trip keeps the same counts (Kaiapoi, Auckland).
  - Peak memory is at most 3.6 GB.
- **Context layer (PR 20, 0.4.1; ADRs 0055, 0057–0059):** analysis only (`analyze-context`). It covers B1 (cells, blocks, metrics, label mixture), B2 (WorldCover, LCZ v3.0.0, CGLS forest type) and B3 (the CityStack spike: concepts only).
  - **Unknown cells:** at most 2.6% on all five sites (Northland rural was 42.9% before WorldCover).
  - **LCZ agreement**, label or runner-up, cells: Kaiapoi 85%, Christchurch 72%, Northland 79%, Zurich 71%, Luxembourg 65%.
  - **New:** `acquire --only` adds a source to an existing lock. The new sources were added to the five sites' locks this way, and every other entry is unchanged (backups: `source_lock.json.bak-pre-worldcover`).
  - **Review checkpoint:** P2-R2 (#25), approved 2026-12-17. The GIS layers stay on the workstation, not released.
- **Checkpoints:** P2-R1 (#24, the city model) approved 2026-12-17.
- **Tucson baseline (PR 28, 0.4.4; ADR 0065):** step 3 (F1).
  - **Sources:** USGS 3DEP LiDAR (EPT on AWS), the 3DEP 1 m DEM and NAIP 2023 at 0.3 m; public domain, no keys.
  - **Region:** `us-utm12`, with GEOID18 composed.
  - **Build:** QA pass, validator 0 errors; 753 s; 4.65 GB.
  - **New:** the vegetation class-1 fallback (plan §6.8), filtered by NAIP NDVI, and a DSM from the LiDAR.
  - **Fixed:** the attribution QA blocker from PR 20.
  - **Known gaps** (for C and D): the dry river renders as water; desert vegetation uses temperate archetypes; the context labels have no desert class (10% of cells called `agricultural`).
  - **Review checkpoint:** #29, answered 2026-12-17: go on to step 4, with four changes:
    - fix the tree close-up that saw through the ground;
    - add close-ups of buildings and the river (0.4.5);
    - detect dry rivers from imagery and LiDAR, with Sentinel-2 colour where neither exists;
    - add a second AOI with a golf course and pools: the Catalina Foothills.
- **Catalina Foothills baseline (0.4.7; ADR 0065, second AOI):** 7.3 km² around La Paloma Golf Club.
  - **Build:** QA pass; 716 s; 4.24 GB.
  - **Gaps:** the washes render as water (ADR 0066 is next), and Overture maps only 28 pools.
  - **Viewer:** every test passes. The first full run stalled after the street close-ups; the remaining three tests then passed on their own (bridges skipped: none 15 m or longer).
- **Dry channels (ADR 0066; 0.5.0; P2-15 approved 2026-12-18):** every water feature is judged wet or dry from NAIP NDWI and LiDAR first-return density; dry ones become opaque beds coloured from the ortho.
  - **Tucson:** 66 dry and 30 wet (pools); 19.1 ha of dry bed.
  - **Catalina Foothills:** 79 dry and 28 wet; 4.9 ha of dry bed.
  - **Other sites:** they keep their wet water unless their LiDAR is dry and the source tags the feature intermittent.
- **Sentinel-2 water evidence (ADR 0067; 0.6.0):** a 10 m water frequency from 59 clear 2023 scenes, as evidence where there is no NIR imagery. It confirms water but cannot rule it out (Christchurch: no water seen on the Avon or on 22 of 22 drains), so it makes a feature dry only with the intermittent tag.
  - **Against NAIP and LiDAR:** Tucson 84% agreement (S2 only), 89% (S2 + LiDAR); Catalina Foothills 92% and 93%. The errors are almost all dry channels left wet.
  - **Builds:** both QA pass, validator 0 errors and 0 warnings. One Tucson feature changes to dry (67 dry, 29 wet).
- **Arid vegetation (ADR 0068; 0.7.0):** the LiDAR fallback drops wires, bridge decks and poles. Most Tucson "trees" over 20 m were wires and towers.
  - **Archetypes:** palm, desert broadleaf, desert shrub and columnar succulent, with `tree.shape_rules` (palms from their measured shape).
  - **Style:** a provisional `styles/sonoran.json`, measured from NAIP over Tucson; desert yards have walls, and hedges only from evidence.
  - **Builds** (`--style styles/sonoran.json`): both QA pass, validator 0 errors and 0 warnings; viewer passes.
    - Tucson: 21,049 trees (570 palms, 592 poles dropped).
    - Catalina Foothills: 47,565 trees (242 palms, 396 poles dropped).
- **Desert context label (ADR 0069; 0.7.1):** `scrub_bare` covers open desert scrub, bare ground and mapped scrub. Tucson: 96 cells (12%), 80 of them were `agricultural`. Northland mangroves stay `water`.
- **Sonoran facades (ADR 0070; 0.8.0):** stucco, adobe and brick walls, set by hand (OSM tags too few facades to measure); fewer windows; more roof tile. Both US builds QA pass, validator 0/0.
- **Deciduous in every season (ADR 0091 §1 follow-up; 0.30.0; PR #68):** a tree's model is the same leaf-on and leaf-off.
  - **Fault:** the evergreen filter on detail models applied only to trees drawn bare, so in a leaf-on build a tree that is bare in winter could be an evergreen model (found in #65's seasons pictures: a tī kōuka in summer, an ash in winter). Christchurch with species weights: 10,340 of 68,001 trees changed model between the two builds.
  - **Fix:** `season.deciduous_of` is drawn in every season; a drawn taxon's leaf habit (`tree_taxa.json`) decides; `stage.candidate_models` filters on it. Vegetation algorithm 17.
  - **Christchurch, canterbury 0.15.0:**
    - leaf-on: 5:25 (cached stages), validator 0/0, QA pass, 1,333 detail tiles, max 1,991,432 triangles, none over budget;
    - leaf-off: 23:59 (buildings re-ran: style change), validator 0/0, QA pass, 1,309 detail tiles, max 1,361,907, none over budget, 44,247 trees bare.
  - **Check:** 0 of 68,001 trees differ in detail model between the two builds. Bare: every *Quercus*, *Acer*, *Platanus* and *Betula* tree. Never bare: *Pittosporum*, *Eucalyptus*, pōhutukawa, tī kōuka.
  - **Gap:** 734 deciduous conifers (*Taxodium* 448, *Metasequoia* 286) are bare pines: there is no deciduous-conifer model.
- **Licence gate (ADR 0105; PR p2-licence-gate, stacked on #83; the owner on hub #22):** a source or user file with a non-commercial, share-alike (not ODbL) or no-derivatives licence stops the build until the user accepts it: `--accept-licence <id>`, a typed confirmation on a terminal, or `accept_licences` in a service request.
  - **The marking:** an accepted product carries `output_licence` in `attribution.json`, `manifest.json`, the QA report, the build result and the viewer's attribution, and an "Output licence" section in ATTRIBUTION.md. QA blocks a product whose restricted sources aren't marked.
  - **Free-text licences:** a descriptor may declare `licence_terms`. It's written to the lock only when declared, so existing locks, fingerprints and products are unchanged.
  - **Tests:** 13 unit; one integration (an NC species-area file on the Kaiapoi fixture is refused, accepted and marked, and published without marking it is blocked).
  - **The GUTI add-in** (`scripts/guti_species_areas.py`): it writes a species-area file for an AOI from the nearest GUTI city's species, weighted by how many cities each is in. It reads the spreadsheet with the standard library and checks its md5.
    - **Christchurch:** its GUTI city is 1.6 km away, and 415 of 420 species resolve. The build is refused (exit 2) until CC-BY-NC-4.0 is accepted; typing the id on a terminal works.
    - **Porirua:** refused, because the nearest GUTI city is 322 km away.
    - **Not built:** a Christchurch product, because disk is at 79% and its vegetation work is 141 GB. The integration test covers an accepted, marked build.
  - **Viewer:** the notice is the first line of the attribution panel, in bold amber (`docs/evidence/licences/viewer-output-licence.jpg`: a Porirua product served with a marked `attribution.json`, checked 2026-12-22).
  - **Approved:** P2-27 (the contract fields). GUTI is CC BY-NC 4.0: the owner confirmed it in the Wiley published version (hub #22); its figshare record states no licence.
- **Deciduous or evergreen from land cover, and user species areas (ADR 0104; PR p2-leaf-habit; the owner on hub #32, P2-25):** a tree's leaf habit comes from the first that knows: its drawn taxon, a user species area, the Copernicus forest type (for trees of its leaf type), or the style.
  - **Species areas:** a GeoJSON (CRS84) of polygons with `species_weights`, `deciduous_share` or both (`vegetation.species_areas`, with licence and attribution). They are fingerprinted, credited in ATTRIBUTION and `licence_refs`, and recorded in QA. The QA rule on `licence_refs` now also accepts user files the product credits.
  - **Porirua, three builds** (`--season time-slider`; QA pass, validator 0 errors):
    - **Land cover decides nothing:** every tree is in a "no forest" (5,349), "unknown" (3,821) or "mixed" (2,309) cell, so the land-cover build equals the style-only one.
    - **With the example bush polygon** (`docs/examples/porirua-native-bush.geojson`): 737 trees inside, drawn as kānuka 146, māhoe 149, karamū 102 and pittosporum 52. 449 were decided by taxon and 288 by the area's share. Deciduous trees go from 5,989 to 5,597.
  - **Ottawa (sampled, no rebuild):** land cover can decide up to 4,866 of 23,682 trees (deciduous broadleaf 5,383, evergreen needleleaf 4,480 and mixed 6,138 at the trees).
  - **Renders, 20 July** (`docs/evidence/seasons/porirua-species-area-july.jpg`): the gully's lower and middle slopes keep their leaves. Trees outside the polygon (upper slopes, the second view's hillside) stay bare, as they should.
  - **Fixed on the way:** the taxa table had *Fuchsia excorticata* as evergreen. A species rule may now set its own leaf habit (`tree_taxa.json` 1.1.0).
- **Seasons for the far trees (ADR 0095; 0.47.0; PR #72; approved by the owner on hub #32, 2026-12-21, P2-20):** the owner's request on hub #24 (2026-12-20 21:35 UTC), then their colour feedback (23:25 UTC).
  - **What:** in a seasonal product every merged vegetation vertex carries a season code (`_FEATURE_ID_1`, label `phenology`):
    - merged trees: their own code, 0 on the trunk;
    - mid-canopy L1/L2: the code of the nearest tree whose crown, widened by half a grid step, reaches the vertex;
    - canopy patches: 0.
  - **Finding (CesiumJS 1.148):** once a custom shader is set, a primitive-level feature-ID set without a property table fails to load (`CustomShaderPipelineStage.getAllPropertyIds` reads `propertyTables[id].class`). So the set points to a small `phenology` table (row c decodes code c), in schema 1.3.0, in seasonal tiles only. The shader guard is `HAS_INSTANCING || HAS_FEATURE_ID_1`, so buildings, terrain and older products are untouched.
  - **Ottawa:**
    - **Build:** QA pass, validator 0 errors and 0 warnings; the vegetation and tiles stages in 2:53.
    - **Coded vertices:** L1 54,119 of 92,780 (58%), L2 146,859 of 284,476 (52%), merged L3 trees 1,064,937 of 1,965,132 (54%).
    - **Renders from 700 m:** green on 17 Jul; red and yellow to the horizon on 11 Oct; thinning on 27 Oct; bare on 10 Dec, the conifers still green. In 0.32.0 the far canopy stayed green at the peak (`docs/evidence/seasons/ottawa-rockcliffe-far-*.jpg`).
  - **Softer autumn colours (owner):**
    - **Roughness:** the instanced leaves take the style's `tree.roughness` (fixed at 0.9 before; every style had 0.9).
    - **`tree.season.autumn_value`:** scales only the autumn tones in the viewer; it reaches the viewer as `extras.phenology.autumn_value` when it is not 1.0, and the URL parameter `autumn=` overrides it.
    - **Style:** `eastern-ontario` 0.2.0 sets roughness 1.0 and 0.7.
    - **Before/after** (same trees, a copy of the style at 0.1.0, 11 Oct): yellows and oranges muted, greens unchanged, near and far matching (`docs/evidence/seasons/ottawa-rockcliffe-tone-{near,far}.jpg`; validator 0 errors).
  - **Unchanged:** products without seasons (the writer's output is byte-identical without the set; unit tests), and 0.31/0.32 products in the new viewer.
- **Vegetation detail distance (ADR 0101; PR #79, merged as 0.46.0 on the owner's approval on hub #32, 2026-12-21; the owner on hub #24 and #32):** the switch from merged far-form trees to instanced trees is at about 117 m today (L3 error 2.0).
  - **Measured** (Edge on the RTX 5070, densest cell, 300 / 700 / 1,200 m): with the switch at about 1 km (error 17), Ottawa drops from 60 to 20.2 / 19.8 / 24.9 fps (tileset memory 0.26–0.41 → 0.75–0.89 GB), and Tapajós from 60 to 33.1 / 29.4 / 31.2 fps (0.27–0.33 → 0.38–0.41 GB).
  - **Inspected** (`docs/evidence/vegetation-lod/switch-117m-vs-1km.jpg`): the detailed trees look far better at 700 m, but full detail to 1 km halves the frame rate. The instanced Amazon trees render dark blue-grey against a green far form.
  - **Built:** `vegetation.instancing.detail_distance_m` (default 1000; error = distance ÷ 58.5) and a mid-range level (`mid_range`, default on, `near_distance_m` 150): each model's low-poly twin (16–58 triangles; cones for conifers, columns for cacti, leafless models as they are) at the model's own size, in `<cell>.mid.trees.glb`, with the detailed trees below it. Library `1.4.0-mid6`; the plain library is unchanged.
  - **Colours, measured on real builds** (luminance of the trees that change between two builds with a switch moved): the leaf cards' cutout made detailed crowns 0.72 of an opaque crown, so their tint gets a gain of 2.06 (hue kept); twins at 0.9 on screen; every step within about 16%. The viewer writes sRGB, so screen brightness goes as factor^(1/2.2). Twins' crown normals lifted, as opaque ellipsoids read blue-grey in Tapajós. Vegetation algorithm 19; the season clamp widens to 2.5.
  - **Measured after** (same cameras): Ottawa 59.9 / 59.9 / 59.4 fps, Tapajós 59.9 / 60 / 59.6 fps (vsync cap; one earlier Ottawa 300 m run gave 49.6). Tileset memory: Ottawa unchanged, Tapajós +6 to +13%. QA pass, validator 0 errors.
  - **Inspected** (`docs/evidence/vegetation-lod/{ottawa,tapajos}-before-after.jpg`): Ottawa has individual autumn trees out to 1 km instead of smooth green blobs from 117 m; the twins read somewhat brighter and more saturated than the detailed trees in front. Tapajós twins are green, close to the far form. Ottawa's far form beyond 1 km stays green (far seasons are PR #72).
  - **Tests:** unit 753, integration 74, viewer 7 (9 skipped locally). Approved by the owner on hub #32 (P2-24).
- **The season slider from one switch (ADR 0103; PR #81; the owner on hub #32):** `build --season time-slider` turns on the detailed trees, sets the style's season mode and finds the site's monthly temperatures.
  - The temperatures come from the first that exists: the profile, the cache, a bundled ERA5 table of the 12 test sites (within 25 km), one Open-Meteo fetch (cached), or latitude.
  - The 12 EZ-Tree models were checked: they reproduce byte for byte from the committed presets (108 files).
  - **Porirua** (M12's profile, AOI and lock from PR #77; sources hard-linked from M12's data folder into `~/3dgeo-data-season`): temperatures from the bundled table; maritime regime, colour peak 4 June, leaf-out 26 August. QA pass, validator 0 errors, 157 MB, 5,989 deciduous trees on the generic profile.
  - Renders on 15 Jan, 1 May, 4 Jun, 20 Jul and 20 Sep (`docs/evidence/seasons/porirua-through-the-year.jpg`): green, then olive-yellow at the peak, bare in July, green in September; 52–60 fps.
  - **Open:** the default deciduous share (Canterbury's 0.6) also strips native hillside bush in Porirua's winter. A lower NZ share, or one from land cover, is a follow-up.
- **Hedges as foliage (ADR 0102; PR #80, merged as 0.39.0; the owner on hub #32):** a hedge was a box with a foliage texture, "a green wall" up close.
  - **Built:** cut-out leaf cards (the tree library's fine-leaved card) over each hedge's sides and top, 8 per m², 0.4 m, pushed up to 0.25 m out and tilted, around a box core inset to 0.6 × 0.85. One more primitive per barrier tile (`alphaMode: MASK`); `barriers.hedge_cards`, on by default; barriers algorithm 5.
  - **Measured (Kaiapoi, 1,612 hedges, 27 km):** about 1.6 M more triangles in the barrier tiles; 60 fps at 12 m and 30 m from two hedges (Edge on the RTX 5070), with and without cards. QA pass, validator 0 errors.
  - **Inspected** (`docs/evidence/hedges/kaiapoi-hedges-before-after.jpg`): the first settings (broadleaf card, 3 per m²) still read as a wall with a few large leaves; the final ones read as a leafy mass with a broken outline.
- **Tapajós TAP_A03 without LiDAR (ADR 0097, proposed; PR #75, draft; plan M14 and D4):** the first build from modelled sources.
  - **Region `br-utm21`:** SIRGAS 2000 / UTM 21S, EGM2008 heights; h − H = −17.81 m at the check point.
  - **Sources:** the `url_cog` and `modelled_terrain` adapters read GLO-30 and the Meta/WRI canopy height as AOI windows and write terrain, surface and 35 classified LAZ tiles. The terrain is GLO-30 over open ground, filled under the forest by a plane trend plus normalised convolution.
  - **Build:** 1:44 (vegetation 79 s, peak RSS 2.2 GB); validator 0/0; QA pass. It holds 151,563 trees, 356 canopy patches, 6 buildings (LoD1) and 1 road; water and barriers are empty layers.
  - **Fixes on the way:**
    - samplers clamp their window into the raster (a road left the prepared DEM);
    - an AOI without water gets an empty water layer;
    - with a modelled point cloud, the QA checks against LiDAR ground and roofs are info.
  - **Renders inspected** (`docs/evidence/amazon/tapajos-first-build.jpg`): the forest and clearing pattern and the road are right. The clearings are bare brown (no imagery yet), and the default style draws temperate trees (54,638 conifers). Next: ground colour from Sentinel-2 or WorldCover, and an Amazon style with the 0.35.0 models.
  - **`height_source: model` (P2-23, approved by the owner on hub #24, 2026-12-22 03:55 UTC; ADR 0108):** heights measured on a modelled source now say `model`. Metadata schema 1.2.0 → 1.4.0; seasonal 1.3.0 → 1.5.0. Tapajós rebuild: 50,555 trees, 1,727 canopy features and 6 buildings all `model`; validator 0/0, QA pass. Unit 836 and integration 76 pass.
  - **M14 exit criteria adopted (P2-22, the owner on hub #24, 2026-12-22):** items 1–2 met on #75. Item 3: tiles within budget, but the GPU benchmark needs the owner's machine (after about 5 Jan). Item 4 is done (2026-12-23; ADR 0097 amendment): against the 2018 airborne LiDAR and GEDI, the modelled ground is about 8 m high (median 8.45 m against LiDAR, 8.75 m against GEDI) and the canopy is about 6 m low under forest. Reported, not gated. Item 5 (Mamirauá) comes after 1–3. GLO-30 redistribution is verified (2026-12-22, from the licence PDF): Article 4 allows reproduction, distribution, publication and adaptation, free, with no NC/SA/ND terms. Article 6 requires the "produced using Copernicus WorldDEM-30 …" notice and the liability sentence, which are now in the descriptor's attribution.
  - **Crown density (algorithm 4):** one modelled return per 1 m cell left most 0.5 m CHM cells empty, so every lone return became a tree top: 151,563 trees, about 300/ha, against the canopy raster's ~20 peaks/ha in closed forest. With 2 × 2 returns per cell: 19,578 trees, median crown radius 4.3 m, P99 20.5 m (3,295 above 10 m). The forest then shows flat merged crowns with gaps, and the 2–6 m canopy values over pasture make low trees in the clearings (`docs/evidence/amazon/tapajos-crown-density.jpg`). The 1 m canopy raster is too smooth for single-tree detection: this is the evidence for the canopy REPLACE spike (a closed canopy surface plus emergents; hub #24).
  - **Closed canopy spike (ADR 0099, proposed):** with `vegetation.closed_canopy` (off by default; Tapajós: emergents ≥ 25 m, patches ≥ 5 m), the canopy patches cover all the canopy and only the emergents stay trees. The build has 860 emergents and 132 patches; QA pass. From a distance it reads as closed forest with emergents, and the clearings stay clear (`docs/evidence/amazon/tapajos-closed-canopy.jpg`). Flaws: one flat surface colour, L2 seams, stair-step edges in regrowth, and disc crowns.
  - **The owner's review of ADR 0099 (hub #24) and allometric crown fill (ADR 0100, proposed):** individual trees are preferred close up, and the canopy surface is only the far view (from about 1 km). `vegetation.crown_fill` (off by default) replaces oversize watershed crowns with trees on a global jittered lattice. At Tapajós (0.25 × height, 8 m): 50,555 trees, at most 290 per 128 m tile; closed canopy without seams; QA pass (`docs/evidence/amazon/tapajos-crown-fill.jpg`). A per-cell greedy fill was rejected: it gave duplicate IDs at the L2 seams and took 17 minutes. Low regrowth stays blocky patches.
  - **Ground colour and style:** Sentinel-2 true colour (S2B 2024-07-14, 0.05% cloud) as the ground evidence at 2 m, and the opt-in `styles/amazon.json` (ADR 0098): no conifers; 130,326 broadleaf, 10,669 columnar and 10,568 palms; 20 taxa (Protium 24,561 … Ceiba 528); QA pass (`docs/evidence/amazon/tapajos-amazon-style.jpg`). A crown-shape palm rule failed here (137,071 palms), because the modelled crowns are narrow, so palms come from the archetype share.
  - **Low regrowth outlines (ADR 0106, proposed; opt-in `vegetation.patch_smooth_m`, Tapajós 2 m):** patch outlines are closed, opened and simplified instead of following the 0.5 m raster. Patch outline vertices go from 147,622 to 20,296 (−86%) and patch area grows from 0.224 to 0.234 km² (+4.3%, gaps closing; corrected: a first count included the 6.8 km² of canopy surfaces); validator 0/0 and QA pass on both builds. **Seen in the renders** (`docs/evidence/amazon/tapajos-patch-smoothing.jpg`): the stair-steps and the chequer of small blocks are gone, but sparse regrowth now merges into continuous patches, and the patches are still flat slabs. Softer edges or shrubs close up are next.
  - **Regrowth as shrubs close up (ADR 0107, proposed; the owner chose it on hub #24):** with instancing on, each regrowth patch in the near tiles (within 150 m) is drawn as instanced shrubs on a 3 m global lattice, and the mid and far levels keep the smoothed slab. Shrubs are the models' low-poly twins by default (`form: twin`). Tapajós: 26,042 shrubs over 1,685 patches (0.234 km²); largest near tile 0.20 M triangles, none over budget; near tiles 56.8 MB; validator 0/0, QA pass. **Seen** (`docs/evidence/amazon/tapajos-patch-shrubs.jpg`): the full models read dark slate (sparse leaf cards; bent normals were tried, changed it by about 2 levels, and were reverted), while the twins give green rounded crowns in the tone of the surroundings. The mid-range level carries the same shrubs (88 tiles, max 0.27 M triangles, 25.2 MB), so the switch to the slab is at the 1 km detail distance, as for the trees (`docs/evidence/amazon/tapajos-patch-shrubs-mid.jpg`).
  - **Canopy against the 21 December budget (hub #24), instanced build with shrubs:**
    - L1: 12 tiles, max 32 k triangles, 1.5 MB in all.
    - L2: 30 tiles, max 33 k triangles, 5.3 MB in all.
    - L3 (merged crowns): 88 tiles, max 124 k triangles (the estimate was 100–115 k) and 1.72 MB (cap 8 MB), 82.2 MB in all.
    - Mid twins: 163 tiles, 25.4 MB.
    - Near: 313 files, 38.9 MB, max 0.20 M triangles.
    - Every level is within budget. Frame rates need the owner's GPU: ADR 0101 measured 29–33 fps for Tapajós at 300–1,200 m, before the shrubs, which add near tiles only.
- **The first Amazon model batch (ADR 0096; 0.35.0):** 17 generated models in 8 forms, the third step of the owner's work plan (hub #24).
  - **Budget check first (posted on hub #24):** at 100–120 crowns/ha a 128 m detail tile holds 165–200 fillers and 8–41 emergents; with fillers under 600 triangles that is 0.18–0.53 M, under the 2 M limit. Full-weight models in the far L1 tiles would be 5–26 M, so the canopy design needs a low-poly emergent level (about 120 triangles at L1, about 1 k at L2).
  - **Models:** canopy fillers 526–568 triangles; Brazil nut alive / dying / dead 1,196 / 980 / 684; umbrella emergent with buttress fins 894; palms 336–2,544 (*Euterpe*, *Oenocarpus*, *Attalea*, babaçu, the açaí clump, buriti); *Cecropia* 1,420; snag 300; stump 60.
  - **Selection:** species or state only (`by_shape: false`; the new `state` field: dying, dead, cut), so no existing product changes its trees. Library 1.4.0.
  - **Fault found:** flat bark parts must wind like `Builder.tube`, or the lit face is culled (the first buttress fins rendered black). A test checks it.
  - **Checks:** unit suite 746 passed; lint and mypy clean; the line-up (`docs/evidence/amazon/amazon-models-lineup.jpg`) inspected: crowns, states, palms and the lit fins as intended.
- **Burlington, the autumn spike's second site (ADR 0094, proposed; 0.33.0; PR #73):** New North End, 3.5 km², and the `us-utm18` region.
  - **Spikes (verified 2026-12-21):**
    - **LiDAR:** USGS 3DEP `VT_Statewide_1_A23` (QL1, flown April 2023, EPT on AWS) covers the AOI; `VT_Statewide_2_A23` does not. Classes 1, 2, 7, 9, 18 and 20, with no vegetation classes, so the class-1 fallback with NDVI applies (as in Tucson). Lake Champlain at 30.0 m (NAVD88).
    - **Geoid:** GEOID18, as in `us-utm12`; h − H = −29.10 m at the check point.
    - **Imagery:** NAIP 2023 for Vermont (0.3 m, RGBN) through the Planetary Computer.
    - **Licences:** all public domain (USGS, USDA).
  - **Climate normals:** ERA5 1991–2020 monthly means at 44.46 N, 73.16 W (Open-Meteo archive API, CC BY 4.0; Copernicus C3S). Peak 14 Oct (day 286, 0-based; T* 10.6 °C); spring base 12 May (day 131).
  - **Acquire:** every source at 100% of the AOI. The first acquire hit its time limit after the four NAIP tiles (6 GB) but before writing the lock; a re-run now reuses complete files (`download` with the caller's size; `stac_api` asks the server for it).
  - **Build** (eastern-ontario 0.1.0, Ottawa's species weights; instanced detail trees): 462 s, peak RSS 4,575 MB, 126 MB, QA pass, validator 0 errors and 0 warnings.
    - **Trees:** 18,608 (9,948 round broadleaf, 6,344 conifer, 2,316 columnar) and 76 canopy patches.
    - **Buildings:** 1,424; 97.4% of those over 30 m² at LoD2.2.
    - **Phenology codes:** 12,018 trees: red-orange maples 2,536, yellow maples 1,603, red oak 788, generic 3,114.
  - **The City's tree layer:** it has no licence, so it informed only a check kept off GitHub (ADR 0094). A Burlington style needs open counts.
- **Ottawa, the autumn spike's main site (ADR 0093, proposed; 0.32.0; PR #71, stacked on #70):** Rockcliffe Park and New Edinburgh, 3.9 km², the first Canadian site.
  - **Spikes (verified 2026-12-21):**
    - **LiDAR:** CanElevation COPC in EPSG:2959 with CGVD2013 heights (product specification §6.2; water at 42.26 m).
    - **DEM and DSM:** the HRDEM project COGs in EPSG:3979.
    - **Imagery:** DRAPE 2024 through Ontario's ImageServer, flown 20 May 2024 (in leaf, not leaf-off).
    - **Geoid:** CGG2013 (`ca_nrc_CGG2013n83.tif`, not CGG2013a); h − H = −32.54 m.
    - **Licences:** OGL-Canada, OGL-Ontario and OGL – City of Ottawa.
  - **Acquire:** 41 downloads, all sources at 100% of the AOI, except the LiDAR index at 99.92%.
  - **Fix found by the first build:** prepare read every DEM as the region's CRS, so the HRDEM window fell outside the AOI (nodata 100%). A DEM in another map projection now keeps its own CRS and nodata; Tucson's EPSG:26912 is read as before.
  - **Build** (eastern-ontario 0.1.0, the instanced detail trees as in the Christchurch demo): 2:43 with the earlier stages cached (8:38 for the first full build), peak RSS 3.2 GB, QA pass, validator 0 errors and 0 warnings, product `90486792836e7715`, 85 MB.
    - **Trees:** 23,682 (median 15.2 m; 13,163 round broadleaf, 7,467 conifer, 3,052 columnar) in 430 detail tiles (max 1,994,376 triangles).
    - **Phenology codes:** 15,929 trees: red-orange maples 3,304, yellow maples 2,095, generic 4,184.
    - **Site:** peak 11 Oct (day 283, 0-based), spring base 11 May (day 130), continental, T* 10.41 °C.
  - **Renders** (`~/3dgeo-data/catalogue/season-ottawa/rockcliffe`; strip and the peak frame in `docs/evidence/seasons/`, 0.66 MB): green on 28 Jun and 21 Sep; colour from 3 Oct; at the peak, sugar and red maples are red-orange, Norway and silver maples yellow, spruces and pines dark green; the reds deepen by 18 Oct and thin by 27 Oct; bare on 10 Dec; in leaf on 31 May. Far trees stay green (ADR 0092).
- **Autumn phenology and the seasons time slider (ADR 0092, accepted; 0.31.0; PR #70, merged; P2-19 approved):** the owner's go-ahead on hub #24 (2026-12-20). One seasonal tileset; the viewer draws the season.
  - **Rule (Model T):** peak of colour where ERA5 1991–2020 daily normals fall to T* = 10.5 + 0.2 (45 − |lat|) °C; spring where they rise through 10 °C, plus 7 days. Predicted peaks against observed: Burlington 14 Oct (12 Oct), Montréal 10 Oct (12 Oct), Toronto 19 Oct (20 Oct), New York 26 Oct (1 Nov), Washington 1 Nov (28 Oct), Atlanta 9 Nov (5 Nov), London 4 Nov (31 Oct), Berlin 23 Oct (20 Oct), Christchurch 1 May (about 25 Apr), Arrowtown 7 Apr (25 Apr), Tempe 7 Dec (10 Dec); Ottawa Rockcliffe 11 Oct.
  - **Normals licence (checked 2026-12-21):** Open-Meteo archive API, CC BY 4.0; ERA5 credited to Copernicus C3S. Only the twelve monthly means are stored.
  - **Spikes (verified 2026-12-21, `reference/spikes/phenology-feature-id`):** a labelled instance feature-ID set reaches a CesiumJS 1.148.1 CustomShader (`fsInput.featureIds.phenology`); `#ifdef HAS_INSTANCING` keeps non-instanced layers out of the shader (without it they fail to compile). Validator 0/0.
  - **Christchurch central** (canterbury 0.15.0 with `mode: time_slider`, Christchurch normals): 34:17 (all stages re-ran in a fresh output folder), peak RSS 3.3 GB, validator 0 errors and 0 warnings, QA pass, product `cff8f6ea09d8d3a3`.
    - Site: peak 1 May, spring base 6 Oct, continental (coldest month 5.9 °C, just under the 6 °C maritime line).
    - 44,247 trees carry a phenology code (28 profiles; generic 10,850), the same number drawn bare in #68's leaf-off build. 1,333 detail tiles, max 1,991,432 triangles, as in the leaf-on build (the same models).
    - Detail tiles 23.9 MB against 16.6 MB leaf-on (+44%: leaves and bark apart, the second set); vegetation layer +5%.
    - **Renders** (`scripts/evaluate/season_renders.py`, `docs/evidence/seasons/`): green on 16 Jan; first yellows by 11 Apr; orange and red from 1 to 17 May, thinning after the peak; bare on 30 Jun; in leaf again on 26 Oct. Evergreens never change. Far trees (merged meshes) stay green.
    - **GPU (RTX 5070, Edge, uncapped; 16 views, the four densest cells):** shader on (8 May) median 78.3 fps, minimum 64; `season=off` median 83.1, minimum 64.5. About 6% median.
  - **Viewer test:** `test_season.py` builds its own three-tree product; maple and oak go red at the peak and bare in winter, the evergreen and the bark never change.
  - **Next:** Ottawa Rockcliffe as its own PR (spikes done: CanElevation COPC in NAD83(CSRS) / UTM 18N with CGVD2013 heights, OGL-Canada, 9 tiles; DRAPE 2024 16 cm through the Ontario image service, flown 20 May 2024, so early leaf-on; the City's tree inventory, 3,702 trees with common names). Then Burlington (analysis only) and the catalogue exemplars.
- **Species input, step 2: style species weights (ADR 0091; 0.29.0; PR #67):** opt-in through the style.
  - `tree.species_weights` (schema; per context rule too): a taxon is drawn per tree within its archetype, from its own stream; the model is chosen among that taxon's models; `style_choices.taxon_drawn` records it (drawn, not observed). Vegetation algorithm 16.
  - Weights: `sonoran` 0.2.0 from City of Tempe counts (29 keys), `canterbury` 0.15.0 from CCC counts (64 keys), by `scripts/evaluate/species_weights.py`.
  - **Tucson:** 9:07 (buildings re-ran: style change), validator 0/0, QA pass, 447 detail tiles, max 1,984,114 triangles, none over budget. Cabbage tree 4.2% → 0, pōhutukawa 3.8% → 0, feather palm 0 → 0.6%, weeping 0 → 1.7%, palo verde : mesquite 48.7 : 6.0 → 33.0 : 21.8 (%).
  - **Christchurch:** 33:33 (buildings re-ran), validator 0/0, QA pass, 1,333 detail tiles, max 1,991,432, none over budget. Pōhutukawa 11.9% → 0.5%, cabbage tree 10.8% → 2.0%, oak 11.6% → 19.1%, ash 10.0% → 17.9%, weeping 0 → 0.2%.
  - A fixture test checks that adding weights changes no other choice.
- **Species input, step 1: plan and taxon resolver (ADR 0091; 0.28.0; PR #66):** no product change.
  - **Plan (ADR 0091, accepted on hub #22, 2026-12-20):** species points (`tree_points`, an `arcgis_feature` adapter, one-to-one matching to crowns) and style species weights (`tree.species_weights`), in three PRs; model choice only, no contract change.
  - **Resolver:** `vegetation/taxa.py` and `tree_taxa.json` 1.0.0 (species → crown form → archetype → model). It is built from the M12 tree scan: 328 genera, 31 forms, species and cultivar rules. Silver birch is not weeping.
  - **Coverage** (`docs/assessments/taxa-coverage.md`): Christchurch, Tempe and Auckland resolve 100%, but by construction, since the table was built from them. Gold Coast is the independent check: 94.6% of named trees resolve (66.3% before 13 subtropical genera were added; 66% of its records have no name). Taipei has common names only: 0% without an alias table, 74% with 15 unverified translations.
  - **Bogotá:** the JBB ArcGIS server timed out on every query on 2026-12-21; retry off-peak.
- **Instanced detail trees: the approved model batch (ADR 0090; 0.27.0; PR #65):** still opt-in. Library 1.3.0 (43 files, 17 MB).
  - **EZ-Tree presets:** pōhutukawa spreading dome (16,780 triangles), small multi-stem to 8 m (12,588), weeping (20,280), rain tree umbrella (10,360; evergreen mode, so no leader spikes through the crown).
  - **Generated** (`vegetation/rosette_models.py`): fan palm with petticoat (2,404), feather palm (1,160), crownshaft palm (612), tree fern (740). Fronds are V-keeled ribbons with alpha-cut textures.
  - **`"by_shape": false`:** weeping, rain tree, crownshaft palm and tree fern are chosen only by species input (planned); catalogue images come from showcase builds (`instancing.only`).
  - **Two faults found and fixed:**
    - thin frond leaflets vanished at small mip levels (the crownshaft palm rendered as a bare pole); a test now requires 25% leaf coverage at 16 px;
    - the library fingerprint missed the generator code, so a texture fix reused stale detail tiles; it now includes it (tested).
  - **Tucson:** 3:22, validator 0/0, QA pass, 438 detail tiles, 24,628 trees, max 1,935,424 triangles per tile, none over budget. Every palm is now instanced (970 fan palms).
  - **Christchurch:** 9:34, validator 0/0, QA pass, 1,327 detail tiles, max 1,919,850, none over budget. Pōhutukawa 8,115, multi-stem 3,875.
  - **Limitations:** shape-only choice puts pōhutukawa in Christchurch and Tucson, and never picks the feather palm; species weights are next.
- **Instanced detail trees, phase 1 part A3 (ADR 0089; 0.26.0; PR #64):** still opt-in. Library 1.2.0.
  - **Desert plants for Tucson** (owner, hub #9), as `tree_models.json` entries:
    - generated: saguaro (16 ribs, two or three elbowed arms; never stretched to the CHM crown), prickly pear (chains of pads), ocotillo (whip stems);
    - EZ-Tree with committed presets: palo verde and mesquite (`desert_tree.json`, two seeds), creosote (`creosote.json`).
  - **Photo textures from anywhere:** seven more Commons sources (CC BY 2.0/2.5, CC0, public domain; no share-alike): saguaro skin, prickly pear pad, mesquite bark, a velvet mesquite leaf (fine leaflets), and oak, aspen and ash leaves. A2's four textures are byte-identical.
  - **One leaf per broadleaf model:** oak, aspen, ash (`pinnate`); jacaranda uses the fine leaflets.
  - **Tucson** (instancing on, shared library): 3:12, validator 0/0, QA pass, 438 detail tiles, 23,658 trees, max 1,988,407 triangles per tile, none over budget.
    - Model use: palo verde 12,487, mesquite 984, saguaro 1,192, prickly pear 350, creosote 327, ocotillo 143; 970 palms keep their archetype.
  - **Christchurch:** 8:26, validator 0/0, QA pass, 1,342 detail tiles, max 1,989,271 triangles (as A2), 11 texture credits.
  - **Renders:** all picks clear (`docs/catalogue/vegetation.md`). Mesquite and creosote first rendered nearly bare; the fine leaf card was made denser (18% to 46% coverage) with fewer, larger cards.
  - **Limitations:** shape-only choice gives palo verde 13 times mesquite's count, and puts tī kōuka in Tucson (1,165 trees). Species weights fix both. Tucson's busiest tile is at 1.99 M of the 2 M budget.
  - **Commands:** `make_textures.py ~/3dgeo-data/textures/trees-a3`; builds with `vegetation.instancing` enabled, shared library, `textures_dir` set; renders with `catalogue_renders.py --key detail_model --range-k 2.4 --pitch -8`.
- **Instanced detail trees, phase 1 part A2 (ADR 0088; 0.25.0; PR #63):** still opt-in.
  - **Pine:** a mature Monterey pine (`pine_mature`, EZ-Tree with committed overrides) beside the narrow one. The 13,866 conifers now split 7,010 narrow and 6,856 mature.
  - **Photo textures** (`make_textures.py`, `texture_sources.json`; `vegetation.instancing.textures_dir`). Each licence was read from the file's own Commons page, and each file is checked against its sha1 before it is opened. No CC BY-SA.
    - needles: Auckland Museum herbarium scan, CC BY 4.0;
    - pine bark: CC BY 4.0;
    - tī kōuka bark: public domain;
    - broadleaf bark: oak, CC BY 4.0.
    - The products credit them in `ATTRIBUTION.md` and `attribution.json` (`assets`).
  - **Models as data** (`vegetation/tree_models.json`, asked for by the owner on hub #9): one entry per model, with crown shapes, species, leaf and bark kinds, and an optional height range.
  - **Tī kōuka rebuilt** (owner, hub #9): a branching trunk, rounded tufts and a dead-leaf skirt; 6,336 triangles.
  - **Fix:** with instancing on, the vegetation fingerprint now includes the tree library's inputs. Before, a new library silently reused A1's detail tiles. Default fingerprints are unchanged.
  - **Christchurch, whole AOI, shared library 1.1.0:**
    - leaf-on: 8:23, 1,342 detail tiles, at most 1,989,271 triangles per tile;
    - leaf-off: 8:23, 34,543 trees bare, never as an evergreen model;
    - both: validator 0/0, QA pass, none over budget.
  - **GPU (RTX 5070, Edge, uncapped):** 16 views over the four cells with the most trees. Median 77.9 fps, minimum 61.8 fps; each of the 13 library files was fetched once. (A first run without `--uncapped` measured at the 60 fps vsync cap; not comparable.)
  - **Limitation:** tī kōuka now matches 8,793 trees (was 6,800), too many for Christchurch. Species weights (after the model batch) fix it.
  - **Next (hub #9, #22):** A3 (textures from anywhere, desert plants for Tucson), then the approved model batch, then species-point input and style weights.
- **Instanced detail trees, phase 1 part A1 (ADR 0086; 0.24.0; PR #60):** approved as step A on #59. Still opt-in.
  - **Christchurch central, whole AOI, Canterbury style:** 1,372 detail tiles holding 68,001 trees, at most 1,991,953 triangles per tile, none over budget. Shared mode: 7:47, peak 2.31 GB, 540.3 MB plus the 5.0 MB library once. Bundle mode: 545.3 MB. Validator 0/0 and QA pass in both.
  - **GPU (RTX 5070, Edge, shared mode):** 16 views over the four densest cells, median 69.5 fps, minimum 62.7 fps. Each of the library's 10 files was fetched once.
  - **Fix found on the way:** trees whose archetype has no detail model (mangrove, palm, arid forms) were drawn as an oak; they now stay merged in the detail tiles. Tucson check: see PR #60.
  - **Default products:** tile content unchanged; on the fixture every non-buildings file is byte-identical to `main` (buildings differ run to run, ADR 0016).
  - **Vegetation catalogue** (`docs/catalogue/vegetation.md`, asked for by the owner on hub #9): 8 archetypes and 6 detail models, each with where it is used, source, licence, triangles and a fixed-camera render.
  - **Output contract:** with instancing on, §5.4 (external library buffers) and §5.6 (the `libraries` folder and manifest block in shared mode). Approved by the owner as P2-17 (hub #9, 2026-12-20 01:31 UTC); amendment notes in the plan.
- **3D Tiles 2.0 readiness (ADR 0087; 0.23.0; hub #20, the owner's task):** output stays 1.1, now `tiles.version` (only 1.1 accepted; fingerprinted only when not the default, so default fingerprints and products are unchanged: checked on the fixture against `main`). Official 3D Tiles inputs: 1.0 and 1.1 only; 2.0, glTF entry documents, implicit tiling and unread leaf types fail clearly instead of leaving a silent gap; GLB container version 2 only.
  - **Checked:** our viewer's CesiumJS 1.148.1 and EDDIE's Terria (`terriajs-cesium` 23.0.2) both reject a `tileset.json` with `asset.version` "2.0"; CesiumJS reads 2.0 only through a glTF 2.1 entry document. Validator 0.6.1 reports `ASSET_VERSION_UNKNOWN` for 2.0. So a 2.0 output mode needs a glTF entry document, not just a version switch.
- **P2-R3 evidence (0.22.1):** default against regional style, both built from 0.21.0, for Kaiapoi, Christchurch, Zurich, Luxembourg and Tucson, with E1, E2 and E3 for each. Details: `docs/evidence/p2-r3/README.md`.
  - **E2:** 29 context closer, 89 no clear difference, 0 generic closer; sparse contexts fall back to generic.
  - **E1 against E3:** measured crown colours match the imagery but render grey (lit twice). Canterbury's palette is worse than the default in Christchurch (15.7 against 10.1).
  - **Luxembourg:** 96% of buildings are official LoD2 models with no style.
  - **Default style:** woodland `canopy_shade` streaks on steep slopes.
  - **Fix:** `summarise` counted missing reasons (NaN) and unstyled buildings as fallbacks.
  - **Build peaks:** Luxembourg 14.4 GB (default style), 13.8 GB in calibration.
- **Render comparisons per context, E3 (ADR 0085; 0.21.0):** `scripts/evaluate/render_compare.py` renders two products from the same per-context cameras under the fixed sun, with a contact sheet per context and a report of variants, fallbacks, size and build time.
  - **Kaiapoi, default@1.16.0 against canterbury@0.14.0:** 21 views, 11 sheets.
    - Canterbury's shelterbelt rule shows clearly as rows of conifers.
    - Its orthophoto-measured crown colours render grey-blue and dull (lit twice). Recommendation: correct them for the viewer's lighting before relying on them.
    - Fallbacks are the same in both products, since they come from the evidence.
  - **Step 5 (E1–E3) is done;** next is P2-R3.
- **Structural distributions by context, E2 (ADR 0084; 0.20.0; PR #55):** `3dgeo-tiles evaluate-structure` compares context-conditioned and generic distributions of observed attributes (footprint area, LiDAR building height, tree height, crown radius, height/crown ratio) with held-out blocks. It reports Wasserstein and Jensen-Shannon distances with block-bootstrap intervals over both calibration and held-out blocks.
  - **Christchurch:** context is closer for building heights and footprints in compact low-rise, compact mid-rise (height W1 8.5 → 2.1 m), large low-rise and open low-rise, and for garden and street trees. Other contexts show no clear difference.
  - **Kaiapoi:** one context gain (riparian tree form); the rest is no clear difference.
  - **Rule for workstream C:** context values only where the verdict is "context closer"; otherwise generic, with the fallback recorded.
  - **Resolved:** the force-push for PR #52 (#54) was not needed: the spike went in as PR #57 (0.22.0); #54 closed.
- **Calibration v2, E1 (ADR 0083; 0.19.0; PR #53):** holdouts are split by street block or context cell, not by feature ID. Held-out ΔE is reported per context with block-bootstrap 95% intervals; sparse contexts are pooled as `unknown`.
  - **Kaiapoi:** roofs 7.2 → 5.7 calibrated; trees unchanged.
  - **Christchurch:** roofs 7.9 → 6.3; trees 15.7 → 4.7; residential roads 21.6 → 4.8. The Kaiapoi calibration does not carry to other imagery.
  - **Context-fitted roof palettes** roughly halve the ΔE in compact low-rise (5.0 → 2.6), compact mid-rise and large low-rise, with no change in open low-rise.
  - **Memory:** the colour sampler now bounds its windows, and Christchurch calibrates at 2.8 GB peak; it reached about 20 GB before and had to be stopped.
  - **Blocked:** the external review's seven acceptance criteria are not in either repository; asked in the decisions batch.
- **Instanced detail trees, phase 0 spike (ADR 0082, accepted; 0.22.0; PR #52, replaced by PR #57):** the owner's go-ahead on hub #9. It is opt-in (`vegetation.instancing`), and no default product changes. Christchurch, two L3 cells (Hagley Park edge; street trees), split into 128 m detail tiles with `EXT_mesh_gpu_instancing` and `EXT_instance_features`.
  - **Models:** EZ-Tree (MIT, headless), a Poly Haven jacaranda (CC0, 3.9 M → 26 k triangles) and a cabbage tree generated in code. The library is shared by relative `uri`.
  - **Results:**
    - CesiumJS fetched each library file **once** (10 files, 5.2 MB).
    - Detail trees tiles are 15-46 KB (41 MB in all when the models are embedded).
    - Validator 0/0; QA pass; picking returns tree IDs.
    - SwiftShader frame rate 0.91 → 0.40 (CPU only).
  - **GPU check (Windows Edge, RTX 5070, uncapped):** instanced trees median 70.6 fps (minimum 65.6), against 77.3 for the archetypes. The go/no-go is met.
  - **Owner's decisions** (hub #9) are in ADR 0082; phase 1 follows them.
- **Seasonal tree palette (ADR 0081; 0.18.0):** plan D3, opt-in `tree.season`. With `mode: imagery`, deciduous trees are drawn leaf-off when the imagery was flown in a leaf-off month, judged from the lock's capture window by hemisphere. Canterbury 0.14.0 opts in: round broadleaf 60% deciduous, columnar 80%.
  - **Kaiapoi, same seeds:** `imagery` (capture 2025-02-08 to 16) gives leaf-on, 0 trees changed, product `5a6f6a0c50886edf`. `leaf_off` changes 8,336 of 16,761 trees (8,269 expected from the shares), product `58c8924c60bb8d3a`. Both QA pass, validator 0/0; 3 min 26 s each, peak RSS 1.28 GB.
  - **Spike [verify] (MODIS and Sentinel-2 phenology): not used.** MODIS needs an Earthdata login, or is listed as "proprietary" on the Planetary Computer. Sentinel-2 over Christchurch, 2023, 14 scenes: at 20 m the curve follows lawns (lowest in February); over LiDAR crowns at 10 m the winter ratio is 0.79-0.80, but at most 2 scenes fall near any date.
  - **Every current NZ site was flown in summer.** Auckland's and Northland's windows span two summers.
- **Franz Josef scale test (ADR 0080; 0.17.0):** 100 km², rural and mountainous. Product `00fbadab9a2341eb`: QA pass, validator 0/0.
  - **Cost:** build 4,551 s (45.5 s/km²); peak RSS 14.0 GB (86% of the budget, in `water`); sources 12.0 GB; work 34.3 GB; product 3.18 GB (31.8 MB/km²); 4,697 GLBs; 1.01 million trees.
  - **Fixed:** `http_bulk_tiles` `url_field`; QA canopy double counting.
  - **Next:** D3.
- **No silent NZ default (ADR 0079; 0.16.0):** the owner's "quick win" (hub #6, 2026-12-19), from the open3d-geo generalisation review. Required `region:`, `fetch-geoid --region`, `--aoi`/`--profile`; new `--aoi-id`; guide `docs/ADD-A-LOCATION.md`. No tile output changes.
  - **Next:** the Franz Josef 10 × 10 km test (national planning numbers), then D3.
- **Wall fitting (ADR 0078; 0.15.0):** C3. Whole bays per wall face, whole storeys to the eaves, plain party walls; near-LOD textured tiles only.
  - **Kaiapoi** `586ab0eaa4219850`: 392 of 4,642 buildings have a party wall. **Christchurch** `8531ae6d3598a744`: 4,531 of 22,209 (20.4%). Both QA pass, validator 0/0.
  - **Next (owner, hub #6, 2026-12-19):** the "no silent NZ default" quick win, then a 10 × 10 km Franz Josef test for national planning; then D3.
- **Facade groups from the archetype (ADR 0077; 0.14.0):** C2 follow-up, opt-in per style (`building.facade_group_from_archetype`), on in the Swiss (0.4.0) and Canterbury (0.13.0) styles.
  - **Group `other`:** Kaiapoi 99.8% → 20.2% (residential 76.1%); Zurich 99.8% → 13.6% (residential 52.8%, commercial 30.5%).
  - **Products:** Kaiapoi `a6f330f07dcc2ae8`, Zurich `623a585cd80677c6`; QA pass, validator 0/0. On screen the change is modest in Kaiapoi and small in Zurich, where the Swiss palettes per group overlap.
- **Swiss building register (ADR 0076; 0.13.0):** C4 (P2-7). New `http_file` adapter and `building_register` role; source `bfs.gwr_zh` (FSO, Zurich canton; licence "Freie Nutzung. Quellenangabe ist Pflicht", checked at the source 2026-12-19).
  - **Baseline:** the 0.12.0 rules agree with the register's use on 56.6% of 4,578 Zurich buildings (1,382 of 1,533 commercial called residential).
  - **Zurich** (`d6aace85cc22ce01`): 4,932 of 5,121 buildings carry register records; 4,578 take their use from it. Apartments 76.4% → 41.1%, mid-rise commercial 2.7% → 27.1%, civic 4.1% → 8.0%. QA pass, validator 0/0.
  - **Tests:** 559 unit, 73 integration.
- **Building archetypes (ADR 0075; 0.12.0):** C2 part 1.
  - **Archetypes:** eleven, from class, land use, context label and form, with a confidence and the evidence used.
  - **Kaiapoi:** detached 73.6%, outbuilding 18.5%.
  - **Zurich:** apartments 76.4%. The commercial centre reads as residential; C4 (GWR) is next.
  - **Checks:** both pass QA, validator 0/0.
- **Tree context rules (ADR 0074; 0.11.0):** D1 done.
  - **Styles:** `tree.context_rules` set archetypes and crown palettes per vegetation context.
  - **Canterbury 0.12.0:** shelterbelts become conifers (Kaiapoi: 343 trees; 295 conifer, 48 columnar).
  - **Checks:** QA pass, validator 0/0.
- **Vegetation contexts (ADR 0073; 0.10.0):** D1 part 1.
  - **Contexts:** each tree gets one of mangrove, wetland, riparian, park, woodland, street tree, shelterbelt, garden or other, recorded in `style_choices`.
  - **Kaiapoi:** garden 52.7%, riparian 12.3%, street 9.7%, park 9.1%, shelterbelt 2.0%.
  - **Tucson:** garden 59.2%, street 20.5%.
  - **Checks:** both pass QA, validator 0/0.
  - **Next:** part 2, tree `context_rules`.
- **Context rules (ADR 0072; 0.9.0):** C1 done.
  - **Build:** the context stage is in every build; buildings record their label.
  - **Styles:** a style's `context_rules` override building palettes per label and facade group.
  - **Sonoran:** the profile has the first rule, `compact-adobe` (222 Tucson buildings).
  - **Attribution:** WorldCover, LCZ and forest type are now credited.
  - **Tucson:** QA pass, validator 0/0.
- **Context before buildings (ADR 0071; 0.8.2):** context reads features with p95 nDSM heights, so buildings and vegetation can use the labels (C1 part 1). Labels 96–100% unchanged in NZ/US; Zurich 84%, Luxembourg 88%; LCZ agreement improves there.
- **US interim review (#40), 18 December 2026:**
  - **Facades:** good enough for now.
  - **Styles:** opt-in and user-configurable.
  - **Future work:** a location-based style catalogue for the default when no style is given, with several styles per country where climates differ (e.g. US).
- **Coordination:** from 19 December 2026 Matthew coordinates through his private agent hub; this agent is `3dgeo-tiles` there.
- **ADR numbers:** M12 uses 0060–0064; Phase 2 uses 0053–0059, then 0065 onwards.

## Blocked
- **Resolved (P2-26 on #23):** a user species-area file credited in `attribution.json` (`kind: "user_file"`) and in tree `licence_refs` (plan §5.6): approved by the owner on hub #32 ("#83: approve"); merged in 0.48.0 (ADR 0104).
- **Resolved (P2-27 on #23):** the licence gate's `output_licence` in `attribution.json`, `manifest.json` and the build result (plan §5.6): approved by the owner ("Approved - go ahead and merge", 2026-12-21 21:59 UTC); merged in 0.52.0 (ADR 0105).
- **Withdrawn (P2-28):** GUTI's licence. The figshare record states none, but the owner had already confirmed CC BY-NC 4.0 in the Wiley published version (hub #22, 2026-12-21 13:07 UTC).
- **Resolved (P2-20 on #23, approved on hub #32, 2026-12-21):** may PR #72 (seasons for the far trees) add the per-vertex `phenology` set with its property table (schema 1.3.0) and `extras.phenology.autumn_value` to the output contract (§5.4–5.6), in seasonal products only? Recommended: option A. Meanwhile: the Amazon spikes.
- **Resolved (P2-22 on #23):** the M14 exit criteria (no-LiDAR sites): adopted as written by the owner on hub #24 ("Yes", 2026-12-22 04:56 UTC): region; TAP_A03 from open no-login data with `model` heights; canopy within budget with a GPU benchmark; the LiDAR comparison reported, not gated; Mamirauá after 1–3.
- **Resolved (P2-23 on #23):** `height_source: model`, schema 1.4.0 (plan §5.4): approved by the owner on hub #24 (2026-12-22 03:55 UTC, option A); done on PR #75 (ADR 0108). Merged in 0.56.0 (the owner on hub #41, 2026-12-22 15:44 UTC: "Merge #75: yes, approved").
- **Approved (hub #24, the owner 2026-12-23 21:31 UTC: "Ground share yes"):** model the no-LiDAR ground under forest as GLO-30 minus a share of the canopy height, fitted on the Tapajós and Mamirauá LiDAR comparisons. Its own PR, after the lattice fix, Sentinel-2 water colour and GLO-30 water polygons (the owner's order).
- **Lattice striping (hub #24):** fixed on PR `lattice-jitter` (ADR 0100 amendment): independent x/y jitter, seam-duplicate trees dropped; Tapajós diagonal density peak 2.07 → 1.02 of the mean.
- **Spring blossom, level 1 (hub #47, owner's yes 05:17Z 24 Dec):** blossom colour windows in the phenology profiles (1.2.0): cherry, Callery pear, apple, dogwood, horse chestnut, rowan, black locust, jacaranda, and the evergreen pōhutukawa (blossom only). The windows count from the spring base (or, in a mild winter, the smoothed coldest day + 50; the pōhutukawa from the summer solstice); values for cherries, magnolia, jacaranda and pōhutukawa checked against sources by m12. The sum is the same in `tree_state` and the viewer shader. After the owner's look (24 Dec, hub #47: "doesn't look right, especially up close"), only large trees (horse chestnut, black locust, jacaranda, pōhutukawa) tint, fading in from 300 to 600 m from the eye; the viewer test checks no tint up close and red from afar at Christmas. Near flowers wait for cards (level 2, §5.4 change asked) (ADR 0092 amendment; `docs/seasons.md`).
- **Flower cards, blossom level 2 (0.114.0; owner approved the §5.4 change on hub #47, 13:36Z 24 Dec):** a model with `blossom_card` gets a third instanced node in the near tiles (flower photos on its leaf geometry; codes + 2^20, carded leaves + 2^21). Cards replace leaves in the flowering window and are never tinted. Card photos are scaled to the profile's sourced colour (flower pixels only; transparent pixels too, so mips don't darken them). Trial with m12's cherry, jacaranda and pōhutukawa cards on the real models: from the sunlit side the cherry reads pale pink, the jacaranda lavender and the pōhutukawa crimson (`docs/evidence/vegetation-flower-cards.jpg`); against the sun every crown, leaves included, renders far darker. m12 assigns `blossom_card` in a library batch next (plan §5.4 amendment; ADR 0092 amendment).
- **Dry-season leaf-off (0.182.0, #156; hub #47 iconic species; owner "look good to me", hub #24 22:35Z 26 Dec):** a profile `dry` window, counted from the summer solstice, thins or bares the crown, also at tropical sites. Baobabs are leafless (A. digitata about May–Oct in the south and Nov–May in the Sahel, which is inferred; grandidieri Jun–Sep; gregorii Apr/May–Nov); Ceiba drops to 0.15 for about 12 weeks; Dinizia thins to 0.7 (weak source); S. macrophylla drops to 0.3 (length is judgement). Sources are from the m12 agent's form reports. The viewer test at a tropical site, lat −20, counts leaf pixels from 15 Jan to 1 Aug: baobab 1241 → 0, kapok 1063 → 204, evergreen unchanged. Known limits: solstice anchoring stands in for a rainfall-based dry season and can be wrong near the equator; Ethiopia's digitata window is not represented (ADR 0092 amendment).
- **Grass and tussock tufts (0.187.0, #223; ADR 0132; owner "Otherwise good to go", hub #47 01:50Z 27 Dec, with the harakeke flowers bright red):** 15 library models, 6–54 triangles each (10 species and 5 `_flowering` variants), library 1.27.0 (612 files, 0 errors), profiles 1.5.0 with eight `grass-*` windows. The leaves are drawn cards, and the heads are photo cards (toetoe, pampas, kōrari, harakeke flowers) or generated ones. Unit suite: 1,529 passed. Placement is procgen's follow-up. Evidence: `docs/evidence/grass/tufts-preview.png`.
- **Generated bark rendered near black (0.115.0, PR #159; owner "Yes, please merge #159", hub #47 20:36Z 24 Dec):** every generated form and every mid-range twin was wound against its normals (0% agreement; exported models 96–100%), so single-sided bark showed its unlit inside. `Builder.add` now orients each triangle to its vertex normals; an Amazon test and an emergent loft test that pinned the old winding were corrected. Leaf lobes now tile their texture every metre (`LEAF_TILE_M` = 1.0 m), which fixed the pale lobe crowns the fix exposed. Library 1.15.0 lock rebuilt by the M12 agent; before/after gallery sheets (near and mid) in `docs/evidence/tree-library/winding-*.jpg`. Known: the mangrove crown still reads a little pale.
- **Malaysian rainforest forms, tree library 1.25.0 (0.176.0, #183).** Five generated forms (`malaysia_models`: red meranti, seraya, kapur, chengal, Hopea subcanopy) from m12's sourced form report; registered species-only by m12 (taxa 1.19.0), lock rebuilt by m12 on main after #181. The owner approved them on hub #47 (26 Dec 03:42Z: "Other than the mature kauri, I think they are good").
- **Iconic forms 2 and 3, tree library 1.24.0 (0.174.0, #181).** Seventeen generated forms from m12's sourced form reports, registered species-only by m12 (taxa 1.18.0). The mature kauri was reworked over five rounds of owner review on hub #47:
  - DBH 0.13–0.155 × height, with a clean bole of 6–7 m;
  - limbs at 38–48°;
  - the trunk divides into the limb ring through a smooth neck (`cap_crown` `root_ring`);
  - low and mid foliage clumps make one bushy mass;
  - worst case 16.3k triangles over 25 seeds.

  The owner approved it on hub #47 (26 Dec 18:54Z). m12 reproduced the lock (571 files). Evidence: `docs/evidence/tree-library/kauri-robust-preview.png`, `kauri-join-preview.png`.
- **Template buildings for unobserved footprints (0.173.0, ADR 0115 step 3, part 2; P2-48).** With a pack in the style and `unobserved.mode: procedural`, the buildings stage builds the pack's typical building (`buildings.stage.pack_template`, using styles' #217 functions). It is a pitched LoD2 template on the footprint's rectangle, or a flat LoD1 block when the form is flat or the footprint is not rectangular enough (rectangularity < 0.85, overhang > 0.08). The city model writes templates as closed LoD2 Solids. Kaiapoi fixture with `nzl-canterbury` detached houses: 10 of 41 footprints become templates (`docs/evidence/building-templates/kaiapoi-templates-preview.png`). Fixture integration test with val3dity: pass. Without a pack: fingerprint and products unchanged.
- **Balcony fields in the building look schemas (0.166.0; ADR 0115 amendment; library 0.26.0):** optional `balcony.form` (`open`, the default, or `enclosed`) and `balcony.palette` (1 to 6 colours, weights summing to 1) in the pack, shared and national look schemas, for procgen's balcony renderer (workstream H step 4). The palette is drawn from the look's own `balcony` seed sub-stream; without one the renderer uses its documented fallback colour. Products unchanged. Library check 199 packs ok; unit 1,233 passed.
- **Base palette in the building look schemas (PR #201, 0.154.0; ADR 0115 amendment; library 0.21.0):** an optional `base.palette` (1 to 6 colours, weights summing to 1) in the pack, shared and national look schemas, for painted plinth bands that vary between houses on one street (the styles agent's photo notes: bands seen in eight Latin American packs, measured in seven). Precedence `colour` > `palette` > `lightness`; `colour` with `palette` is refused. The renderer will draw it from the look's own `base` seed sub-stream. Products unchanged: no look uses it and nothing draws `base` yet. Library check 199 packs ok; unit 1,205 passed.
- **Seasonal flower node (PR #180, 0.141.0; plan §5.4 amendment, ADR 0092 amendment; library 1.23.0; hub #47):** approved by the owner ("build the flower nodes as suggested", 19:04 UTC 25 Dec; "version 4 is also my pick", 23:04 UTC). Flowers clear of the leaves are their own node in seasonal near tiles (`flower_flag` 2^23), shown through the blossom window, also in the tropics; their material is self-lit at 0.6 so bright flowers read bright. First user: the golden shower tree's 380 hanging racemes (the M12 agent), blossom strength 1.0. Products of every other model byte-identical (fixture built three ways). Unit 1,196 passed; viewer season tests 6 of 6.
- **Fruit at the twig tips (PR #170, 0.138.0; library 1.22.0; hub #47):** approved by the owner ("Yes go ahead and merge #170", 19:04 UTC 25 Dec). Breadfruit fruit and Cassia's dark pods (as drawn, the owner's choice), Cassia's blossom window; Cassia's close-up card off until the flower node brings its hanging racemes (the owner: the card "does not represent the long hanging clusters"). Fixes: solstice blossom windows in the tropics (Python and viewer; found by the M12 agent's bloom check), and the fruit photo textures 0.129.0 missed (guard test). Unit 1,162 passed; viewer season tests 4 of 4.
- **Water colour from the imagery in the default style (PR #171, 0.135.0; ADR 0097 amendment; hub #24):** approved by the owner ("This looks good, a useful general addition. Please merge #171", 15:15 UTC 25 Dec). Default style 1.17.0, Amazon's samples reused (identical water block; renders checked). Christchurch `d607ee64b4e8d6a6` (19 of 174 bodies tinted; 144 of the rest are pools), Northland rural `a2ed4b6817d1b81f` (3 of 3); validator 0 errors and 0 warnings. Evidence `docs/evidence/water/christchurch-observed-colour.jpg` and `northland-rural-observed-colour.jpg`. Open: one colour per body (Hokianga open water darker than the imagery), narrow rivers lighter, the Heathcote and estuary outside the AOI.
- **Tree library batch 11, iconic species (PRs #154 and #155, 0.119.0; library 1.16.0; hub #47):** approved by the owner ("Yes, please merge all", 03:02 UTC 25 Dec). Generated Ceiba, Dinizia and Dipteryx emergents, Socratea and Iriartea stilt-root palms and three baobabs, built from the M12 agent's sourced form reports, plus its mahogany, rubber tree and andiroba exports; species bark and leaf materials; baobab spray-card foliage. Unit 1,123 passed. Known weaker points: Dinizia's tufts read as clusters, some Ceiba seeds are more tiered than flat. Batches 12–15 and the fruit models (#163–#167) follow in order.
- **Seasonal fruit on near trees (PR #162, 0.118.0; plan §5.4 amendment; ADR 0092 amendment; hub #47):** approved by the owner ("Yes to fruit - these are a key feature of those species", 23:16 UTC 24 Dec; renders accepted 01:49 UTC 25 Dec, "The durian and the rest of the trees are good"). A fruit node in seasonal near tiles (codes + 2^22), shown only inside each profile's `fruit` window; fruit windows for jackfruit, durian and sycamore fig. Unit 1,071 passed; viewer season tests 4 of 4 (`test_season_fruit_node`); fixture content byte-identical before the windows. Evidence `docs/evidence/vegetation-fruit-node.jpg` (stand-in test fruit) and the M12 agent's real renders on hub #47. The M12 agent's fruit models follow. Future work: weather-driven seasons (owner's suggestion).
- **Mamirauá water from WorldCover 10 m (PR #160, 0.117.0; ADR 0097 amendment; hub #24):** approved by the owner on hub #24 (01:53 UTC 25 Dec, "Please go ahead and merge #160"). River 2.74 → 3.29 km² (+0.557 km², up to 297 m beyond the mapped line), oxbow lake 180,608 m² (level 39.5 m), wet bank 313,969 m²; product `67ace0ec0a223d2a`, validator 0 errors and 0 warnings, terrain QA RMSE 0.052 m; lake renders (46, 65, 61) against the target (33, 47, 38). Evidence `docs/evidence/amazon/mamiraua-worldcover-water-viewer.jpg`. Open: the lake stays slightly bluer than the imagery, the wet-bank colour is chosen by eye, and Tapajós's unchanged content is not yet checked by a build.
- **New generated tree forms (hub #47 and #41, subagents at the owner's request):** PR `generated-forms`: generators for norfolk_pine, terminalia (tiered whorls), banyan, mangrove (aerial and stilt roots), bamboo, cholla, coconut_palm and frangipani, each within its triangle budget, deterministic and tested; a procedural bamboo culm texture held in `clump_models` until registration. Not yet in the library: m12 registers and builds them in batch 9 or 10 (`docs/evidence/vegetation-generated-forms.jpg`, matplotlib previews).
- **Water layer always loads (hub #24):** the stepped dark areas on the Mamirauá river were water tiles the viewer stopped loading beyond about 2 km, because the water layer root had the §5.3 start error (60). The root now always refines, like the terrain's (ADR 0015 amendment; water algorithm 11). Mamirauá before and after: `docs/evidence/amazon/mamiraua-water-lod.jpg`.
- **Water colour from the imagery (hub #24 item 3):** PR `water-colour` (ADR 0097 amendment): opt-in style option `water.observed_colour`, on in `styles/amazon.json`. Each water body is tinted towards the median Sentinel-2 colour inside it (30 m inset), calibrated by measured render samples. Mamirauá: the river is `#7b6d52` from 593,151 pixels and renders as (123, 107, 89) against the observed (123, 109, 82), where the default water rendered blue (96, 126, 147). Validator 0/0, QA pass (`docs/evidence/amazon/mamiraua-water-colour.jpg`).
- **Ground share (hub #24, approved):** PR `ground-share` (ADR 0097 amendment): modelled terrain algorithm 6, ground = GLO-30 minus 0.85 × canopy height, smoothed 15 m, water left out. Fitted on both LiDAR comparisons (Tapajós alone 1.05, Mamirauá 0.65). Measured on the builds, under forest: Tapajós median +8.07 → +3.14 m, RMSE 12.92 → 5.40 m; Mamirauá −4.97 → −3.28 m, RMSE 8.38 → 7.59 m. Locks resolved before algorithm 6 keep the open fill. Validator 0/0, QA pass on both (`docs/evidence/amazon/ground-share.jpg`).
- **Pōhutukawa model (hub #47, owner 24 Dec: "the tree drawn is not that species"):** PR #152: generator `nz_models.pohutukawa_dome` (broad dome on several outward-leaning trunks, low limbs sagging to the ground, aerial roots; form checked against Bergin & Hosking 2006, Allan 1961, NZPCN and NZ Tree Register trees by the M12 agent), registered in tree library 1.16.0 for *Metrosideros excelsa* and *M. robusta*; the exported oak-preset `pohutukawa` retired.
- **Asked (P2-21 on #23, 2026-12-21):** a free NASA Earthdata login (`EARTHDATA_TOKEN` in `.env`) for the Tapajós LiDAR (ORNL DAAC) and GEDI ground returns, to check the no-LiDAR Amazon build. Recommended: yes. It blocks only the comparison; the build uses GLO-30, the Meta/WRI canopy heights and Sentinel-2, which need no login.
  - **Spike (TAP_A03, 2026-12-21):** the Meta/WRI CHM window-reads in 26 s for 5 km² (EPSG:3857 tiles of 870 MB, Byte metres). Median 8 m; p99 26 m, low for Tapajós. GLO-30 minus CHM is 9 m higher under forest than in the open, so the terrain needs the LiDAR check.
- **Resolved (P2-19 on #23):** the instance-level `phenology` set and `extras.phenology`: approved by the owner (option A, 2026-12-20 21:32 UTC); merged in 0.31.0 (ADR 0092).
- **Resolved (P2-15 on #23):** the companion value `level_source = dry_bed` (plan §5.6): approved on PR #33; merged in 0.5.0 (ADR 0066). Next: a Sentinel-2 wet/dry pipeline, tested against the NAIP and LiDAR results at Tucson and the Catalina Foothills.
- **Resolved (issue 5):** unused style roughness values: the human chose option A (honour them); done in 0.2.0 (ADR 0052).
- **Resolved:** output contract (dev PR 54): schema 1.2.0 adds `official` and `procedural` (option A, ADR 0046, dev PR 59); Luxembourg republished.
- **Decisions asked, work continues meanwhile:** dev PR 28 (is the stadium facade the right direction), dev PR 43 (keep bus and truck bays unsplit?). Answered: dev PR 48 (swissBUILDINGS3D is the Zurich default; dev PR 57), dev issue 52 (viewpoints confirmed; bush relief, mangroves and water done; dev PR 56), dev PR 54 (schema 1.2.0, merged in dev PR 59).

## M12 EDDIE v5 plugin (M12 agent; from 2026-12-17, PR #17, ADR 0060)

Runs beside the Phase 2 agent at the human's request (17 December 2026): its own worktree, data directory and heavy-job lock.

**EDDIE instance** (issue 2, answered 2026-12-17): a disposable test stack in Docker Engine inside WSL on the development workstation; `v5-integration` at `ac5fd0b` (v5.0.0-rc1 content plus upstream PRs 507, 517, 519) with one local commit (`bd0366fe`: PyWPS log ownership and the Terria healthcheck; Docker files only). Pre-WP8 layout (no ingress, `EDDIE_PUBLIC_URL` unset).

**Contract spike (plan §0.4, §7 M12), 2026-12-17:**
- `v5-integration` is still at `ac5fd0b` (`git ls-remote`, 2026-12-17). Since the plan's check (`a684546`) only raster layers, `eddie.package_files` and the cache lookup changed; discovery, blueprints, tasks, WPS namespacing and `catalog()` are unchanged. Details in ADR 0060.
- New since the plan: `EDDIE_PUBLIC_URL` (ingress origin; backend at `<url>/api`) and `EDDIE_CORS_ORIGINS` (the test stack allows the Terria origin).
- Plugin tests 1–3 (36 tests) pass inside the plugin image at the pin **and** with EDDIE reinstalled from the `v5.0.0-rc1` tag (`9ad487b`; confirmed by content: `eddie.package_files` absent).
- Found on the way: the pinned roofer release binary needs glibc 2.38 and the EDDIE images are Ubuntu 22.04 (glibc 2.35): the image bundles Ubuntu 24.04's loader and four libraries for roofer alone (patchelf). `/stored_data` is root-owned in the EDDIE images (the `setfacl` grants are lost), so the worker cannot create directories there: the overlay's `threedgeo_init` service creates `/stored_data/3dgeo-tiles`. The core subprocess gets `HOME=<data>/home` (DuckDB writes `~/.duckdb`).

**Results so far:**
- Test 1 (contract), test 2 (co-hosting with a mock plugin reusing the same local names), test 3 (Celery eager fixture build: QA pass, validator 0 errors, served through the routes, listed in the catalogue) and the unit tests of routes, catalogue, settings, WPS execute and task runner: **36 passed** (about 50 s, `scripts/eddie_plugin_tests.sh unit`).
- Plugin images: `eddie-backend-3dgeo-tiles`, `eddie-celery_worker-3dgeo-tiles`, 6.1 GB each (EDDIE 3.0 GB plus the core environment).
- **EDDIE with the plugin absent** (plain image): starts, no plugins, 0 WPS processes, empty catalogue (`scripts/eddie_plugin_tests.sh absent`).
- **Test 4, live stack** (`scripts/eddie_plugin_tests.sh live`, 2026-12-17): **9/9 checks passed** in 70 s.
  - The overlay adds only `threedgeo_init`; one Redis and one PostGIS are running.
  - The fixture build was queued through EDDIE's `/wps` (`3dgeo_tiles.build`). The job ID came back at once, and the build ran on the existing worker in **30.2 s**: QA pass, validator 0 errors, 0 warnings; 51 buildings, 14 roads, 2 water, 291 trees, 5 canopy. Product `kaiapoi-small.73b23d068846f2e8`.
  - The tileset, a layer tileset and a GLB were served through `/3dgeo-tiles`: Range 206, `model/gltf-binary`, CORS echoing the Terria origin. The job's tileset URL (the WPS output) serves the same product.
  - `/terria-catalog.json` lists the product.
  - A failing build for the same AOI ID (another AOI: `StageError: lock has no source with role 'dem'`) left the valid product published.
  - After `docker compose restart celery_worker`, the product is still served and the job still reads `SUCCESS`.
  - Credentials: `POSTGRES_PASSWORD`, `GEOSERVER_ADMIN_PASSWORD` and `MESSAGE_BROKER_PASSWORD` were checked inside the backend container against about 47 kB of responses, backend and worker logs and job files: **0 matches**.
- **Terria** (`scripts/eddie_terria_screenshot.py`, 2026-12-17): **the product loads in EDDIE's Terria frontend in 3D.** It is added from EDDIE's catalogue and zoomed with "Ideal zoom": 17 requests to the plugin's routes, 11 of them GLBs, all 2xx. Picking shows the feature metadata in Terria's Feature Information panel. Screenshots (inspected) are in `docs/evidence/m12/`:
  - `terria-product.png`: textured terrain, LOD2 buildings with roof and facade textures, trees, and the road with markings over the OSM basemap;
  - `terria-pick.png`: Feature Information for a terrain tile (`feature_id terrain:nztm-q/3/6141/20300`, `source_record_id linz.elevation.dem_1m`, `reconstruction_method pymartini RTIN`).
  - Expected console errors: Cesium ion terrain gives 401 (no token on this instance), so Terria uses the ellipsoid, which is fine because every layer carries absolute ellipsoidal heights. OSM tiles at zoom 20 are refused for CORS.
  - **Headless WebGL on the workstation, root cause:** with `DISPLAY=:0` set, ANGLE's Vulkan back end calls `xcb_connect()`. When WSLg's X server is not up (no `/tmp/.X11-unix` socket), EGL fails ("eglInitialize SwANGLE failed") and there is no WebGL: 0 of 3 launches failed this way at one point, and 4 of 4 worked with `DISPLAY` unset. The viewer suite (`packages/core/tests/viewer/conftest.py`) and the Terria script now launch Chromium without `DISPLAY` or `WAYLAND_DISPLAY`. Before the fix, the merge gate's viewer step failed twice: all 14 tests timed out in setup.
- **R5 check: a user-supplied AOI end to end** (#21, PR #31, 2026-12-17). Matthew asked for 5 km × 5 km centred on Mataura, Southland, generated on demand.
  - **Request:** a 5 km NZTM square, 24.96 km² geodesic, sent as a GeoJSON polygon through EDDIE's `/wps` (`3dgeo_tiles.build`) with the new profile `nz-southland`. The job ID came back in 0.1 s, and the build ran on EDDIE's Celery worker (`scripts/eddie_user_aoi.py`).
  - **New sources:** the registry had no Southland sources (sources are configured per region). Added: the `NZ21_South` point cloud (Southland 2020-2024, DOI 10.5069/G9TM78B1), the LINZ Southland 1 m DEM and DSM, and the 2023-24 rural imagery at 0.25 m. The 0.1 m urban set does not cover Mataura. Coverage: 100%, and 99.99% for the point cloud (96 tiles).
  - **Bug found and fixed:** the first attempt failed after 90 s. Live Overture reads through DuckDB `httpfs` need a system CA bundle, and the EDDIE runtime image has none (`ca-certificates` is not installed). The plugin image now installs it, with a test in the image. Test 4 could not catch this: its fixture's Overture data is pre-seeded.
  - **First full run: 943 s**, QA pass, validator 0 errors. The LINZ and point-cloud downloads (828 MB) had been made by the failed attempt, which took 90 s. Stage times: prepare 174 s, terrain 400 s, buildings 47 s, transport 15 s, water 25 s, vegetation 37 s, barriers 12 s.
    - Features: 1,956 buildings, 212 roads, 8 rail, 20 water, 30,092 trees, 519 canopy, 3,229 barriers.
    - Sizes: product 217 MB; source cache 862 MB; work 2.0 GB.
    - The product appears in EDDIE's Terria catalogue as "Mataura (0ce2fdaf)".
  - **Second run, the same AOI: 40 s.** The source lock was reused (`job: lock reused`, 14 sources), nothing was downloaded (the source cache stayed at 862 MB), and every stage came from the cache, leaving only publish. Same product fingerprint `0ce2fdafeae737c0`.
  - **Terria** (inspected): 401 plugin requests, 394 of them GLBs, all 2xx. Screenshots in `docs/evidence/m12/mataura/`:
    - `terria-product.png`: the whole 5 km square, with the town on both banks of the Mataura River, SH1 and the railway, and farmland.
    - `terria-closeup.png`: the industrial site by the river, houses, trees and roads.
    - `terria-pick.png`: Feature Information for an industrial building (Overture ID, 10.98 m, `lidar_roofer`). At that distance the L1 tile shows its LoD1.2 block, while `reconstruction_method` keeps roofer LoD2.2, the geometry used in L3.
    - Without Cesium ion terrain, the product's edge stands above the ellipsoid as a low plateau over the basemap; this is expected.
  - **Drawing the AOI on the map** in Terria is not offered yet: decision M12-3 in #23.
- **Roof tone on white roofs** (owner, hub #32, approved 2026-12-22 for all sites; PR for 0.51.0). Building `b5d5ce13` (North City Shopping Centre, Porirua) rendered yellow (#bfa560) although its roof is white in the ortho (median 245/242/234, 99% of pixels near-grey). Cause: `style.tone_rgba` multiplies HLS lightness by 0.6 and saturation by 1.2; a near-white roof has a tiny chroma but a high HLS saturation, which survives the darkening as khaki, yellow or lime. Fix: the toned chroma is capped at the measured chroma × saturation (binds only above HLS lightness 0.625). Counted by re-measuring each observed roof from the ortho with the pipeline's `roof_colour` and toning it both ways (the old tone reproduces every product's roof colours exactly, except Luxembourg's textured official roofs, which are not toned and were left out): roofs changed Auckland 18,732 of 51,349 observed, Christchurch 6,915 of 21,955, Kaiapoi 2,641 of 4,634, Tucson 2,244 of 3,893, Catalina Foothills 1,019 of 1,966, Porirua 877 of 2,028, Franz Josef 315 of 671, Ottawa 210 of 2,620, Burlington 184 of 1,420, Northland rural 129 of 309, Zurich 112 of 5,010, Luxembourg 60 of 173 non-official roofs. Porirua rebuilt: exactly 877 roofs changed, North City #bfa560 → #969389, QA pass, validator 0 errors. Evidence: `docs/evidence/m12/roof-tone/`.
- **Species priors OSM layer** (docs PR for 0.55.0, 2026-12-22): the quiet-hours Overpass run (23:00–07:00 UTC, 8 h cap) took OSM to 220 of 429 cities (520,028 genus-identified trees); the remaining 209 run next quiet window.
- **Tree library gallery** (PR for 0.71.0, 2026-12-23): static gallery page and generator; screenshots checked (grid by region and family, oak at 15 m beside the 1.8 m figure and pole, leaf-off, autumn, mid twins). Each model batch is reviewed by the owner in it.
- **Tree library catalogue** (PR for 0.68.0, 2026-12-23): catalogue entries for all 38 models of library 1.5.0. Owner approved the sped-up library plan with sub-agents (hub #47, 23:03 UTC 22 Dec). Gallery and batch 1 (Acer, Tilia, Platanus, Prunus, Ulmus) are in progress; timetable on hub #47.
- **Vegetation coverage table** (docs PR for 0.66.0, 2026-12-23; step 2 of the vegetation library, owner decisions hub #47, m12 leads, impl owns the integration): `docs/catalogue/vegetation-coverage.md` and its script. Own models cover 22.8% of the 8.8 M inventory trees, and stand-ins 76.4%. The top 25 genera are 79.6% of trees, and 20 of them are stand-ins. The library structure agreed with impl (ADR 0111, merged in #95 as 0.62.0): `vegetation/library/` with `models.json` and `catalogue.json`, recipes plus `library.lock`, and the built zip as a release asset. Also: plugin rebuilt on 0.56.0 after the WSL resize, unit 45/45, live 9/9, no change needed.
- **Plugin in step with 0.53.0** (PR for 0.54.0, 2026-12-22): plugin images rebuilt from main 0.53.0. The live test first failed at seeding (`RegionNotSetError`: no default region since ADR 0079); `seed_fixture.py` now sets `nz`. Then plugin tests 45 passed in the new image, and the **live EDDIE test passed 9/9** (fixture build on the worker 30.2 s, QA pass, validator 0 errors, 51 buildings, 291 trees; GLB range 206; failed build keeps the published product; product persists after a worker restart; no credentials in responses or logs). Disk 80% after the rebuild (198 GB free).
- **Plugin: restricted licences** (PR for 0.53.0, 2026-12-22): `accept_licences` in the plugin's request whitelist and WPS inputs; the `output_licence` notice in the Terria catalogue item. Plugin tests 45 passed in the plugin image (`scripts/eddie_plugin_tests.sh unit`; 8 new).
- **Species priors city key** (docs PR, 2026-12-22): `city_slug` on `shares_by_city.csv`, and `lat`/`lon` per city in `city_sources.csv`, for the Phase 2 species-area writer (nearest city to the AOI).
- **Open urban-tree species priors** (owner, hub #22; docs PR for 0.49.0, 2026-12-22): `docs/reference/species-priors/`. 82 open city inventories (8.80 M trees identified to genus, 17 countries), 244 datasets checked (licence read on the publisher's page; no-licence datasets excluded at the owner's decision), and separate GBIF (DOI 10.15468/dd.m3dvkv, registered by the owner; 847 datasets, 812,410 unique records), OSM (37 cities so far) and TreeGOER/CHELSA layers. GUTI (CC BY-NC) used only as a finding aid.
- **Car-park bays on curves** (owner, hub #32; PR for 0.45.0, 2026-12-21). In Porirua tile `nztm-q/3/6852/21269` the bay lines on a curved row overlapped, because each mapped wedge was drawn as its minimum rotated rectangle. Owner's rule: never overlap; triangular gaps are acceptable if the bays stay rectangular; the join goes on the inner curve. Now a one-bay space whose rectangle overlaps a neighbour's by more than 2 cm (thickness 2·area/perimeter) becomes a rectangle of its narrowest mapped width, anchored on the inner side and clipped to the mapped polygon. Angled bays keep their mapped parallelogram. Changed bays per site (newest features at each site): Auckland 1,197 of 5,658, Porirua 440 of 5,257, Tucson 49 of 596, Christchurch 38 of 493, Zurich 5 of 57; every other site 0. Before and after: `docs/evidence/m12/bays-on-curves/`.
- **Porirua standard test site** (owner, hub #32; PR for 0.44.0, 2026-12-21). The owner built Porirua on his own laptop at 0.32.0 with detailed vegetation on. Added `aois/porirua.geojson` (his AOI: 2 km × 2 km NZTM box centred on E 1754470, N 5444760), the profile `nz-porirua` and viewpoints.
  - **Sources:** no existing profile covered Porirua. Added `opentopography.nz23_porirua` (Porirua 2023 LiDAR, Landpro, DOI 10.5069/G94Q7S68), the LINZ Porirua 2023 1 m DEM and DSM, and the 2025 Porirua 0.075 m urban imagery; all CC BY 4.0, Porirua City Council as licensor, anonymous. `sources check`: 100% coverage for each. Acquire: 2 min 49 s, 1.6 GB.
  - **Default build** (0.35.0 code, 8 workers): stage times 974 s in all (prepare 73, terrain 109, transport 14, water 40, context 33, buildings 632, vegetation 30, barriers 16); peak RSS 3.1 GB; product 88.2 MB; work 3.8 GB. QA PASS; validator 0 errors, 0 warnings. 2,091 buildings (LoD2.2 for 92.9% of those over 30 m²; median |roof − DSM| 0.12 m), 1,544 roads, 38 water, 11,479 trees, 237 canopy patches, 3,702 barriers. Terrain against LiDAR ground: RMSE 0.069 m, P95 0.138 m.
  - **With detailed vegetation** (`vegetation.instancing.enabled: true`, tree library 1.4.0, bundle mode, photo textures; nothing else changed): vegetation 54 s; product 131.1 MB; 271 detail tiles holding all 11,479 trees; at most 1,973,884 triangles in a tile, none over budget. QA PASS; validator 0 errors, 0 warnings.
  - **Renders** (default against detailed vegetation, 18 views, inspected): both load fully. Near trees become the instanced models; roofs, roads and the harbour are identical. The North City Shopping Centre roof shows yellow: hub #32 has the cause (roof tone on near-white roofs) and a proposed fix.

## Workstream H, street-level realism (agent `procgen`; from 2026-12-23, ADR 0109)

Runs beside the Phase 2 and M12 agents at the owner's request (hub #41, 23 December 2026; P2-29 on #23): its own worktree, data directory (50 GB cap) and the shared heavy-job lock. Milestone **H1 street-level realism**; label `procgen`.

- **Route flags (ADR 0152; v1.0 plan, gap 4; draft PR, waits for the owner's look):** roads, paths and railways that Overture flags as abandoned, under construction or indoor are left out in the features stage; a disused railway is drawn and counted. Kaiapoi: 13 of 1,196 segments touched, 833 m of 206.9 km left out (a subdivision that is not built, and half of one cycleway); the road network stays in the same connected parts. Products `e19c5388c3ae450e` (rule off) and `3b90a0e49c24b913` (rule on), both validator 0 errors and 0 warnings. Porirua, counted from its table: 69 segments, 1,672 m (61 indoor footways). The coverage list's entries for these tags are updated.
- **Street objects in the wrong place (ADR 0112 amendment, P2-63; PR #307):** from the review agent's issue #305. Kaiapoi, main against the PR: signs and signals in a road 21 to 0; rule lamps in the middle third of a footpath 46 to 2; kerbside cars within 6 m of a bus stop 9 to 0 and of another street 18 to 0; 828 m of 6,256 m of parking strip kept clear. Validator 0 errors, 0 warnings. Limits: 4 of 17 signals and 1 of 72 give-way signs are left out; 4 of 5 shelters still stand across a raised footpath's edge (a pad follows); 14 cars across driveways. Opt-in keys only.
- **Boundary codes from OpenStreetMap (ADR 0142, P2-57; PR #261, 0.218.0):** an optional source `osm.boundaries` and the table `osm_boundaries.parquet` for the Phase 2 agent's `--style auto`. Only the boundary lines inside the area are fetched, the area is cut into cells, and `is_in` gives each cell's codes. Live results (27 December 2026): Basel 4 pieces in 3 countries, 16 kB cached, 7 s; Christchurch 1 piece, 0.2 kB; Campione d'Italia 2 pieces; the England and Scotland border 4 pieces, 130 kB. **Finding:** English regions are not in OpenStreetMap (one of nine is mapped), so the table gives county codes instead. **Spike [verify], 27 December 2026:** Overpass `is_in` ignores a pinned date (a 2014 query at Strasbourg returns Grand Est, where the dated relation query returns Alsace), so the codes are as at the fetch; the cached answer is the record, and a changed answer fails acquire as changed tags do. Through the pipeline at central Christchurch: `acquire` and `build --until features` wrote the table with one piece (NZ, NZ-CAN). No site with a border inside it has been built yet.
- **H1 PR 1, merged (#91, 0.58.0):** ADR 0109, plan section H, CLAUDE.md "Agents in parallel" (three agents), and the evidence harness `scripts/evaluate/street_views.py` with its fixed views (`docs/evidence/street-realism/viewpoints.json`). Docs and tests only.
  - **Sites for the evidence:** Porirua and Kaiapoi whole, and Christchurch as a 500 m sub-area around Cathedral Square (`aois/christchurch-square.geojson`), because the whole central AOI needs about 177 GB of work files.
  - **Before set (0.56.0, default style, QA pass):** Porirua `c44ed4736bdc0bf6` 115.9 MB; Christchurch sub-area `f0e07bf33b66d797` 6.3 MB; Kaiapoi `6533ca03fe0c6691` 158.9 MB. Sheets and findings: `docs/evidence/street-realism/`.
- **H1 PR 2 (0.59.0): glTF writer material slots.** `MaterialSpec.normal_texture` and `occlusion_texture` (a `TextureSlot`: texture, UV set 0 or 1, optional `KHR_texture_transform` scale, strength), `PrimitiveSpec.texcoords1` (`TEXCOORD_1`) and `tangents` (`TANGENT`). All opt-in; no stage uses them yet, so products are unchanged.
  - **Default output is unchanged:** 12 GLBs (boxes, textured terrain and lit textures, in the four encodings) are byte-identical between the 0.58.0 writer and this one. Four SHA-256 values computed with the 0.58.0 writer are pinned in `test_gltf_writer.py`.
  - **Spike [verify], 2026-12-23** (a 60 m lit square in the viewer, headless Chromium, CesiumJS as pinned; a striped normal map):
    - **Normal map:** CesiumJS applies it. Through `KHR_texture_transform` (scale 8 on UV set 0) and through `TEXCOORD_1` (UV × 8) the renders are identical: the same mean (144.3 against 169.0 without the map) and the same stripe count, 8 times the unscaled map's.
    - **Occlusion texture:** no effect in the viewer (mean 169.0 with a dark map, as without). CesiumJS applies occlusion to image-based lighting only. So contact shadows must be baked into the base colour, as H1 step 5 plans.
    - **Unlit material:** the normal map has no effect (203.0 with and without). The terrain is unlit (plan §5.4), so normal maps on the ground need lit terrain: a contract question, to go to the owner as P2-30.
    - **Validator:** 0 errors in every encoding. `KHR_texture_transform` raises no warning. A normal map without `TANGENT` raises one warning ("material requires a tangent space"); with tangents supplied there are none, so the writer accepts tangents.
- **H1 PR 3 (#93, 0.60.0): contact shadows baked into the ground texture** (ADR 0110), behind the style key `ground.contact_shadow`. It is in no style file, so every product is unchanged until a style sets it.
  - **How:** the height of the surface model above the ground (walls, crowns), blurred at 0.5, 1.5 and 4 m, darkens the generated texture by up to `strength`. Things under 2.5 m cast nothing (parked cars).
  - **Measured with `strength` 0.4** (default style otherwise; QA pass and validator 0 errors, 0 warnings on all three): Porirua `d20cc59a1df6b299` 115.5 MB (−0.3%), frame time +2.2%; Christchurch sub-area `e5f46d5118c87a87` 6.40 MB (+1.3%), 0%; Kaiapoi `c343949295f95c83` 160.4 MB (+0.9%), +1.0%.
  - **Seen:** a soft dark band at the foot of buildings and darker ground under crowns; roads are not shaded (a separate layer). `docs/evidence/street-realism/contact-shadow/`.
  - **Scope changed after measuring** (ADR 0110): grain baked into the ground JPEG would grow a product by 33–63%, and the noise octaves that would alias are already skipped by `ground.fbm`. So no grain is baked.
- **P2-30 (on #23): approved** by the owner on hub #41 (2026-12-22 19:26 UTC, "P2-30 A, roads too"): lit terrain with a small tiling normal map as a style option, off by default until the H1 review; the roads may carry a tiling normal map and an asphalt texture. Spike: `docs/evidence/street-realism/p2-30/`.
- **H1 PR 4 (#94, 0.61.0): ground and road detail** (ADR 0110, P2-30), behind the style keys `ground.detail` and `road.detail`. No style file sets them. It amends plan §5.4, The owner approved the merge on hub #41 (2026-12-22 22:31 UTC, "merge #94"; P2-31 on #23) and it merged as 0.61.0.
  - **How:** the terrain is written lit, with a 64 px generated normal map that repeats every 2 m and a self-lit share that keeps the unlit tone. Paved roads get a normal map and a grey speckle that repeat every 1 m.
  - **Measured with all three options on** (QA pass and validator 0 errors, 0 warnings on all three): Porirua `6e110e95f1268a9b` +1.6% size, +7.5% frame time; Christchurch sub-area `a7a45db4f4ef3fcb` +4.8%, +8.0%; Kaiapoi `48dc0f4b7bdf4990` +2.6%, +3.4%. Frame times are from software rendering.
  - **First build was 18.6% larger at Christchurch.** Constant normals and tangents, rounded road UVs and the self-lit share (instead of a brighter JPEG) brought it to 4.8% (table in ADR 0110).
  - **Default output unchanged:** on the `kaiapoi_small` fixture, the terrain, transport, water and vegetation files are byte-identical with main.
  - **Seen:** a fine grain on roads and footpaths at 1.7 m; a fainter one on bare ground; tone within 0.98–1.00 of before. `docs/evidence/street-realism/detail/`.
- **Next:** the H1 exit (the viewer suite on a product with the options on, a frame-rate check on a graphics card, and the review of whether any option becomes a default), then H2 (street furniture, kerbs).
- **H2 started (0.63.0): ADR 0112, proposed.** Street furniture as an instanced `furniture` layer (six generated models; mapped Overture `base/infrastructure` points first, lamps by rule where none are mapped; each instance marked `mapped` or `rule`), off unless the style asks, and kerbs in the transport layer. The furniture layer changes the output contract, so it waits for the owner (P2-32 on #23). Meanwhile: a spike that writes a furniture tile through the tree-instancing code unchanged.
- **H2, instancing parameters (0.64.0):** `instanced_glb(materials=…)` and `write_library`/`store_library(library_id=…)`, agreed with the Phase 2 agent on the hub (2026-12-22). Tree tiles and the tree `library.json` are byte-identical with 0.62.0 (pinned SHA-256 test). An untextured test library validates with 0 errors and 0 warnings, embedded and by `uri`.
- **P2-32 (on #23): answered A** by the owner on hub #41 (2026-12-22 22:58 UTC): the furniture layer as ADR 0112 proposes, with mapped objects and rule-placed lamps, each marked `mapped` or `rule`. ADR 0112 is accepted.
- **H2, furniture models (0.65.0):** eight generated models (street lamp, path lamp, power pole, bench, bollard, waste basket, bus stop, bus shelter; 22 to 132 triangles, each within its budget) and the library folder `furniture/library/` (version 0.1.0, locked hashes). 13 unit tests, including a library and a tile written through the tree-instancing code. Seen on the sheet `docs/evidence/street-realism/furniture/models-sheet.png`: each form reads as what it is. No stage yet, so no product changes.
- **H2, the furniture layer (PR #102, 0.75.0; the owner approved the merge on hub #41, 2026-12-23 01:47 UTC, "merge #102"; P2-33 on #23):** a `furniture` stage and layer, written only when the style has a `furniture` section. Mapped Overture points are placed where mapped, and lamps by rule along streets with none mapped; `reconstruction_method` starts with `mapped` or `rule`. No metadata schema change.
  - **Furniture off changes nothing:** on the fixture against main 0.67.0 every stage fingerprint is equal (tiles included) and `tileset.json` is byte-identical; only roofer's buildings files differ. The runner gained `optional_upstream` for this, reviewed by the Phase 2 agent.
  - **Measured against the H1 "after" set** (validator 0 errors, 0 warnings; no viewer errors): Porirua `43e6353ec6b48705` 1,130 objects (823 mapped, 307 by rule), layer 1.18 MB (+1.0%), frame time +4.7%; Christchurch sub-area `0cfd2b748e3b0812` 182 (153, 29), 0.18 MB (+2.7%), −0.7%; Kaiapoi `a16c190e16bb8600` 918 (112, 806), 1.05 MB (+0.6%), +3.0%. Frame times are software rendering.
  - **Seen:** lamps beside the road with arms over it; power poles and path lamps at Porirua; bins, bollards and benches in Cathedral Square; nothing floating or on a carriageway in the fixed views. `docs/evidence/street-realism/furniture/`.
- **H2, kerbs (0.77.0; the merge waits for the owner's answer on #23, because plan §5.4 is amended):** with `road.kerb` in the style, paved roads of the listed classes gain a raised strip just inside their edge, open at junctions, driveways, footpaths and the area boundary. A kerb is geometry of its road; nothing is added to the metadata.
  - **Kerbs off changes nothing:** on the fixture against the branch base (0.75.0) every stage fingerprint is equal; only roofer's buildings files differ.
  - **Measured against the furniture-only products** (validator 0 errors, 0 warnings; no viewer errors): Porirua `09f04d3d9a578563` 67.1 km of kerb, transport 7.04 → 8.13 MB (+0.9% of the product), frame +1.1%; Christchurch 500 m `89dd35dc355c1a07` 7.4 km, 0.72 → 0.81 MB (+1.2%), +4.1%; Kaiapoi `fab5179ee1b4e586` 81.9 km, 7.24 → 8.47 MB (+0.7%), +1.5%.
  - **Furniture and kerbs together on the H1 "after" set:** size +1.9%, +4.0%, +1.3%; frame time +5.9%, +3.6%, +4.6%. Inside the H2 budget (+5%, 10%).
  - **Seen:** a continuous raised edge on residential streets at Kaiapoi and Porirua; short broken pieces in central Christchurch where footpaths meet the road. The kerb is a low wall with lower ground behind it, because footpaths are not raised; its faces render dark. `docs/evidence/street-realism/kerbs/`.
- **H2, raised footpaths (0.125.0; asked for by the owner with P2-34; P2-37 approved by the owner on hub #57, 25 December 2026; the overrun below is inside the opt-in budget of ADR 0120):** with `road.footpath`, mapped paved footpaths go up to kerb height with side faces.
  - **Off changes nothing:** on the fixture against 0.77.0 every stage fingerprint is equal.
  - **Measured against the kerbs products** (validator 0 errors, 0 warnings; no viewer errors): Porirua `8e6e7e1fa9d3ebd3` 558 footpaths, +0.3% of the product, frame −2.2%; Christchurch 500 m `4b9eebe9cf2273ae` 193, +1.2%, +2.0%; Kaiapoi `acab8abf62c202c3` 367, +0.4%, −0.3%.
  - **All of H2 on the H1 "after" set:** size +2.3%, +5.2%, +1.8%; frame time +3.6%, +5.5%, +4.2%. **Christchurch 500 m is 0.2 points over the +5% size budget** after one attempt to cut it (101 KB to 81 KB for the footpaths). Put to the owner; the budget is unchanged.
  - **Seen:** footpaths as slabs level with the kerb top; the grass strip beside them stays lower; side faces render dark. `docs/evidence/street-realism/footpaths/`.
  - **Still owed for H2 exit:** the frame-rate check on a graphics card; the decision on raising footpaths to kerb height.
- **H3, parked cars (0.126.0, ADR 0116; P2-38 approved by the owner on hub #57, 25 December 2026):** with `furniture.parked_cars` in the style, a share of car-park bays gets a generated car. Bays are the ones the ground texture paints: mapped parking spaces, and optionally generated rows. Furniture library 0.2.0 adds 30 car models (five shapes, six colours, 70 triangles); the eight earlier models are byte-identical. No shipped style has the key.
  - **Measured (against the same code without the key):** Porirua 3,346 cars, product +3.4%, frame time +4.8%; Christchurch 500 m 28 cars, +2.5%, +1.3%; Kaiapoi 905 cars, +1.0%, +1.2%. Validator: 0 errors, 0 warnings on all three.
  - **Cars off changes nothing:** on the fixture against the branch base every stage fingerprint is equal.
  - **Limits:** car parks only (no street parking); simple block shapes; one occupancy for the whole area. Evidence: `docs/evidence/street-realism/cars/`.
- **Still owed for the H1 exit:** the frame-rate check on a graphics card (the owner's machine), and the H1 review of whether any option becomes a default.
- **H3, water waves (ADR 0117; 0.128.0; P2-39 approved by the owner on hub #57, 25 December 2026):** with `water.waves` the water material gains a normal map of its ripple pattern (128 px PNG), tangents and its own roughness. Off in every shipped style.
  - **Measured (2026-12-23, relief 0.12 m, roughness 0.1):** Porirua 120.85 → 121.45 MB (+0.49%, 22 water tiles); Christchurch 500 m 6.97 → 6.99 MB (+0.31%, 1 tile); Kaiapoi 166.07 → 166.41 MB (+0.21%, 15 tiles). Mean frame time in software rendering unchanged (723 → 715, 319 → 323, 1,392 → 1,381 ms). Validator: 0 errors, 0 warnings at all three.
  - **Seen:** wave relief and glints on the Porirua stream and the Kaiapoi River; slight on the Avon. The view-angle tint is the lower roughness (glTF has no such material term). Evidence: `docs/evidence/street-realism/water/`.
- **H3, roof relief by normal maps: tried, not adopted (ADR 0118, 2026-12-23).** With a normal map per roof pattern and per-vertex tangents, Porirua grew 1.29% and Christchurch 500 m 2.99%, frame time unchanged, and no street view changed (at most 0.2 of 255 mean pixel difference). Only a close-up from above shows slightly crisper tile courses. The code stays on branch `h3-roof-normals`.
  - **Spike [verify]:** without TANGENT, CesiumJS derives the tangent frame and renders the same, but the validator warns on every such primitive. So tangents are written wherever a normal map is used.
  - **For facades:** only relief at the scale of window reveals and bays is worth a normal map; a compact tangent encoding will be proposed to the Phase 2 agent first.
- **Opt-in budget (ADR 0120, 2026-12-25):** the owner's decision on hub #41 (23 December 2026): with every opt-in option on, vegetation included, a product may be up to 25% larger than without them. The same figure is applied to frame time. It replaces the 5% and 10% of ADR 0109. Default products are unchanged. Each option PR reports its own cost and the running total.
- **H3, mapped pedestrian crossings (ADR 0119; 0.132.0):** with `road.markings.crossings`, crossings mapped as zebra or as two lines are painted on the road and the road's other lines stop there. No style file sets it; plan §5.4 is unchanged.
  - **Measured (0.121.0 base, street style without and with the key; validator 0 errors, 0 warnings on all six builds):** drawn crossings Porirua 22, Christchurch sub-area 37, Kaiapoi 10. Transport layer +0.1% to +0.3%, product under +0.1%, frame time within the run-to-run spread.
  - **Seen:** `docs/evidence/street-realism/crossings/pairs.jpg`. Bars and lines sit square to the road, between its edge lines.
  - **Not drawn:** crossings tagged only "marked" (no marking type), crossings on bridges, and a second crossing within `min_gap_m` on the same road.
- **LiDAR intensity, looked at for markings and surfaces (spike, 23 December 2026; in ADR 0119 under Alternatives):** point density decides. Christchurch (21 ground points per m²) shows painted markings clearly at 0.25 m; Porirua (6 per m²) shows zebra bars and long lane lines only; Kaiapoi (3 per m²) shows none. Not used yet.
- **H3, roof relief as an optional style key (ADR 0118 amended; 0.137.0; the owner's request on hub #41, 25 December 2026; P2-40 approved by the owner on hub #41, 25 December 2026, 19:05 UTC):** `building.roof_texture.relief` (height per roof pattern) and `relief_px` (map size). No style file sets them.
  - **Measured (0.130.0, none / default / strong; validator 0 errors, 0 warnings on all nine builds):** product +1.3% and +3.8% at Porirua, +3.4% and +7.0% at the Christchurch sub-area, +1.5% and +3.5% at Kaiapoi; frame time unchanged.
  - **Seen:** at the strong setting tile courses and corrugated ribs read as relief from 16 m (`docs/evidence/street-realism/roofs/option-strong.jpg`).
- **All workstream H options together against the 25% budget (ADR 0120; 0.132.0; all six builds validator-clean):** size Porirua +8.7%, Christchurch sub-area +14.2%, Kaiapoi +6.2%; mean frame time +11.1%, +8.5%, +8.0% (software rendering). Roof relief is extra: up to +7.7 points at Christchurch at the strong setting.
- **H3, overhead wires (ADR 0123; 0.183.0; approved by the owner on hub #41, 26 December 2026; asked for by the owner on hub #41, 26 December 2026, 03:56 UTC):** `furniture.wires` draws three sagging wires between two consecutive points of a mapped minor line that both lie on a drawn, mapped power pole; those poles turn to the line. The wires are a plain mesh in the furniture tile (`instancing.PlainMesh`, agreed with the Phase 2 agent); each span is a furniture feature. No style file sets the key; plan §5.4 is unchanged.
  - **Measured (Porirua, the only test site with mapped pole lines):** 153 spans; furniture layer 3.864 → 4.542 MB; product +0.5%; mean frame time 785 ms against 810 ms (within the run-to-run spread). Validator 0 errors, 0 warnings.
  - **Seen:** `docs/evidence/street-realism/wires/pairs.jpg`.
  - **Limits:** wires break into dashes beyond about 80 m; no wires where a pole is not mapped; no transmission towers.
- **H3, openings at mapped gates (ADR 0126; 0.181.0; approved by the owner on hub #41, 26 December 2026; in the barrier layer, agreed with the Phase 2 agent):** `barrier.gate_gap_m` cuts a mapped barrier at each mapped gate within 1 m of it, by a width for each gate class and a narrower one on foot ways. No style file sets the key; bytes and fingerprint are unchanged without it; plan §5.4 is unchanged.
  - **Measured:** openings cut: Porirua 59, Christchurch 500 m 2, Kaiapoi 7. Validator 0 errors, 0 warnings. Barriers layer within 8 KB of before.
  - **Seen:** `docs/evidence/street-realism/gate-gaps/pairs.jpg`: all 9 close views that had a fence through the gate (ADR 0125) now show the gate in an opening.
  - **Limits:** parcel-inferred barriers are not opened; the width is the style's, not the gate model's.
- **H3, gates across the way (ADR 0125; 0.180.0; approved by the owner on hub #41, 26 December 2026; furniture library 0.6.0; the follow-up named in ADR 0124):** `furniture.gates` puts a mapped gate, barrier arm, block or cycle barrier on the centreline of the way it is mapped on, lying across it; a vehicle way gets the wide gate. Five models. No style file sets the key; plan §5.4 is unchanged.
  - **Placed:** Porirua 44, Christchurch 500 m 5, Kaiapoi 16. All builds passed QA and the validator (0 errors, 0 warnings). Furniture layer +43 to +97 KB.
  - **Seen:** `docs/evidence/street-realism/gates/pairs.jpg`. Good on open ways. Poor where a solid fence is drawn through the gate (9 of the 13 gate views at Porirua and Kaiapoi): ADR 0126 (`barrier.gate_gap_m`, PR #199) opens the fence there.
- **H3, small street objects (ADR 0124; 0.145.0; furniture library 0.5.0; asked for by the owner on hub #41, 26 December 2026, 03:56 UTC; waits for the owner's look before the merge):** 13 models for nine more mapped classes (fire hydrant, post box, drinking water, vending machine, information board, recycling, waste disposal, charging station, street cabinet); `utility_pole` can use the power pole. A general model gives way to the model for the country of the build's region (`furniture/library/countries.json`): the hydrant is a yellow cover plate in NZ, GB, IE and AU; the post box has US, GB and yellow forms. No style file names the classes; plan §5.4 is unchanged.
- **H3, small street objects (ADR 0124; 0.179.0; approved by the owner on hub #41, 26 December 2026; furniture library 0.5.0; asked for by the owner on hub #41, 26 December 2026, 03:56 UTC):** 13 models for nine more mapped classes (fire hydrant, post box, drinking water, vending machine, information board, recycling, waste disposal, charging station, street cabinet); `utility_pole` can use the power pole. A general model gives way to the model for the country of the build's region (`furniture/library/countries.json`): the hydrant is a yellow cover plate in NZ, GB, IE and AU; the post box has US, GB and yellow forms. No style file names the classes; plan §5.4 is unchanged.
  - **Placed:** Porirua 145 (128 hydrant plates), Christchurch 500 m 25 (18), Kaiapoi 7 (3). All builds passed QA and the validator (0 errors, 0 warnings).
  - **Cost:** product +0.12%, +0.6%, +0.02% (27 to 154 KB); frame times within the run-to-run spread (808, 329, 1,421 ms against 769, 327, 1,425 ms).
  - **Seen:** `docs/evidence/street-realism/objects/pairs.jpg` (without and with) and `objects/models.jpg` (the 13 models). 5 of 17 views picked at new objects showed nothing new (camera inside a building or behind a tree, or the object outside the frame).
  - **Limit:** gates, lift gates and blocks need a rule that puts them across the way; that is the next step.
- **H3, traffic signals (ADR 0122; 0.144.0; furniture library 0.4.0; asked for by the owner on hub #41, 25 December 2026, 21:12 UTC; waits for the owner's look before the merge):** `furniture.signals` places one pole for each approach of a mapped signal, on the drivers' side, facing them. The model follows the region's country through `furniture/library/signals.json` (default, US mast arm with a mirror image for regions that keep left, FR backboard and repeater); a style may override it. No style file sets the key; plan §5.4 is unchanged.
- **H3, traffic signals (ADR 0122; 0.178.0; approved by the owner on hub #41, 26 December 2026; furniture library 0.4.0; asked for by the owner on hub #41, 25 December 2026, 21:12 UTC):** `furniture.signals` places one pole for each approach of a mapped signal, on the drivers' side, facing them. The model follows the region's country through `furniture/library/signals.json` (default, US mast arm with a mirror image for regions that keep left, FR backboard and repeater); a style may override it. No style file sets the key; plan §5.4 is unchanged.
  - **Placed:** Porirua 6 poles (6 mapped points), Christchurch 500 m 18 (11), Kaiapoi 17 (10). All builds passed QA and the validator (0 errors, 0 warnings).
  - **Cost:** product +0.03%, +0.6%, +0.02% (32 to 46 KB); frame times within the run-to-run spread (785, 344, 1,498 ms against 810, 329, 1,408 ms). Running total with every H option but roof relief: size +9.1%, +16.3%, +6.5%.
  - **Seen:** `docs/evidence/street-realism/signals/pairs.jpg` (without and with) and `signals/models.jpg` (the three models at the same two junctions).
  - **Limit:** the pipeline carries no one-way tag, so at a junction mapped as one point a one-way street leading away still gets a pole.
- **OpenStreetMap tags source (ADR 0131; 0.197.0; step 3 of the four parking steps the owner approved on hub #41, first part; he approved the merge, opt-in, on 27 December 2026).** Overture drops the tags that parking strips, lane counts and landmark looks need. Each Overture record names its OpenStreetMap object, so the tags are joined by id.
  - **What it adds:** an optional source `osm.way_tags` (adapter `overpass`, role `osm_tags`), in no shipped profile. The features stage writes `osm_tags.parquet` (road tags by way id) and `osm_areas.parquet` (buildings and landmark areas with outlines, the table landmark looks read, ADR 0133).
  - **Pinned:** the query carries the date in the lock. Only cleaned content is cached (type, id, version, allow-listed tags, outline); no contributor names or ids reach the disk. A replay that cannot get the same content fails; live data is never used in its place.
  - **Measured at Christchurch 500 m (validator 0 errors, 0 warnings):** 447 of 457 road and path records name a way and 431 found it; the other 16 are tram tracks, which are not fetched. All 183 buildings with an id found their area; 5 were edited after the Overture release. Cached files: 89 KB and 126 KB.
  - **Spikes (plan §8.3):** a dated query returns the same content on repeat fetches while the live data moves on (26 December 2026). Overture buildings carry an OpenStreetMap id on 95.5%, 95.3% and 82.8% of records at Kaiapoi, Porirua and Christchurch 500 m; road segments on 99.4%, 99.3% and 97.8%. Not verified: how far back a dated query is served.
  - **Second part, the transport stage reads the tags (#242, merged as 0.207.0; approved by the owner on hub #41, 27 December 2026):** with strips on, a road takes the mapped lane count in place of the two-lane assumption, and `parking:left`, `parking:right` and `parking:both` decide each side. At Christchurch 500 m, 51 roads took a lane count, 7 counts were set aside as not fitting the width, and one 120 m street lost its strips (4 roads and 690 m by rule alone, 3 roads and 570 m with the tags). Validator 0 errors, 0 warnings. 4 unit tests.
  - **Tests:** 11 for the adapter and 6 for the tables.
- **Kerbside parking strips (ADR 0129; 0.196.0; step 1 of the four the owner approved on hub #41, 26 December 2026; he approved the merge on 27 December 2026).** The owner asked whether the extra width of measured streets is kerbside parking. It is, on the streets checked against the orthophotos, and OpenStreetMap maps it on 1 street in 675 at the three sites.
  - **What it does:** with `road.markings.parking` in the style, a measured street of 10.5 m or more gets a dashed line 2.2 m in from each edge, and bay marks on tertiary and busier streets. Mapped parking on the road record wins where a source gives it. No source does yet.
  - **Measured (key absent against `parking: true`, six builds, validator clean):** strips on 4, 34 and 15 roads (0.7 km, 6.3 km and 2.9 km) at Christchurch 500 m, Kaiapoi and Porirua. Transport layer +12 KB, +162 KB and +76 KB. The roads carry the "by rule" note in the product metadata (3, 13 and 31 roads inside the areas).
  - **Close views inspected (9 streets, two heights):** the strips read as parking beside two traffic lanes. One defect found and fixed: strips ran across a zebra crossing at Porirua; they now stop either side of a marked crossing.
  - **Left out as lopsided:** 0%, 14% and 3% of the length that would otherwise get strips. Those streets wait for a road drawn with a separate offset on each side.
  - **Also changed, for every LiDAR site:** `street_widths.parquet` gains `left_m` and `right_m`, and the terrain stage rebuilds once.
  - **Spike for step 3 (plan §8.3), 26 December 2026:** the main Overpass instance accepts a dated query (`[date:"..."]`) for `out tags meta`. For the Kaiapoi bounding box it returned 1,575 road ways, and the same dated query 7 minutes later, after the live data had moved on, returned byte-identical sorted content. A dated response still reports the live data time, so the source must pin the date it asked for. Not tested: how far back dated queries are served, and larger areas.
  - **Tests:** 12 unit tests for the strips; full suite 1,583 unit tests passed (7 skipped) and 15 integration tests passed (9 skipped).
- **Parked cars at the kerb (ADR 0134; #243, merged as 0.208.0; step 4 of the four parking steps; approved by the owner on hub #41, 27 December 2026).** With `furniture.parked_cars.kerbside` in the style, a share of the bays in the kerbside parking strips gets a car.
  - **How:** the transport stage writes the strips' bays to a side table that is not part of the product, and the furniture stage reads it. The runner counts the table's content in the furniture fingerprint, and only where the table exists and the key is on (agreed with the Phase 2 agent, who owns the runner).
  - **Measured (strips only against `kerbside: 0.6`, validator 0 errors, 0 warnings):** 72, 894 and 311 cars at the kerb at Christchurch 500 m, Kaiapoi and Porirua. Furniture layer 462 KB to 608 KB, 2.5 MB to 3.6 MB and 4.1 MB to 4.3 MB.
  - **Close views inspected:** cars stand in the strips, parallel to the kerb, clear of the traffic lanes, the junctions and the zebra crossing. The direction each car faces is covered by a unit test, not judged from the views.
  - **Tests:** 7 unit tests.
- **Crenellated parapets (ADR 0137; facade detail, first part; 0.221.0; the owner approved the merge on hub #65, 28 December 2026).** A landmark look's `parapet` (ADR 0133) is drawn as battlements along the level outer wall tops of flat roof parts: an upstand with whole merlons fitted to each run. Near tiles only, in the wall colour, with no new material. The mesh, the heights and the city model are unchanged.
  - **Tried on real roofs:** no castle site is built, so a temporary test entry gave the castle look to 39 mapped offices, hotels and churches at Christchurch 500 m. 37 drew a parapet: 1,600 merlons on 3,627 m of wall top, 22,654 triangles, +381 KB in the buildings layer. Validator 0 errors, 0 warnings.
  - **Close views inspected:** merlons are whole, evenly spaced and flush with the wall; none carries a window. Roofs with many small parts look busy.
  - **Fingerprint:** changes only for a pack whose landmark looks have a parapet.
  - **Tests:** 11 unit tests; 335 related unit tests pass.
- **Plinth band, follow-up (ADR 0148 amendment; PR open, stacked on the doors PR #271):** the band stops at the door as drawn (place and width) and at a door on a wall without bays. Unit tests pass; a Kaiapoi build and pictures to come.
- **Plinth band (ADR 0148; PR open, waits for the Phase 2 agent's review and the owner's look):** a look's `base` drawn as a band along the foot of the walls, colour recorded per building. Central Christchurch: 24 of 142 buildings with the Uruguay pack (988 m, 1,000 triangles), 3 with the Canterbury pack; validator 0 errors and 0 warnings. Picture: `docs/evidence/street-realism/plinth/pairs.jpg`.
- **Plain parapet renderer (ADR 0138; merged, 0.229.0, PR #279):** a plain upstand with a 5 cm coping; no product changes until the stage and a pack use it.
- **Eaves soffit and fascia (ADR 0147; 0.239.0, PR #277; the owner approved the merge on hub #65, 28 December 2026):** a raked soffit and a 0.18 m fascia under each template roof overhang, in the trim tone. Basel (`--style auto`): 561 of 2,013 buildings, 4,836 soffit and 6,692 fascia triangles, buildings layer +3.4%, validator 0 errors and 0 warnings. Picture: `docs/evidence/street-realism/eaves/pairs.jpg`.
- **Gable ends without window rows above the eaves (ADR 0146; PR open, reworked on the owner's direction of 28 December 2026, waits for the review agent's check and the owner's look):** with a style pack, the wall above the eaves of a gable end is plain in the textured near tiles; each wall face has its own eaves and no window row reaches above them, except on a steep gable (35 degrees or more) that is more than half the wall's height. In a kept gable a window the roof line would cut is left out, and the edges beside each cut are split at its corners so the walls do not crack in the tiles. Kaiapoi, Canterbury pack (29 December 2026): 2,937 of 4,642 buildings changed, 49,228 m² of wall plain, 75,672 wall triangles added; buildings layer 22.8 MB to 24.8 MB (+9%), building triangles over all detail levels +13%, heaviest tile unchanged; validator 0 errors and 0 warnings. Default products unchanged. Picture: `docs/evidence/street-realism/gables/pairs.jpg`.
- **Porches at the door (ADR 0143; facade detail, third part; 0.224.0; the owner approved the merge on hub #65, 28 December 2026, with porches held to the entrance area):** canopies, porches, verandas and arcades from a pack look's `porch`, on the door face, made smaller where a neighbour is in the way. By the owner's direction (hub #65, 28 December 2026) a canopy or porch keeps to the entrance area (at most 4.5 m and 60% of its face) and a veranda to 12 m; only an arcade runs the whole face. Christchurch 500 m, Canterbury pack: 49 of 105 buildings drawn (46 canopies, 3 verandas), 586 triangles, validator 0 errors and 0 warnings. 50 not drawn because the door edge is on a shared wall. Sizes not quoted (roofer varies between runs). Picture: `docs/evidence/street-realism/porches/pairs.jpg`.
  - **Doors and porches, the owner's corrections (ADR 0143 amendment; PR open, reworked on the owner's second look, waits for the review agent's check and the owner's look):** the door is drawn on its wall face in the middle of a window bay and replaces that window (plain wall on a punched front, a glass double door on a glazed one); a porch is centred on its door with an even number of evenly spaced posts; a canopy sits at most 0.9 m over the door's head, measured from the door's foot. Christchurch 500 m: 135 of 136 doors on the wall, 48 porches (45 canopies, 3 verandas, 10 posts), validator 0 errors and 0 warnings. The door change reaches every product. Picture: `docs/evidence/street-realism/porches/doors-corrected.jpg`.
- **Balconies on the street front (ADR 0139; facade detail, second part; 0.222.0; the owner approved the merge on hub #65, 28 December 2026).** A look's `balcony.share` is the share of its buildings with balconies. They are drawn on the door's wall face, one to a window bay on each upper storey (a house gets one over the door), open or enclosed, near textured tiles only. The mesh, the heights and the city model are unchanged.
  - **Measured:** Christchurch 500 m in the Malta pack (a stress test): 43 of 142 buildings drew balconies, 18 got them (280 single, 17 full-width storeys), 7,650 triangles, buildings layer +8.2%, stage 76.8 → 77.7 s. Validator 0 errors, 0 warnings. Canterbury pack: 1 building got them.
  - **Views inspected:** balconies line up with the bays and floors of the facade texture. Two buildings have them on a narrow end wall, because the door is there.
  - **The cap on a dense site:** central Auckland 500 m (136 buildings) in the Malta pack: 23 buildings got balconies, 56 full-width storeys, largest building 1,820 triangles, buildings layer +12.5%, largest tile +7.9%, validator clean.
  - **Fingerprint:** changes for a pack with a look whose share is above 0, which is nearly every pack. No shipped style names a pack.
- **Parked cars reshaped (ADR 0140; furniture library 0.7.0; 0.223.0; the owner approved the merge on hub #65, 28 December 2026).** The owner asked on hub #41 (27 December 2026) for less boxy cars that stay generic. The 30 car models gain a sloped bonnet, chamfered nose, tail and roof edge, windows between painted pillars, and eight-sided wheels in dark arches. Sizes, colours and materials are unchanged.
  - **Measured:** Christchurch 500 m, 28 cars: 182 or 186 triangles a car (70 before); furniture layer 445 KB to 556 KB; validator 0 errors, 0 warnings.
  - **Views inspected:** the cars read as cars from 5 to 20 m. Tyre and arch share one dark material and read as one large wheel.
  - **Fingerprint:** the furniture stage carries the library version, so products with furniture rebuild that stage.
- **Grass tufts on open ground (ADR 0135; `groundcover` in the style; the owner asked for grasses for very close views on hub #47; he approved the merge and the level 3 and level 5 tiles on 27 December 2026).** A new opt-in stage and layer place the tree library's tuft models (ADR 0132) in the land classes a style lists and beside water.
  - **Species are the style's choice.** The evidence styles follow the M12 agent's table for each site.
  - **Detail in two steps:** a level-3 tile holds the tall clumps and a tenth of the rest; tiles two levels finer (64 m) hold the others and load within about 120 m. This is new in the output contract (plan §5.2 and §5.3), so it is put to the owner with the merge.
  - **Hard budgets:** 400 tufts and 12,000 triangles in a tile, 60,000 tufts in a site, thinned evenly.
  - **Measured (library 1.28.0; validator 0 errors, 0 warnings):** 2,011, 18,138 and 51,073 tufts kept at Christchurch 500 m, Kaiapoi and Porirua (of 2,011, 28,234 and 78,730 placed). Layer 0.45 MB, 3.6 MB and 5.6 MB.
  - **Close views inspected:** flax and toetoe stand above low tussock on the river banks, and rough grass lies in patches on scrub and grassland, clear of water and paths. The first views showed dark tufts; with the even card lighting of library 1.29.0 (0.198.0) the sites were rebuilt and the views redone, and the tufts now read green and straw-coloured. From 8 m the low ones read as dots.
  - **Found on the way:** the library's tufts drew upside down in the viewer (fixed by the Phase 2 agent in 0.194.0), and the library stores each tuft 10 m tall, so placement scales it.
  - **Tests:** 10 unit tests; the full unit suite passed on the branch (1,547 passed, 6 skipped) before the last merge of `main`.
- **Street widths measured from the ground model (ADR 0128; 0.170.0; approved by the owner on hub #41, 26 December 2026, P2-47).** The owner asked on hub #41 (26 December 2026) for street width from the LiDAR, generic for any site with LiDAR, and on by default.
  - **What it does:** the terrain stage measures each street kerb to kerb from cross-sections of the ground model and writes `street_widths.parquet`. Every stage that reads the road features uses the measured width in place of the class width. A mapped width wins, and a street is never narrower than its class width.
  - **Where:** sites whose ground model source has a grid of 1 m or finer (`native_res_m`, new on every ground model source). A style switches it off with `road.measured_width: false`.
  - **Measured (off against default, six builds, validator clean):** 5 of 49 streets at Christchurch 500 m (15% of street length, median widening 5.0 m), 103 of 399 at Kaiapoi (31%, 3.0 m), 53 of 350 at Porirua (24%, 1.0 m).
  - **Checked against the orthophoto on 14 streets:** the measured edge lies on the kerb line.
  - **Five sites outside New Zealand (measured only, not built):** 14% of street length at Tucson, 17% at Burlington, 5% at Ottawa, 8% at Zürich, 2% at Luxembourg. On 40 streets drawn over the orthophotos, no measured edge lies clearly outside the seal. Tucson follows the kerb. Elsewhere the measured width falls short of the real one, and at Burlington the kerb is missed.
  - **Product changes:** Kaiapoi road area +6.8%. No building lost or gained at any site. At Kaiapoi 3 footpaths and 1 cycleway now lie wholly under a wider street and drop out. Terrain tiles are byte-identical at Christchurch and Porirua. At Kaiapoi 6 of 148 change, under the one street wider than 16 m.
  - **Main limits:** most street length is not measured and keeps its class width. The width is centred on the mapped centreline. The single centre line is unchanged on a street twice as wide.
  - **Tests:** 18 unit tests and one fixture test (default and opt-out). Full suite: see the pull request.
- **Findings and limitations document (0.163.0, documents only):** `docs/STREET-REALISM-FINDINGS.md`, asked for by the owner on hub #41 (26 December 2026). One section for each piece of the workstream (what it does, findings, limitations and open questions), the limits that apply to all of them, and a checklist for the review at the end. It is updated as the open pull requests merge.
- **Research, kerbs from ground LiDAR points (first spike, 26 December 2026; no code in the repository):** cross-profiles every 5 m along streets in a 300 m window at each site, ground-class points only, looking for a step of 0.06 to 0.25 m within 2.5 m of the road edge that the road width gives.
  - **Found on:** 50% of street sides at Porirua (6 ground points/m², 552 sides), 10% in central Christchurch (21 points/m², 342 sides), 6% at Kaiapoi (3 points/m², 254 sides). The same test inside the carriageway, where no kerb is, fires on 6.5%, 0.6% and 0.4%.
  - **Where:** at Porirua the step lies a median 0.3 m inside the width-based edge, with a wide spread (quartiles -1.5 and +0.5 m). In Christchurch and Kaiapoi the few steps found lie about 1.6 m outside it.
  - **Reading:** point density does not explain it (Christchurch is densest and finds few). Not yet checked: whether central Christchurch has low or flush kerbs, and whether the ground classification smooths the step away.
  - **All last returns instead of ground-class points:** no better (9%, 42%, 0%), so the ground classification is not what hides the step.
  - **A wider search explains Christchurch:** looking up to 6 m outside the modelled edge finds a step on 50% of sides there, a median 3.1 m outside it (quartiles 2.9 and 4.1 m).
  - **The modelled streets are too narrow on the flat sites** (`docs/evidence/street-realism/kerbs/sections.jpg`, the median cross-section of all sections of a site). No street in the three windows has a mapped width, so each gets its class width from the style.
    - **Central Christchurch:** the road crowns at the centreline and falls to a gutter 6.7 m out on both sides (quartiles of single sections 5.5 and 6.9 m). The model draws 3.0 m a side: about 13.4 m kerb to kerb against 6 m.
    - **Kaiapoi:** gutters 5.3 and 6.1 m out; the model draws 3.0 m a side: about 11.4 m against 6 m.
    - **Porirua:** hilly, so the lowest point is not the gutter; the step test puts the kerb a median 0.1 to 0.3 m from the modelled edge (12 m streets).
  - **Whole sites, from the 1 m ground model (second spike):** one width per street part of 30 m or more, from the part's median cross-section, kept only where both gutters show (a low point with a rise of 4 cm behind it) and the part is near flat. This is the check on the windows above, and it narrows the finding.
    - **Measured:** 46% of street length at Kaiapoi (133 of 341 parts), 26% in the Christchurch 500 m area (10 of 49) and 26% at Porirua (63 of 258).
    - **Kaiapoi:** residential streets 8.0 m (84 parts, quartiles 7.5 and 10.1) against 7 m modelled, so close; unclassified 10.0 m (29 parts) against 6 m; secondary 13.0 m (13 parts) against 10 m. The window above lay on unclassified streets, so its 11.4 m does not stand for the town.
    - **Christchurch:** tertiary 13.2 m (4 parts) against 8 m; secondary 11.5 m (3) against 10 m; unclassified 12.0 m (2) against 6 m.
    - **Porirua:** residential 7.8 m (26 parts) against 7 m; secondary 11.5 m (19) against 10 m; unclassified 10.0 m (11) against 6 m.
    - **Buildings:** no widened street touched a building footprint at any site.
  - **Reading:** the class widths are about right for residential streets and too narrow for unclassified streets (by about 4 m) and for central-city streets. A width per street fits this better than new class widths.
  - **Limits:** one 300 m window a site; the real width includes parking lanes; the lowest point stands for the gutter only on flat ground.
  - **So far:** kerb steps alone are not a basis for placing kerbs, but the cross-section gives a street's real width on flat ground. The map source cannot fill the gap: it has no lane counts, and a width on 2.8% of 13,517 street segments in the cached areas. Road widths belong to the Phase 2 agent's stages, which has agreed to an option, off by default, that measures a width per street from the ground model; it comes as a separate pull request.
- **Research, orthophoto detail on paved and bare ground: tried, not adopted (ADR 0127; 0.157.0, docs only):** a spike of a style key that laid the photo's fine brightness pattern over the generated texture on clear paved and bare ground. Cheap (+0.6% and +1.3% product size on two sites), but the pattern arrives as scraps and speckle and hardly shows from the street. Two attempts; code on branch `h3-ortho-detail`, not merged. Better sources for paved detail: LiDAR intensity for markings, mapped surface tags for paving patterns.
- **H3, give-way and stop signs and bicycle stands (ADR 0121; 0.140.0; furniture library 0.3.0; P2-41 approved by the owner on hub #41, 25 December 2026, 21:12 UTC):** `furniture.signs` places mapped signs beside the road, on the drivers' side, facing them; bicycle parking goes through `furniture.classes` with the new variant `single`. No style file sets them; plan §5.4 is unchanged.
  - **Placed (all three builds validator-clean):** Porirua 87 give-way, 2 stop, 9 racks; Christchurch sub-area 3 give-way, 43 racks, 1 single stand; Kaiapoi 72 give-way, 32 stop, 14 racks, 10 single stands.
  - **Cost:** furniture layer +0.13%, +0.71% and +0.16% of the product; frame time within the run-to-run spread.
  - **Seen:** `docs/evidence/street-realism/signs/pairs.jpg`.

## Workstream I, regional building styles (agent `styles`; from 2026-12-23, ADR 0114)
- **Approved** by the owner on hub #41 (2026-12-23 04:23 UTC); recorded as P2-35 on #23. Plan: `docs/PHASE2-PLAN.md` section I.
- **Merged:** #116 (0.81.0: ADR 0114, plan section I, the fourth agent's rows) and #117 (0.84.0: ADR 0115, the style-pack format, agreed with the Phase 2 agent and `procgen`).
- **Survey (PR #119):** method, ten pilot countries (NZL, AUS, USA, CAN, CHE, LUX, DEU, GBR, ESP, BRA), 71 regions, 497 region-and-class rows, 521 sources, joined and checked by `scripts/catalogue/building_styles_join.py` (0 problems). No row has high confidence: 111 medium, 386 low. Evidence behind the rows: literature 173, statistics 168, judgement 143, photographs 8, measured 5. Measured statistics from 12 of our own products are in `docs/reference/building-styles/measured.md`.
- **Landmark policy (PR #118):** a draft for the owner, reviewed by `m12`; ten open questions at its end.
- **Style library and gallery (PR #122, 0.94.0):** the first pack, `nzl-canterbury` (25 looks, 8 classes), drawn in the building gallery with preview walls. The owner looked and said "Merge #122" (hub #41, 2026-12-23 17:01 UTC). Nothing in a build uses the library yet.
- **The owner's notes from the look:** doors more obvious; eaves, verandas and balconies; a dark variant of each building; some houses that are not rectangles (L-shaped); 5 to 7 looks per class; first packs for the other nine pilot countries before the rest of New Zealand, reusing types across countries where they overlap.
- **Open decision:** P2-36 on #23 (how the US housing microdata was fetched).
- **International run (PR #134, 0.96.0, library 0.2.0):** ten packs and 446 looks: `nzl-canterbury` 0.2.0 and first packs for New South Wales, the US Midwest, Ontario, the Swiss Mittelland, Luxembourg (Gutland), Rhine-Ruhr, South East England, Mediterranean Spain and Brazil's Southeast. Each pack has 5 to 7 looks per class, dark looks where the region has them, and L, T or U plans. Seven packs have confidence low. The gallery draws wings, eaves, doors, porches and balconies; contact sheets are in `docs/evidence/building-gallery/`. Notes per pack: `docs/reference/building-styles/packs/`.
- **The owner's look at the ten packs** (hub #41, 2026-12-23 21:01 UTC): good for now; no window above the line where the roof slope begins unless it is whole; no window against the front door; keep the batches rolling; merge as they come. #134 merged as 0.96.0. Both window rules are in the gallery preview and were passed to `procgen`.
- **Every region (PR #135):** 71 packs and 3,425 looks, one pack for each region of the survey, written by sub-agents from the survey with no web requests. The looks come from 1,126 definitions: 27 shared across countries (`library/shared.json`), 321 shared within a country (`library/national/<iso3>.json`) and 778 regional. Confidence is medium for Canterbury, New South Wales, Ontario and provincial North Island and low elsewhere. Three wall materials added (log, timber shingle, pebbledash). Unit tests and lint pass; all 71 packs pass the schema, the cross-checks and the 5 to 7 looks rule.
- **Not yet expressible in a pack** (from the pack notes): two wall materials on one building, dormers, bay windows, parapets in front of pitched roofs, open under-storeys and piles, barrel roofs, an empty class.
- **Country-wide packs (0.127.0, library 0.4.0):** 128 packs `<iso3>-country` and 6,028 looks for countries the survey does not cover yet, asked for by the owner (hub #41, 2026-12-23 21:51 UTC). Written by sub-agents from general knowledge with no sources and no web requests; confidence is low and every pack is a draft. Each note lists the regions that would need their own pack (China, Russia and India are far too coarse as one pack). The library holds 199 packs. The owner then asked for the survey alongside (hub #41, 2026-12-23 22:19 UTC): survey and revision of these packs is in progress, country by country. Checks: `packs` check `building-styles 0.4.0: 199 packs ok`; pack unit tests 11 passed.
- **Country surveys, first 90 (library 0.5.0):** survey pages and tables for 90 countries, each as one region `<iso3>-country` (630 rows, 2,388 sources, 499 of them statistics), and their packs revised from them (pack version 0.2.0). 124 rows are medium and 506 low; 22 packs are medium and 68 low. No photograph could be viewed (the page reader returns text only), so colours and windows remain judgement. For ten countries (China, Taiwan, India, Bangladesh, Indonesia, Malaysia, Singapore, Nepal, Japan, South Korea) sub-agents read some sources with their own scripts while the web tools were at the usage limit; the owner chose to keep those sources with a note in each page (hub #41, 2026-12-25 09:47 UTC), and the brief now allows the web tools only. P2-36 closed: the US RECS shares were recomputed from the owner's download and match. Checks: survey join `100 countries, 0 problems`; library check ok. 38 country-wide packs are still unsurveyed drafts; their surveys are running.
- **Country surveys, all 128 (library 0.6.0):** the last 38 countries surveyed and their packs revised, so every country-wide pack rests on a survey: 128 countries, 896 rows, 3,001 sources (658 statistics); 167 rows medium and 729 low; 25 packs medium and 103 low. Moldova lowered to low on staging. Seven late countries have 13 or 14 sources instead of 15. Next: checking colours against photographs (downloaded through the Wikimedia Commons API by one rate-limited agent, stored outside the repository; plan on hub #41), first as a pilot. Checks: survey join `138 countries, 0 problems`; library check ok.
- **Photo colour pilot (library 0.7.0):** France, Mexico and Japan wall and roof colours checked against 97 Wikimedia Commons photographs. The first fetch was refused (429) after 11 calls; a single retry, following Wikimedia's User-Agent policy with batched calls at 1 request per 5 s, made 126 requests with no refusal. Notes and provenance in `docs/reference/building-styles/photos/`; images kept outside the repository.
- **Photo colour checks, 15 more countries (library 0.8.0):** Italy, Poland, the Netherlands, India, China, Indonesia, Türkiye, Egypt, Nigeria, Viet Nam, Thailand, the Philippines, Pakistan, Bangladesh and South Korea; 295 photos sampled; about 700 Commons requests with no refusal. Offices, industry and (in Indonesia and Nigeria) apartments have too few photos and are unchanged. Next: further countries in batches of six, one fetcher at a time.
- **Photo colour checks, 12 more countries (library 0.9.0):** Russia, Ukraine, Romania, Czechia, Greece, Portugal, Austria, Belgium, Sweden, Norway, Finland, Hungary; 322 photos sampled, no refusal. Corrections now also extend to looks of the same class that shared the corrected palette (28 looks). 30 of 128 country packs are checked.
- **Photo colour checks, 12 more countries (library 0.10.0):** Argentina, Chile, Colombia, Peru, South Africa, Kenya, Morocco, Algeria, Iran, Saudi Arabia, Malaysia, Sri Lanka; 185 photos sampled, no refusal. 42 of 128 country packs are checked. Blocked and resolved: auto mode blocked the merge of #182 for a while after a relayed hub instruction was read (needs-human #184); a later attempt went through.
- **Photo colour checks, 12 more countries (library 0.11.0):** Venezuela, Ecuador, Bolivia, Uruguay, Guatemala, the Dominican Republic, Ireland, Denmark, Slovakia, Croatia, Serbia, Bulgaria; 256 photos sampled, no refusal. 54 of 128 country packs are checked. Plinth and lower-wall bands seen in Uruguay, Guatemala and the Dominican Republic are passed to procgen for the facade renderer (ADR 0115 step 4).
- **Photo colour checks, 12 more countries (library 0.12.0):** Estonia, Latvia, Lithuania, Slovenia, Bosnia and Herzegovina, Albania, Georgia, Armenia, Azerbaijan, Kazakhstan, North Macedonia, Montenegro; 198 photos sampled, no refusal. 66 of 128 country packs are checked. Bosnia (10 photos) and Albania (13, colourful houses over-represented) are thin.
- **Photo colour checks, 12 more countries (library 0.13.0):** Israel, Tunisia, Ghana, Tanzania, Uganda, Ethiopia, Senegal, Côte d'Ivoire, Cameroon, Mozambique, Zambia, Zimbabwe; 166 photos sampled, no refusal. 78 of 128 country packs are checked. Sub-Saharan Commons coverage is thin (roads, overcast light, walled houses); Côte d'Ivoire is unchanged and Ethiopia and Zimbabwe are at half share.
- **Photo colour checks, 12 more countries (library 0.14.0):** Angola, Namibia, Botswana, Rwanda, Malawi, Madagascar, Jordan, Lebanon, Iraq, Kuwait, Qatar, Oman; 136 photos sampled, no refusal. 90 of 128 country packs are checked. Kuwait is unchanged (4 usable photos); Malawi's burnt brick could not be measured; a white-rendered Madagascan trano gasy look is deferred.
- **Photo colour checks, 12 more countries (library 0.15.0):** Costa Rica, Panama, Honduras, El Salvador, Nicaragua, Cuba, Paraguay, Jamaica, Haiti, Nepal, Cambodia, Laos; 184 photos sampled, no refusal. 102 of 128 country packs are checked. Suburbs and barrios are thinly photographed; colonial centres are over-represented, and eye-only shares (white colonial towns, rust counts) are not applied.
- **Photo colour checks, 12 more countries (library 0.16.0):** Taiwan, Singapore, Myanmar, Mongolia, Uzbekistan, Kyrgyzstan, Iceland, Cyprus, Malta, Moldova, Tajikistan, Afghanistan; 145 photos sampled, no refusal. 114 of 128 country packs are checked. Facade-only findings (Maltese balcony colours, Afghan commercial cladding) and a mid-grey for the shared precast-panel looks (Moldova) are noted for procgen and the schema owner, not applied.
- **Photo colour checks, last 14 countries (library 0.17.0):** Fiji, Papua New Guinea, Solomon Islands, Vanuatu, Samoa, Tonga, Burkina Faso, DR Congo, Libya, Mali, Sudan, Yemen, the United Arab Emirates, Belarus; 155 photos sampled, no refusal. All 128 country packs are now checked (about 2,100 photos in all). Findings a palette cannot hold (plinth bands, Maltese balconies, Sana'a tracery, a precast-panel grey, a stone wall material, a few new looks) are listed for the end review.
- **New Zealand regional packs, photo check (library 0.19.0):** six regions, 76 photos sampled, no refusal; Canterbury 0.3.0, the five drafts 0.1.1. Heritage villas dominate Commons, so dark shares were kept and brick is unsettled; Northland, Gisborne, Hawke's Bay and Southland houses are barely photographed.
- **New Zealand regional packs, survey revision (library 0.20.0):** the five drafts revised from NZL.md (weights only); all six NZ regional packs are 0.3.0.
- **Plinth palettes (library 0.22.0):** measured two-colour `base.palette` on GTM, DOM and SLV town and colonial looks; single-colour countries keep `lightness`. CHN.md: the chn-4 re-read claim corrected (could not be re-confirmed).
- **Findings and limitations (0.159.0):** `docs/reference/building-styles/FINDINGS.md`, at the owner's request (hub #41, 26 Dec 12:50Z): what was built, main findings, limits of the survey and photo evidence, what does not render yet, and 19 open items for the end-of-work review with who acts.
- **Second photo pass, nine thin countries (library 0.23.0):** owner chose option (d) on hub #41 (26 Dec 13:49Z). CIV KWT ETH ZWE LBN OMN TJK AFG MWI: 352 more photos, 113 sampled, no refusal; half-share changes (cell-grid readings), packs 0.3.1.
- **Second photo pass, batch 2 (library 0.24.0):** FJI PNG SLB VUT WSM TON BFA MLI SDN and Northland, Gisborne, Hawke's Bay, Southland: 446 more photos, 88 sampled, no refusal; ten packs 0.3.1 (Tonga and Gisborne unchanged). NZ dark-clad share still unsettled; no dark share reduced. Option (d) done; next (a) to (c).
- **New looks (library 0.25.0, option (a)):** `mdg-trano-gasy-rendered` (mdg-villa folded into mdg-highland-house-l for the 7-look cap) `blr-brick-tower`, and (option (b)) `kgz-dry-stone-winter-station` on the existing `stone_rubble` material, so no schema change. Next: (c) facade details (Maltese balconies, Sana'a tracery), with procgen.
- **Facade details (library 0.27.0, option (c)):** Maltese closed timber balconies `form: enclosed` with a measured `balcony.palette` (impl's balcony fields, 0.26.0); Sana'a facade mean #b09a86 added at 0.10. Options (a) to (d) done.
- **ADR 0115 step 3 (owner's yes, hub #41, 26 Dec 18:50Z):** template functions in `buildings/templates.py` (0.169.0), wired in by the Phase 2 agent (#219, 0.173.0). Every pack now covers outbuildings in `no_lidar` (library 0.30.0, 0.175.0).
- **Regional packs for China and India (owner's yes, hub #41, 26 Dec 18:48Z; only these two countries):** China done, 7 packs (library 0.28.0, 0.171.0, `CHN-REGIONAL.md`). India done: 8 packs (library 0.29.0, 0.172.0, `IND-REGIONAL.md`; the survey found no new state tables, so 52 of 56 rows are low confidence).
- **ADR 0115 step 2 (0.160.0; P2-46 approved by the owner, hub #41, 26 Dec 13:49Z):** `building.pack` in the style schema, pack resolution in `style.py`, the hook in `appearance()`, `style_choices` keys `pack`, `look`, `wall_material`, and the pack hash in the buildings fingerprint only when a pack is named. Byte identity without a pack pinned. kaiapoi_small with `nzl-canterbury`: 39 of 51 buildings get a look, 6 looks; texture bytes unchanged. Opt-in only; no shipped style names a pack.
- **Landmark looks (27 Dec):** the Carlisle castle look (ADR 0133, #230, 0.191.0) and the generic landmark looks the owner asked for on hub #41 (ADR 0136, #239, 0.204.0; loader by the Phase 2 agent, #240). Library 0.34.0 adds eight generic looks (castle, church, mosque, temple, stadium, glasshouse, silo, hangar), tried after a pack's own entries, with pack only. A check on the real OSM areas of Carlisle Castle found that its buildings are separate `building=yes` ways inside a `historic=castle` ring: the Phase 2 agent's enclosure fix (#244) and `historic=city_gate` in the castle match cover it. More landmark looks (#251, 0.209.0, library 0.35.0): a Japanese castle and a country house, plus temples, mosques and a Greek church split through 38 country packs. Plain parapets on class looks: ADR 0138 draft (#246), template buildings only, after the parapet renderer (#245).
- **Next:** contact sheets of the 71 packs; national looks proposed in the pack notes; the US shares from the owner's copy of RECS (P2-36); step 2 of ADR 0115 (the `building.pack` wiring, as a P2 item on #23 first).
- **Blocked:** nothing.

## Small plants (agent `flora`; from 2026-12-29)

The owner approved a separate agent for plants under about 3 m on agent hub #65 (28 December 2026, 13:51 and 13:53 UTC): shrubs, hedge plants, grasses and ground cover for close views. The M12 agent keeps the trees and the library's taxa; the Phase 2 agent owns the library schema; the workstream H agent owns placement on open ground (ADR 0135).

- **Model kinds (ADR 0132 amendment):** library models have a `kind`, and a tree can only be drawn as a small plant where `taxa.json` `plants` says so. No product changes: 5,222 names resolve as before, and the vegetation files of the `kaiapoi_small` fixture are byte-identical to main's with instancing off (9 files) and on (1,052 files). `_stage.json` differs only in timings, memory and, with instancing on, the library fingerprint.
- **Grasses and shrubs in the library (1.38.0, 29 December 2026; ADR 0132, second amendment):** five grasses (7 models, 12–64 triangles) and 22 shrubs (296–1,180 triangles), 18 of them with a low version of at most 300 triangles. The owner saw them in Cesium with their triangle counts and approved them for the library (hub #65, 28 December 18:08 UTC). Every model records its real height and footprint radius (`size_m`), and the library check enforces the rules. The lock gains 97 entries, and no existing entry changes. Pictures: `docs/evidence/small-plants/`.
- **Tip dashes gone (library 1.39.0, 29 December 2026):** the first fifteen tufts' cards stop 2% short of the image's top. Only texture coordinates change. The owner approved it from before and after pictures (hub #65, 28 December 19:17 UTC).
- **The season slider shows long flowering seasons in full (0.247.1, 29 December 2026):** it held a window's ends as at most 127 days from the solstice, and so cut 7 of the new profiles and 4 released ones (pampas, marram, little bluestem, toetoe). `viewer/season.js` now stores the days as they are. A unit test runs its code against `phenology.py` for every profile on every day in both hemispheres, and a viewer test checks pampas on 15 January in the north.
- **Autumn and winter forms, and fuller shrubs (library 1.40.0, 0.257.0, 29 December 2026; ADR 0132, third amendment):** the five deciduous shrubs colour, fall and stand bare. Fourteen shrubs that showed a smooth dark core when alone are fixed; the first approval pictures had hidden it, because the bushes stood in a crowd. The owner approved both from pictures with triangle counts (hub #65, 28 December 23:59 UTC). In the lock, 30 shrub models change, and no tree or grass does. Pictures: `docs/evidence/small-plants/` (`shrubs-seasons.jpg`, `shrubs-seasons-low.jpg`, `shrubs-alone.jpg`).
- **Known limits:** the solid core of a shrub can still be made out from some angles. Many autumn dates and colours are estimates.
- **Next:** leaf textures for the hedges in the barriers stage. The workstream H agent places the shrubs.

## CI: local gate until the Actions minutes reset (ADR 0037, 2026-12-12)
- **Superseded 2026-12-17 (ADR 0056):** the repository is public, and CI runs on pull requests and pushes to `main` again (#16, P2-11). The notes below are the record.
- **Why:** the account's GitHub Actions minutes reached 99% on 2026-12-12 (about 1,700 billed minutes since 1 December: 125 runs of about 14 minutes; viewer job about 8.4 minutes, lint and tests about 5.9).
- **Now:** `ci.yml` runs only on `workflow_dispatch`, and no runs are started unless the human asks. The merge gate is `scripts/ci_local.sh` on the PR head, with its result block pasted into the PR.
- **Pushes:** in batches.
- **Open item: the reset date.** Probably 1 January 2027; the human will confirm it from Settings → Billing.
- **Trimmed workflow: not used.** The human said no on dev issue 50 (2026-12-12): the repository will be public by then. Branch `ci-trim-after-reset` stays unmerged.

## Review dev issue 50 (2026-12-12): decisions
- **Proceed.** The human checked all four sites, Zurich included.
- **dev PR 48:** tile names `ch-lv95-q` approved; neutral manifest anchor names approved (§5.4 change, own PR); Zurich roof colours and the PROJ/REFRAME height difference documented as input-data limitations (ADR 0040); building sources as a pipeline option, with official 3D buildings first and OSM buildings they lack still included, several sources allowed.
- **dev issue 49:** terrain QA option B (RMSE within 1 m, plus a limit on the share beyond 1 m), after re-measuring NZ. **Done in ADR 0043 (dev PR 55)**; Zurich published 2026-12-13 as `a806bfed6da0d0e5` (all QA pass, validator 0 errors): re-measured RMSE within 1 m / share beyond: Kaiapoi 0.060 m / 0.0001%, Christchurch 0.055 m / 0.003%, Auckland 0.080 m / 0.015%, Zurich 0.106 m / 0.52%; share limit 1%.
- **Roofer determinism:** accept small differences.
- **CI trim around 1 January: no**; the repository will be public by then. The local gate (ADR 0037) stays until then.
- **Old worktrees:** removed (11 worktrees, 1.4 GB of scratch builds).
- **Usability:** the tile-generation API must be flexible, with options (parcel boundaries, multiple building sources).
- **Neutral anchor names** done in ADR 0041 (`projected`, `projected_crs`, `H`, `vertical_crs`).
- **Feedback issues:** dev PR 46 straight fences and optional parcel boundaries; dev PR 43 straight car-park bays split into about 6 m spaces; dev PR 13 water shading; dev PR 39 no vegetation inside buildings, and the latest source wins in conflicts; dev PR 28 a stadium style; dev PR 18 an Auckland bridge; dev PR 22 Auckland railway.
- **New sites:** dev issue 51 Luxembourg with official 3D buildings (**priority**); dev issue 52 Northland rural (non-urban).

## Review dev issue 50 fixes (dev PR 58, ADR 0045; in progress)
- **Done in code:** dev PR 39 (no trees in buildings; a much taller footprint record edited after the LiDAR wins), dev PR 43 (straight car-park spaces of at most about 6 m), dev PR 46 (straight fence lines; optional parcels: LINZ NZ Primary Parcels or a user file), dev PR 18 (bridge ends follow the DSM where the DEM dips), dev PR 22 (rail tunnels and bridges from Overture `rail_flags`), dev PR 28 (stadium facade group), dev PR 13 (water gradient and ripples).
- **Spike (2026-12-13), LDS WFS:** layer 50772 (NZ Primary Parcels, CC BY 4.0, updated 2026-12-11) via WFS 2.0 GetFeature with `cql_filter` (BBOX on `shape` plus a where clause), `sortBy=id` paging (1,000 per page, about 0.8 s, no overlap between pages). The key works as an `Authorization: key <value>` header, so it never goes in a URL. The LDS API metadata endpoint refuses this key (401), so the licence was read from the public layer page. Parcels in the locks: Christchurch 24,557, Auckland 42,964, Kaiapoi 3,811.
- **Christchurch rebuilt:** product `2664ba2b736897f8` (QA pass, validator 0 errors, 1,072 s from cached prepare). Newer footprints: 9 buildings (One New Zealand Stadium 48 m, was 6.2 m). 2,725 trees dropped from inside buildings. Plots: 7,574 of 12,472 from parcels; 23,506 barriers, 420 km. Screenshots: `docs/evidence/review-50/`, posted on dev PR 39, dev PR 28, dev PR 13 and dev PR 46.
- **Found on the way:** GDAL's COG driver wrote a 451 MB temporary file into the checkout (now `CPL_TMPDIR` = the stage workspace; `*.tmp_*` ignored); the parcels source was read but not credited, which blocked publish (now credited; a test checks that every stage's lock roles are attributed).
- **Auckland rebuilt:** product `88afa026154a244b` (QA pass, validator 0 errors, 3,928 s). Hopetoun Street's west end: the 4.52 m step is gone (deck 27 m longer, following the DSM). Rail tunnels: the City Rail Link (3 km, all tunnel in Overture) is no longer laid on the surface; tunnel length skipped 10.8 → 22.8 km. Plots: 23,151 of 32,899 from 41,419 parcels. Posted on dev PR 18, dev PR 22 and dev PR 43 (dev PR 43 asks whether bus and truck bays should stay unsplit).
- **Kaiapoi, Zurich, Luxembourg rebuilt** (all QA pass, validator 0 errors): Kaiapoi `25c49d355765e8f7` (333 s; 1,511 of 2,907 plots from parcels; 26 of 44 decks placed), Zurich `9d3d6a19a0f4b05b` (744 s), Luxembourg `77ead62596a2d57e` (748 s). Zurich and Luxembourg have no parcel source, so QA records `parcels.source: none` and the plot rules apply.
- **Next:** the local gate on dev PR 58 (it runs the integration and viewer suites); then the M10 `review-checkpoint` issue.

## Zurich with swissBUILDINGS3D (dev PR 48, dev PR 57, ADR 0044)
- **Default since the human's decision on dev PR 48:** `ch-zurich` = swissBUILDINGS3D first (LoD2.2 99.5%; landmarks such as the Grossmünster's towers modelled); `ch-zurich-roofer` for comparison. Roofs a median 0.24 m from the 2024 DSM (roofer 0.06 m), on their own QA row.
- **Backlog (opt-in, low priority):** procedural windows on untextured official walls.

## Northland rural (dev issue 52, dev PR 56, ADR 0047)
- **Built:** product `c09ef582758e82dc`, 35.05 km², QA pass, validator 0 errors; viewpoints confirmed on dev issue 52.
- **Review on dev issue 52, done:** distant bush shaded from the DSM (the flat olive areas were woodland ground texture beyond the L3 tree distance, not canopy patches: corrected on dev issue 52); 15,518 mangroves; open water darkens over 400 m; river-mouth sediment tint; parcels credited though no barriers are drawn. Offered: a coarse 3D canopy at L1–L2 (§5.3), not done.

## Europe: Luxembourg (dev issue 51, priority; dev PR 54, ADR 0042)
- **Roof check: option A** (the human, dev PR 54, 2026-12-13). Product `66637fa4208594ad`: reconstructed roofs 0.183 m (0.5 m), official roofs 0.552 m (1.0 m, own row); 55 DSM-conflict footprints flagged `not_observed`, 24 empty footprints dropped; validator 0 errors; QA pass.
- **Built:** `luxembourg-central`, 5.63 km², from ACT open data (CC0). 5,235 official LoD2.2 textured buildings replace 5,774 Overture footprints; 160 roofer and 60 LoD1 buildings fill the gaps.
- **QA:** terrain RMSE 0.114 m within 1 m, 0.40% beyond; anchor 3.5 mm; LoD2.2 share 99.3%. The roof check fails at 0.553 m (see Blocked).
- **Budgets:** peak RSS 10.2 GB, largest GLB 2.6 MB, product 242 MB. Validator 0 errors; viewer suite 14 passed.
- **Fixed on the way:** the JPEG 2000 orthophoto is read in 500 m windows (one read of it reached 34.9 GB, and Claude Code stopped the first build); one texture atlas of at most 2048 px per tile (was 19.9 MB GLBs; 4096 px atlases exhausted the viewer's tile memory); `buildings_3d` attribution.

## Europe: Zurich PoC (dev issue 31: "go ahead with the first PoC for Zurich"; merged in dev PR 48)
### E0 spikes and E1 region profiles (ADR 0039)
- **Spikes (2026-12-12):** swisstopo OGD terms read in full: free use, redistribution, derivatives and commercial use, with a mandatory "© swisstopo" credit; no keys. The STAC API, a 2018 LAS tile (LAS 1.2, no CRS in the header, 12.9 pts/m², classes 2/3/6), a SWISSIMAGE COG window read (5.4 s for 100 m) and the LV95 + LN02 transform all work. Details and numbers in ADR 0039.
- **Vertical datum [verify]:** PROJ's CHGeo2004 grids agree with each other to 1 mm, but swisstopo's REFRAME `lv95towgs84` heights differ from them by 0.08–0.22 m in Zurich (0.63 m at the Bern origin). This matters only for absolute heights; all Swiss inputs share LN02.
- **Region profiles:** `config/regions/<id>.yml` sets the CRS, height system, geoid grid and checks, and the tile grid. The source profile chooses it (default `nz`), the lock records it, and worker processes get it through `$THREEDGEO_REGION`.
- **NZ unchanged:** Kaiapoi built from scratch with `main` and with this change in two fresh data dirs gives the same product ID (`1ba8091598a83894`). All 494 files are byte-identical except the buildings layer and the files that summarise it (94 GLBs).
- **Open issue, buildings determinism:** the buildings layer also differs between two runs of `main` itself (88 GLBs). roofer's output varies slightly between runs (for example, a LoD1.2 volume of 970.09 against 969.96 m³, with roof heights within a few centimetres). M9 recorded identical products from two clean data dirs, so this is a regression since M9, not caused by regions. To investigate (roofer threads, `-j`).

### E2 and E3: Zurich from swisstopo (ADR 0040; draft PR, §5.2 wording waits for approval)
- **Sources:** new `stac_api` adapter; swissSURFACE3D 2024 COPC (25.5 pts/m², replaces the 2018 LAS the plan expected), swissALTI3D 2026, swissSURFACE3D Raster 2024, SWISSIMAGE 10 cm 2025, CHGeo2004; Overture as in NZ. Resolve and acquire: 100% coverage, 1.7 GB.
- **Region `ch`, grid `ch-lv95-q`, AOI `zurich-central`** (5.04 km²), style `switzerland@0.1.0` (roofs and roads measured; trees, water, facades and boundaries set by hand: the photo is leaf-off).
- **Build:** every stage runs; 1,406 s. Validator 0 errors; integrity and companion join pass; 37,364 features (4,976 buildings, 4,672 LoD2.2; 15,223 trees; 10,087 barriers); 140 MB. **Not published:** terrain RMSE (see Blocked).
- **Fixes found by the first non-NZ build:** the HTTP client dropped URL query strings when it passed parameters (httpx), the companion check fixed the `nztm-q` prefix, and swisstopo's upper-case checksums.
- **Screenshots, inspected:** `docs/evidence/europe/zurich/zurich-views.jpg` (the whole AOI, the Limmat, the Grossmünster's towers above the old town, the domed main building on the hill, the Bellevue lake edge, an old-town lane). Roofs render grey-lilac where the old town has brown-red tiles.
- **Viewer suite on the Zurich output** (product `b0f61f9bab1a019f`, validator 0 errors): 14 passed in 1,834 s, after fixing NZ assumptions in the tests (NZTM, the NZ geoid, the `nztm-q` prefix) and the terrain rows' fixed `linz` provider. Zurich viewpoints proposed in `viewer/viewpoints/zurich-central.json`; the sheet shows the six of them.

## M1 results (2026-12-09)
- **PR:** dev issue 2, squash-merged as `912d25f`, tagged `m1-done`. CI on the PR head: https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48165214017 (green). CI on main (`ffcfd60`, the merge plus this STATUS update; the run for `912d25f` alone was cancelled by the concurrency group when this commit was pushed): https://github.com/MatthewDWilson/3DGeo-Tiles/actions/runs/48165819643 (green).
- **Tests:** 39 passed locally (37 unit, 2 integration) in about 6 s; the same in CI. Lint: ruff clean, mypy strict clean (8 source files).
- **`pixi run doctor` on the build machine:** exit 0. 11 OK, 0 failed, 1 pending:
  - python 3.12.16; GDAL 3.13.3 (GTiff/COG/Parquet/WEBP/GPKG/JPEG drivers; LERC/WEBP/JPEG codecs); PDAL 2.10.2 / python-pdal 3.5.5; PROJ 9.9.0 / pyproj 3.8.0, network off
  - geoid: `nz_linz_nzgeoid2016.tif` in `~/3dgeo-data/proj`, h − H at the AOI centre = 12.168 m
  - node v22.23.5; 3d-tiles-validator 0.6.1, @gltf-transform/cli 4.5.1; Docker Engine 29.10.1
  - **roofer: PENDING** (installed in M6; `doctor.ROOFER_REQUIRED` flips then)
  - licence (no triangle/py3dtiles/gltfpack); disk 1% used, 1020 GB free; optional LINZ keys both set (presence only)
- **Anchor** (AOI centroid, H = 0): NZTM x 1571859.47, y 5196641.98; lon 172.652590, lat −43.382565; h = 12.168 m.
- **Resolved versions:** shapely 2.2.0, pymartini 0.6.0, pydelatin 0.4.0, mapbox_earcut 2.1.0, trimesh 5.2.2, fast-simplification 0.2.0, pygltflib 1.16.5, rasterio 1.5.2, geopandas 1.2.1, pyarrow 25.0.1, duckdb 2.0.1, numpy 2.5.5, manifold3d 3.5.5 (pypi), cjio 0.10.1 (pypi). `.pixi` is 1.9 GB; `tools/node/node_modules` is 300 MB.
- **Milestone-exit routine:** validator smoke on the reference spike tileset and GLB gave 0 errors. Playwright and screenshots do not apply until M2.

## M2 results (2026-12-09)
- **PR:** dev issue 5 (branch `m02-walking-skeleton`).
- **Product:** `pixi run skeleton` builds `build/kaiapoi-poc/c6d65452e43d90a0/` in 1.2 s (peak RSS 174 MB). It holds 20 synthetic boxes on a 4×5 lattice inside the AOI, with bases at H = 5 m NZVD2016 and heights 6–30 m. There are 26 GLBs (6 at L1, 20 at L3), 5.9–8.9 kB each; 223 kB in total. Two builds are byte-identical in every file.
- **Validator** (`3dgeo-tiles validate`, reading `numErrors`): **0 errors, 0 warnings**, 1 info. The info is glTF-Validator not recognising the two metadata extensions and flagging property-table bufferViews as "may be unused"; the 3D Tiles validator checks the metadata itself.
- **Tests:** 64 unit + integration passed (5.4 s). **Viewer (Playwright): 4/4 passed** in 195 s: tiles load with no console errors; 5/5 picks by projection return the right `feature_id`; depth-picked roof heights are within 4 cm of the expected ellipsoidal heights (tolerance 0.5 m); 11 screenshots; the layer toggle hides and restores features. Lint (ruff + mypy strict) is clean.
- **Headless WebGL:** works at the first attempt with SwiftShader, so no plan §10 fallback is needed. About 1 launch in 3 stalls for 50–100 s on the first WebGL context (ADR 0012 §8); the tests allow for it.
- **Screenshots inspected** (`docs/evidence/m2/`, 0.36 MB):
  - `context-globe`: the AOI marker sits on the east coast of the South Island just north of Christchurch, which is correct for Kaiapoi. The right hemisphere.
  - `context-region`: the marker on the coastal plain; the base map is blurry Natural Earth II at this scale.
  - `overview`: all 20 boxes in a regular 4×5 lattice, upright, class colours (tan, blue, grey, mauve) distinguishable, no missing boxes.
  - The 8 candidate views: boxes upright with consistent flat shading (lit roofs, darker walls). No cracks, z-fighting, flipped faces or texture problems.
  - **Expected, not a defect:** with no terrain yet, the globe is the bare ellipsoid (h = 0). Box bases sit at h ≈ 17 m (H = 5 m + 12.17 m geoid), so they float about 17 m above the base map. Terrain arrives in M5.
  - Candidate views show at most one or two boxes, because the synthetic lattice does not follow real places.
- **Viewpoints:** 8 candidates (2 each residential, commercial, river, park) plus an overview, from Overture `2026-11-18.0` `places`/`base`. See `docs/evidence/m2/viewpoints.md`. **Confirmed at R2** (dev issue 6).
- **Viewer access:** `serve` was checked inside WSL (200s, MIME, CORS, 206 ranges). **The Windows-side routes could not be verified from this session:** WSL interop fails (`UtilAcceptVsock: accept4 failed 110`, probably because WSL was started by the S4U keep-alive task), and the agent has no Windows SSH credentials. Windows sshd is reachable from WSL on :22. The human is asked to confirm both routes at R2; `viewer/README.md` documents a fallback (`--host 0.0.0.0` plus the WSL IP). **R2 outcome:** the human confirmed `http://localhost:8080` works in a browser on the build machine; the SSH tunnel from another computer did not work, which the human accepted (not pursued).

## Methods-review fixes (2026-12-15, one PR each)
- **0.1.4 (PR 6):** `tiles3d` caches tilesets without `tilesetVersion` under `url-<sha12>`, not `None/`.
- **0.1.5 (PR 7, ADR 0051):** the tiles stage fingerprints its credited lock roles and the version, so products record the release that built them. Product IDs change; layer content does not.
- **0.1.6 (PR 8):** stale NZTM docstrings.
- **0.2.0 (PR 10, issue 5 option A, ADR 0052; approved by the human, merged and released 2026-12-16):** transport uses every roughness in the style, one material and primitive per distinct value (`transport` 0.95, `transport-r90` structures and sleepers, `transport-r60` rails). Kaiapoi rebuilt: product `b8bca13b1aa5af0c`, QA pass, validator 0 errors and 0 warnings; only the transport layer (29 GLBs: 15 roads only, 7 with `transport-r90`, 7 also with `transport-r60`), the companion and the root tileset changed. A first build labelled the extra primitives with their material names and failed the validator (`EXT_mesh_features` labels must be identifiers); every primitive now carries the layer label `transport`, as buildings do.
- **0.2.1 (PR 11):** `local_file` assets expand their path templates (`~`, `${THREEDGEO_DATA_DIR}`, `${PROJ_GRID_DIR}`) wherever a file is opened, through one `asset_path` helper used by the runner, jobs and the GDAL environment. No output changes.

## Sites rebuilt at 0.1.6 (2026-12-15)
Each site was rebuilt in the working clone from the source lock of its previous product (`--workers 8`, default style). All pass QA with no blockers, validator 0 errors, and the manifests record `3dgeo-tiles 0.1.6`:

| Site | Product | Was | Size | Time | Changed files |
|---|---|---|---|---|---|
| Kaiapoi | `ee39c4e7434f85ee` | `9ae1476822b0cbcc` (0.1.0) | 109 MB | 19 s | root `tileset.json` only (generator) |
| Northland rural | `c0716fc3adfb69c4` | `31b71bae1ecc43ce` (0.1.0) | 813 MB | 49 s | root `tileset.json` only |
| Christchurch | `3b94836da7a1a855` | `79726aa949df181e` (0.1.0) | 464 MB | 66 s | root `tileset.json` only |
| Zurich | `17669dd83f88638b` | `6dc2cbdbddaae6c2` (0.1.0.dev0) | 207 MB | 620 s | every layer |
| Luxembourg | `659a346a2a8f8258` | `c478a31676699bfb` (0.1.0.dev0) | 268 MB | 707 s | every layer |
| Auckland | `75ca34d073dd1a27` | `4d9507240c10d6c3` (0.1.0.dev0) | 1,245 MB | 1,940 s | every layer |

- The 0.1.0 products re-ran only the tiles stage (ADR 0051). The three pre-0.1.0 products re-ran their layer stages: same feature IDs and companion columns, with the 0.1.0 methods-review fixes (for example Zurich barriers now `draped on max(DEM, rendered terrain) + 0.15 m`) and roofer's run-to-run height differences of a few millimetres.
- Products are in the working clone's `build/`; logs and the locks used are in `$THREEDGEO_DATA_DIR/logs/rebuild-0.1.6/`. Since ADR 0051 a later release changes product IDs again (only the tiles stage re-runs).

## Backlog: coastal bathymetry site (issue 1, 2026-12-15)
- Added to plan M13 at the human's request: a coastal site using LINZ coastal bathymetric LiDAR, to test depth attributes for rendering.
- Spike: public bucket `nz-coastal`, about 30 surveys (2024–2026), DEMs with the seabed (Bay of Islands tile AV29 down to −27.8 m), CC BY 4.0, EPSG 2193. The files carry no vertical CRS, so the datum is still [verify], as are the offshore extent and bathymetric point classes.

## Repository move (2026-12-15)
- This repository (`MatthewDWilson/3DGeo-Tiles`) was created fresh by the human. It holds the development history with issue and PR references made plain text ("dev PR N", "dev issue N"), and every tag. The development repository is now `MatthewDWilson/3DGeo-Tiles-dev` (private) and stays the record.
- Before the push, local CI passed at `main` (`2a1976e`), and `v0.1.0` built from scratch (Kaiapoi product `9ae1476822b0cbcc`, QA pass, validator 0 errors).
- Re-created here: the v0.1.0 release, the labels `review-checkpoint` and `needs-human`, the M12 milestone, the review checkpoint (issue 1) and the M12 EDDIE request (issue 2).
- Working clone: `~/src/3dgeo-tiles-public`. See CLAUDE.md, "Where things run".

## Northland rural test site renamed (2026-12-15)
- The rural NZ test site is now called "Northland rural" everywhere: AOI `aois/northland-rural.geojson`, profile `nz-northland-rural`, AOI ID `northland-rural`, ADR 0047, the evidence folder and the viewpoints. The coordinates are unchanged.
- Rebuilt under the new name: product `31b71bae1ecc43ce`, 813 MB, QA pass, validator 0 errors. The old build and work folders are deleted.

## Release 0.1.0 preparation (2026-12-14/15, dev PR 65)
- **Decisions (the human, dev issue 62):**
  - The Kaiapoi fixture goes in the public repository; other sites' products go to Zenodo later.
  - Licence: AGPL-3.0-or-later.
  - History: publish as is, no rewrite. The audit found no identifiers, keys or tokens in any file, commit or GitHub text.
  - The agent-workflow files (`CLAUDE.md`, `.claude/settings.json`) are kept for the record.
- **Done:**
  - `VERSIONING.md` (after FloodA5) and `VERSION` 0.1.0;
  - `docs/METHODS.md`;
  - licence provenance per feature (`licence_refs` as lock source IDs), with a QA check;
  - SPDX identifiers in every source file;
  - the dependency licence audit (all compatible);
  - three bug fixes from the methods review: barrier `ground_elev_m`, building holes in canopy patches, give-way side per region;
  - stale documentation corrected;
  - M14 (international fallback pipeline) added to the plan.
- **Mid-level canopy standard (dev issue 52, dev PR 66, ADR 0049).** Six sites rebuilt from main (`921fc42`), all QA pass, validator 0 errors:

  | Site | Product | Size | Vegetation | Canopy surface tiles (L1 / L2) | Surface triangles |
  |---|---|---|---|---|---|
  | Kaiapoi | `c0c3b71d40735960` | 109 MB | 26 MB | 12 / 30 | 0.18 M |
  | Northland rural | `d53b8dc442db09d1` | 813 MB | 423 MB | 44 / 159 | 2.53 M |
  | Christchurch | `fb00ab5877585d16` | 464 MB | 105 MB | 30 / 99 | 1.15 M |
  | Auckland | `4d9507240c10d6c3` | 1,245 MB | 330 MB | 60 / 213 | 3.56 M |
  | Zurich | `6dc2cbdbddaae6c2` | 207 MB | 26 MB | 9 / 25 | 0.29 M |
  | Luxembourg | `c478a31676699bfb` | 268 MB | 42 MB | 9 / 30 | 0.43 M |

  Inspected: the Auckland view at 1.5 km and 700 m over Eden Park has no canopy surface on roofs, and the trees resolve into separate crowns.

## M11 exit (2026-12-14, dev PR 64, ADR 0050)
- **API:** `jobs.run_build` plus a FastAPI app (`3dgeo-tiles api`): submit, status, cancel, environments with ranged product files, sources, styles, health. Bearer token, 127.0.0.1, AOI 25 km², body 1 MB; one job at a time in a spawn process pool, state on disk.
- **Exit evidence:** 17 API unit tests (auth failures, validation, submit, status, cancel, limits, traversal, ranges, cancellation between steps); the fixture build through the API with a real process pool, QA pass, validator 0 errors, tileset served (52 s).
- **Not done (optional in the plan):** `GET /features/{id}`; the companion GeoParquet ships with each product.

## M10 exit (2026-12-14)
Products rebuilt on `main` after dev PR 60 (`e530a3f`); every one publishes with QA pass and validator 0 errors.

| Site | Product | Size | Buildings: LiDAR/DSM · official · inferred | Style |
|---|---|---|---|---|
| Kaiapoi (POC) | `a5512385bfe6674d` | 101 MB | 100% · 0% · 0% (4,642) | default 1.16.0 |
| Christchurch | `fe1227c4f1a38d1d` | 426 MB | 100% · 0% · 0.04% (22,209) | default 1.16.0 |
| Auckland | `c986189ef58450ad` | 1.2 GB | 100% · 0% · 0% (52,485) | default 1.16.0 |
| Zurich | `166fc22bf30d8533` | 193 MB | 2.7% · 97.3% · 0% (5,121) | switzerland 0.3.0 |
| Luxembourg | `6af57314ba575dca` | 242 MB | 3.0% · 96.0% · 1.0% (5,455) | luxembourg 0.1.0 |
| Northland rural | `8f6cfa6e74837e5b` | 741 MB | 100% · 0% · 0% (309) | default 1.16.0 |

- **Viewer suite (14 tests):** passed on Northland rural (dev PR 56), Zurich (dev PR 57), Luxembourg (dev PR 60) and Kaiapoi (exit PR).
- **Screenshots inspected:** Northland rural before and after the dev issue 52 review, Luxembourg Swiss vs Luxembourg style, Auckland bridge and rail (dev PR 18, dev PR 22), Zurich comparison sheet (dev PR 48).
- **Open questions, not blocking:** dev PR 28 (stadium facade direction), dev PR 43 (bus and truck bays). Offered on dev issue 52: a coarse 3D canopy at L1–L2 (§5.3).
- **Backlog recorded in the plan (M13):** procedural building details (dev PR 54), opt-in procedural windows on official walls (dev PR 48), the official NG95 Helmert route (ADR 0042).

## M10 results

### Item 1: bridges (dev PR 18, ADR 0020)
- **Pre-existing M7 defect, fixed.**
  - **Cause:** Overture `level` and `is_bridge` apply to *ranges* of a segment, but M7 skipped the whole segment.
  - **Effect:** 33 road segments were missing in full.
  - **Fix:** segments are now cut along `linear_ranges` (features stage v2).
- **Decks:**
  - **Profile:** the point cloud has no class 17, so heights come from the LiDAR DSM (cross-section median every 2 m, rolling median), with an 8% grade envelope that removes structures seen above the deck.
  - **Ends:** an end within 1 m of the DEM is pinned to it; a higher end is extended up to 15 m to the abutment.
  - **Geometry:** a 1 m skirt and underside in the style's `bridge_structure` colour.
- **POC, R4 → now:**
  - **Roads:** 1087 → 1119 features, 577,248 → 614,348 m².
  - **Decks:** 24 placed, 1,355 m in total, highest 10.6 m. No fallback decks.
  - **Deck ends:** 10 of 11 high ends extended by 1–10 m. One end keeps a 4.7 m step (Kaiapoi to Pinacres path), recorded.
  - **Unchanged:** overlap 0.0; clearance min 0.048 m, P01 0.15 m.
  - **Sizes:** transport GLBs 16.7 → 18.1 MB; product 206.2 → 207.6 MB.
  - **QA:** validator 0 errors, 0 warnings; QA PASS.
- **Screenshots:** `docs/evidence/m10/bridges/`. The decks span the Kaiapoi River (motorway, Williams Street, Smith Street), and the overpass crosses the motorway, which continues beneath. The decks meet the draped roads at the abutments.
- **Style:** `default@1.1.0`, which adds `road.bridge_structure`.
- **Checks:**
  - **Determinism:** after deleting and rebuilding transport, all 29 transport GLBs are byte-identical.
  - **Tests:** `test-all` 256 passed (skeleton viewer 4 passed, 9 skipped).
  - **Viewer tests on the full product:** 13 passed in 17 min 45 s, including the new `test_bridge_closeups`, whose screenshots I inspected.

### Item 2: vegetation texture (dev PR 19, ADR 0021; approved by the human on 2026-12-11, §5.4 amendment)
- **§5.4 amended** as approved on dev issue 16: JPEG base-colour textures on lit layers, multiplying COLOR_0, which stays the fallback.
- **Writer:** per-material textures with REPEAT or CLAMP samplers.
- **Foliage texture:**
  - procedural and seamless: 256 px, about 10 KB, mean brightness 0.81;
  - set by the style key `tree.foliage_texture` (`default@1.2.0`);
  - metric, seamless UVs (seam vertices and per-segment poles), only when textured.
- **POC, against a same-seed control:**
  - **Geometry:** 1,322,103 triangles in both; vertices 744,369 → 1,187,585.
  - **Size:** vegetation 36.0 → 61.4 MB (largest GLB 4.71 MB, within the 8 MB budget); product 207.6 → 232.9 MB.
  - **Validator:** 0 errors.
  - **Backward compatibility:** the untextured 1.1.0 style reproduces the previous vegetation byte for byte.
  - **Determinism:** the textured layer rebuilds byte-identically.
- **Screenshots:** `docs/evidence/m10/vegetation/before-after.jpg`, inspected. Two UV artefacts showed in close-ups inside a dense stand (pole squeeze, per-ring shear); both were fixed.

### Item 3: building and roof textures (dev PR 20, ADR 0022; approved by the human on 2026-12-11)
- **What:** only L3 tiles are textured; walls and roofs are separate primitives.
  - **Walls:** a shared procedural facade texture (one window per 3 m bay and 3 m storey), set by the style key `building.facade_texture` (`default@1.3.0`).
  - **Roofs:** a per-tile JPEG atlas from the ortho. Each roof is stored divided by its 95th-percentile colour, which becomes its COLOR_0, so the texture times COLOR_0 gives back the ortho. Unobserved roofs keep the fallback colour.
- **POC, against a same-style control:**
  - **Size:** buildings 45.4 → 74.9 MB (the largest L3 GLB 1.83 MB); product 232.9 → 262.3 MB.
  - **Atlases:** 83 tiles, 4,639 roofs, 22.2 MB of JPEG, the largest 627 KB.
  - **Validator:** 0 errors.
  - **Determinism:** the atlas and facade images are byte-identical after a rebuild; geometry stays within the roofer tolerance (ADR 0016).
- **Screenshots:** `docs/evidence/m10/buildings/before-after.jpg`, inspected. Roofs show real materials, ridges and solar panels; walls show storeys of windows.
- **Limitation:** every building class shares one facade texture; per-class facades were requested on dev PR 20 and follow in their own PR.

### Item 3b: facades by building class (ADR 0029; asked for on dev PR 20)
- **What:** facades now differ by class. Commercial buildings are glazed, industrial ones have cladding, and the rest keep punched windows. Set by `building.facade_texture.by_group` (`default@1.4.0`).
- **POC:** only 8 of 4,647 buildings have a mapped class (commercial 2, residential 6). Buildings 74.85 → 74.87 MB (measured before compression, dev PR 24, was merged); validator 0 errors; QA pass.
- **Screenshot:** `docs/evidence/m10/facades/before-after.jpg`, inspected: the riverbank commercial building shows ribbon glazing.
- **Next:** industrial cladding gets its first real test in Christchurch (dev PR 27).

### Item 7: compression in our GLB writer (dev PR 24, ADR 0026; option B with a fallback to A, approved by the human on 2026-12-11)
- **What:** a `gltf` section in `pipeline.yml`.
  - `quantize`: `KHR_mesh_quantization` (SHORT positions with a node scale and offset, BYTE normals). Terrain keeps FLOAT positions to hold the 0.01 px UV alignment.
  - `meshopt`: `EXT_meshopt_compression` on vertex and index views, encoded by the MIT `meshoptimizer` 1.3 library through ctypes. Metadata, images and the 8-byte alignment are untouched.
- **POC sizes:** plain 262.3 MB → quantized 226.0 MB (0.86) → quantized + meshopt 165.2 MB (0.63). Buildings 74.9 → 38.0 MB, vegetation 61.3 → 22.1 MB, transport 18.1 → 4.0 MB, water 3.2 → 0.6 MB, terrain 99.3 → 94.7 MB.
- **Validator:** 0 errors, 0 warnings. It cannot decode meshopt views (INFO only), so our reader's round trip and the viewer suite cover them.
- **Checks:** 289 non-building GLBs byte-identical after a rebuild; `test-all` 272 passed; viewer suite 13 passed on the compressed product; CesiumJS screenshots differ from plain by a mean of 0.15–0.22 grey levels.
- **Hygiene rule:** the M1 test forbade the `meshoptimizer` package. This PR narrows it to gltfpack (package and binary), pending approval.

### Item 4: water lines as narrow channels (dev PR 21, ADR 0023)
- **What:** each water line is buffered to its class width (`water.channel_width_m`: stream 3 m, drain 2 m, ditch 1.5 m…), gives way to the polygons and to earlier channels, and is draped on the terrain + 0.05 m (`level_source = dem_drape`).
- **POC:**
  - 14 channels (2,374 m²) added to the 10 polygons; gap lines 14 (1,057.5 m) → 0;
  - water GLBs 3.19 → 3.29 MB (15 tiles); validator 0 errors;
  - after a clean rebuild of water, all 15 water GLBs are byte-identical.
- **Tests:** `test-all` 258 passed (skeleton viewer 4 passed, 9 skipped); viewer on the full product 13 passed.
- **Screenshots:** `docs/evidence/m10/water/before-after.jpg`, inspected: the channels follow the drains in the ortho, without gaps.

### Item 5: railway (dev PR 22, ADR 0024; waits for the human's approval, §5.5 amendment)
- **ID:** rail segments become `rail:overture:<GERS id>` (`feature_type = rail`) in the transport layer.
- **Review on dev PR 22 (2026-12-11):** a railway cannot change level quickly, and sleepers were wanted. Both are done:
  - **Rail profile:** built from max(LiDAR DEM, rendered terrain) along the line. Dips are spanned between the banks, spikes are removed with a running median, and the grade is capped at 1 % with an upper envelope.
  - **Use of the profile:** the bed follows it on the ground and on decks, and rail decks no longer use the DSM. Every piece has a skirt.
  - **Sleepers:** 0.25 m sleepers every 0.7 m; the rails sit above them.
- **POC (before = first version, after = this revision, both on current main):**
  - steepest bed grade over 5 m: 15.0 % → 1.4 %;
  - cycle-path deck: 0.8 m below its approaches → level with them;
  - river deck: straight between the banks;
  - terrain clamp lifts the bed off the profile by at most 0.084 m;
  - transport 18.92 → 20.57 MB (max GLB 1.86 MB); validator 0 errors; QA pass;
  - all 29 transport GLBs byte-identical after a clean rebuild.
- **Tests:** unit + integration 292 passed (after merging compression); viewer suite on the railway product 13 passed, screenshots inspected (bridges and town centre unchanged).
- **Screenshots and long section:** `docs/evidence/m10/railway/before-after.jpg`, inspected.
- **Canterbury profile:** 0.1.1 adds the default's rail keys, which are not measured.

### Item 6: Giro3D empty-node check (dev PR 23, ADR 0025)
- **Method:** Giro3D 3.0.0 traverses with 3d-tiles-renderer 0.5.3. A headless sweep of 164 camera positions (4 headings, 100–420 m) at error targets 16 and 8 compared the collapsed buildings tree with a strict one (27 empty L2 nodes, error 4.0 like their L1 parent). A Giro3D browser load at the Kaiapoi Domain viewpoint matched (9 L3 tiles, 34,188 triangles each).
- **Results:**
  - **Strict tree:** 0 differences at both targets. The library never stops at a node whose error equals its parent's (3DTilesRendererJS#1304).
  - **Control** (empty nodes with half the error): 102 of 164 positions lose up to 9 L3 tiles, which is the CesiumJS failure.
- **Decision:** keep the collapse; it works in both viewers.
- **Notes for a future Giro3D viewer:** pass an absolute tileset URL; buildings disappear beyond about 3 km by design (root error 60).

### Item 8: Canterbury style profile with an evidence sample (ADR 0027)
- **What:**
  - a new command, `3dgeo-tiles style-calibrate`, and the module `three_dgeo_tiles.stylecal`;
  - an optional `evidence` block in the style schema;
  - `styles/canterbury.json` 0.1.0, which is **provisional** and not the default.
- **Sample:** 4,738 features measured from the ortho: 1,824 roofs, 1,149 roads, 1,760 trees, 5 rivers. The sample is stratified, with a 50/50 calibration/held-out split by feature-ID hash.
- **Held-out ΔE (median), default → Canterbury:**
  - roof fallback palette 22.7 → 5.5; crowns 20.1 → 4.2;
  - residential roads 27.3 → 2.9; footways 13.7 → 5.3;
  - water (all 5) 15.5 → 2.8.
- **Reproducibility:** a rerun is byte-identical.
- **Renders:** `docs/evidence/m10/style/before-after.jpg`, inspected.
  - Roads are lighter, water is darker.
  - Trees read greyer: CesiumJS scales lit colours by about 0.6–0.75 and adds a blue cast.
  - Render-space ΔE against the ortho is still lower with Canterbury (trees 18.8 vs 20.7, roads 24.1 vs 35.3).
  - Whether the tree look is wanted is a question for the human.
- **Builds:** both profiles pass QA with validator 0 errors, at 207.7 MB.
- **Contact sheet:** `docs/evidence/m10/style/sample-sheet.jpg`.


### Item 9: larger AOIs, Christchurch central and Auckland central (dev PR 27, ADR 0028)
- **AOIs:**
  - **Christchurch central:** 20 km², 3.8× the POC; 2020–21 sources.
  - **Auckland central:** 48 km², 9.1× the POC; 2024 sources (NZ24_Auckland LiDAR, LINZ DEM, DSM and 0.075 m imagery).
  - **Coverage:** 100% for each, with no keys.
- **Fixes needed at this scale:**
  - **Footprint subset per LiDAR tile:** the first 37 Christchurch prepare steps had taken about 8 h; after the fix the other 47 took 157 s.
  - **PDAL streaming:** a peak of 0.4 GB per worker instead of 3.6 GB, with identical statistics.
  - **roofer timeout:** it now grows with the largest footprint; a 33,738 m² building took 574 s on its own.
  - **Drape fallback:** for a road triangulation that matplotlib rejected.
  - **GEOS CDT, piece by piece:** an Auckland road piece failed in GEOS's constrained Delaunay.
  - **Lift probes on the clearance grid (transport algorithm 5):** motorways in cuttings had left 139 clearance samples under 0.05 m.
  - **Budgets scale with area:** wall time, disk and product size scale by the AOI's area over the POC's 5.28 km².
  - **Viewpoints per AOI:** the viewer and screenshot test use `viewer/viewpoints/<aoi_id>.json`.
  - **Viewer tests:** two tests had assumed Kaiapoi's anchor (the geoid range, and camera heights measured from H = 0); fixed.
- **Final products** (merged code, including dev PR 28 and dev PR 29):

  | | Christchurch `9ab8935e1492bb36` | Auckland `fb1b0860ab173974` |
  |---|---|---|
  | Features (buildings; LoD2.2) | 104,139 (22,209; 21,053) | 296,331 (52,510; 48,921) |
  | Product | 657 MB, 1,338 GLBs | 1,659 MB, 2,981 GLBs |
  | Validator / QA / viewer | 0 errors / pass / 13 of 13 | 0 errors / pass / 13 of 13 |
  | Full build from cached sources | about 34 min | about 46 min |
  | Peak RSS of the build process | 6.6 GB | 9.3 GB |
  | Working disk | 9.9 GB | 19.2 GB |
  | Terrain RMSE; roof median \|Δ\| | 0.056 m; 0.158 m | 0.082 m; 0.034 m |

- **Budgets:** all §5.8 budgets pass for both AOIs.
- **Determinism:**
  - **Christchurch:** 982 non-building GLBs are byte-identical after rebuilding transport, water and vegetation.
  - **Auckland:** 1,133 GLBs are byte-identical after rebuilding the same three stages, and the product ID is reproduced.
- **Screenshots:** `docs/evidence/m10/christchurch/views.jpg`, `facades-before-after.jpg` and `docs/evidence/m10/auckland/views.jpg`, all inspected.
- **Partitioning (asked for on dev PR 26):** at 48 km², memory and disk are far from their limits, so per-L1 partitioning is deferred. ADR 0028 gives the triggers for doing it.
- **Viewpoints:** the new ones are proposed and wait for the human's review.

### Item 10: coarse terrain under roads (ADR 0030; found by the Christchurch pick test, dev PR 27)
- **Problem:** roads and water drape on L3, but CesiumJS shows L2 terrain until about 40 m away (SSE 16), and L1 further out. On Kaiapoi road vertices, L2 lay above the road at 13.4% of them (up to 0.49 m) and L1 at 27.7% (up to 1.57 m). At mid distance this showed as terrain patches through the roads.
- **Fix:** coarse meshes are lowered to the DEM inside fixed road (8 m) and water (5 m) corridors. Each geometricError is still the measured deviation (§5.3); SSE stays 16.
- **POC:**
  - **Coarse terrain:** now never above a road vertex: L2 at least 0.14 m below, L1 at least 0.15 m.
  - **Measured errors (median):** L2 0.80 → 1.24 m, L1 2.10 → 2.90 m, L0 3.61 → 5.48 m.
  - **Size:** terrain is still 94.7 MB.
  - **Checks:** validator 0 errors; viewer suite 13 passed; 384 GLBs byte-identical after rebuilding terrain.
- **Screenshot:** `docs/evidence/m10/terrain/under-roads-before-after.jpg`, inspected. At 250 m the roads are continuous; before, terrain patches cut them.

### Item 11: procedural roofs; the ortho is colour evidence only (dev PR 33, ADR 0031; dev issue 31 item 1; §5.4 amendment approved by the human on 2026-12-12, merged as `2f2eb7a` on the local CI gate)
- **Change:** the per-tile roof atlas cut from the ortho is gone. Every roof carries one of four shared procedural tiling textures (corrugated, tile, membrane, gravel; REPEAT wrap, metric UVs), chosen from the style by slope and group and seeded per building. COLOR_0 is still the ortho's roof colour, but from 20 m height only when the pixels agree (luminance IQR ≤ 0.12); otherwise the style's fallback palette applies.
- **Roof patterns:** Christchurch (22,209 buildings) corrugated 44.3%, tile 24.6%, membrane 21.7%, gravel 9.4%; colour rejected on 67 roofs (153 buildings are 20 m or taller). Auckland (52,510) corrugated 44.9%, tile 26.5%, membrane 19.8%, gravel 8.7%; colour rejected on 468 (970 are 20 m or taller).
- **Products and sizes (before → after):**

  | AOI | Product | Size | Build |
  |---|---|---|---|
  | Kaiapoi | `738bb2492fc74f19` | 165 → 146 MB | buildings 76 → 62 s |
  | Christchurch | `827bb637a3f5e6fb` | 657 → 561 MB | 2,407 s (buildings 1,323 s) |
  | Auckland | `ba702bdb211d5345` | 1,659 → 1,425 MB | 3,345 s (buildings 1,340 s) |

- **Checks:** validator 0 errors on all three; viewer suite 13 passed on Christchurch (34 min) and Auckland (49 min); all §5.8 budgets pass (largest GLB 1.47 MB, peak RSS 10.0 GB in Auckland).
- **Determinism:** two rebuilds of the Kaiapoi buildings stage give identical roof patterns, roof colours, materials and texture images. As before, roofer 1.0.0 is not bit-reproducible (ADR 0016 item 7): 3 of 4,647 heights differ by more than 1 mm (at most 0.061 m) and 1 building changed LOD, so 89 buildings GLBs differ in their geometry.
- **Screenshots, inspected:** `~/3dgeo-data/screens/roofs-{kaiapoi,christchurch-central,auckland-central}` and the tall-building close-ups (`tall-before-*`, `tall-after-*`). See ADR 0031 for what they show.
### Viewer: fixed sun time (found while comparing dev issue 31 screenshots)
- **Problem:** the viewer never set Cesium's clock, so the sun followed the wall clock. Lit layers (buildings, roads, trees) were shaded by the real sun at the moment of viewing; the unlit terrain was not. On Kaiapoi the same road colour rendered as dark asphalt in screenshots taken at 06:30 NZDT and as mid grey at 10:30, which made before/after comparisons of lit layers misleading.
- **Fix:** the clock is stopped at 11:00 local solar time on the March equinox at the tileset's longitude (`?time=` overrides). New viewer test `test_sun_time_is_fixed`.

### Buildings: LiDAR noise above the DSM (dev PR 38; found by the human on dev issue 31)
- **Cause:** a building in Christchurch was 234 m tall on a 50 m² footprint.
  - It had 22 class-6 LiDAR points at 239.1–239.8 m, while the DSM there is 5.6–10.2 m: noise (birds or atmospheric returns) classified as building.
  - roofer skipped the building, so LOD1 took the P70 of those points.
- **Fix (buildings algorithm 3):** LOD1 drops class-6 points more than 3 m above the DSM maximum around the footprint (1 m buffer) before the 10-point check.
- **Scan:** roofs more than 3 m above the DSM maximum: Kaiapoi 0 of 112, Christchurch 2 of 504, Auckland 0 of 1,198.
- **Christchurch rebuild** (tiles `5c49c35b59be0978`):
  - the building is 1.04 m (`dsm` source, LoD1), and the tallest building is now 78.0 m (roofer);
  - validator: 0 errors; viewer suite: 14 passed (33 min). The CBD view shows towers at plausible heights and no spikes.
  - Evidence: `docs/evidence/m10/buildings/christchurch-lidar-noise-before-after.jpg`. Before: a thin tower rises far above the suburb. After: the street has only houses.
- **Publish blocked:** the product was blocked from publishing by an attribution check for `overture.land_cover`/`overture.land_use`. The source lock in the shared data cache was written by the dev PR 36 stack, which adds those sources. This is not caused by this change, and it goes away when dev PR 36 merges.

### Item 12: building variety (dev PR 34, ADR 0034; dev issue 31 item 2)
- **Change:** facade colours are drawn from wider palettes (residential 14 colours, about half the weight on coloured entries; commercial 8) and jittered per building in HLS (lightness ±0.08, saturation ±0.06, hue ±10°), seeded by the feature ID. Facade textures come in variants per group (5 shared, 4 commercial with one punched-window variant, 3 industrial) with different window sizes (`window_h`). The companion records `facade_palette_colour`, `facade_colour` and `facade_variant`.
- **Measured (top of the dev PR 33–dev PR 36 stack, same building style):**
  - Christchurch, 22,209 buildings: variants 0–4 used 35/20/20/15/9%; 29 palette entries and 12,003 distinct facade colours.
  - Auckland, 52,510 buildings: 35/20/20/15/10%; 29 palette entries and 18,453 distinct colours.
  - Buildings layer: Kaiapoi 18 → 20 MB, Christchurch 95 → 106 MB, Auckland 254 → 278 MB (more facade textures per tile).
- **Checks:** validator 0 errors and viewer suite 13 passed on all three top-of-stack products (see item 14); budgets pass.
- **Screenshots, inspected** (top of the stack: `docs/evidence/m10/ground/*-main-roofs-top.jpg`, added in dev PR 36; fixed sun, dev PR 37): streets now mix white, cream, grey-blue, brick and dark houses instead of near-uniform grey; city blocks show brick, beige and pale facades. The change is clear at street and neighbourhood scale and subtle from far away.

### Item 13: road markings (dev PR 35, ADR 0032; dev issue 31 item 4)
- **Change:** centre, lane and edge lines as extra triangles of each paved road's own feature (no §5.4–5.6 change), by scheme per class (divided, arterial, collector, local), from the road width; rail and unpaved roads are skipped. Style `road.markings`.
- **Measured (top of the stack):** Kaiapoi 395 roads, 7,088 m², 56,641 triangles; Christchurch 1,965 roads, 34,378 m², 278,356 triangles; Auckland 4,814 roads, 83,265 m², 679,015 triangles. The transport layer grows by 0–10% (Auckland 58 → 64 MB).
- **Checks:** validator 0 errors and viewer suite 13 passed on all three; budgets pass.
- **Screenshots, inspected:** street-level views show dashed centre lines and solid edge lines on the road surface without z-fighting; lane lines on wider arterials. Junctions were not inspected close up. Not modelled: crossings, stop lines, arrows, parking bays.

### Item 14: procedural ground texture (dev PR 36, ADR 0033; dev issue 31 item 3; waits for the human's approval: terrain texture §6.4 and two ODbL sources)
- **Change:** the terrain texture is synthesised per cell from OSM land use and land cover (Overture `base/land_use` and `base/land`, new optional sources) and coloured from the ortho as evidence. Buildings, roads, water, everything above the ground (nDSM), layover bands around tall structures, shadows and strong blues are masked, and the rest is blurred at two scales and modulated by world-space value noise. `terrain.texture: ortho` restores the old texture.
- **Sources:** the three locks gained `overture.land_use` and `overture.land_cover` through the new `3dgeo-tiles sources add` (backups `source_lock.json.bak`).
- **Products (top of the dev PR 33–dev PR 36 stack):** Kaiapoi `ff7ce576567f491b`, Christchurch `3d39b8815f6e9da4`, Auckland `0748aa582fe4b302`.

  | AOI | Product size (main → roofs → top) | Terrain layer | Terrain stage | Evidence share | Classified | Build |
  |---|---|---|---|---|---|---|
  | Kaiapoi | 165 → 146 → 92 MB | 91 → 37 MB | 15 → 153 s | 0.38 | 0.70 | 192 s (buildings onwards) |
  | Christchurch | 657 → 561 → 384 MB | 308 → 126 MB | 92 → 509 s | 0.12 | 0.75 | 2,166 s |
  | Auckland | 1,659 → 1,425 → 1,016 MB | 723 → 302 MB | 211 → 1,183 s | 0.13 | 0.79 | 3,822 s |

- **Checks:** validator 0 errors on all three; viewer suite 13 passed (Kaiapoi 20 min, Christchurch 33 min, Auckland 38 min); every §5.8 budget passes (peak RSS 9.5 GB in Auckland; largest GLB 1.47 MB; terrain leaf GLBs at most 0.56 MB).
- **Determinism:** all 148 Kaiapoi terrain GLBs are byte-identical after rebuilding the terrain stage.
- **Screenshots, inspected:** `docs/evidence/m10/ground/{kaiapoi,christchurch,auckland}-main-roofs-top.jpg` (main, roofs, top; fixed sun, dev PR 37). Flat cars, tree shadows and layover are gone and seasonal colour is kept; fine detail not in OSM is lost (Kaiapoi gardens become soft blotches, pitch lines fade, a white-patterned area in Newmarket without a building footprint becomes plain ground), and car parks are plain light paving. See ADR 0033.
- **Verified external behaviour:** see the spike entry below (Overture land types).

### Car parks (dev PR 43, ADR 0036; dev issue 31: "Please go ahead with the car parks")
- **Change:** OSM car parks (Overture `base/infrastructure`, new optional source `overture.infrastructure`, added to the three locks with `sources add`) become a dark `asphalt` ground material, and unpaved car parks become gravel. Multi-storey, underground and rooftop car parks are left out.
- **Bay lines:** painted into the finest terrain level (≤ 0.25 m per pixel):
  - the outlines of mapped `parking_space` bays;
  - otherwise procedural 2.5 × 5 m rows with 6 m aisles along the car park's long axis, clear of buildings.
- **Products:**

  | AOI | Product | Validator | Size | Build |
  |---|---|---|---|---|
  | Kaiapoi | `27ee1a574c41b10a` (42 car parks) | 0 errors | – | 262 s |
  | Christchurch | `5f74df592d084fa8` | 0 errors | 376 MB (373 MB before) | 1,925 s (terrain 519 s, buildings 1,128 s rerun on the new terrain) |
  | Auckland | `1b3d401e6abd32fc` | 0 errors | 989 MB (975 MB at dev PR 36) | 3,055 s (terrain 1,100 s, buildings 1,279 s) |

- **Screenshots, inspected** (`docs/evidence/m10/feedback/kaiapoi-car-parks-before-after.jpg`, `christchurch-car-parks-before-after.jpg`):
  - **Kaiapoi:** the two largest car parks change from pale ground to asphalt with rows of bays between the service roads.
  - **Christchurch, mapped bays:** a 100-bay car park shows the mapped bay outlines in rows beside the road; before, it was plain ground.
  - **Christchurch, procedural lot (19,700 m²):** from 150 m it is plain asphalt (coarser level), and from 60 m rows of bays show between the lanes, clear of trees and the building.
  - **Auckland, mapped angled bays** (670 bays in a 20,500 m² car park): herringbone double rows between the aisles; before, plain mottled ground (`auckland-car-parks-before-after.jpg`).
- **Tests:** 339 pass.

### Fences, hedges and walls (dev PR 46, ADR 0038; dev issue 31: "Fences, hedges and walls: yes, as discussed; please go ahead, including the new feature type this needs")
- **Change:** a new stage and optional layer, `barriers` (feature type `barrier`; plan §5.3 and §5.5 amended by ADR 0038).
  - **Mapped:** OSM barriers from `overture.infrastructure` keep their class (fence, wall, retaining wall, hedge, guard rail).
  - **Rules:** residential blocks (land use minus streets) are divided among their houses by a Voronoi of the house outlines. Plot rims within 8 m of a street become fronts (none, low wall, hedge or picket fence, with a driveway gap); shared lines become side fences (paling 85%, hedge 15%); the rest are block edges.
  - **Evidence:** a rule line becomes a hedge where at least 60% of samples on and beside it are green in the photo and 0.6–3.5 m tall in the nDSM.
  - **Look:** thin boxes on the terrain, one primitive per material with procedural paling and masonry textures and the foliage texture; all `synthetic_appearance = 1`.
- **Products:**

  | AOI | Product | Validator | Barriers | Hedges from evidence | Layer / product size | Barriers stage |
  |---|---|---|---|---|---|---|
  | Kaiapoi | `1ba8091598a83894` | 0 errors | 9,407 lines, 156 km (313 mapped; 1,885 front, 6,603 side, 606 edge) | 1,268 | 15 MB / 91 MB | – |
  | Christchurch | `f650304728aa666a` | 0 errors | 39,463 lines, 599 km (2,744 mapped) | 17,268 | 62 MB / 381 MB | 469 s |
  | Auckland | `f1613aae52db34eb` | 0 errors | 102,513 lines, 1,702 km (1,589 mapped) | 21,968 | 171 MB / 1,003 MB | 430 s |

- **Performance fix:** the first Auckland build spent 5,158 s in the stage (7,104 s in total). The obstacle query matched bounding boxes, and the harbour polygons (up to 50,621 vertices) enclose every block, so each of the 1,189 blocks unioned the coastline. Obstacles are now clipped to the block's box: 430 s, with the same lines and attributes (145 of 102,513 lines differ by at most 2×10⁻¹⁰ m in coordinates).
- **Robustness:** real data produced GEOS errors (a self-intersecting Voronoi cell, overlay dimension errors, duplicate Voronoi sites). Invalid cells are repaired, sites are deduplicated at 10 cm, and overlays retry on repaired inputs snapped to 1 cm.
- **Screenshots, inspected** (`docs/evidence/m10/feedback/kaiapoi-fences-before-after.jpg`):
  - **Site 1:** paling fences run between neighbouring houses and along the rear lines, with a hedge along one shared boundary; a low front hedge and fences mark the street side at the top.
  - **Site 2:** a long paling fence runs along the railway edge of the block, hedges separate the units, and front walls and hedges line the street at the top.
  - **Weaknesses:** some boundaries bend towards a small house beside a large one, and rear sections get side lines only. Fences were near-black in the first build; the palette is now weathered timber.
- **Tests:** 353 unit and integration tests pass, plus a validator check of a barriers GLB (one primitive per kind); the viewer suite passes 14 of 14 on the Kaiapoi product.

## M9 results (2026-12-10)
- **Product:** `2dc5db84fc596a27`, the same from two clean data dirs and from the main data dir. Report: `docs/POC-REPORT.md`; decisions: ADR 0019; QA: `docs/evidence/m9/qa-report.md`.
- **Style profile:**
  - `styles/schema.json` and `styles/default.json` (`default@1.0.0`) are validated: schema plus weight rules, and an `inf` fallback band.
  - §5.10 seeds use PCG64.
  - Every generated feature carries `style_profile`; buildings and trees also carry `style_seed` and `style_choices`.
  - Roof colours stay observed wherever the orthophoto sees the roof (99.8%).
- **Style fingerprints:** on the fixture, a new profile re-ran exactly buildings, transport, water, vegetation and tiles. On the full AOI those stages take 1.6 min.
- **Companion layer:**
  - 23,000 rows and 47 columns, all documented in `metadata/FIELDS.md`; optional GPKG with `--gpkg`.
  - Join: 23,000 IDs in tiles equal 23,000 in the companion, both ways. 0 `tile_ids` mismatches; terrain excluded.
- **QA report** (`qa/qa-report.{json,md}`; `3dgeo-tiles qa <product>`): status **PASS**, no blockers.
  - Validator: 0 errors, 0 warnings, 5 infos.
  - 6 tilesets and 383 GLBs: every URI resolves and every GLB parses.
  - Attribution covers 8 of 8 sources.
  - Terrain plan area against the AOI: 0.079% at every level (limit 0.5%).
  - Anchor vertical check: 0.064 m.
  - Terrain RMSE 0.060 m and P95 0.123 m.
  - LoD2.2 share 98.1%; median |roof − DSM| 0.048 m.
  - Roads: overlap 0, and 0 clearance samples low.
- **Budgets (§5.8):**
  - wall time 5 min 37 s (limit 2 h);
  - peak RSS 3.3 GB (16 GB);
  - working disk 0.97 GB (30 GB);
  - product 206 MB (1.5 GB);
  - largest GLB 4.9 MB (8 MB); largest terrain leaf 1.3 MB (12 MB).
- **Publish:**
  - Products go to `build/<aoi>/<fp16>/`.
  - `latest.json` is replaced only when QA has no blockers. Tested: a blocked build keeps the previous pointer, and its product stays for inspection.
- **Clean machine and lock repeatability:**
  - Run 1 in a fresh data dir: `fetch-geoid`, then `acquire` with no lock (95 s), then `build` (347 s). QA PASS.
  - Run 2 in a fresh data dir: `acquire --lock` with run 1's lock (80 s), then `build --lock` (342 s). The same product fingerprint.
- **Determinism (run 1 against run 2):**
  - Byte-identical: every terrain, transport, water and vegetation GLB (289), and every tileset.
  - Buildings: the same IDs in all 94 GLBs, but 28 GLBs differ in vertex count (roofer, ADR 0016 item 7).
  - Ground and base heights are identical.
  - 1 of 4,647 buildings changed LoD (LoD1 ↔ LoD2.2); 8 roof heights differ by more than 2 mm, at most 0.215 m.
  - LoD2.2 share: 98.14% and 98.11%.
- **LOD tuning:**
  - SSE 8, 16, 24 and 32 were compared at 3 viewpoints (`docs/evidence/m9/sse-sweep.jpg`).
  - SSE 16 is kept:
    - SSE 8 costs 1.5–2.6× the texture memory at street views, for little gain;
    - at SSE 24 and above, roads and trees drop out of the overview, and the Mansfield terrain blurs.
  - The §5.3 geometric errors are kept (ADR 0019 item 7).
- **Found and fixed during the exit routine:**
  - Since M8 the building base close-ups had targeted canopy patches: vegetation rows also have `base_elev_m`. The viewer test now picks buildings only.
  - Re-run: all four most-lowered buildings meet the ground with no gap.
- **Exit routine:**
  - `pixi run test-all`: **242 passed**; skeleton viewer 4 passed, 8 skipped. The obsolete `qa` stub test was replaced by a `qa` CLI test.
  - Viewer on the full product: **12 passed** (15 min 53 s).
  - 37 screenshots inspected: aerial views aligned to the photo; roads draped; matte water; trees with trunks; light-grey facades from the default profile; base close-ups as above.

## M8 results (2026-12-10)
- **PR:** dev PR 14 (branch `m08-vegetation`). Decisions: ADR 0018. Evidence: `docs/evidence/m8/vegetation-views.jpg`.
- **Full-AOI build:**
  - `vegetation` stage: **9.2 s** (points cached after the first run), peak RSS 0.45 GB.
  - Product 196 MB, five layers. Validator: **0 errors**, 0 warnings, 5 infos.
- **Counts reported** (`vegetation_qa.json`):
  - **Input:** 6,753,406 vegetation points (classes 3–5, AOI plus a 15 m margin).
  - **Trees: 16,956.**
    - 19,983 tops were detected across the batches, counting margins twice; 519 had crowns under 4 m².
    - Heights: median 7.46 m, P95 18.44 m, max 37.43 m. By band: 5,777 at 3–6 m, 9,013 at 6–15 m, 2,166 at 15 m or more.
    - Crown area 498,932 m², 9.4% of the AOI.
    - Archetypes: 10,550 round broadleaf, 3,721 conifer, 2,685 columnar.
  - **Canopy patches: 300, total area 4,233.5 m².** Most vegetation forms tree crowns; patches are hedges and low shrubbery.
  - **Tiles:** 98 L3 tiles; largest GLB 2.5 MB, total 35.7 MB.
  - **Tallest trees:** 34–37 m, with crowns of 50–480 m² (gum and pine stands). Only 6 objects over 20 m have crowns under 8 m², so misclassified poles are negligible.
- **Exit criteria:**
  - **Trees render at plausible positions and heights** (screenshots reviewed):
    - `tree-0`: a field-edge row of mixed conifers and broadleaf trees standing on the ground, trunks visible.
    - `tree-1`: street and garden trees between houses.
    - `tree-2`: tall columnar riverside trees, seen from inside one crown.
    - `tree-3`: trees at the AOI edge.
    - `park-domain`: the Kaiapoi Domain woodland, 3D trees exactly where the ortho shows tree cover.
    - `res-mansfield`, `com-williams`, `river-raven-quay`: garden trees, river-bank rows.
    - No floating or sunken trees. Colours are one green family (style comes in M9).
  - **Trees are pickable:** the viewer test picks 3 trees of 8 m or more top-down, and each returns its `feature_id` with `feature_type=tree`.
  - **Count and patch area reported:** above, and in QA.
- **Tests:**
  - Synthetic CHM: recall ≥ 0.9 with at most 10% extra tops.
  - Deterministic IDs and §5.10 seeds; closed, outward-facing archetypes.
  - Fixture: unique IDs, trunks in the AOI, tile IDs matching the companion.
  - Vegetation GLBs are byte-identical across clean builds.
- **Exit routine:**
  - `pixi run test-all`: 223 passed.
  - Viewer tests on the skeleton: 4 passed, 8 skipped (no reconstructed layers).
  - Viewer tests on the full product: **12 passed** (16 min, up from 9.5 min because of the 98 vegetation tiles).
  - Screenshots in `~/3dgeo-data/screens/m8/` (37 files), inspected as above.
- **Open, for R4 or the backlog:**
  - Crown colour variety and archetype look are style work for M9.
  - Tree positions follow the 2020–2025 LiDAR, so changes since then show against the 2025 ortho.

## M7 results (2026-12-10)
- **PR:** dev PR 13 (squash-merged `0ed5ba3`, tag `m7-done`). Decisions and deviations: ADR 0017. Evidence: `docs/evidence/m7/transport-water-views.jpg`.
- **Full-AOI build:**
  - Clean rebuild of `transport`, `water` and `tiles` (earlier stages cached): **17.5 s**; peak RSS 0.69 GB. The stages took 9.3 s, 6.2 s and 0.4 s.
  - The rebuild reproduced the previous fingerprints exactly.
  - Product 161 MB, four layers. Validator: **0 errors**, 0 warnings, 4 infos.
- **Transport** (`transport_qa.json`):
  - **Segments:** 1,192 in total, 1,158 draped.
  - **Skipped (34):** 30 at level 1 and 3 at level −1 (bridges and underpasses), plus 1 rail segment.
  - **Result:**
    - **1,087 road surfaces**, 408 of them named; 8 swallowed whole by higher-priority roads, 63 lying wholly in the halo.
    - 577,248 m² in 1,424 pieces across 29 L2 tiles. The largest GLB is 1.2 MB, the total 16.7 MB.
  - **Non-overlap:** the union area equals the sum of the areas (`overlap_rel` 0.0).
  - **Clearance against the rendered L3 terrain** (2,308,739 samples on a 0.5 m grid): **minimum 0.048 m**, P01 0.150 m, 0 samples below 0.05 m. With the plan's DEM-only drape, 2.5% of samples were below 0.05 m, with a minimum of −0.16 m. That was fixed (ADR 0017 item 1).
- **Water** (`water_qa.json`):
  - **10 polygons**, 191,252 m², 14 L2 tiles.
  - **Levels:**
    - From the class-9 median: the three Kaiapoi River polygons (10,670, 6,156 and 5,854 points; levels −0.22, −0.37 and −0.19 m).
    - From the DEM P5 fallback: the remaining 7 (Cam River, an unnamed river, 4 intermittent basins, a pool), none of which has any class-9 points.
  - **Terrain above the flat level:** 35% of the area, which is why the surface follows the terrain there (ADR 0017 item 3).
  - **Gaps:**
    - 18 water lines are not meshed. 14 of them are not covered by a polygon, totalling 1,057 m of unnamed drains, ditches and streams.
    - 332 of 23,510 class-9 points (1.4%) are more than 3 m from any water polygon.
- **Exit criteria:**
  - **Roads visible and pickable, with names:**
    - The viewer test picks 3 named roads top-down, and each returns its `feature_id` and `name`, with the depth-picked height within 0.5 m.
    - Roads show in every town view.
  - **No z-fighting at street level:** the clearance QA above, plus 8 screenshots at about 5 m eye height of the largest primary, secondary, tertiary and residential roads (`street-*`). Road edges are crisp against the ortho, with no flicker or striping.
  - **Water present where Overture provides it, gaps recorded:** all 10 polygons are rendered and fully visible. The Kaiapoi River is flat; the largest water surface picks with its `feature_id`. Gaps are listed in `water_qa.json`.
- **Exit routine:**
  - `pixi run test-all`: 205 passed.
  - Viewer tests on the skeleton: 4 passed, 6 skipped (no transport or water layers).
  - Viewer tests on the full product: **10 passed**.
  - Screenshots in `~/3dgeo-data/screens/m7/` (33 files), inspected:
    - `com-williams`, `res-mansfield`, `park-norman-kirk`: dark grey road network (roundabout, curved residential streets, park paths) aligned with the ortho and the buildings.
    - `river-raven-quay`: flat blue-grey Kaiapoi River between its banks.
    - `river-cam`:
      - The Cam River surface follows its banks. A sun glint on part of it is a style matter for M9 (roughness).
      - Before level normals, this surface looked faceted.
    - `street-*`: street level, no z-fighting.
    - `water-4-*`: a low view over the river, flat and evenly shaded.
    - `overview`: roads and water are correctly absent at that range (root geometric errors of 30 m and 60 m).
    - Roads stop at the rivers where bridge segments are skipped.
- **Determinism:** two clean fixture builds give byte-identical transport and water GLBs and tilesets (tested). Buildings stay within tolerance (ADR 0016).
- **Open, for R4 or the backlog:**
  - Bridges and underpasses are not modelled (34 segments).
  - Intermittent basins render as water.
  - Water colour and glint, and road colours, are style work for M9.

## M6 results (2026-12-10)
- **PR:** dev PR 10 (squash-merged `faef1b0`, tag `m6-done`). Decisions and deviations: ADR 0016. Evidence: `docs/evidence/m6/buildings-views.jpg`.
- **roofer:** 1.0.0 release binary, sha256 verified, CLI verified (ADR 0016 items 1–3). Spike on 56 fixture buildings: 0.63 s, median 15 ms per building.
- **Full-AOI build** (`buildings` and `tiles`; earlier stages cached):
  - **61 s** wall time; peak RSS 0.69 GB.
  - 4,785 buildings in 27 batches; roofer time summed over batches 195 s; 0 exit hangs.
  - Product: 141 MB. Buildings: 96 tiles (11 at L1, 85 at L3), 45.8 MB in total, largest GLB 4.9 MB (the per-GLB budget is 8 MB).
- **Exit criteria:**
  - **§6.6 QA thresholds:**
    - **LoD2.2 share for buildings over 30 m²: 96.1%** (threshold 80%).
    - **Roof vs DSM: median |Δ| 0.047 m** (threshold 0.5 m), P90 0.235 m, from 560,017 DSM cells inside the LoD2.2 footprints.
    - LiDAR density inside footprints: median 6.2 pts/m² (`rf_pt_density`).
  - **Overall LOD:**
    - LoD2.2: 4,407 buildings.
    - roofer LoD1.2: 1.
    - Our LOD1: 377. Of these, 338 were skipped by roofer for insufficient points (median area 23.5 m²), 8 were `lod11_fallback`, 31 were `standard` but had no geometry, and 1 failed the area check. Their heights come from class-6 P70 (112) or the DSM (265).
  - **Base gap:**
    - **0 buildings over 0.3 m**; the maximum, measured on the written geometry against the L3 terrain, is −0.10 m.
    - The wall base was lowered to meet the terrain on 416 sloping sites, by up to 0.58 m (ADR 0016 item 8). Before that fix, 10 buildings floated 0.30–0.48 m.
    - The fixture test reads the gap back from the GLBs alone.
    - The `base-*` screenshots show the 4 most-lowered buildings, from two directions each: walls meet the ground, with no visible gap.
  - **Picks:**
    - All 5 sampled buildings return `height_source=lidar_roofer`, `lod=LoD2.2`, matching the companion. Depth-picked roof heights are within 0.5 m.
    - Across the AOI, 4,408 of 4,785 buildings (92%) are `lidar_roofer`.
  - **Validator:** 0 errors, 0 warnings, 2 infos on the full product.
- **Exit routine:**
  - `pixi run test-all`: 184 passed.
  - Viewer tests on the full product: 7 passed.
  - Viewer tests on the skeleton: 4 passed, 3 skipped (layers or columns it does not have).
  - Screenshots in `~/3dgeo-data/screens/m6/` (23 files), inspected:
    - `overview`, `res-*`, `com-*`, `river-*`, `park-*`: LoD2.2 houses with pitched roofs. Roof colours are mostly greys, with some reds, blues and pinks taken from the ortho. Facades are a provisional grey-beige (style comes in M9).
    - Buildings stand on the textured terrain with no floating or sunken blocks, and line up with their footprints in the ortho.
    - `crack-*`: magenta only above the horizon.
- **Found and fixed during the exit routine:**
  - **Hole in the buildings layer:** at the Kaiapoi Domain viewpoint one L1 buildings tile's subtree vanished, because CesiumJS stopped refining at an empty L2 node. Content-less nodes below a layer root are now collapsed (ADR 0016 item 13).
  - **roofer exit hang:** roofer once deadlocked on exit after writing its output. The runner now kills it after a 30 s grace period and accepts only complete output (ADR 0016 item 12).
- **Determinism:**
  - roofer 1.0.0 is not bit-reproducible (ADR 0016 item 7).
  - Over two clean full-AOI builds, ground and base heights are identical, 1 of 4,785 buildings changed LOD, and 7 roof heights differ by more than 2 mm (at most 0.14 m).
  - The fixture test compares buildings within tolerance and terrain byte for byte.
- **Open question for R3:** 121 footprints with no building in the LiDAR are kept as flat LOD1 blocks under 0.5 m tall (ADR 0016 item 14).

## R3 follow-up (2026-12-10, dev PR 12)
- **The human's answers on dev issue 11:**
  - Drop footprints with no building in the LiDAR by default, behind a user-configurable flag that can keep and flag them instead.
  - Deviations 1–3 are accepted. The wall base drop is expected, since buildings are level and sit on foundations.
  - The empty-node collapse is to be documented as a limitation to revisit, with a check of Giro3D first.
- **Done:**
  - Added `buildings.unobserved: {mode: drop | flag, max_height_m: 1.0}`. An unobserved building is LOD1 with a DSM height under 1 m.
  - With `flag`, such buildings stay in the product with `height_source=not_observed`; metadata schema 1.1.0 adds that value.
  - Recorded both decisions in ADR 0016 items 13 and 14.
- **Full-AOI build** with the default `drop`:
  - Wall time 61 s; peak RSS 0.66 GB.
  - **138 footprints dropped** and listed in `buildings_qa.json` → `unobserved`. The 1 m limit catches 17 more than the 121 under 0.5 m.
  - 4,647 buildings remain.
  - **LoD2.2 share 98.1%.** It rose from 96.1% partly because the dropped footprints no longer count in the denominator.
  - Roof vs DSM median 0.047 m; 0 base gaps over 0.3 m; validator 0 errors.
- **Tests:**
  - `test-all`: 187 passed.
  - Viewer tests on the full product: 7 passed.
  - The fixture contains one unobserved footprint, and both modes are tested against it.
- **Evidence:** `docs/evidence/m6/unobserved-domain-before-after.jpg`, a crop of the Kaiapoi Domain view (`~/3dgeo-data/screens/m6-r3/park-domain.png`). Nine flat grey patches on the cleared lot south of the Domain are gone; the real buildings beside them are unchanged.

## M5 results (2026-12-10)
- **PR:** dev PR 9 (branch `m05-terrain`). Decisions and deviations: ADR 0015. Evidence: `docs/evidence/m5/terrain.md`, `road-alignment.jpg`.
- **Stages:** `terrain` (§6.4) and `tiles` (product directory: root tileset, terrain layer, lock copy, attribution, manifest).
- **Full-AOI build** (`3dgeo-tiles build`, with `prepare` and `features` cached):
  - `terrain` and `tiles` took **16 s** wall time; peak RSS of the main process 0.28 GB.
  - Product size: 96 MB.
  - 148 terrain tiles: 6 at L0, 12 at L1, 30 at L2, 100 at L3. 434,735 triangles in total.
  - Largest GLB: 1.33 MB (the L3 budget is 12 MB).
  - **Measured geometric error (max / median):**
    - L0: 6.13 / 3.61 m
    - L1: 2.63 / 2.10 m
    - L2: 1.01 / 0.80 m
    - L3: 0.75 / 0.34 m

    L3 sits above the plan's expected 0.15 m because L3 nodes on whole metres average four DEM pixels (ADR 0015 item 1).
  - **Layer root geometric error:** 1000, so the root always refines. The 2× L0 value of 12.27 m left the overview blank (ADR 0015 item 3).
- **Exit criteria:**
  - **Validator:** 0 errors, 0 warnings, 1 info on the full product.
  - **Terrain against LiDAR ground points** (15,228,822 class-2 points in the AOI, against the L3 meshes): **RMSE 0.060 m** (threshold 0.15 m), **P95 0.123 m** (threshold 0.35 m), bias −0.001 m, P99 0.173 m.
  - **Ortho on terrain, 20 road points** (texture read back from the GLBs): UV fit residual 0.0005 texels. 19 of 20 points were measurable; the other is under tree shadow. Median |offset| **0.44 m**, all 19 within 2 m, maximum 1.81 m. PASS against the criterion in ADR 0015.
  - **Cracks:** in the viewer crack test (globe hidden, magenta background, four oblique views from inside the AOI), **0 magenta pixels** below the horizon at every view.
  - **Anchor height:** at the anchor (tile `nztm-q/3/6140/20299`) DEM H = 1.725 m and mesh H = 1.661 m. Geoid N = 12.168 m. Mesh ellipsoidal h = 13.829 m, so **h − DEM = 12.10 m**. The CesiumJS depth pick there agrees to within 0.3 m (viewer test).
- **Exit routine:**
  - `pixi run test-all`: 150 passed.
  - Viewer tests on the full product: 4 passed, 2 building-only tests skipped.
  - Viewer tests on the skeleton: 4 passed, 2 terrain-only tests skipped.
  - Screenshots in `~/3dgeo-data/screens/m5/` (15 files), inspected:
    - `overview`: the whole AOI textured and clipped exactly to the polygon. The river, the Kaiapoi town centre and the motorway along the north-west edge line up.
    - `river-cam` and `park-domain`: oblique close views. The orthophoto sits on the terrain with no seams between tiles.
    - `crack-*`: magenta only above the horizon, beyond the AOI.
    - No floating or sunken terrain and no wrong hemisphere. Buildings and trees appear only as orthophoto texture until M6/M8.
- **Robustness fix:** a SIGKILL during a stage used to leave orphaned `forkserver` workers holding the output pipes. Workers are now spawned with `PR_SET_PDEATHSIG` (ADR 0015 item 11), and the new terrain SIGKILL-resume test checks this.

## M4 results (2026-12-10)
- **PR:** dev issue 8 (branch `m04-prepare`). Decisions: ADR 0014.
- **Stage runner (§5.8):**
  - Stages are fingerprinted (upstream fingerprints, lock entries without `retrieved_at`, stage config, `ALGORITHM_VERSION`, AOI, grid) and cached in `work/<aoi>/<stage>/<fp16>/` with `_stage.json`.
  - Work resumes per step from a deterministic `.partial-<fp16>` directory under a file lock.
  - CLI: `3dgeo-tiles build --aoi --lock [--until] [--workers]`.
- **Full-AOI run** (`build --until features`, 8 workers):
  - Exit 0. **3 min 52 s** wall time (`prepare` 230 s, `features` 0.6 s); **peak RSS 3.2 GB**; working disk 343 MB. All far inside the §5.8 whole-pipeline budgets (2 h, 16 GB, 30 GB).
  - **DEM/DSM:** 2,864 × 2,965 m grid aligned to whole metres (AOI + 50 m halo + 256 m pad). LZW float32 COGs tagged NZTM + NZVD2016 (read back as EPSG:11460). **Nodata 0.0% of the AOI** for both (limit 0.5%).
  - **Ortho:** 14,725 × 15,350 px at 0.16 m (AOI + halo, aligned to 4 m), RGB JPEG COG of 87.8 MB, from 77 items. **98 MB downloaded** (GDAL network stats; the plan estimated about 350 MB), so only overview bytes were read.
  - **LiDAR:** 24 tiles, 36,962,597 points after cropping to the AOI + halo; 5,036 buffered footprints; **1,289,402 points reclassified** to class 6 (rule: class ∈ {1, 6}, HAG > 2 m, inside footprints + 0.5 m).
  - **Class histogram inside the AOI** (34,098,656 points; the "before" column matches the M3 evidence report exactly):

    | Class | Before | After |
    |---|---|---|
    | 1 unclassified | 9,672,359 | 8,439,518 |
    | 2 ground | 15,228,822 | 15,228,822 |
    | 3 low vegetation | 2,794,940 | 2,794,940 |
    | 4 medium vegetation | 2,066,543 | 2,066,543 |
    | 5 high vegetation | 1,043,295 | 1,043,295 |
    | 6 building | 3,268,891 | **4,501,732** (+37.7%) |
    | 7 low noise | 209 | 209 |
    | 9 water | 23,510 | 23,510 |
    | 18 high noise | 87 | 87 |

    Vegetation classes 3–5 are present, so vegetation does not need the §6.8 fallback.
  - **Canonical features:** 5,034 buildings (2 dropped under 4 m², listed in `drops.json`), 1,192 transport segments and 30 water features (polygons and lines). All three files pass the schema checks.
- **Exit routine (2026-12-10):**
  - `pixi run test-all`: 131 passed, plus Playwright viewer tests 4/4.
  - Validator on the walking-skeleton tileset (`3dgeo-tiles validate`): **0 errors**, 0 warnings, 1 info.
  - Screenshots (`~/3dgeo-data/screens/m4/`, 11 files) inspected. `overview.png` shows the M2 synthetic boxes in a regular grid over green terrain, with the panel saying "All visible tiles loaded". `river-cam.png` shows a close grey box with shaded faces. They are the same as M2, as expected: M4 adds no tile output.
- **Tests:** 107 unit and 24 integration tests. They cover:
  - runner fingerprints, caching and resume;
  - aligned bounds and nodata share;
  - an overview-only mosaic over local HTTP (770 kB of a COG of about 20 MB);
  - on the fixture: grid alignment and vertical tag, the nodata failure, histogram invariants, the reclassified LAZ, schema, Overture field mapping, repair and drops;
  - two runs byte-identical;
  - **a real SIGKILL during `prepare`, after which the rerun resumes only the unfinished steps.**

## M3 results (2026-12-10)
- **PR:** dev issue 7 (branch `m03-sources`).
- **Sources and lock:** `config/sources/defaults.yml` (plan §3 descriptors), `profiles/nz-poc.yml`, `user.example.yml`, plus `schema.json` and `lock.schema.json` generated from the pydantic models (a test keeps them in sync). Adapters: `http_bulk_tiles`, `stac_static`, `overture`, `local_file`. CLI: `sources check|resolve`, `acquire [--lock]`. Decisions in ADR 0013.
- **`acquire` from clean** (`--aoi aoi.geojson --profile config/sources/profiles/nz-poc.yml`): exit 0, 32 downloads. Raw cache: LiDAR 185.6 MB (24 tiles, AOI plus 50 m halo), DEM 70.8 MB and DSM 86.9 MB (2 items each), Overture 1.2 MB; imagery items recorded only (ADR 0013 §1). `coverage.md`: every source covers 100.00% of the AOI (OT tile index 99.997%, a seam in the index polygons).
- **`acquire --lock` rerun: 0 downloads**, 1.0 s, every sha256 re-verified.
- **Pinned versions:** OT `NZ20_Cant2` (tile index sha256 `54ef3270…`); DEM collection `01HQRJG560KWTF0Q8YKRY1ER69`, DSM `01HQRJHF9AYZCGQEXM45GYH20X` (capture 2020-04-30 to 2025-03-19); imagery `01JZ1E46S9GSYBBFB13QRDNNKT` (captured 2025-02-08 to 2025-02-16, 77 items in the AOI plus halo); Overture `2026-11-18.0`, schema 2.0.0.
- **Evidence report:** `docs/evidence/kaiapoi-sources.md` (byte-identical on rerun), with overlay `docs/evidence/m3/alignment-overlay.png`:
  - LiDAR in the AOI: 34.1 M points, **6.46 pts/m²** (ground 2.88, building 0.62); LAS 1.4 PDRF 6; all 24 tiles declare NZVD2016.
  - Overture: 4,820 buildings in the AOI (95.5% OSM, 4.5% Esri). `height` is filled for 0.1%, `num_floors` 0.2%, `roof_shape` 0.0%. 1,204 segments, `width_rules` 0%. This confirms plan C8: heights from LiDAR, widths from class defaults.
  - Water: polygons cover 3.6% of the AOI; the Kaiapoi River is mapped as polygons (127,697 m² in the AOI).
  - **Footprint–LiDAR alignment:** class 6 is 93.4% inside the 1 m-buffered footprints. The best raster shift is within one 0.5 m cell of zero for both OSM and Esri, and 94.3% of footprint cells have a building point within 1 m. **Finding for M6:** 50.1% of class-1 points above 2 m HAG lie inside footprints that cover only 18.4% of the AOI, so many roof returns are unclassified (ADR 0013).
  - **Overlay inspected:** a residential block in south-west Kaiapoi. The black Overture outlines enclose the red building points on every house with no visible offset; a few small outlines (sheds) hold no class-6 points.
- **Fixtures:** `kaiapoi_small/` 1.95 MB (LAZ 300,218 points, 1.15 MB; 1 m DEM/DSM; 0.16 m ortho; Overture extracts; `ATTRIBUTION.md`; `fixture.json` with sha256s), byte-identical on rerun. **Ortho inspected:** the Kaiapoi River with willows along the west edge, a riverside reserve with a circular garden, the main road with a signal-controlled junction, and a residential block with trees and a pool. North is up and cars are clear at 0.16 m. Plus `synthetic/` (15 KB). Fixtures total 2.0 MB of the 15 MB budget.
- **Tests:** 112 unit + integration (5.1 s), including 25 respx-mocked HTTP and adapter tests (retries, give-up, no retry on 4xx, Range resume, size/sha256 mismatch, coverage gap, missing key, expired Overture release, offline `local_file` with the network blocked) and a sentinel-key test.
- **No secrets:** two LINZ keys are set in `.env` and were loaded during `acquire`. None of the secret values appears in the lock, logs, cache metadata or any tracked file (146 files scanned; only counts were printed).
- **Milestone-exit routine (2026-12-10):** `pixi run test-all`: 112 unit + integration passed, **viewer 4/4 passed** (120 s). Validator on a fresh skeleton build: **0 errors, 0 warnings**, 1 info, with the same product hash as M2 (`c6d65452e43d90a0`). Screenshots inspected: the same as M2 (overview: all 20 boxes in the 4×5 lattice, upright, class colours; candidate views: lit roofs, darker walls, "All visible tiles loaded"). M3 does not change the viewer or tiles.
- **Operator request:** `doctor`, every CLI command and all log lines now show paths under `$HOME` as `~` (`display.tilde`, `tests/unit/test_display.py`).

## Facts recorded
- `aoi.geojson` sha256: `4044bccaaf63341336fece6c66781c6259a28299635f7e54a6f87d49271ac2ef`
- **Build machine survey (2026-12-08):**
  - Windows 11 Enterprise 26300; ASUS ROG STRIX B550-F GAMING WIFI II (BIOS 3405)
  - Ryzen 9 5950X 16C/32T, 47.9 GB RAM, RTX 5070, C: 1.6 TB free
  - The SSH session is elevated (local admin)
  - WSL and VirtualMachinePlatform features were disabled at survey time (enabled later the same day; see Log)
  - No Docker, Node, pixi or Claude Code installed
  - Network: direct, no proxy; all required hosts return HTTP 200 with clean TLS

## Verified external behaviour (spikes)
- **2026-12-09, conda-forge linux-64:** pdal 2.10.2, python-pdal 3.5.5, pymartini 0.6.0, pydelatin 0.4.0, mapbox_earcut 2.1.0, fast-simplification 0.2.0, pygltflib 1.16.5 and gdal 3.13.3 are all available. An unconstrained solve picks mapbox_earcut 1.0.0, so `pixi.toml` pins `2.1.*`.
- **2026-12-09, npm:** 3d-tiles-validator 0.6.1 is `latest`; @gltf-transform/cli 4.5.1 exists. Validator flags `--tilesetFile`, `--tileContentFile`, `--reportFile` confirmed from `--help`.
- **2026-12-09, validator exit code:** 0.6.1 **exits 0 even with errors** (a broken tileset gave `numErrors: 3`, exit 0). Always use `3dgeo-tiles validate` / `run_validator`, which read the report (ADR 0008).
- **2026-12-09, geoid:** without the grid PROJ 9.9.0 silently uses a ballpark vertical transform (h − H = 0). `projsync --file nz_linz_nzgeoid2016.tif --target-dir ~/3dgeo-data/proj` fetched it (5,232,082 bytes, sha256 `b986261d778e30b52b7d9ae24280c704c280c13bb02e51f3dca65fa862d1f027`); then `vgridshift` gives 12.168 m. PROJ 9.9.0 knows the compound CRS as EPSG:11460 (ADR 0009).
- **2026-12-09, `prefix-dev/setup-pixi` v0.11.3:** inputs `pixi-version`, `locked`, `cache`, `cache-write` confirmed from its `action.yml`. `actions/checkout@v7` and `actions/cache@v6` tags exist.
- **2026-12-09, gh 2.45 (Ubuntu package):** `gh pr edit` and `gh pr checks` failed (Projects-classic GraphQL deprecation; the PAT lacked the checks scope). Resolved: gh 2.106.1 from GitHub's apt repository, now acting as `MatthewDWilson-agent`.
- **2026-12-09, hosted runner:** ubuntu-latest's root disk is about 84% used by the image, so CI runs `doctor --skip disk`.
- **2026-12-09, schema id:** 3d-tiles-validator 0.6.1 rejects the plan's metadata schema id `3dgeo_tiles` (`STRING_PATTERN_MISMATCH`, ids must match `^[a-zA-Z_][a-zA-Z0-9_]*$`). Now `three_dgeo_tiles` (ADR 0011).
- **2026-12-09, Playwright:** playwright 1.65.3 / pytest-playwright 0.10.0 (pixi lock); Chromium headless shell 159.0.8154.6, downloaded to `~/.cache/ms-playwright`; system libraries via `playwright install-deps chromium` (apt, sudo). WebGL2 renderer: ANGLE / SwiftShader (Vulkan 1.3).
- **2026-12-09, CesiumJS:** 1.148.1 is the jsDelivr `latest`; `Build/Cesium/Cesium.js`, `Widgets/widgets.css` and `Assets/Textures/NaturalEarthII` all return 200.
- **2026-12-09, Overture water:** `base/water` covers the Kaiapoi River in the AOI (named polygons plus a 3.2 km centreline) and the Cam River / Ruataniwha (resolves plan §3 [verify]).
- **2026-12-09, Python `http.server`:** ignores `Range`; `serve` implements single-range 206 itself (plan §5.9 [verify]).

- **2026-12-09/10, OpenTopography `NZ20_Cant2`:** the bucket listing is S3 XML. `NZ20_Cant2_TileIndex.zip` (7,180,834 bytes) is a shapefile (EPSG:2193, "Measured 3D Polygon", 99,006 features; fields `file_name`, `num_points`, min/max x/y/z, URL). S3 ETags are dummy values; `Range` is supported. 20 tiles intersect the AOI (exactly the plan §3 names) and 24 the AOI plus 50 m halo (54.5 M points).
- **2026-12-09, LINZ static STAC:** `file:checksum` is a multihash (`1220` + sha256 hex). The DEM collection has 1,273 item links, the asset key is `visual` with relative hrefs (`./X.tiff`), the capture area is the collection asset `capture_area` (`./capture-area.geojson`), and `providers` names the licensor (Environment Canterbury for elevation, Waimakariri District Council for imagery). Item ids follow NZTopo50 sheet tile names, verified for scales 10000, 1000 and 500.
- **2026-12-10, imagery COGs:** 6000×9000 px RGBA, lossless WebP, overviews down to 1/32. `gdalwarp -of VRT` with several sources silently uses only the first; mosaic with `gdalbuildvrt` first (ADR 0013 §1).
- **2026-12-09, Overture STAC:** `https://stac.overturemaps.org/catalog.json` has `latest` (`2026-11-18.0`); the release catalogue has `schema:version` 2.0.0. DuckDB needs `SET geometry_always_xy = true`; geometries are typed `GEOMETRY('OGC:CRS84')`.

- **2026-12-10, GDAL 3.13 COG with `EPSG:2193+7839`:** writes a compound CRS that reads back as EPSG:11460 (`IsCompound`, vertical code 7839). `gdal.NetworkStatsGetAsSerializedJSON` is available (enable with `CPL_VSIL_NETWORK_STATS_ENABLED=YES`).
- **2026-12-10, roofer 1.0.0 (ADR 0016):** release `v1.0.0` Linux tarball sha256 `85834b28…a1` equals GitHub's asset digest; `bin/roofer` ships without the execute bit. Docker Hub `3dgi/roofer` has no `v1.0.0` tag (only `develop` and `v1.1.0-beta.*`). CLI verified from `--help-all`: `roofer [options] <pointcloud>... <polygons> <outdir>`, `--lod12/--lod13/--lod22`, `--id-attribute`, `--bld-class` 6, `--grnd-class` 2, `-j`. Output: CityJSONSeq 2.0, `Building` + `BuildingPart` with LoD 1.2/2.2 Solids and semantics; attributes prefixed `rf_`. Writes `roofer.log.json` into its working directory. **Not bit-reproducible**, even with `-j 1`: roofs differ by ≤ 1 mm on the fixture, and over the AOI 1 of 4,785 buildings changed LOD.
- **2026-12-10, PDAL 2.10 `filters.overlay`:** the `where` option accepts `(Classification == 1 || Classification == 6) && HeightAboveGround > 2.0` (resolves plan §6.2 [verify]). `filters.ferry` keeps the original class for before/after histograms. FlatGeobuf works as the overlay datasource.

- **Overture land types (2026-12-12, release 2026-11-18.0, Kaiapoi bounding box; ADR 0033):** `theme=base/type=land_use` holds OSM landuse, leisure and amenity areas with `class` and `subtype` (82 residential, 30 pitch, 29 park, 26 grass, 17 playground, 15 garden, 10 industrial, 7 farmland, …). `theme=base/type=land` holds OSM natural areas (127 tree, 2 scrub, 1 wetland, 1 shingle). `theme=base/type=land_cover` is ESA WorldCover at 10 m with no OSM class column, so it is not used.

## Log
- 2026-12-08 — The plan was reviewed and written; external facts verified (plan Appendix B). Repository initialised from the planning laptop with the plan, the original design, the Nemotron review, the AOI and the research spikes.
- 2026-12-08 — Enabled the Windows features `Microsoft-Windows-Subsystem-Linux` and `VirtualMachinePlatform` on the build machine over SSH (DISM, no reboot). They take effect at the next reboot. Still waiting on the BIOS SVM setting (dev issue 1; human visit planned for 2026-12-09).
- 2026-12-09 — SVM was enabled in the BIOS (human). The hypervisor is present and the machine booted at 08:25.
- 2026-12-09 — The inbox `wsl.exe` stub won't install over SSH (it just prints "not installed"). Installed the WSL **3.0.5** MSI from github.com/microsoft/WSL instead (sha256 `2313EFC5…25EAA`, Authenticode Valid, Microsoft Corporation). Kernel 6.18.58.1-1.
- 2026-12-09 — Wrote `C:\Users\xxx\.wslconfig` (memory=36GB, processors=24, swap=16GB) and set the WSL default version to 2. Power plan: AC standby and hibernate set to 0 (never).
- 2026-12-09 — `wsl --install -d Ubuntu-24.04 --no-launch --web-download` re-ran DISM for VirtualMachinePlatform and reported "Changes will not be effective until the system is rebooted". No distribution was registered. Waiting for one reboot.
- 2026-12-09 — Rebooted remotely, with the user's agreement, and the machine was back in about 2 minutes. Ubuntu-24.04 installed (WSL 2). Root bootstrap:
  - user `xxx` with passwordless sudo
  - `/etc/wsl.conf` (`systemd=true`, `default=xxx`)
  - `apt upgrade` plus build-essential, git, curl, unzip, jq, tmux, ca-certificates and gh
  - Docker Engine 29.10.1 from Docker's apt repository, with `xxx` in the `docker` group

  User bootstrap: pixi 0.86.0, Claude Code 2.1.339 (native installer, `~/.local/bin` on PATH) and the global git identity (Matt Wilson / noreply). Scripts kept in `~/bootstrap/`.
- 2026-12-09 — Created the Windows scheduled task `3DGeo-WSL-KeepAlive`: at startup and at logon, S4U, it runs `wsl.exe -d Ubuntu-24.04 --exec /bin/sleep infinity`, so the VM stays up with no one logged in. A `tmux` session started over SSH survived the disconnect for over 100 s.
- 2026-12-09 — Agent-side M0 checks, in WSL over SSH:
  - `whoami` xxx; PID 1 systemd; `sudo -n` ok
  - `docker run --rm hello-world` ok, without sudo
  - `pixi --version` 0.86.0; `claude --version` 2.1.339; gh 2.45.0; git 2.43.0
  - `nproc` 24; `free -g` total 35; `df -h ~` 1007G with 953G free
  - Ubuntu 24.04.5 LTS, kernel 6.18.58.1-microsoft-standard-WSL2
  - `nvidia-smi`: RTX 5070, driver 610.88, 12 GB

  Still to do: `gh auth status`, `gh repo view`, the clone and the `.env` check. All are waiting on the human steps.
- 2026-12-09 — Human M0 steps done: a fine-grained PAT (the first one was revoked after exposure and reissued), the Claude Code login in WSL, and `.env`.
- 2026-12-09 — **M0 exit checks all pass**, using `~/bootstrap/access-check.sh` on the build machine. Keys are passed to curl via stdin and scrubbed from the output, and are never printed.
  - GitHub: `gh auth status` shows MatthewDWilson logged in; `gh repo view` shows the private repository, default `main`; `gh auth setup-git` is the credential helper. The clone at `~/src/3dgeo-tiles` is at 9fa6259 and clean, and a push dry-run succeeds. The AOI sha256 matches.
  - `.env`: mode 600, owner xxx. Git ignores it and doesn't track it. `LINZ_DATA_SERVICE_API_KEY` and `LINZ_BASEMAPS_API_KEY` are set; `THREEDGEO_DATA_DIR` is empty (default).
  - LINZ Data Service: WFS GetFeature on layer 101290 over the AOI returns HTTP 200 GeoJSON with features (`building_id`, `capture_method`, …). A bogus key gets HTTP 400.
  - LINZ Basemaps: the WMTSCapabilities request with the key returns HTTP 200. **Basemaps only checks the key's format:** a malformed key gets 400 "API Key Invalid: malformed", but a well-formed made-up `c01…` key gets 200, and tile requests return 200 even with no key. So "key accepted" is the strongest check possible. Code must not treat a Basemaps 200 as proof the key is valid.
  - Anonymous sources:
    - OpenTopography: the listing finds all 20 AOI LAZ tiles; a sample HEAD returns 200 at 8.1 MB.
    - LINZ: the DEM and DSM collections, DEM item `BW24_10000_0402`, and the imagery 0.04 m and 0.25 m collections all return 200.
    - Overture: the STAC `latest` is `2026-11-18.0`; the S3 buildings listing and the Azure mirror both return 200.
    - PROJ: the `cdn.proj.org` geoid grid returns 200 at 5.2 MB.
  - Claude Code 2.1.339: `claude auth status` shows loggedIn true (claude.ai).
- 2026-12-09 — **M1 done.** Branch `m01-scaffold`, dev issue 2 (squash-merged, `912d25f`, tag `m1-done`). Delivered: pixi environment and lock; core package `three_dgeo_tiles` with `crs` (geoid guard), `doctor`, `validator`, `secrets`, `logging` and a Typer CLI skeleton; pinned Node tools; GitHub Actions CI with a cached geoid grid; Dependabot for Actions; ADRs 0001–0010; CLAUDE.md reconciled with plan §8. M1 GitHub milestone closed; R1 review-checkpoint dev issue 3 opened. **Not starting M2 until R1 is approved.**
- 2026-12-09 — **R1 decisions (dev issue 3, MatthewDWilson):**
  1. CLI loading `.env`: accepted.
  2. CI fetching the geoid grid on a cold cache: accepted.
  3. Grid checksum: a **warning, not a failure**. `doctor` now reports `WARN` if the grid's sha256 differs from `crs.GEOID_GRID_SHA256`; the h − H check still gates.
  4. gh upgraded to 2.106.1 (setup session). The agent now acts as `MatthewDWilson-agent`.
  5. CI required before merging to `main`: **branch protection and rulesets are unavailable** (private repository on GitHub Free; GitHub refuses them), so this is **enforced by rule** (CLAUDE.md): never merge a PR unless its latest CI run is green. No protection is configured.

  **R1 approved** by MatthewDWilson.
- 2026-12-09 — **M2 done** (dev issue 5): GLB and tileset writers, synthetic skeleton product, `serve`, CesiumJS viewer, Playwright tests (also in CI), 8 viewpoint candidates. ADRs 0011–0012. R2 review-checkpoint issue opened; M3 may proceed while waiting, M4 waits for R2.
- 2026-12-10 — The development workstation restarted twice (Windows Update) during M3. Each time the session was resumed by the watcher: git state and draft dev issue 7 checked, no long job had been interrupted, work continued. Merged `main` (5789a37: private-identifier and restart rules) into `m03-sources`.
- 2026-12-10 — **M3 done** (dev issue 7): source registry, four adapters, lock, `acquire` (0 downloads on a `--lock` rerun), evidence report, `kaiapoi_small` and synthetic fixtures; CLI, doctor and logs show `$HOME` as `~` (operator request). ADR 0013. Still waiting at R2 (dev issue 6); M4 not started.
- 2026-12-10 — **R2 approved** by MatthewDWilson (dev issue 6): viewpoints confirmed; localhost route works, SSH tunnel does not (accepted); LiDAR class histogram reported in the M3 evidence report (agreed). M4 started.
- 2026-12-10 — **M4 done** (dev issue 8): stage runner, `prepare`, `features`; full AOI in 3 min 52 s. ADR 0014. Then **paused** at the operator's instruction for a repository migration to a cleaned history: M5 not started, no further pushes until told to resume.
- 2026-12-10: repository recreated with a cleaned history (private identifiers and emails removed); PR records in docs/history/pull-requests.md; commit hashes and CI run links before this date refer to the old history.
- 2026-12-10 — Resumed at the operator's instruction; **M5 (terrain) started** on branch `m05-terrain`.
- 2026-12-10 — **M5 done** (dev PR 9, squash-merged `3b429d6`, tag `m5-done`): terrain at four levels, full AOI in 16 s, LiDAR RMSE 0.060 m. ADR 0015.
- 2026-12-10 — **M6 (buildings) started** on branch `m06-buildings`: roofer spike and pin (ADR 0016).
- 2026-12-10 — **M6 done** (dev PR 10, squash-merged `faef1b0`, tag `m6-done`):
  - roofer 1.0.0 is pinned.
  - Buildings: LoD2.2 share 96.1%, roof vs DSM median 0.047 m, 0 base gaps over 0.3 m, validator 0 errors.
  - ADR 0016.

  **R3 review-checkpoint dev issue 11 opened.** Stopped; M7 waits for approval.
- 2026-12-10 — **R3 follow-up merged:** dev PR 12 (`f2e85d2`). Footprints with no building in the LiDAR are dropped by default (`buildings.unobserved`), and 138 were dropped in the AOI.
- 2026-12-10 — **R3 approved** by MatthewDWilson (dev issue 11). The answers were:
  - drop unobserved footprints by default, with a flag mode;
  - deviations 1–3 accepted;
  - the empty-node collapse documented as a limitation to revisit with Giro3D.

  **M7 started.**
- 2026-12-10 — **M7 exit routine run:**
  - `transport` and `water` stages; ADR 0017.
  - Roads are draped against the rendered terrain, so no z-fighting.
  - Water never sits under the terrain.
  - Validator 0 errors; tests 205 passed; viewer 10 passed.
- 2026-12-10 — **M7 done** (dev PR 13, squash-merged `0ed5ba3`, tag `m7-done`, CI run 48494327316 green). **M8 started.**
- 2026-12-10 — **M8 exit routine run:**
  - `vegetation` stage: 16,956 trees and 300 canopy patches (4,234 m²); ADR 0018.
  - Validator 0 errors; tests 223 passed; viewer 12 passed.
- 2026-12-10 — **M9:**
  - Style, companion, QA report and publish work done.
  - Two clean POC runs give the same product, `2dc5db84fc596a27`, with QA PASS.
  - POC-REPORT written.
- 2026-12-10 — **M9 merged** (dev PR 15, tag `m9-done`). R4 review-checkpoint opened (dev issue 16).
