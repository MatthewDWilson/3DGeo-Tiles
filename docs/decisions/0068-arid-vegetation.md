# ADR 0068: arid vegetation (wires and poles out of the fallback, desert tree forms, a Sonoran style)

- **Status:** accepted (the agent's design; Phase 2 plan D2, step 4). There is no output-contract change: archetype names live in `style_choices` (free JSON), and the style profile is §5.10.
- **Date:** 19 December 2026.

## Context
The Tucson review (#29) showed temperate tree forms and green hedges in desert yards. Plan item D2 asks for arid archetypes (columnar succulent, desert shrub, palm), chosen from measured shape where possible.

The 3DEP Pima LiDAR has no vegetation classes, so trees come from the class-1 fallback (ADR 0065): unclassified points above 2 m, away from buildings and on green NDVI. Before designing the palm rule, a spike looked at the tall, slim "trees" the fallback finds: at least 8 m tall, with a crown radius under 0.15 of the height. There were 1,385 in Tucson and 436 in the Catalina Foothills. Chip sheets of the NAIP ortho showed that most are not trees:
- power lines over trees and over bare ground;
- transmission towers along the railway;
- street lights and utility poles;
- bridge decks over the sunken I-10.

A wire over a 6 m tree raised it to 26 m or more.

## Spike (one Tucson LiDAR tile, 2.2 million class-1 points above 2 m)
- **Point linearity** (PDAL covariance features) does not separate them cleanly: wire tops score 0.95, but other false peaks score 0.3.
- **Crown fill** (points above half the height per m² of crown) does:

  | Detected peaks | Median fill (points/m²) |
  |---|---|
  | Tall slim | 2.1 |
  | The rest | 15 (10th percentile 6.5) |

  But a real tree with a wire over it is also "hollow" at its false height. So the wire has to go first, at the point level.
- **Suspended points:** in each 1 m column, the points above the highest vertical gap of more than 3 m count as suspended, if the 3 × 3 cells around them hold fewer than 40 such points. This dropped 3.3% of the points.

  | Tall slim peaks lowered by more than 3 m | Other peaks lowered by more than 3 m |
  |---|---|
  | 142 of 227 | 83 of 2,426 |

  The chips of the second group are mostly bridge decks and trees under wires.

## Decisions
1. **Suspended-point filter** in the fallback (`vegetation_points`, `suspended_points`; `vegetation.fallback.suspended`: gap 3 m, 1 m cells, 40 neighbours). Dense crowns without trunk returns (palms) stay.
2. **Hollow-crown filter** after detection (`_hollow_crowns`; `vegetation.fallback.min_relative_fill` 0.25). A peak whose crown fill is below 0.25 of the median of its window's peaks is dropped as a pole or mast. The threshold is relative, so it adapts to the survey's density. This applies only in the fallback: classified surveys already exclude poles.
3. **Four arid archetypes,** generated in code like the others:
   - `palm`: a bare trunk to 0.84 of the height, under a drooping frond fan;
   - `desert_broadleaf` (mesquite, palo verde): a short trunk under a wide, flat, open crown;
   - `desert_shrub`: a mound from the ground;
   - `columnar_succulent` (saguaro): a green column with two arms. Its radius comes from the height (0.035 h, 0.2–0.4 m), not from the CHM's blur.
4. **Shape rules** in the style (`tree.shape_rules`): the first rule whose height and crown/height bounds a tree meets sets its archetype, ahead of the random height-band draw. The Sonoran profile has one rule: palm for at least 8 m tall with crown/height under 0.15. This is safe only after decisions 1 and 2.
5. **`styles/sonoran.json`** (provisional, scope US-AZ):
   - **Measured** with `style-calibrate` from NAIP 2023 over central Tucson (6,183 features): roof fallback, road surfaces and tree crowns.
   - **Water:** the default's. The measured colour was the dry washes'.
   - **Trees:** arid height bands (under 4 m: shrubs, desert broadleaf, a few saguaros; 4–10 m: mostly desert broadleaf), plus the palm rule and arid crown palettes.
   - **Desert yards:** front lines open, low wall or wall; side lines block walls (80%) or fences, in tan stucco colours. The rules draw no hedges; a hedge appears only where the photo and nDSM show green growth along the line (ADR 0038).

   Builds choose it with `--style styles/sonoran.json`.

## Results
(Filled in from the builds.)

## Consequences
- **Product changes:** the vegetation stage is algorithm version 11 at every site. Only fallback sites (the US AOIs) change content. Sites with vegetation classes keep the same trees.
- **Saguaros are drawn, not detected:** they come from the height-band weights, not from detection. A saguaro is 0.4 m wide, and the 0.5 m CHM rarely finds one. Where they appear, they are procedural, and `style_choices` records the draw.
- **Utility poles in classified surveys** are not affected; they never were trees there.
