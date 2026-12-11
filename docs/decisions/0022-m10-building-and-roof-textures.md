# ADR 0022: Building facade texture and per-tile roof atlas

- **Status:** proposed. It follows the §5.4 amendment the human approved on dev issue 16 (ADR 0021); the PR waits for their review of the result.
- **Date:** 2026-12-11
- **Context:** M10 item 3, "building and roof facades: procedural, with aerial-imagery guidance". The approval on dev issue 16 says: roofs get a per-tile atlas from the ortho; walls get a shared procedural tiling texture marked `synthetic_appearance = 1`; COLOR_0 stays the fallback; JPEG; validator 0 errors, budgets and determinism still apply.

## Decisions

1. **Where.** Only L3 (leaf) building tiles are textured. L1 tiles keep the LoD1.2 vertex-coloured blocks: they are seen from far away, where a texture adds bytes but no detail.

2. **Two primitives per textured tile.** Walls and roofs are separate primitives with separate materials (`buildings-walls`, `buildings-roofs`), in one GLB with one feature table. Feature IDs are unchanged, so picking and the companion are unaffected.

3. **Walls: a shared procedural facade texture (`textures.facade`).**
   - **Content:** one bay by one storey: a near-white render with faint noise, and one window (a darker, slightly cool pane with a light frame and a sill) from 0.30 to 0.80 of the storey height. 256 px JPEG, about 3.5 KB.
   - **Colour:** it multiplies COLOR_0, the style's facade colour, so the palette still decides the colour.
   - **Mapping:** u runs along each wall's horizontal tangent in bays of `bay_m`, v up from the building's lowest vertex in storeys of `storey_m`, with REPEAT. Coordinates are taken relative to the building's own origin, because float32 UVs lose precision at NZTM magnitudes.
   - **Style:** set by the optional style key `building.facade_texture` (`seed`, `bay_m`, `storey_m`, `window`, `contrast`). `default@1.3.0` enables it: seed 0, 3 m, 3 m, 0.38, 0.5. A profile without it builds buildings as before.
   - **Honesty:** the windows are synthetic. Facades were always `synthetic_appearance = 1`, and they still are.

4. **Roofs: a per-tile atlas from the ortho (`buildings/atlas.py`).**
   - **Content:** for every observed roof in the tile (`roof_colour_observed`), the ortho rectangle of its footprint plus `margin_m` (1 m), at the ortho's resolution (0.16 m in the POC).
   - **Stored divided by a ceiling colour.** glTF multiplies the texture by COLOR_0, so each rectangle is stored divided by its *ceiling* C: the 95th percentile per channel of the footprint's pixels, floored at 0.25 so that dark channels do not amplify noise. The roof's COLOR_0 becomes C. The product of the two is the ortho again; only pixels brighter than C are clipped. COLOR_0 alone is still a plausible roof colour for a client that does not draw textures.
   - **Unobserved roofs** (fewer than 30 usable pixels) keep their fallback style colour and map to a white block in the atlas, so they look as before.
   - **Packing:** deterministic shelf packing, sorted by (height descending, feature_id), with a 2 px edge-replicated gutter against mipmap bleeding. Width is about the square root of the total area. If the atlas would exceed `max_px` (2048), every rectangle is downsampled by 2 and packing repeats.
   - **Sampler:** CLAMP_TO_EDGE.
   - **Config:** `buildings.roof_atlas` in `pipeline.yml` (`enabled`, `margin_m`, `percentile`, `max_px`). The atlas is used only when the style also has `facade_texture` and the build has an ortho.

5. **Roof imagery is observed, but the projection is simple.** The ortho is projected straight down onto the roof planes. Steep roofs stretch a little, and lean in the ortho (it is not a true ortho) can put a little wall or ground at the eaves; the 1 m margin keeps the edges inside the image. Ortho shadows are kept, because they are part of the observed appearance.

## Evidence (Kaiapoi POC)

The control is built with the same style `default@1.3.0` minus `facade_texture`, so buildings, palettes and seeds are identical; only the textures differ.

| | Control (vertex colour) | Textured |
|---|---|---|
| Building GLBs (L1 + L3) | 45.4 MB | 74.9 MB |
| L3 GLBs (83 tiles) | 29.9 MB | 59.4 MB, largest 1.83 MB |
| Largest building GLB | 4.88 MB (an L1 tile) | same |
| Product | 232.9 MB | 262.3 MB |
| Validator | 0 errors, 0 warnings | 0 errors, 0 warnings |

- **Roof atlases:**
  - 83 tiles with 4,639 roofs;
  - 22.2 MB of JPEG in total, the largest 627 KB;
  - the largest side 1,808 px, so no tile needed downsampling under `max_px` 2048.
- **Where the cost goes:** of the +29.4 MB, 22.2 MB is roof imagery. The rest is TEXCOORD_0 (8 bytes per vertex) and one 3.5 KB facade JPEG per tile. All GLBs stay well within the 8 MB §5.8 budget. Compression (M10 item 7) would shrink the geometry part; the atlas could drop to JPEG quality 75 or 0.32 m per pixel if size matters.
- **Determinism:**
  - after deleting and rebuilding the buildings stage, the roof atlas and facade images are byte-identical in all 83 textured tiles;
  - the geometry varies within roofer's known non-reproducibility (ADR 0016, decision 7), which also shows in the untextured L1 tiles;
  - buildings are compared within tolerance, as before.
- **Screenshots:** `docs/evidence/m10/buildings/before-after.jpg`, against the same-style control:
  - **Residential tiles from 160 m:** roofs show their real material, colour, hips, ridges and solar panels instead of a flat median colour, and the walls show storeys of windows. Textured roofs read darker than before, because they now show the ortho itself, including its shading, rather than a shadow-free median.
  - **Largest building:** the ortho shows the skylight bands and ridge lines; the walls show a row of windows.
  - **A house close-up:** windows on every wall; this roof is a uniform grey in the ortho, so it changes little.

## Limitations

- **One facade for every class:** the same window size and spacing are used on houses, sheds and large commercial buildings. Per-class facade textures (for example, larger glazing for commercial and none for industrial) would be a small follow-up.
- **Windows ignore wall width and real openings:** a wall narrower than a bay can show a cut window, and windows can fall at corners.
- **Steep roof faces** are stretched by the vertical projection.
