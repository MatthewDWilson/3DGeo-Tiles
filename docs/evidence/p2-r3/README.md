# P2-R3 evidence: before and after per context, per site

Phase 2 step 5 checkpoint (`docs/PHASE2-PLAN.md` §6). For each site, the generic `default` style ("before") and the site's regional style ("after") were built from the same code (0.21.0) and the same source lock, then compared three ways:

- **E1, colour** ([ADR 0083](../../decisions/0083-calibration-v2-blocked-holdouts.md)): held-out median CIEDE2000 between each palette and the orthophoto, on spatial blocks never used for fitting, with 95% block-bootstrap intervals.
  - **Columns:** the default palette, the regional style's palette, a palette refitted to the whole site, and one refitted to each context alone.
  - **Caveat:** E1 measures agreement with the *imagery*. The default palettes are made for the viewer's lighting (darker), so their large ΔE is expected and is not what a viewer sees. Roof palettes only colour roofs whose colour was not observed.
- **E2, structure** ([ADR 0084](../../decisions/0084-structural-distributions-by-context.md)): context against generic distributions of building footprint and height and tree size, compared with held-out blocks. Verdicts carry block-bootstrap intervals.
- **E3, renders** ([ADR 0085](../../decisions/0085-render-comparisons-per-context.md)): the same cameras and fixed sun for both products. One contact sheet per context (left: default, right: regional); variants and fallbacks per context; product size and build time.

Builds ran on the development workstation, one at a time under the heavy-job lock. Build times are the sum of stage times (`qa/stages.json`) and include stages reused from earlier runs, so they are indicative only.

## Headline

| Site | Regional style | E1 roof ΔE: default / regional / refit | E1 tree ΔE: default / regional / refit | E2 verdicts (context closer / no clear difference / generic closer / too sparse) | Size, default → regional |
|---|---|---|---|---|---|
| Kaiapoi (NZ) | canterbury@0.14.0 | 40.1 / 7.2 / 5.7 | 19.7 / 4.1 / 4.1 | 1 / 21 / 0 / 5 | 108.0 → 99.0 MB |
| Christchurch (NZ) | canterbury@0.14.0 | 35.9 / 7.9 / 6.3 | 10.1 / **15.7** / 4.7 | 14 / 16 / 0 / 5 | 460.9 → 426.0 MB |
| Zurich (CH) | switzerland@0.4.0 | 17.2 / 4.5 / 4.5 | 23.8 / 23.8 / 4.1 | 3 / 18 / 0 / 5 | 207.1 → 207.1 MB |
| Luxembourg (LU) | luxembourg@0.1.1 | 37.6 / 4.1 / 4.3 | 13.6 / 4.8 / 4.6 | 6 / 14 / 0 / 5 | 267.8 → 259.3 MB |
| Tucson (US) | sonoran@0.1.0 | 47.6 / 4.4 / 4.7 | 15.8 / 4.6 / 4.5 | 5 / 20 / 0 / 5 | 133.2 → 132.1 MB |

## Findings
1. **No context is worse than generic anywhere** (E2): 29 "context closer", 89 "no clear difference", 0 "generic closer". The sparse contexts fall back to the generic model, as designed.
   - **Christchurch** is where context helps most: building footprint and height in four contexts, and tree size in gardens and on streets.
2. **Measured colours match the imagery but render too grey** (E1 against E3). Canterbury's crown palette is close to the orthophoto in Kaiapoi (4.1) but renders grey-blue in both NZ sites, because the viewer lights a colour that was already sunlit.
   - In Christchurch it is also farther from the imagery than the default (15.7 against 10.1). Canterbury's colours were measured over the Kaiapoi AOI only (ADR 0027), and Christchurch's imagery differs from Kaiapoi's.
   - Refitting per site brings every site to 4–5. **Recommendation:** convert measured colours to the viewer's lighting (an albedo correction) before they are used in styles.
3. **Zurich's style keeps the default crown palette** (23.8 against a refit of 4.1). The Switzerland style changes facades (lighter sandstone and beige; see the sheet) but not trees.
4. **Luxembourg:** 96% of buildings (5,235 of 5,455) are the official LoD2 models, used as given. They carry no style choices and show as `unknown` / "style not applied". Only the 220 reconstructed buildings take the style.
   - The default render also shows black streaks on the Pétrusse valley cliffs: the default style's woodland `canopy_shade` (0.8) darkens the ground under woodland, which shows on steep slopes. The Luxembourg style does not set it.
