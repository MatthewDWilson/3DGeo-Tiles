# 3DGeo-Tiles — Phase 2 development plan

> **History.** Replaced on 30 December 2026 by [V1-PLAN.md](V1-PLAN.md), the only live plan, which holds what was left unfinished here. This page stays because decision records refer to its sections.

**Date:** 16 December 2026 (drafted by Claude Code in the human's laptop session; added to the repository on 17 December 2026, Decisions batch 1, P2-2)
**Baseline:** public repository `MatthewDWilson/3DGeo-Tiles` at 0.1.7–0.2.0. Milestones M0–M11 and release 0.1.0 are done; M12 (EDDIE) waits on an instance.
**Inputs:**
- the external review `3DGEo-Tiles-v0.1.0-review.md` (commit `dd87e36`, 15 December 2026);
- the CityJSON/CityGML spike (issue 12, draft PR 13, ADR 0053 proposed);
- the open backlog (plan M13 and M14);
- your notes on regional style, vegetation and new climate zones.

Estimates are in agent working days: one agent working continuously, including tests, documentation and the local merge gate. Items marked **[verify]** are facts not yet confirmed at the source.

**Since drafting (17 December 2026):** PR 10 (0.2.0) and PR 11 (0.2.1) are merged, and M12 runs in parallel with Phase 2 in a second agent session (CLAUDE.md, "Two agents in parallel").

---

## 1. Where Phase 1 ended

- **Pipeline:**
  - sources are locked and checksummed;
  - regional CRS and geoid handling (NZ, CH, LU);
  - LoD2.2 buildings (roofer), with official 3D buildings where available;
  - terrain, transport (bridges, rail, markings, car parks), water, LiDAR vegetation (crowns plus L1/L2 canopy) and barriers (mapped and parcel-inferred);
  - style profiles with a colour calibrator;
  - 3D Tiles 1.1 output with feature metadata, a companion GeoParquet layer, QA, a viewer and an API (M11).
- **Sites:** Kaiapoi, Christchurch, Auckland, Northland rural, Zurich and Luxembourg, all QA pass and 0 validator errors.
- **Integration:** the tiles loaded straight into FloodA5's visualisation, including the Luxembourg vertical datum (the offset measured within a few centimetres of the one expected). This is good evidence that the output contract (ENU-at-anchor transforms, ellipsoidal heights, stable feature IDs) works for a real outside consumer.

## 2. Assessment of the external review

The review is accurate and well grounded in the code. Its central point is right: **the next gain is not more random variety, but choosing styles from local context.** Today a building's style follows its Overture class, which is almost always `other`, and a tree's follows its height band. Neither knows whether it sits in a terraced inner suburb, an industrial estate, a shelterbelt or a riparian strip.

| Review point | Response in this plan |
|---|---|
| Add a context/typology layer before more variants (P1) | **Adopt.** Workstream B. Analysis only: it never moves sourced geometry. |
| Building archetypes from form + neighbourhood (P1) | **Adopt.** Workstream C. |
| Vegetation context from LiDAR structure + land use (P1) | **Adopt and extend** with global land-cover, leaf-type and climate layers (workstream D). |
| Calibration with spatially blocked holdouts, per-context scores (P1) | **Adopt.** Workstream E. It also fixes a real weakness: the current split is by feature ID, which leaks between neighbouring features. |
| CityStack/citypy as a bounded spike, not a dependency | **Adopt.** A one-day spike inside B. |
| Unused road roughness values (P2) | **Already in hand:** issue 5 and PR 10 (0.2.0, ADR 0052) honour them. Needs your merge decision. |
| Make parcel-inferred barriers distinguishable (P2) | **Mostly there** (`synthetic_appearance`, `procedural`). Add an inference-confidence attribute, a QA count, and a per-context frequency in the style. Small, in G. |
| LLM-drafted profiles behind review (P3) | **Keep deferred** until the context schema has settled (end of Phase 2). |
| Version labels out of step (METHODS says 0.1.0; STATUS says "release preparation") | **Adopt:** housekeeping in G. |
| No Google Street View for style training | **Agree.** Recorded as a rule: only licensed or open imagery, or photos we are authorised to use. |

One addition the review does not make: a context layer also helps **outside NZ**. The same rules ("compact mixed-use", "detached low-rise") can carry different regional values. Profiles then become *region × context*, not region only (section 5, workstream C).

## 3. CityJSON/CityGML spike: findings and assessment

**Result: a success.** The spike exported Kaiapoi, Christchurch and Auckland from the stage outputs before tiling, with the tiles' feature IDs. All three were:
- valid against the CityJSON schema (cjval);
- imported into 3DCityDB 5 with no errors;
- converted to CityGML 3.0 XML that passed schema validation.

| | Kaiapoi | Christchurch | Auckland |
|---|---|---|---|
| Buildings / water / terrain TINs | 4,642 / 24 / 100 | 22,209 / 280 / 340 | 52,485 / 1,915 / 768 |
| CityJSON (vs tiles' 3 layers) | 34 MB (61 MB) | 138 MB (256 MB) | 593 MB (656 MB) |
| CityGML 3.0 XML | 341 MB | 1.25 GB | 5.5 GB |
| val3dity invalid objects | 1.7% | 2.8% | 3.8% |
| Time for all steps | 1.0 min | 3.3 min | 12.5 min |

**Key findings:**
- **Buildings:** all invalid solids are roofer LoD2.2. Nearly all were invalid in roofer's own output, and for 95% of them the LoD1.2 solid is valid. Every LoD1 extrusion and every terrain tile is valid.
- **Size:** CityJSON is about the size of the tiles' layers. XML is 9–10× larger, so the product must be split into one file per level-1 tile.
- **Mapping problems found and solved:**
  - no EPSG compound CRS for NZTM + NZVD2016;
  - `gml:id` must be an XML NCName;
  - CityGML 3.0 drops LoD refinement (1.2 and 2.2);
  - attribution has no place in the XML;
  - the terrain must be one TIN per tile.
- **Estimates:** phase 1 (buildings, terrain, water) 6.5–7 days; phase 2 (transport, vegetation, barriers and bridges, appearances) 7.5–8.5 days.

**My assessment.** The method is sound and the recommendations in ADR 0053 are right: CityJSON 2.0 as the main format, with XML by conversion. Points to add before phase 1 starts:
1. **Official buildings were not trialled.** Luxembourg and Zurich, the official-building pass-through, were not part of the spike. Luxembourg is also the only site with an EPSG compound CRS. Add Luxembourg to phase 1's acceptance set (about 0.5 day; the estimate already covers the code).
2. **Colours belong in phase 1.** Without them the city model is grey while the tiles are coloured. Per-building roof and facade colours as CityJSON materials are cheap (about 0.5 day); textures can stay in phase 2.
3. **The Extension schema needs a stable public URL.** Use a tagged path in the repository, or the Zenodo record when products go there.
4. **Invalid LoD2.2 (the open question).** Recommend **(a) keep it, plus a flag**: a `geometry_validity` attribute listing the val3dity codes. Every roofer building also carries a valid LoD1.2 in the same object, so analysis users can choose. Option (b) would make the city model disagree with the tiles.
5. **val3dity is GPL-3.0.** That is compatible with AGPL as an external binary, which is how it would be used. Record it in the licence audit.

**Decisions needed (ADR 0053):** 1 format, 2 procedural content, 3 official buildings, 4 terrain, 5 opt-in MINOR release, plus the invalid-LoD2.2 question. I recommend accepting all five as proposed, with points 1–4 above.

## 4. Open datasets for vegetation and urban character

Each one enters as a **source in the lock**, with licence and attribution like every other source. Each is used as **evidence that conditions a style choice**, never as geometry. Global layers are coarse (10–300 m), so they set *priors per context cell*; LiDAR stays authoritative where it exists.

### 4.1 Vegetation and land cover

| Dataset | Resolution | What it adds | Licence |
|---|---|---|---|
| ESA WorldCover 2020/2021 | 10 m | Global land-cover classes: tree, shrub, grass, crop, built, bare/sparse, snow/ice, wetland, mangrove, moss/lichen. Covers arid and polar classes. | CC BY 4.0 |
| Dynamic World (Google/WRI) | 10 m, per scene | Land-cover probabilities that can be matched to the imagery date (season) | CC BY 4.0 |
| Copernicus Global Land Cover (CGLS-LC100) | 100 m | **Forest type:** evergreen/deciduous × needleleaf/broadleaf. Maps directly onto the structural groups the review proposes. | Copernicus free and open [verify version] |
| ESA CCI Land Cover PFT fractions | 300 m | Fractions of plant functional types per cell (broadleaf/needleleaf, evergreen/deciduous, shrub, grass) | CC BY 4.0 [verify] |
| Copernicus HRL Dominant Leaf Type + Tree Cover Density | 10 m (Europe) | Leaf type and tree cover for Zurich and Luxembourg | Copernicus free and open |
| **NZ LCDB v5** (Manaaki Whenua) | about 1 ha polygons | NZ classes: indigenous forest, exotic forest, mānuka/kānuka, broadleaved hardwoods, mangrove, flaxland, gorse/broom. Strong for Northland rural and Kaiapoi. | CC BY 4.0 [verify] |
| Meta/WRI Canopy Height v2 | about 1 m | Canopy height for **sites without LiDAR** (M14) and as a cross-check | CC BY 4.0 |
| ETH Global Canopy Height 2020 | 10 m | Coarser canopy height, with an uncertainty layer | CC BY 4.0 |
| GEDI L2A/L2B | footprints | Vertical profiles (heights, cover) to validate structure classes | Public domain (NASA) |
| Köppen–Geiger 1 km (Beck et al. 2023) | 1 km | The **climate zone**: chooses the regional default vegetation prior (e.g. BWh desert, ET tundra) | CC BY 4.0 |
| RESOLVE Ecoregions 2017 | polygons | Biome/ecoregion, to choose a palette and an archetype family | CC BY 4.0 |
| MODIS Land Cover Dynamics (MCD12Q2) | 500 m | Green-up and senescence dates, to tell whether imagery is leaf-on or leaf-off and to support seasonal palettes | Public domain |
| City street-tree inventories (e.g. Zurich Baumkataster) | points | Optional local species/genus evidence, where openly licensed | Varies [verify per city] |
| GBIF occurrences | points | Optional regional genus mix | Per record (CC0/BY/BY-NC). **Filter out NC.** |

**How these feed vegetation:**
- **Inputs:** context cell (workstream B) + land use (OSM/Overture) + LiDAR structure (height percentiles, crown size and spacing, vertical layers) + leaf type/PFT + climate zone.
- **Outputs:** a *structural group* (broadleaf spreading, conifer, columnar, palm, shrub, succulent/columnar cactus, low wetland, mangrove, tundra mat) and a palette, each with a confidence.
- No species claims without a local inventory, as the review advises.

### 4.2 Urban form and building character

| Dataset | What it adds | Licence |
|---|---|---|
| Global Local Climate Zones map (Demuzere et al. 2022) | 100 m urban form classes (compact/open/sparse × high/mid/low-rise, industrial, etc.): an independent check on our own typology | Paper CC BY 4.0; **dataset licence [verify]** (Zenodo 10.5281/zenodo.6364594) |
| GHSL GHS-BUILT-C and BUILT-H (EC JRC) | Settlement morphology classes and building height, global | CC BY 4.0 [verify version] |
| World Settlement Footprint 3D (DLR) | Building fraction, height and volume at 90 m | [verify] |
| Google Open Buildings 2.5D | Building presence and height over time for the Global South (not NZ or Europe). Useful for M14. | CC BY 4.0 [verify] |
| EUBUCCO | EU building stock with height, age and type where known (Luxembourg; partly Switzerland) | Mixed by source [verify] |
| National building registers: Swiss GWR; Spanish Catastro; US county assessor (e.g. Pima County) | **Construction period, storeys and use**: the strongest predictors of facade and roof style | Open in CH, ES and most US counties [verify per site]. Not available openly in NZ, where LINZ outlines carry only use for some councils. |
| OSM/Overture tags (`roof:shape`, `roof:material`, `building:material`, `building:levels`) | Sparse but direct evidence; already in our inputs | ODbL |

**How these feed buildings:**
- A building archetype is derived from footprint form, height/storeys, roof form (from roofer), adjacency, neighbourhood context and, where present, register age/use.
- Region × context × archetype then selects the facade palette, window rhythm, cladding pattern and roof-material prior.
- Without a register (most of NZ), the archetype rests on form and context only, and its confidence says so.

## 5. Workstreams

### A. CityJSON/CityGML product (from ADR 0053)
- **A1 phase 1:** a new `citymodel` stage; buildings (including official buildings as surfaces), per-tile terrain TINs, repaired water; CityJSON 2.0 per level-1 tile; optional CityGML 3.0 via citygml-tools; QA with cjval, val3dity and the XML validator; Luxembourg in the acceptance set; per-building colours as materials. **7–8 days.** MINOR release (additive contract change).
- **A2 phase 2:** transport (`Road`/`Railway` with `TrafficArea`); vegetation (`SolitaryVegetationObject` with template geometry); barriers, bridges, appearances and textures. **7.5–8.5 days.**
- **A3:** a 3DCityDB how-to and an opt-in docker test (included in A1).
- After workstream B, a context cell could also be exported as a CityJSON `CityObjectGroup` or attribute. Optional; not costed.

### B. Context/typology layer (review Phase A)
- **B1:** an `analyze-context` command and stage. It reads the canonical features, the LiDAR rasters and the companion data, and writes:
  - 100 m cells and street blocks with raw metrics, normalised metrics, a **probability mixture** of context labels and a confidence;
  - GeoParquet plus a report and contact sheet.

  It changes no styles or geometry. **3–4 days.**
- **B2:** global evidence adapters for WorldCover, Köppen–Geiger, LCZ and CGLS forest type (each a locked source with attribution), joined to the cells. **2–3 days.**
- **B3:** a CityStack/citypy spike: does its typology fit, and what are its licence, API and CRS handling? **1 day.** Adopt concepts only, unless it fits cleanly.
- **Run on:** Kaiapoi, Christchurch and Northland rural (urban + rural), then Zurich and Luxembourg (transfer).

### C. Context-conditioned building styles (review Phases B and 2)
- **C1:** style schema 2.x with optional `context_rules`: region × context × archetype → named, validated parameters. It falls back to today's profile when no context is present, and records the chosen rule and seed per feature. Backward compatible. **3 days.**
- **C2:** building archetypes from form, context and (where available) register attributes, with confidence. **3–4 days.**
- **C3:** geometry-aware constraints: templates must fit the actual walls; no openings on party walls; near LOD only. **2–3 days.**
- **C4:** a register adapter for Swiss GWR (Zurich) as the first case where age and use are known. **1–2 days.**

### D. Vegetation context
- **D1:** vegetation contexts from land use, LiDAR structure, CGLS/HRL leaf type and LCDB (NZ): street tree, garden, park, shelterbelt, riparian, woodland, wetland, mangrove. **3 days.**
- **D2:** new structural archetypes as needed by the new sites: **columnar succulent, desert shrub and palm** (arid); **dwarf shrub/tundra mat** as ground texture rather than objects (polar). Profile distributions for crown shape, height/crown ratio, density and palette. **3–4 days.**
- **D3:** seasonal palette from the imagery date and MODIS phenology (leaf-on/off). **1 day.**
- **D4 (M14 overlap):** vegetation for sites without LiDAR, from Meta CHM v2 + WorldCover, flagged `height_source: model`. **2–3 days.**

### E. Calibration v2 and evaluation (review Phase C)
- **E1:** spatially blocked holdouts (by context cell or block, not by feature ID); per-context sample counts with confidence intervals; an `unknown` class for sparse strata. **2 days.**
- **E2:** structural distributions (footprint, height, roof form, crown size, road width) by context. Compare output against held-out evidence with histogram distances by class, and no single overall score. **2–3 days.**
- **E3:** fixed-camera, fixed-sun render comparisons and a human-review contact sheet per context. **1–2 days.**
- **Acceptance criteria:** the review's seven criteria, adopted as the Phase 2 definition of done for B–E.

### F. New climate-zone test sites

Both recommended sites are in the US. They use **public-domain USGS 3DEP LiDAR**, so **one new `us` region profile** covers both: NAD83(2011) / UTM zone per site; NAVD88 via the GEOID18 grid; 3DEP and NAIP adapters. That one profile also starts the plan's "further regions (UTM)" backlog item.

**F1 Arid: Tucson, Arizona (Köppen BWh, hot desert).** Recommended.
- **LiDAR:** USGS 3DEP *AZ PimaCo 2 2021*, made fully open on OpenTopography by Pima Association of Governments and OpenTopography. Public domain. An older 2015 Pima Association of Governments survey also exists. Density and QL level [verify].
- **Imagery:** USDA NAIP, about 0.6 m, leaf-on summer, public domain [verify the latest Arizona year].
- **Buildings and parcels:** Overture/OSM; Pima County open-data parcels and assessor (year built) [verify licence].
- **What it tests:**
  - flat roofs and parapets (roofer on very low-slope roofs);
  - low-rise sprawl and courtyard housing;
  - pools;
  - sparse desert vegetation (saguaro, palo verde, mesquite, creosote shrubs): crown segmentation below 2 m, and a columnar archetype;
  - irrigated against native contexts (lawns, golf courses against washes);
  - dry washes as "water" that is usually dry;
  - bright, high-albedo ground textures;
  - a new geoid and a new UTM zone.
- **Estimate:** `us` region profile + 3DEP/NAIP adapters + Tucson AOI and review: **5–6 days** (Luxembourg took about this, including fixes).
- **Alternative, European arid:** south-east Spain (Almería or Murcia; BWh/BSh).
  - LiDAR: PNOA-LiDAR third coverage, 2022–2026 at 5 pts/m², licence [verify; earlier IGN products are CC BY 4.0].
  - Catastro buildings with storeys and year built.
  - This gives a Mediterranean contrast to Zurich and Luxembourg in the same continent, but is a second new region profile.

**F2 Polar: Utqiaġvik (Barrow), Alaska (71.3° N, Köppen ET, tundra on permafrost).** Recommended.
- **LiDAR:** USGS 3DEP North Slope 2018 **QL1** (classified LAS), and Alaska DGGS Utqiaġvik–Atqasuk 2019 (classified LAZ + DEM/DSM, on the NOAA Data Access Viewer). Both collected snow-free. DGGS licence [verify]; USGS is public domain.
- **Imagery:** [verify]. NAIP coverage of the North Slope is uncertain; DGGS may have orthoimagery with the 2019 survey. Fallback: Sentinel-2 at 10 m for colour evidence.
- **What it tests:**
  - **high-latitude geodesy** (ENU at 71°, meridian convergence, UTM zone 4N);
  - **buildings on piles** (the LiDAR ground lies under the floor: base elevation and walls must not run down to the ground);
  - no trees, with tundra and polygonal ground as ground texture;
  - gravel roads;
  - thermokarst ponds and lagoons;
  - a coastline.
- **Estimate:** **2–3 days** on top of F1 (reuses the `us` region).
- **Alternatives:**
  - **Tromsø, Norway (69.6° N, subarctic):** national LiDAR, mostly CC BY 4.0. But Norge i bilder orthophotos and parts of FKB buildings are not open [verify], so imagery would be Sentinel-2.
  - **Longyearbyen, Svalbard (78° N):** only an NPI 5 m DTM (CC BY 4.0) and OSM, with no open LiDAR found. A good **M14 fallback** test site for the far north, not a LiDAR site.
  - **Antarctica (Scott Base/McMurdo, REMA 2 m DEM):** a possible later NZ-linked demonstration, but too sparse to test buildings and vegetation.

**F3 (optional, links to M14):** build one F site twice, once with LiDAR and once in fallback mode (Copernicus DEM + Meta CHM v2 + Open Buildings/OSM heights). The difference quantifies what the fallback loses. M14's exit already asks for exactly this comparison.

### G. Housekeeping and the review's small items (about 2 days in all)
- Merge decision on PR 10 (issue 5 roughness, 0.2.0); merge PR 11 (`local_file` path expansion).
- Align version labels in METHODS and STATUS; add a "release state" line that the release script updates.
- Parcel-inferred barriers: an inference-confidence attribute, a QA count, and a per-context frequency in the style; mapped and inferred barriers distinguishable in the viewer legend.
- Roofer run-to-run determinism (open since M10): pin threads (`-j`) or document a tolerance.
- **FloodA5 integration:** record it as a reference consumer in the docs (the anchor and vertical-datum checks it relies on). Add a regression test that the anchor and ellipsoidal heights stay within the tolerances FloodA5 measured.

### H. Street-level realism (added 23 December 2026; ADR 0109)
Approved by the owner on hub #41 (P2-29 on #23). A third agent, `procgen`, runs it in parallel with the rest of Phase 2 and M12 (CLAUDE.md, "Agents in parallel").

**Aim:** make the products look real from eye height (1.7 m) to about 50 m, using what LiDAR, imagery and OpenStreetMap don't give: ground textures, street furniture, lamp posts and procedural facade detail.

**Starting point:** the M12 agent's assessment (hub #32 part 4, 21 December 2026, from the code at 0.35.0 and the Porirua builds):
- The finest terrain texture is 12.5 cm per pixel. It is generated from blurred colour evidence and noise (ADR 0033), so it is blurry within 20 m.
- The finest noise octaves (0.12–0.15 m) are at or below one texel, and alias into speckle.
- The glTF writer supports base-colour textures only: no normal map, no occlusion texture and no second UV set.
- Nothing has a contact shadow, so buildings and trees look pasted on.
- Streets have no furniture and no kerb; the road is a drape 4 cm above the terrain.
- Water is flat vertex colour.
- No LiDAR survey used so far has a pole or wire class. Intensity and return counts are never read.

**H1, the ground** (one PR per step):
1. ADR 0109, this section, and the evidence harness: `scripts/evaluate/street_views.py` renders fixed ground-level views at Porirua, Christchurch and Kaiapoi, each at 1.7 m and 20 m eye height, with the viewer's fixed sun. The "before" set is in `docs/evidence/street-realism/`.
2. glTF writer: normal and occlusion textures and a second UV set (or `KHR_texture_transform`), with tests. No visual change.
3. Ground detail textures by material class: tiling 1–2 m textures, CC0 (Ambient CG, Poly Haven) or generated. The noise octaves below one texel are dropped.
4. Normal maps: generated first, CC0 later.
5. Ambient occlusion baked into the ground texture: contact shadows at walls, kerbs and under trees.

**H1 as built (ADR 0110):** steps 3 to 5 changed after measuring.
- **Step 5 came first** (0.60.0): contact shadows baked into the ground texture, behind `ground.contact_shadow`.
- **Steps 3 and 4 became one** (P2-30): grain baked into the per-tile ground texture would grow a product by 33–63%, and the noise octaves below one texel were already skipped. So the grain is a small generated normal map that repeats, on terrain written lit (`ground.detail`) and on paved roads with a grey speckle (`road.detail`). No downloaded texture is used.
- **All three are style options that no style file sets.** The H1 review decides whether any becomes a default.

**H1 exit:**
- before and after screenshots from the fixed viewpoints;
- validator 0 errors, and the viewer suite green;
- product size and frame time within the opt-in budget (ADR 0120: 25% with every option on; it replaces the first rule, 5% and 10%);
- every asset CC0 or generated, and recorded in `docs/licences.md`;
- a style switch that turns it off.

No change to the output contract (plan §5.4–5.6) is expected. If one is needed, it goes to the owner as a P2 item before merging.

**H2:** street furniture (a new `furniture/` stage, instanced as the trees are: lamps, shelters, benches, bollards, signs; from OpenStreetMap and Overture where mapped, and by rule elsewhere) and kerbs and footpaths as geometry.

**H3:** the water surface (a normal map and a view-angle tint), then facade detail, which builds on the M12 agent's building scan and catalogue (#10, #19).

**Not in H:** vegetation, seasons, regions and profiles, and the Amazon sites (the Phase 2 agent); the EDDIE plugin and the catalogue (the M12 agent).

### I. Regional building styles (added 23 December 2026; ADR 0114)
Approved by the owner on hub #41 (P2-35 on #23). A fourth agent, `styles`, runs it in parallel with the rest of Phase 2, M12 and workstream H (CLAUDE.md, "Agents in parallel").

**Aim:** make buildings look like the place. Buildings are reconstructed from data, so a style is the look applied to them: roof and wall materials and colours, window and door patterns, proportions, and, where there is no LiDAR, typical heights, roof forms and template buildings.

**Starting point:** eight style files whose measured part is the roof fallback palette; five facade groups and four generated wall patterns shared by every region (ADR 0029); the M12 agent's building scan (the [3D building reference](reference/3d-buildings.md)).

**I1, the survey and the policy** (documentation only):
1. ADR 0114, this section and the CLAUDE.md rows for the fourth agent.
2. The survey method and the ten pilot countries (NZL, AUS, USA, CAN, CHE, LUX, DEU, GBR, ESP, BRA) in `docs/reference/building-styles/`: one page per country, sub-national regions, and per region and building class the roof forms, materials, colours, windows, storeys, footprints and era, with `regions.csv`, `classes.csv` and `sources.csv`.
3. The landmark policy, `docs/reference/landmark-policy.md`. No landmark replacement stage is built before the owner has accepted it.

**I2, style packs:**
1. The pack format, agreed with the Phase 2 agent (style schema) and `procgen` (facade rendering), in its own ADR.
2. The building gallery: every class per region on a grid, with a region switch and a 1.8 m figure.
3. One full New Zealand pack, shown in the gallery. Then the other pilot countries.

**Rules:**
- Shipped assets are CC0, CC BY 4.0 or generated. Our own packs are CC BY 4.0. Credits go in `docs/licences.md`.
- Photographs are reference only: the survey records each URL and licence and copies none.
- Packs and templates are off by default (ADR 0079). The owner looks at the gallery before any merge that changes products.
- A change to the output contract (plan §5.4–5.6) goes to the owner as a P2 item before merging.

**I1 exit:** the three documentation PRs merged; every survey row names its evidence and confidence; the tables pass their format test.

**I2 exit:** the format ADR accepted by both agents; gallery screenshots posted; the New Zealand pack built on one NZ site with the validator at 0 errors and the viewer suite green; default products unchanged (fixture fingerprints equal with no pack named).

**Not in I:** facade rendering code (`procgen`); vegetation (the Phase 2 and M12 agents); the core of the style schema (the Phase 2 agent); the EDDIE plugin (the M12 agent).

### Continuing milestones
- **M12 EDDIE plugin:** unchanged. Starts when you have an instance (issue 2).
- **M13 coastal bathymetry site:** unchanged. A natural pair with FloodA5 (water depth).
- **M14 international fallback:** now well informed by section 4. D4 and F3 make a running start on it.
- **LLM profile drafting:** after C and E have settled the schema; not in Phase 2.
- **Instanced detail trees (ADR 0082, accepted 20 December 2026):** the phase 0 spike passed its go/no-go, including about 70 fps on an RTX 5070. Phase 1 follows the owner's decisions:
  - one shared, versioned tree library with a `bundle` option;
  - EZ-Tree with the pine retuned;
  - open, licence-checked NZ leaf and bark textures;
  - per-tree tint from the style palette;
  - variants chosen by crown shape;
  - a triangle budget per detail tile.

  It runs alongside step 5.
- **Install generalisation (owner, hub #32, 21 December 2026):** make the repository easier to install on other machines. The owner's independent install on his own laptop (by his own agent) produced suggestions; he will supply the list. To be picked up later.
- **Own flown data (deferred; owner, hub #6, 20 December 2026):** bring in user-flown data (drone LiDAR, photogrammetry, local surveys) once the full pipeline is complete, probably January or later. It needs a plan and a test dataset first (the owner can likely get LiDAR test data). Scope (open3d-geo's option A):
  - an `add-data <files>` tool that reads the headers, detects role, CRS and datum, and writes the source descriptor and profile;
  - reprojection of local point clouds and rasters, including ellipsoidal to orthometric heights;
  - SMRF ground classification when class 2 is missing;
  - a DEM from the LiDAR ground;
  - thinning of dense clouds;
  - a priority mosaic: own data inside its footprint, national data around it;
  - a surface-only mode for photogrammetry;
  - user data treated as "own, not redistributed" by default.

## 6. Suggested sequence and checkpoints

| Step | Content | Days | Checkpoint |
|---|---|---|---|
| 0 | G housekeeping; your decisions on ADR 0053 and PR 10 | 1–2 | — |
| 1 | **A1** CityJSON phase 1 (independent of the rest; can run in parallel with step 2 on a separate branch) | 7–8 | **P2-R1:** city model review (Kaiapoi, Auckland, Luxembourg in ninja/3DCityDB) |
| 2 | **B1–B3** context layer + global evidence + CityStack spike | 6–8 | **P2-R2:** context maps for 5 sites, reviewed as GIS layers |
| 3 | **F1** `us` region + Tucson (built with today's styles first, as a baseline) | 5–6 | Tucson baseline viewpoints |
| 4 | **C1–C4 + D1–D3** context-conditioned buildings and vegetation, including arid archetypes | 15–19 | — |
| 5 | **E1–E3** calibration v2 and evaluation across NZ, CH, LU and Tucson | 5–7 | **P2-R3:** before/after per context, per site |
| 6 | **F2** Utqiaġvik; **D4/F3** fallback comparison | 4–7 | **P2-R4:** climate-zone review (arid + polar) |
| 7 | **A2** CityJSON phase 2, incl. vegetation and transport with context attributes | 7.5–8.5 | Release (MINOR) |

**Total:** about 50–65 agent days. Steps 1 and 2 can overlap. At the recent pace, with usage limits and review waits included, plan on roughly **8–12 calendar weeks**. M12 can slot in whenever the EDDIE instance arrives; it is independent of all of this.

If time is short, the **minimum valuable Phase 2** is steps 0–2, then C1, D1, E1 and F1 (about 25–30 days). That gives context-conditioned styles, honest evaluation, a CityJSON product and an arid site.

## 7. Decisions for you

1. **ADR 0053:** accept decisions 1–5 and invalid-LoD2.2 option (a) with a validity flag? Add Luxembourg and per-building colours to phase 1?
2. **PR 10:** merge the road-roughness change (0.2.0)?
3. **Test sites:** Tucson (arid) and Utqiaġvik (polar) as recommended, or the Spanish or Norwegian alternatives?
4. **Global datasets:** approve adding WorldCover, CGLS forest type, Köppen–Geiger, LCZ (after its licence check) and LCDB (NZ) as locked sources. Note that ODbL and CC BY credits grow in `ATTRIBUTION.md`.
5. **Building registers:** use Swiss GWR now; add Catastro or a US assessor only if those sites are chosen.
6. **Sequence:** is the order in section 6 right, or should a climate site come before the context work (a quicker visible result, but styled with today's generic profile)?
7. **Products to Zenodo:** now or at the end of Phase 2? This affects where the CityJSON Extension schema URL points.

## 8. Risks

| Risk | Mitigation |
|---|---|
| Global layers (10–300 m) are too coarse for 100 m cells | Use them as priors with confidence; LiDAR and local land use stay authoritative; report missing strata. |
| Licence terms of some datasets unclear ([verify] items) | Each source passes the existing licence check before it enters a lock; nothing ships without attribution. |
| Context labels look plausible but are wrong | Mixtures with confidence, GIS-inspectable outputs, spatially blocked evaluation, and review checkpoints P2-R2 and P2-R3. |
| Style schema 2.x breaks existing profiles | Optional blocks, fallback to current behaviour, schema-migration tests on all six sites. |
| New region profiles expose NZ assumptions (as Zurich did) | Expected: budget is included in F1. The `us` profile is shared by both F sites. |
| CityGML XML size for large AOIs | Per-tile files (ADR 0053), with XML opt-in. |
| roofer LoD2.2 invalid solids (up to 4%) | Flagged in the city model; LoD1.2 alongside; an upstream issue with examples. |

## Sources (new datasets and sites)
- Meta/WRI Canopy Height v2: <https://registry.opendata.aws/dataforgood-fb-forestsv2/>; method <https://arxiv.org/abs/2603.06382>
- Global LCZ map (Demuzere et al. 2022): <https://essd.copernicus.org/articles/14/3835/2022/>; data <https://doi.org/10.5281/zenodo.6364594>
- Pima County 3DEP LiDAR on OpenTopography: <https://opentopography.org/news/pag>
- USGS 3DEP products (free, no use restrictions): <https://www.usgs.gov/core-science-systems/ngp/3dep/about-3dep-products-services>
- Utqiaġvik LiDAR: USGS North Slope QL1 <https://www.fisheries.noaa.gov/inport/item/80371>; DGGS 2019 <https://www.fisheries.noaa.gov/inport/item/67945>
- PNOA-LiDAR third coverage: <https://pnoa.ign.es/resources/archivos/pdf/Procesado_distribucion_nubes_puntos_proyecto_PNOA-LiDAR.pdf>
- Kartverket elevation data (Norway): <https://data.norge.no/en/datasets/8c62e33e-76ba-3c00-9db6-3a10e44135bc>; national 1 m DEM CC BY 4.0 <https://object.cloud.sdsc.edu/v1/AUTH_opentopography/www/metadata/NO_1mDEM_metadata.pdf>
- Svalbard DTM 5 (NPI, CC BY 4.0): <https://data.norge.no/en/datasets/4d62e5e6-f44a-4cb7-ad19-204398f528ad/svalbard-dtm-5>
- The other datasets in section 4 are standard products whose licences I know from before; they are marked [verify] where the version or licence needs checking at the source.
