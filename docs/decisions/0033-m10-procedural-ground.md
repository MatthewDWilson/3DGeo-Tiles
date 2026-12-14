# ADR 0033: Procedural ground texture; the orthophoto is colour evidence only

- **Status:** proposed. It changes the terrain texture (§6.4 step 5; the §5.4 format is unchanged: unlit, JPEG, same UVs) and adds two ODbL sources (§3), so the PR waits for the human's approval.
- **Date:** 2026-12-12
- **Context:** dev issue 31, item 3. The human wrote: "it would be better if the aerial image were not included in the terrain. It causes strange visual effects, like 'flat cars' or building layover. We should generate these textures instead, using the aerial image as evidence, alongside any available land classification from the OpenStreetMap data."

## Decisions

1. **Plan change (§6.4 step 5).** "Texture: crop the ortho mosaic to the cell" becomes "a procedural ground texture per cell, classified from OSM land use and land cover and coloured from the ortho mosaic as evidence (masked and blurred)". The tile layout, UVs, material and JPEG encoding are unchanged. `terrain.texture: ortho` in `config/pipeline.yml` restores the old texture, and the M5 alignment test uses it.
2. **Sources.** Two Overture base types join the profiles as optional sources (ODbL, attributed in the product's `ATTRIBUTION.md` through the terrain layer):
   - `overture.land_use` (`base/land_use`, role `land_use`): from OSM landuse, leisure and amenity areas;
   - `overture.land_cover` (`base/land`, role `land_cover`): from OSM natural areas such as wood, scrub, wetland, sand and shingle.

   The features stage writes their polygons to `land.parquet`. That file is an internal input of the terrain texture, not a published layer. Overture's `base/land_cover` (ESA WorldCover at 10 m) was considered and left out: it is coarser than the ortho evidence.
   - **Spike, release 2026-11-18.0, Kaiapoi bounding box:** 82 residential areas, 30 pitches, 29 parks, 26 grass areas, 17 playgrounds, 15 gardens, 10 industrial, 7 farmland, and others in `land_use`; 127 tree, 2 scrub, 1 wetland and 1 shingle record in `land`.
   - **Adding the sources to existing locks:** a new command, `3dgeo-tiles sources add <ids> --lock <lock>`, resolves and acquires new sources into an existing lock. The other entries are left as they are, and Overture is pinned to the lock's release.
3. **Materials.** The style's `ground.land` maps an OSM class, else its subtype, to one of nine materials: grass, pasture, garden, paved, bare, woodland, wetland, sand, gravel and water.
   - **Painting order:** polygons are painted in `ground.priority` order, so a park inside a residential area is grass. Water polygons from the water features are painted last.
   - **Unclassified pixels** are `auto`.
4. **Evidence.** The ortho is used only after removing what would show as flat artefacts.
   - **Masked:**
     - building footprints, grown by 1.5 m;
     - roads, grown 4 m about the centreline (the road meshes cover them anyway);
     - water;
     - everything above the ground in the nDSM (DSM minus DEM over 1.5 m, grown by 1 m): roofs and trees;
     - a layover band around structures over 15 m, 0.2 × their 95th-percentile height wide, at most 25 m;
     - shadows: pixels darker than 0.7 × their surroundings;
     - strongly blue pixels (pools, tarpaulins).
   - **Blur:** what remains is blurred with a normalised Gaussian on a 0.5 m grid, at two scales: a coarse colour (σ 4 m) and a fine colour (σ 1.5 m). Gaps are filled from a wider blur (σ 12 m), then from the material colour.
   - **Greenness:** the excess-green index of the fine colour splits `garden` into grass and paved (lawns against driveways) and `auto` into pasture and bare.
5. **Synthesis.** Each pixel is its material colour blended towards the evidence (`evidence`, 0.6–0.9) at the material's level of detail (`detail`: the share of the fine colour), then modulated by fractal value noise.
   - **Noise:** 2–4 octaves with metric wavelengths, from 20 m down to 0.08 m. Octaves finer than two pixels are dropped at coarse levels.
   - **World space:** the noise is defined in NZTM world coordinates, with float64 lattice indices and a 64-bit integer hash. Tiles and levels are therefore seamless and the output is deterministic.
6. **Fingerprint.** The terrain stage reads only the style's `ground` section and hashes only that (`style_sections`). The mesh, which every draped layer depends on, is not rebuilt when other parts of the profile change. The noise is seeded by `ground.seed`, not `global_seed`, for the same reason.
7. **QA:** `terrain_qa.texture` records the mode, the median share of the ortho left as evidence, and the share of pixels classified by OSM.
8. **Algorithm:** terrain algorithm 3, features 4, tiles 3. The style versions move to `default@1.9.0` and `canterbury@0.4.0`; Canterbury's ground section is copied, not measured.

## Evidence

- **Products (top of the dev PR 33–dev PR 36 stack):** Kaiapoi `ff7ce576567f491b`, Christchurch `3d39b8815f6e9da4`, Auckland `0748aa582fe4b302`. Validator 0 errors on all three; viewer suite 13 passed on each (Kaiapoi 20 min, Christchurch 33 min, Auckland 38 min); every §5.8 budget passes.
- **Measured:**

  | AOI | Terrain layer (ortho → procedural) | Terrain stage | Evidence share (median) | Classified by OSM |
  |---|---|---|---|---|
  | Kaiapoi | 91 → 37 MB | 15 → 153 s | 0.38 | 0.70 |
  | Christchurch | 308 → 126 MB | 92 → 509 s | 0.12 | 0.75 |
  | Auckland | 723 → 302 MB | 211 → 1,183 s | 0.13 | 0.79 |

  The evidence share is lower in the cities because more of the ground is masked (buildings, roads, nDSM, layover bands). The terrain stage is 5–10× slower (about 3 s per L3 cell against 0.45 s) but remains well inside the 2 h budget (Auckland's whole build: 3,822 s).
- **Screenshots, inspected** (`docs/evidence/m10/ground/*-main-roofs-top.jpg`, columns main, roofs, top of the stack; all taken with the fixed sun of dev PR 37, so lit layers are comparable):
  - **Gone:** flat cars in car parks and streets, tree shadows, and roof and facade layover around tall buildings. At street level the ground beside the road is a plain surface instead of smeared photo pixels.
  - **Kept:** seasonal colour (dry Canterbury grass, green Auckland parks), sports fields and the cricket oval as colour areas, park paths as light lines.
  - **Lost or weaker:** fine real detail that is not in OSM. Residential gardens in Kaiapoi read as soft beige and green blotches, without the driveways and fences of the photo. The pitch markings in Merivale fade. A large white-patterned area in Newmarket (Auckland), with no building footprint, becomes plain ground. Car parks are plain light paving.
- **Determinism:** after deleting and rebuilding the Kaiapoi terrain stage (116 s), all 148 terrain GLBs are byte-identical. The unit tests also check tile seams and repeat synthesis.

## Limitations

- **Smoothness:** the ground is deliberately smooth. Small real features that are not in OSM, such as paths across a lawn, flowerbeds and driveway edges, appear only as soft colour changes.
- **Car parks:** without OSM `parking` polygons, car parks are coloured from blurred evidence, with cars removed by the blur and not by a mask.
- **Noise:** the noise is generic; a regional style can change its amplitudes and colours.

> **Note (2026-12-14):** item 3's count is off: it says "nine" and lists ten. The code (`terrain/ground.py:MATERIALS`) now has 12 entries: `auto` (no polygon), the ten listed here, and `asphalt`, added for car parks by ADR 0036. `auto` and `garden` are split by greenness into pasture/bare and grass/paved (`SPLIT`).