5. **Fallbacks come from the evidence, not the style:** the same in both products of each site. The exception is a few geometry fallbacks (Tucson 91 → 95 in open low-rise) that move because roofer is not run-to-run reproducible (ADR 0016); the buildings stage reruns for each style.
6. **Feature IDs across styles:** every source-derived feature (buildings, trees, roads, water) keeps its ID. Only the procedural fences and hedges (`barrier:rule:*`) differ, because the style generates them (for example Christchurch: 3,085 only under default, 3,205 only under Canterbury).
7. **Stage reuse after a style change (review criterion 3): not met.** The style enters the fingerprints of every stage except `prepare`, `features` and (except in Luxembourg) `terrain`. A style change therefore reruns roofer: Christchurch took 22.7 min with the default style, against 4.7 min for Canterbury from cache. Proposed fix: keep the style out of the geometry stages' fingerprints.

## Contact sheets (one per site; all sheets are in the run directories)
![Kaiapoi shelterbelt](kaiapoi-tree-shelterbelt.jpg)
![Christchurch compact mid-rise](christchurch-building-compact_midrise.jpg)
![Zurich compact mid-rise](zurich-building-compact_midrise.jpg)
![Luxembourg park](luxembourg-tree-park.jpg)
![Tucson street trees](tucson-tree-street_tree.jpg)

## Per-site tables
### Kaiapoi (NZ)

- **default:** `b52c8d955cd9df8f`, style `default@1.16.0`, 108.0 MB, build 404 s
- **canterbury:** `5a6f6a0c50886edf`, style `canterbury@0.14.0`, 99.0 MB, build 406 s

**E1 Roof colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | canterbury | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 936 (62) | 40.1 [38.8, 41.5] | 7.2 [6.8, 7.8] | 5.7 [5.4, 5.9] | – |
| open_lowrise | 792 (31) | 40.4 [39.1, 42.2] | 7.4 [6.9, 8.0] | 5.7 [5.2, 5.9] | 5.7 [5.4, 6.0] |
| sparse_built | 50 (6) | 37.8 [22.7, 47.0] | 5.8 [4.1, 14.8] | 4.8 [2.9, 8.4] | 6.7 [5.6, 11.3] |
| unknown (pools agricultural, compact_lowrise, green_open, large_lowrise) | 94 (25) | 39.1 [34.5, 41.6] | 6.6 [6.1, 8.5] | 5.8 [4.4, 6.6] | – |

**E1 Tree crown colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | canterbury | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 970 (44) | 19.7 [19.1, 20.2] | 4.1 [3.9, 4.6] | 4.1 [3.9, 4.5] | – |
| green_open | 145 (6) | 19.7 [16.4, 21.8] | 4.7 [4.2, 6.6] | 4.6 [4.0, 7.1] | 4.4 [4.0, 5.9] |
| open_lowrise | 561 (25) | 19.9 [19.4, 20.5] | 4.1 [3.8, 4.3] | 4.1 [3.8, 4.3] | 3.9 [3.7, 4.2] |
| sparse_built | 217 (7) | 18.8 [18.2, 23.0] | 3.7 [3.6, 6.5] | 3.8 [3.7, 6.5] | 4.2 [3.7, 8.9] |
| unknown (pools agricultural, compact_lowrise, paved_open, scrub_bare, woodland) | 47 (6) | 20.3 [15.0, 26.7] | 4.9 [3.8, 5.5] | 4.5 [4.0, 6.8] | – |

**E2 structure by context (held-out blocks):**

| Attribute | Context closer | Generic closer | No clear difference | Too sparse (pooled to unknown) |
|---|---|---|---|---|
| building.footprint_area | – | – | open_lowrise, sparse_built | agricultural, compact_lowrise, green_open, large_lowrise, woodland (generic only) |
| building.height | – | – | open_lowrise, sparse_built | agricultural, compact_lowrise, green_open, large_lowrise, woodland (generic only) |
| tree.crown_radius | – | – | garden, other, park, riparian, shelterbelt, street_tree | wetland, woodland (generic only) |
| tree.height | – | – | garden, other, park, riparian, shelterbelt, street_tree | wetland, woodland (generic only) |
| tree.height_to_crown_width | riparian | – | garden, other, park, shelterbelt, street_tree | wetland, woodland (generic only) |

**E3 variants and fallbacks (default → regional):**

