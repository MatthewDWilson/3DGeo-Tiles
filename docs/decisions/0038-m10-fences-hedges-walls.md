# ADR 0038: Fences, hedges and walls by rules, from OSM and the aerial photo

- **Status:** accepted. The human approved the work and the new feature type on dev issue 31 (2026-12-12): "Fences, hedges and walls: yes, as discussed; please go ahead, including the new feature type this needs." It amends plan §5.3 (a new `barriers` layer) and §5.5 (barrier IDs).
- **Date:** 2026-12-12
- **Context:** dev issue 31. Property boundaries were among the details lost when the photo stopped being draped (ADR 0033). The human: "For the property boundaries, we need to keep things internationally transferable, and bringing LINZ parcel data goes against that. I'd prefer to use aerial imagery and OSM as guidance, then proceedurally generate fence, hedge or wall boundaries based on a set of rules, similar to the look of the buildings." The assessment (`docs/assessments/fences-and-car-parks.md`) has the background.

## Decisions

1. **Mapped first.** OSM barriers (Overture `base/infrastructure`, subtype `barrier`) keep their class.
   - **Types by class** (style `barrier.mapped`): fence → paling fence; wall and city wall → wall; retaining wall; hedge; guard rail.
   - **Skipped:** points (gates, bollards) and other classes (kerbs, cycle barriers).
   - **Polygons** (hedge areas) give their outline.
   - **Height:** the OSM height where it is 0.2–6 m, else the type's.
2. **Rules where nothing is mapped** (`barriers.rules`). All inputs are OSM, so this transfers internationally:
   - **Houses:** footprints of 60–400 m² (style `house_area_m2`) inside residential land use.
   - **Blocks:** residential land use minus the public streets (`layout.street_surfaces`, ADR 0035), widened by a 2.5 m front setback (footpath and verge). Living streets count as streets here, though the layout leaves them out.
   - **Plots:** each block is divided among its houses. The Voronoi diagram of points every 2 m along each house's outline is merged per house and clipped to the block, then simplified as a coverage (0.5 m). Boundaries therefore run midway between walls, not between house centres, so staggered houses do not give diagonal boundaries.
   - **Lines:**
     - *front:* each segment of a plot's block rim whose midpoint is within 8 m (`front_max_m`) of a street. OSM residential areas often stop several metres short of the road, so a fixed setback alone missed most fronts;
     - *side:* shared by two plots (sides and backs);
     - *edge:* the block's other sides.

     They are kept within 30 m of a house and 0.4 m clear of buildings, clear of driveways and service roads (at class width), water and mapped barriers (1.5 m).
3. **Types by rule** (style `barrier.rules`):
   - **Front:** each plot draws one type: none 30%, low wall 25%, hedge 20%, picket fence 25%. A 3 m driveway gap is left near one end.
   - **Side and edge:** 1.8 m paling fence 85%, hedge 15%.
   - **Evidence turns any rule line into a hedge** (`barriers.evidence` in `pipeline.yml`). The photo and the nDSM are sampled every metre, on the line and 0.75 m either side. The line is a hedge where at least 60% of samples are green (excess green ≥ 0.04) and 0.6–3.5 m tall. Its height is then the median nDSM there, within 0.8–3 m.
   - **Seeds:** choices use the style's per-feature seed, so they are deterministic.
4. **Look:**
   - **Geometry:** a thin box on the rendered terrain (sunk 0.15 m), with flat faces.
   - **Materials:** one primitive per material: fence boards (a paling texture), rendered blocks (a masonry texture), foliage (the tree texture), and rails (plain). Each has metric UVs and REPEAT wrap.
   - **Colour:** COLOR_0 from the type's palette (timber browns and greys, white pickets, white, grey and brick walls, dark greens).
   - **Flag:** every barrier is `synthetic_appearance = 1`.
5. **Contract:**
   - **§5.3:** a new optional layer, `barriers` (L3, ADD, root error 20 m). Products without the style section or without the sources have no barriers layer.
   - **§5.5:**
     - mapped barriers are `barrier:overture:<GERS id>`;
     - rule lines are `barrier:rule:<E>_<N>`, from their midpoint rounded to 0.5 m.
   - **Feature type:** `barrier`. The class is the type.
   - **New companion columns:** `length_m`, `barrier_role` (mapped, front, side, edge) and `hedge_evidence_share`.
   - **Attribution:** the layer credits the infrastructure, land-use, building, transport, imagery and DSM sources.

## Limitations

- **Plots are a model, not a cadastre.** The cells approximate real boundaries well on regular streets with one house per section. They do less well with rear sections (which get side lines only), units, corner sites with two street fronts, and a small house beside a large one (the boundary bends towards the small house).
- **Geometry robustness.** Real data trips GEOS now and then (a self-intersecting Voronoi cell, overlay dimension errors). Invalid cells are repaired, and overlays retry on repaired inputs snapped to a 1 cm grid.
- **Evidence only adds hedges.** Fences are too thin for the 1 m DSM, and their colours are too varied in the photo, to be detected reliably (the LiDAR spike in the assessment). Rule fences are therefore drawn where there may be none, and real fences in non-residential land are drawn only when mapped.
- **Mapped barriers are drawn as OSM maps them,** including approximate lines.
