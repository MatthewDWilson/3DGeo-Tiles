# ADR 0031: Procedural roofs; the orthophoto is colour evidence only

- **Status:** proposed. It changes the roofs line of §5.4 (as amended in ADR 0021), so the PR waits for the human's approval.
- **Date:** 2026-12-12
- **Context:** dev issue 31, item 1. The human wrote: "for the tall buildings in Christchurch and Auckland, using the image to create a roof texture doesn't work, because of layover in the image. We need to revise the method: use the aerial image as evidence (e.g. roof colour), but always generate the roof texture procedurally." Supersedes the roof atlas of ADR 0022.

## Decisions

1. **No roof pixels from the ortho.** The per-tile roof atlas is removed. Every L3 roof carries a shared, seamlessly tiling procedural texture with REPEAT wrap and metric texture coordinates, like the facades (ADR 0022, 0029).
   - **§5.4 change:** "Roofs: a per-tile atlas cut from the ortho, with CLAMP_TO_EDGE wrap" becomes "Roofs: shared procedural tiling textures by roof pattern, with REPEAT wrap; the roof colour (COLOR_0) is measured from the ortho where reliable".
   - **Unchanged:** buildings were already `synthetic_appearance = 1`.

2. **Four patterns** (`textures.roof`), each near white so that COLOR_0 stays the colour:

   | Pattern | Look | Tile (default style) |
   |---|---|---|
   | `corrugated` | profiled metal, 6 ribs per tile running down the slope, weathering streaks | 1.2 m |
   | `tile` | 4 staggered courses of 5 tiles, a shadow under each course, a tone per tile | 1.2 m |
   | `membrane` | seams every 2 m, mottling, a few patches | 4 m |
   | `gravel` | ballast speckle | 2 m |

   **Colour:** COLOR_0 is the roof colour divided by the texture's mean brightness (0.83–0.90), so the roof's average colour is the measured one.

3. **The pattern per building.** It comes from the style's `building.roof_texture`, drawn with a generator seeded by the feature ID, so a building keeps its roof between builds (§5.10):
   - **Slope:** the roof's area-weighted slope. Below 8° the roof is flat, otherwise pitched.
   - **Weights:**
     - flat: membrane 0.7, gravel 0.3;
     - pitched: corrugated 0.65, tile 0.35;
     - overrides by group: commercial pitched roofs are corrugated 0.9 and tile 0.1; industrial pitched roofs are always corrugated.
   - **Colour as evidence:** on a reddish pitched roof the tile weight is tripled. Red roofs are often tiles, but red-painted corrugated steel is common in New Zealand, so this is evidence, not a rule. A first version forced `tile` for every reddish roof, and the close-ups showed tiles on a large commercial roof.
   - **Record:** the choice goes into `style_choices.roof_pattern`.

4. **Texture coordinates.**
   - **Sloped faces:** `v` runs down the slope, measured along the face so that tiles keep their size on steep roofs, and `u` along the eave.
   - **Flat faces:** the axes follow the footprint's main axis (the long side of its minimum rotated rectangle).
   - **Precision:** coordinates are local to the building, as for the walls.

5. **Colour evidence, and layover.** The roof colour is still the median of the ortho pixels inside the footprint shrunk by 1 m, without shadows (`colour.roof_evidence`). On tall buildings it may be the colour of facades and street instead.
   - **Rule:** from 20 m height, the colour is used only when the pixels agree, meaning a luminance interquartile range of at most 0.12. Otherwise the style's fallback palette applies, recorded as `style_choices.roof_colour_rejected`.
   - **Evidence for the thresholds:** 300 Christchurch buildings per height band.

     | Height | Median spread | 75th percentile | 90th percentile |
     |---|---|---|---|
     | Under 10 m | 0.077 | 0.133 | 0.227 |
     | 10–25 m | 0.103 | 0.201 | 0.344 |
     | 25–50 m | 0.182 | 0.372 | 0.459 |
     | 50 m and over (7 buildings) | 0.232 | 0.346 | 0.442 |

6. **Primitives.** An L3 tile has one primitive per facade group and one per roof pattern used, at most 8. Feature IDs and the property table are unchanged.

## Evidence

- **Products:** Kaiapoi `738bb2492fc74f19`, Christchurch `827bb637a3f5e6fb`, Auckland `ba702bdb211d5345`. Validator 0 errors on all three; viewer suite 13 passed on Christchurch and Auckland; every §5.8 budget passes.
- **Size (before → after):** Kaiapoi 165 → 146 MB, Christchurch 657 → 561 MB, Auckland 1,659 → 1,425 MB. The shared patterns are smaller than per-tile atlases.
- **Patterns chosen:**

  | AOI | Buildings | Corrugated | Tile | Membrane | Gravel | Colour rejected (≥ 20 m) |
  |---|---|---|---|---|---|---|
  | Christchurch | 22,209 | 44.3% | 24.6% | 21.7% | 9.4% | 67 of 153 |
  | Auckland | 52,510 | 44.9% | 26.5% | 19.8% | 8.7% | 468 of 970 |

- **Determinism:** two rebuilds of the Kaiapoi buildings stage give identical patterns, roof colours, materials and texture images. Geometry varies only within roofer's known tolerance (ADR 0016 item 7): 3 of 4,647 heights by more than 1 mm (at most 0.061 m), 1 LOD change.
- **Close-ups of the four tallest buildings per city,** before and after (`docs/evidence/m10/roofs/christchurch-tall-before-after.jpg`, `auckland-tall-before-after.jpg`), inspected:
  - **Before:** tower roofs carry displaced photo content. In Christchurch a glazed roof and smeared street pixels sit on top of a 64 m tower. In Auckland a neighbouring stadium-like roof grid is drawn on a podium, and the tower tops show street and facade pixels.
  - **After:** every roof is a clean procedural surface. Flat tower tops are membrane or gravel in a plain grey, and several podiums use the fallback palette (muted tan or mauve) where the photo pixels disagreed.
- **Overview views** (`~/3dgeo-data/screens/roofs-*`): residential streets show mostly grey corrugated and tile roofs with some terracotta and dark tiles. The CBD views have no photo artefacts on roofs.

## Limitations

- **Patterns:** the four patterns are generic. A regional style can change the weights but not the drawings.
- **Flat roofs:** roof plant, skylights and solar panels are not modelled.