| Kind | Context | Features | Distinct variants (before → after) | Fallbacks (before → after) |
|---|---|---|---|---|
| building | agricultural | 18 | archetype 3→3, facade_group 1→2, facade_variant 5→5, roof_pattern 4→3 | geometry_fallback 3→3, roof_colour_not_observed 1→1 |
| building | compact_lowrise | 44 | archetype 5→5, facade_group 1→3, facade_variant 5→5, roof_pattern 4→4 | none |
| building | green_open | 24 | archetype 4→4, facade_group 2→3, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 11→11 |
| building | large_lowrise | 5 | archetype 3→3, facade_group 1→3, facade_variant 2→4, roof_pattern 4→2 | none |
| building | open_lowrise | 4338 | archetype 10→10, facade_group 3→4, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 1→1, geometry_fallback 216→216, roof_colour_not_observed 7→7 |
| building | sparse_built | 212 | archetype 5→5, facade_group 1→4, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 20→19 |
| building | woodland | 1 | archetype 1→1, facade_group 1→1, facade_variant 1→1, roof_pattern 1→1 | geometry_fallback 1→1 |
| tree | garden | 8840 | archetype 3→3, detail 2→2 | none |
| tree | other | 1339 | archetype 3→3, detail 2→2 | catch_all_context 1339→1339 |
| tree | park | 1517 | archetype 3→3, detail 2→2 | none |
| tree | riparian | 2054 | archetype 3→3, detail 2→2 | none |
| tree | shelterbelt | 343 | archetype 3→2, detail 2→2 | none |
| tree | street_tree | 1620 | archetype 3→3, detail 2→2 | none |
| tree | wetland | 2 | archetype 1→2, detail 1→1 | none |
| tree | woodland | 1046 | archetype 3→3, detail 2→2 | none |

### Christchurch (NZ)

- **default:** `c2795d82615f7da7`, style `default@1.16.0`, 460.9 MB, build 2847 s
- **canterbury:** `0cc9c07b02eba384`, style `canterbury@0.14.0`, 426.0 MB, build 2021 s

**E1 Roof colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | canterbury | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 1241 (332) | 35.9 [33.7, 37.9] | 7.9 [7.6, 8.4] | 6.3 [6.1, 6.6] | – |
| compact_lowrise | 158 (41) | 45.4 [43.6, 46.6] | 6.0 [5.4, 6.7] | 5.0 [4.2, 5.7] | 2.6 [2.4, 3.3] |
| compact_midrise | 49 (19) | 43.8 [34.7, 47.3] | 6.7 [6.0, 7.3] | 4.8 [4.2, 6.4] | 3.6 [2.8, 4.6] |
| large_lowrise | 55 (29) | 48.9 [43.7, 52.9] | 6.0 [5.4, 6.7] | 5.4 [4.6, 6.2] | 2.6 [2.3, 3.2] |
| open_lowrise | 872 (198) | 31.1 [28.6, 34.3] | 8.8 [8.2, 9.1] | 6.7 [6.5, 7.0] | 6.8 [6.5, 7.1] |
| unknown (pools green_open, open_midrise, sparse_built) | 107 (45) | 26.9 [23.1, 35.2] | 9.1 [8.2, 10.0] | 6.7 [6.0, 7.7] | – |

**E1 Tree crown colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | canterbury | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 983 (243) | 10.1 [9.0, 10.6] | 15.7 [15.2, 16.4] | 4.7 [4.4, 5.3] | – |
| open_lowrise | 606 (169) | 9.1 [8.5, 10.1] | 16.2 [15.9, 16.8] | 5.1 [4.8, 5.4] | 4.8 [4.6, 5.0] |
| sparse_built | 227 (6) | 11.3 [8.9, 19.3] | 14.4 [12.3, 15.2] | 4.1 [4.0, 5.6] | 4.3 [3.9, 6.0] |
| unknown (pools agricultural, compact_lowrise, compact_midrise, green_open, large_lowrise, open_midrise, paved_open) | 88 (59) | 15.5 [9.5, 18.7] | 13.6 [9.5, 15.9] | 5.8 [4.9, 7.1] | – |
| woodland | 62 (9) | 10.3 [5.8, 10.9] | 16.1 [15.4, 18.5] | 3.4 [3.3, 4.3] | – |

**E2 structure by context (held-out blocks):**

