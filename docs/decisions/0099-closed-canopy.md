# ADR 0099: Closed canopy, a surface with emergents (spike)

- **Status:** proposed (spike); amended 2026-12-21 after the owner's review
- **Date:** 2026-12-21
- **Context:**
  - **The plan:** the owner's work plan (hub #24) has a canopy REPLACE spike after the
    Amazon models, with per-tile counts checked against the budget first.
  - **The problem:** at Tapajós (ADR 0097) the 1 m modelled canopy is too smooth for
    single-tree detection, at about 20 peaks/ha in closed forest. Every crown drawn as a
    tree gives flat merged discs with ground between them (19,578 trees; P99 crown radius
    20.5 m). Its 2–6 m values over pasture also make low trees in the clearings.

## Decision

1. **A `vegetation.closed_canopy` setting, off by default:** `{emergent_min_m, patch_min_m}`,
   set per source profile. Products without it are unchanged.
2. **When it is set:**
   - only crowns of at least `emergent_min_m` stay instanced trees;
   - the canopy patches cover every canopy cell, emergents' crowns included, so no ground
     shows between crowns. The patches are the existing §6.8 step 4 surfaces, whose relief
     follows the CHM (`canopy_relief`);
   - patches lower than `patch_min_m` are dropped.
3. **Tapajós (`br-tapajos`):**
   - `emergent_min_m` 25, about the canopy's P90;
   - `patch_min_m` 5.
   - The build has 860 emergents (745 broadleaf, 72 palms, 43 columnar) and 132 canopy
     patches; QA pass (`docs/evidence/amazon/tapajos-closed-canopy.jpg`).
   - The vegetation stage reports how many crowns merged into the canopy.

## Consequences

- From a distance the forest reads as a closed canopy with emergents above it, and the
  clearings stay clear. The triangle budget falls far below the limit.
- **Known flaws of the spike:**
  - The canopy surface has one flat colour.
  - The L2 cell edges show as seams.
  - Fragmented regrowth gets stair-step edges, from 0.5 m cells.
  - The emergents' crowns are discs at the size of their merged watershed.
- **Next:**
  - shade and colour variation on the surface;
  - smoother edges;
  - emergent crowns capped by an allometric radius.
- Whether this becomes the standard for no-LiDAR forest, and for LiDAR forest too, waits
  for the LiDAR comparison (P2-21).

## Amendment: the owner's review (hub #24, 2026-12-21)

The owner preferred individual trees close up: "the generalised views of vegetation are
only really effective at ~1 km distance, and the transition between generalised and
detailed is also abrupt if it happens too close". So:

- **Closed canopy is the far view only.** It is not the close or mid-range view at
  Tapajós. The surface keeps its per-vertex colour: crown-palette colours blended
  between the corners of 6 m cells, and shaded to 0.7 at the lowest point of a patch.
  This stops it reading as one flat tone from far away.
- **Gaps in dense forest are filled with individual crowns,** sized allometrically.
- **The switch from detailed to generalised moves out to about 1 km for every site,**
  after a budget check, with a gradual transition. It changes the geometric errors in
  every product, so it goes in its own PR and waits for approval.
