# ADR 0098: An opt-in Amazon terra firme style

- **Status:** proposed
- **Date:** 2026-12-21
- **Context:** the first Tapajós TAP_A03 build (ADR 0097) used the default style, which
  draws temperate trees: 54,638 of its 151,563 trees were conifers. The owner's work plan
  (hub #24) asks for the Amazon models (ADR 0096) in the Tapajós and Mamirauá builds.
  Styles are opt-in (`--style`), never a region's default.

## Decision

1. **`styles/amazon.json`, version 0.1.0, provisional, scope `BR`.** It starts from the
   default style and changes only the tree section. Building, road, ground and water stay
   as in the default.
2. **No conifers:**
   - Archetype weights are round broadleaf 0.93 and palm 0.07 at every height. Columnar
     (0.07 at first) is dropped: no Amazon model has that form, so with instanced trees
     3,474 Tapajós trees drew the temperate `aspen_medium`. Taxa are drawn within the tree's archetype, so the palm share decides how
     many palms there are; palms are 5–10% of stems in terra firme plots.
   - **No shape rule.** Palms come from the species weights only. In the first try, a
     Sonoran-style rule (≥ 6 m, crown radius over height ≤ 0.18) turned 137,071 of 151,563
     trees into palms: the crowns segmented from the 1 m modelled canopy are narrow (median
     radius 2.0 m at 19 m height, radius over height 0.12), so shape can't tell palms here.
3. **Species weights:**
   - **Taxa:** the hyperdominant and common genera of eastern Amazon terra firme, from the
     M12 scan (ter Steege et al. 2013, Science 342, 1243092; published numbers only).
   - **Models:** they reach the Amazon models through `tree_models.json`.
   - **Weights:** relative and set by hand. Rare emergents such as Bertholletia, Dinizia,
     Parkia and Ceiba get small weights.
4. **Crown colours:** set by hand from the Sentinel-2 true colour over the Tapajós
   National Forest (2024-07-14), as darker and more saturated greens than the default. They
   are to be measured, as the Sonoran and Canterbury styles were, once the LiDAR epoch
   gives crown masks (P2-21).

## Consequences

- An Amazon build passes `--style styles/amazon.json`; without it, the default applies.
- The style is provisional. Per-plot weights from forest inventories are future work, and
  no plot data is used or redistributed.
- Mamirauá várzea will need its own weights (more palms and Cecropia, fewer terra firme
  genera), as a second style or a variant. It is decided when that site is built.