| Attribute | Context closer | Generic closer | No clear difference | Too sparse (pooled to unknown) |
|---|---|---|---|---|
| building.footprint_area | compact_lowrise, compact_midrise, large_lowrise, open_lowrise | – | open_midrise, sparse_built | green_open, paved_open, woodland (generic only) |
| building.height | compact_lowrise, compact_midrise, large_lowrise, open_lowrise | – | open_midrise, sparse_built | green_open, paved_open, woodland (generic only) |
| tree.crown_radius | garden, street_tree | – | other, park, riparian, woodland | shelterbelt (generic only) |
| tree.height | garden, street_tree | – | other, park, riparian, woodland | shelterbelt (generic only) |
| tree.height_to_crown_width | garden, street_tree | – | other, park, riparian, woodland | shelterbelt (generic only) |

**E3 variants and fallbacks (default → regional):**

| Kind | Context | Features | Distinct variants (before → after) | Fallbacks (before → after) |
|---|---|---|---|---|
| building | compact_lowrise | 1801 | archetype 10→10, facade_group 5→5, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 2→2, geometry_fallback 53→53, roof_colour_not_observed 6→6 |
| building | compact_midrise | 241 | archetype 9→9, facade_group 3→4, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 1→1, geometry_fallback 26→24, roof_colour_not_observed 33→33 |
| building | green_open | 19 | archetype 3→3, facade_group 3→3, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 15→15, geometry_fallback 1→1 |
| building | large_lowrise | 136 | archetype 8→8, facade_group 4→4, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 2→2, geometry_fallback 4→4 |
| building | open_lowrise | 19458 | archetype 10→10, facade_group 5→5, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 3→3, geometry_fallback 1031→1034, roof_colour_not_observed 182→182 |
| building | open_midrise | 213 | archetype 9→9, facade_group 4→4, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 15→16, roof_colour_not_observed 24→24 |
| building | paved_open | 6 | archetype 3→3, facade_group 2→3, facade_variant 2→3, roof_pattern 1→3 | geometry_fallback 1→1, roof_colour_not_observed 1→1 |
| building | sparse_built | 321 | archetype 9→9, facade_group 3→4, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 27→26, roof_colour_not_observed 8→8 |
| building | woodland | 14 | archetype 5→5, facade_group 2→3, facade_variant 4→5, roof_pattern 4→3 | archetype_without_evidence 1→1, geometry_fallback 2→2 |
| tree | garden | 40631 | archetype 3→3, detail 2→2 | none |
| tree | other | 380 | archetype 3→3, detail 2→2 | catch_all_context 380→380 |
| tree | park | 9410 | archetype 3→3, detail 2→2 | none |
| tree | riparian | 4607 | archetype 3→3, detail 2→2 | none |
| tree | shelterbelt | 38 | archetype 3→2, detail 2→2 | none |
| tree | street_tree | 12101 | archetype 3→3, detail 2→2 | none |
| tree | woodland | 834 | archetype 3→3, detail 2→2 | none |

### Zurich (CH)

- **default:** `a7ca238236d8c8d3`, style `default@1.16.0`, 207.1 MB, build 1460 s
- **switzerland:** `6b2faef0716767a3`, style `switzerland@0.4.0`, 207.1 MB, build 1432 s

**E1 Roof colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | switzerland | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 1176 (247) | 17.2 [16.5, 18.3] | 4.5 [4.3, 4.8] | 4.5 [4.3, 4.6] | – |
| compact_midrise | 686 (121) | 17.1 [16.2, 18.7] | 4.4 [4.1, 4.7] | 4.3 [4.1, 4.6] | 4.7 [4.3, 5.1] |
| open_midrise | 339 (78) | 18.2 [16.8, 19.0] | 4.7 [4.3, 5.1] | 4.7 [4.3, 5.2] | 5.3 [4.9, 5.6] |
| unknown (pools compact_highrise, compact_lowrise, green_open, large_lowrise, open_lowrise, sparse_built, water, woodland) | 151 (48) | 17.0 [14.5, 20.1] | 5.0 [4.3, 5.5] | 5.0 [4.3, 5.7] | – |

**E1 Tree crown colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | switzerland | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 896 (172) | 23.8 [23.4, 24.2] | 23.8 [23.4, 24.2] | 4.1 [4.0, 4.3] | – |
| compact_midrise | 211 (53) | 24.6 [24.2, 25.4] | 24.6 [24.2, 25.4] | 4.3 [4.0, 4.7] | 4.0 [3.7, 4.4] |
| open_midrise | 508 (75) | 23.3 [22.5, 23.7] | 23.3 [22.5, 23.7] | 4.2 [4.0, 4.4] | 4.1 [3.9, 4.2] |
| sparse_built | 44 (6) | 23.4 [22.3, 27.5] | 23.4 [22.3, 27.5] | 3.3 [2.6, 3.5] | – |
| unknown (pools compact_highrise, compact_lowrise, green_open, large_lowrise, open_lowrise, paved_open, scrub_bare) | 46 (22) | 25.1 [23.4, 26.7] | 25.1 [23.4, 26.7] | 3.7 [3.4, 4.8] | – |
| water | 52 (9) | 24.5 [24.0, 25.9] | 24.5 [24.0, 25.9] | 4.0 [3.6, 5.9] | – |
| woodland | 35 (7) | 22.2 [20.0, 26.4] | 22.2 [20.0, 26.4] | 4.4 [3.2, 5.8] | – |

**E2 structure by context (held-out blocks):**

| Attribute | Context closer | Generic closer | No clear difference | Too sparse (pooled to unknown) |
|---|---|---|---|---|
| building.footprint_area | – | – | compact_lowrise, compact_midrise, open_midrise | compact_highrise, green_open, large_lowrise, paved_open, sparse_built, water, woodland (generic only) |
| building.height | – | – | – | compact_highrise, compact_lowrise, green_open, open_lowrise, sparse_built, water, woodland (generic only) |
| tree.crown_radius | park | – | garden, other, riparian, street_tree, woodland | – |
| tree.height | riparian | – | garden, other, park, street_tree, woodland | – |
| tree.height_to_crown_width | street_tree | – | garden, other, park, riparian, woodland | – |

**E3 variants and fallbacks (default → regional):**

| Kind | Context | Features | Distinct variants (before → after) | Fallbacks (before → after) |
|---|---|---|---|---|
| building | compact_highrise | 31 | archetype 8→8, facade_group 1→4, facade_variant 5→4, roof_pattern 2→1 | archetype_without_evidence 1→1, geometry_fallback 1→1, roof_colour_not_observed 2→2 |
| building | compact_lowrise | 74 | archetype 8→8, facade_group 1→4, facade_variant 5→5, roof_pattern 2→2 | geometry_fallback 1→1, roof_colour_not_observed 6→6 |
| building | compact_midrise | 2911 | archetype 10→10, facade_group 3→4, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 23→23, roof_colour_not_observed 66→66 |
| building | green_open | 1 | archetype 1→1, facade_group 1→1, facade_variant 1→1, roof_pattern 1→1 | none |
| building | large_lowrise | 6 | archetype 4→4, facade_group 1→3, facade_variant 4→2 | none |
| building | open_lowrise | 55 | archetype 7→7, facade_group 1→4, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 1→1, roof_colour_not_observed 1→1 |
| building | open_midrise | 1962 | archetype 10→10, facade_group 3→4, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 23→23, roof_colour_not_observed 28→28 |
| building | paved_open | 4 | archetype 3→3, facade_group 1→2, facade_variant 4→2 | archetype_without_evidence 1→1 |
| building | sparse_built | 29 | archetype 5→5, facade_group 1→3, facade_variant 4→5, roof_pattern 1→2 | geometry_fallback 3→3, roof_colour_not_observed 1→1 |
| building | unknown | 8 | archetype 2→2, facade_group 1→1, facade_variant 3→4 | archetype_without_evidence 4→4, catch_all_context 8→8, roof_colour_not_observed 2→2 |
| building | water | 22 | archetype 5→5, facade_group 2→2, facade_variant 5→5, roof_pattern 1→1 | archetype_without_evidence 10→10, geometry_fallback 1→1, roof_colour_not_observed 2→2 |
| building | woodland | 18 | archetype 8→8, facade_group 1→4, facade_variant 5→4, roof_pattern 2→2 | archetype_without_evidence 5→5, geometry_fallback 4→4, roof_colour_not_observed 3→3 |
| tree | garden | 7192 | archetype 3→3, detail 2→2 | none |
| tree | other | 246 | archetype 3→3, detail 2→2 | catch_all_context 246→246 |
| tree | park | 1110 | archetype 3→3, detail 2→2 | none |
| tree | riparian | 1215 | archetype 3→3, detail 2→2 | none |
| tree | street_tree | 4410 | archetype 3→3, detail 2→2 | none |
| tree | woodland | 426 | archetype 3→3, detail 2→2 | none |

### Luxembourg (LU)

- **default:** `c8db80cca37f6b21`, style `default@1.16.0`, 267.8 MB, build 3205 s
- **luxembourg:** `20b32f49eaaf8d35`, style `luxembourg@0.1.1`, 259.3 MB, build 3114 s

**E1 Roof colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | luxembourg | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 919 (129) | 37.6 [35.4, 39.4] | 4.1 [4.0, 4.3] | 4.3 [4.2, 4.5] | – |
| compact_midrise | 375 (44) | 40.8 [38.6, 42.8] | 4.0 [3.8, 4.4] | 4.2 [4.0, 4.4] | 4.2 [4.0, 4.4] |
| open_lowrise | 30 (6) | 43.6 [38.7, 49.6] | 4.1 [2.1, 4.9] | 3.9 [2.6, 4.3] | 4.6 [4.1, 5.1] |
| open_midrise | 372 (49) | 33.2 [32.0, 35.4] | 4.1 [3.9, 4.4] | 4.5 [4.3, 4.7] | 4.8 [4.5, 5.2] |
| unknown (pools compact_highrise, compact_lowrise, green_open, large_lowrise, sparse_built) | 81 (21) | 34.2 [32.4, 40.6] | 4.4 [3.8, 4.6] | 4.6 [4.0, 5.0] | – |
| woodland | 61 (9) | 38.0 [33.7, 40.7] | 4.4 [4.2, 5.9] | 4.5 [3.9, 4.9] | 5.5 [4.9, 7.1] |

**E1 Tree crown colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | luxembourg | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 770 (105) | 13.6 [12.7, 14.7] | 4.8 [4.5, 5.1] | 4.6 [4.4, 4.9] | – |
| compact_midrise | 99 (32) | 16.3 [15.6, 18.2] | 5.0 [4.5, 5.4] | 4.9 [4.4, 5.3] | 4.5 [4.4, 5.1] |
| open_midrise | 421 (43) | 12.9 [12.3, 14.4] | 4.6 [4.2, 5.1] | 4.4 [4.0, 4.9] | 4.3 [4.1, 4.6] |
| unknown (pools compact_highrise, green_open, open_lowrise, paved_open, scrub_bare, sparse_built) | 67 (19) | 14.7 [13.2, 18.2] | 5.0 [4.4, 5.8] | 4.8 [4.4, 5.7] | – |
| woodland | 183 (11) | 12.6 [11.9, 15.1] | 5.0 [4.4, 5.6] | 4.8 [4.4, 5.3] | 4.5 [4.1, 5.0] |

**E2 structure by context (held-out blocks):**

| Attribute | Context closer | Generic closer | No clear difference | Too sparse (pooled to unknown) |
|---|---|---|---|---|
| building.footprint_area | – | – | open_midrise | compact_highrise, compact_midrise, green_open, open_lowrise, paved_open, sparse_built, woodland (generic only) |
| building.height | – | – | open_midrise | compact_highrise, compact_midrise, green_open, open_lowrise, paved_open, sparse_built, woodland (generic only) |
| tree.crown_radius | garden, street_tree | – | other, park, riparian, woodland | shelterbelt, wetland (generic only) |
| tree.height | garden, other, street_tree | – | park, riparian, woodland | shelterbelt, wetland (generic only) |
| tree.height_to_crown_width | garden | – | other, park, riparian, street_tree, woodland | shelterbelt, wetland (generic only) |

**E3 variants and fallbacks (default → regional):**

| Kind | Context | Features | Distinct variants (before → after) | Fallbacks (before → after) |
|---|---|---|---|---|
| building | compact_highrise | 1 | archetype 1→1, facade_group 1→1, facade_variant 1→1, roof_pattern 1→1 | none |
| building | compact_midrise | 38 | archetype 5→5, facade_group 3→3, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 12→12, roof_colour_not_observed 8→8 |
| building | green_open | 4 | archetype 3→3, facade_group 1→1, facade_variant 3→3, roof_pattern 2→3 | archetype_without_evidence 2→2, geometry_fallback 1→1, roof_colour_not_observed 3→3 |
| building | open_lowrise | 19 | archetype 4→4, facade_group 2→2, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 2→2, roof_colour_not_observed 3→3 |
| building | open_midrise | 102 | archetype 9→9, facade_group 3→3, facade_variant 5→5, roof_pattern 4→4 | geometry_fallback 29→29, roof_colour_not_observed 16→16 |
| building | paved_open | 3 | archetype 1→1, facade_group 1→1, facade_variant 2→3, roof_pattern 3→3 | geometry_fallback 1→1, roof_colour_not_observed 2→2 |
| building | sparse_built | 16 | archetype 3→3, facade_group 1→1, facade_variant 3→5, roof_pattern 4→4 | geometry_fallback 4→4, roof_colour_not_observed 6→6 |
| building | unknown | 5235 |  | catch_all_context 5235→5235, style_not_applied 5235→5235 |
| building | woodland | 37 | archetype 7→7, facade_group 3→3, facade_variant 5→5, roof_pattern 4→4 | archetype_without_evidence 16→16, geometry_fallback 10→10, roof_colour_not_observed 9→9 |
| tree | garden | 6606 | archetype 3→3, detail 2→2 | none |
| tree | other | 242 | archetype 3→3, detail 2→2 | catch_all_context 242→242 |
| tree | park | 4874 | archetype 3→3, detail 2→2 | none |
| tree | riparian | 2075 | archetype 3→3, detail 2→2 | none |
| tree | shelterbelt | 12 | archetype 2→3, detail 2→2 | none |
| tree | street_tree | 2769 | archetype 3→3, detail 2→2 | none |
| tree | wetland | 11 | archetype 3→3, detail 2→2 | none |
| tree | woodland | 8719 | archetype 3→3, detail 2→2 | none |

### Tucson (US)

- **default:** `673f68a3adf27b5b`, style `default@1.16.0`, 133.2 MB, build 864 s
- **sonoran:** `dd96937ef2616c60`, style `sonoran@0.1.0`, 132.1 MB, build 849 s

**E1 Roof colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | sonoran | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 1009 (258) | 47.6 [45.2, 51.4] | 4.4 [4.0, 5.0] | 4.7 [4.1, 5.3] | – |
| compact_lowrise | 69 (16) | 59.2 [55.1, 61.6] | 2.9 [2.4, 4.3] | 3.0 [2.4, 4.5] | 2.8 [1.9, 3.8] |
| compact_midrise | 55 (15) | 53.5 [48.2, 60.7] | 3.9 [2.4, 6.1] | 4.2 [2.5, 6.6] | – |
| open_lowrise | 684 (155) | 44.7 [43.0, 46.8] | 4.6 [4.2, 5.3] | 5.2 [4.5, 5.5] | 5.0 [4.3, 5.5] |
| sparse_built | 76 (15) | 46.8 [43.9, 54.9] | 4.7 [3.5, 7.8] | 4.7 [3.4, 7.1] | 4.5 [3.9, 5.6] |
| unknown (pools compact_highrise, green_open, large_lowrise, open_midrise, paved_open, scrub_bare) | 125 (57) | 55.5 [45.9, 59.1] | 3.9 [2.8, 5.9] | 4.0 [2.8, 5.5] | – |

**E1 Tree crown colour, held-out median ΔE2000 [95% block-bootstrap CI]; lower is better:**

| Context | Held-out n (blocks) | Default | sonoran | Refitted (region) | Refitted (context) |
|---|---|---|---|---|---|
| **all** | 1023 (221) | 15.8 [14.6, 17.5] | 4.6 [4.3, 4.9] | 4.5 [4.4, 4.8] | – |
| compact_midrise | 87 (9) | 26.8 [22.8, 44.0] | 7.2 [6.9, 8.7] | 7.9 [7.0, 9.3] | – |
| large_lowrise | 44 (11) | 18.9 [14.8, 25.9] | 4.9 [4.0, 6.9] | 5.1 [4.1, 7.4] | 6.4 [5.4, 9.2] |
| open_lowrise | 422 (117) | 13.9 [13.1, 15.4] | 4.4 [4.2, 4.6] | 4.3 [4.1, 4.5] | 4.2 [4.0, 4.4] |
| open_midrise | 51 (9) | 21.8 [13.5, 29.3] | 4.5 [4.2, 5.2] | 4.6 [4.3, 5.2] | 4.9 [4.2, 5.4] |
| paved_open | 42 (26) | 23.0 [20.7, 24.9] | 6.5 [4.9, 7.6] | 6.5 [5.2, 7.7] | 5.8 [4.7, 7.3] |
| scrub_bare | 89 (6) | 14.5 [8.9, 21.7] | 4.5 [4.3, 7.0] | 4.5 [4.4, 7.4] | 4.6 [4.0, 6.4] |
| sparse_built | 194 (15) | 13.9 [12.1, 15.8] | 4.1 [3.7, 4.5] | 4.1 [3.7, 4.5] | 4.2 [3.7, 4.6] |
| unknown (pools compact_highrise, compact_lowrise, green_open, woodland) | 94 (28) | 20.6 [18.7, 25.4] | 5.4 [3.8, 6.1] | 5.5 [3.8, 6.2] | – |

**E2 structure by context (held-out blocks):**

| Attribute | Context closer | Generic closer | No clear difference | Too sparse (pooled to unknown) |
|---|---|---|---|---|
| building.footprint_area | compact_midrise, large_lowrise, open_lowrise | – | compact_lowrise, sparse_built | compact_highrise, green_open, open_midrise, paved_open, scrub_bare, woodland (generic only) |
| building.height | compact_midrise, open_lowrise | – | compact_lowrise, large_lowrise, sparse_built | compact_highrise, green_open, open_midrise, paved_open, scrub_bare, woodland (generic only) |
| tree.crown_radius | – | – | garden, other, park, riparian, street_tree | shelterbelt, woodland (generic only) |
| tree.height | – | – | garden, other, park, riparian, street_tree | shelterbelt, woodland (generic only) |
| tree.height_to_crown_width | – | – | garden, other, park, riparian, street_tree | shelterbelt, woodland (generic only) |

**E3 variants and fallbacks (default → regional):**

| Kind | Context | Features | Distinct variants (before → after) | Fallbacks (before → after) |
|---|---|---|---|---|
| building | compact_highrise | 6 | archetype 4→4, facade_group 3→3, facade_variant 3→3, roof_pattern 2→1 | roof_colour_not_observed 6→6 |
| building | compact_lowrise | 256 | archetype 9→9, facade_group 3→3, facade_variant 5→4, roof_pattern 4→4 | geometry_fallback 7→7, roof_colour_not_observed 8→8 |
| building | compact_midrise | 105 | archetype 9→9, facade_group 3→3, facade_variant 5→4, roof_pattern 4→4 | archetype_without_evidence 2→2, geometry_fallback 3→3, roof_colour_not_observed 22→22 |
| building | green_open | 5 | archetype 2→2, facade_group 1→1, facade_variant 4→2, roof_pattern 3→3 | archetype_without_evidence 3→3, geometry_fallback 2→2, roof_colour_not_observed 1→1 |
| building | large_lowrise | 79 | archetype 6→6, facade_group 4→4, facade_variant 5→4, roof_pattern 4→4 | archetype_without_evidence 2→2, geometry_fallback 4→4, roof_colour_not_observed 2→2 |
| building | open_lowrise | 3116 | archetype 9→9, facade_group 4→4, facade_variant 5→4, roof_pattern 4→4 | geometry_fallback 91→95, roof_colour_not_observed 32→32 |
| building | open_midrise | 80 | archetype 6→6, facade_group 3→3, facade_variant 5→4, roof_pattern 4→4 | geometry_fallback 4→4, roof_colour_not_observed 6→6 |
| building | paved_open | 2 | archetype 1→1, facade_group 1→1, facade_variant 2→2, roof_pattern 2→2 | geometry_fallback 2→2, roof_colour_not_observed 2→2 |
| building | scrub_bare | 33 | archetype 6→6, facade_group 2→2, facade_variant 5→4, roof_pattern 4→4 | archetype_without_evidence 1→1, geometry_fallback 1→1, roof_colour_not_observed 2→2 |
| building | sparse_built | 293 | archetype 9→9, facade_group 4→4, facade_variant 5→4, roof_pattern 4→4 | geometry_fallback 13→13, roof_colour_not_observed 1→1 |
| building | woodland | 1 | archetype 1→1, facade_group 1→1, facade_variant 1→1, roof_pattern 1→1 | geometry_fallback 1→1, roof_colour_not_observed 1→1 |
| tree | garden | 12471 | archetype 3→6, detail 2→2 | none |
| tree | other | 1495 | archetype 3→6, detail 2→2 | catch_all_context 1495→1495 |
| tree | park | 909 | archetype 3→6, detail 2→2 | none |
| tree | riparian | 1729 | archetype 3→6, detail 2→2 | none |
| tree | shelterbelt | 60 | archetype 3→4, detail 2→2 | none |
| tree | street_tree | 4315 | archetype 3→6, detail 2→2 | none |
| tree | woodland | 70 | archetype 3→5, detail 2→2 | none |

