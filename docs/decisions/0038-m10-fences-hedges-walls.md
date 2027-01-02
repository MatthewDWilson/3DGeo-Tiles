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

## Amendment, 31 December 2026: walls and fences on a bridge

**Problem.** The owner saw two parallel lines on the ground under Grafton Bridge at Auckland. They are the walls along the bridge's edges, 289 and 290 m long: the stage drapes every barrier on the terrain, so they ran along the gully floor.

**Decision.** A mapped barrier stands on the deck when the source gives it a level of 1 or more (Overture's `level`, OpenStreetMap's `layer` or `level`) or a `bridge` tag, it is not a retaining wall, and at least half its length lies over mapped decks. Heights come from the decks as the transport stage draws them, through a shared function. The transport stage does not become an input of this stage, because then every change to the roads would rebuild the barriers.

- **The level is not matched to the deck's.** On the Luxembourg bridge with the two longest walls, the road is at level 2 and the walls at level 1. The level only chooses between several decks.
- **Barriers without a level stay on the terrain,** and QA lists those over a high deck. A guard rail on a bridge and one beside the road below it look the same from above, and the map does not say which it is.

**Evidence.** 84 barriers (7.0 km) at Auckland, Luxembourg and Zurich, and none at the other sites. Nine were checked in the aerial photos, and all stand on a bridge. The base of 79 is within 1.5 m of the DSM. In four of the other five the DSM shows something else: water, a railway, a tall screen or a construction site beside the line. The fifth is one of the Grafton walls, 2.7 m below the DSM; the shelter roof beside it is the likely reason.

## Amendment, 1 January 2027: no hedges from evidence in dry country

**Problem** (register row 64, issue #361). At Catalina Foothills, 910 rule lines (19.8 km) became hedges because the photo shows green on them at hedge height. Of 24 taken at random and compared with the aerial photo, one or two are planted strips. The others are desert scrub, gaps between houses, or garden walls. The Sonoran style would have drawn them too: the evidence overrides the style's own weights.

**Decision.** A new optional style key, `barrier.hedge_evidence`, default true. Where it is false, no rule line becomes a hedge, and each keeps the type the style's rules give it. Mapped barriers are not affected: the evidence is never asked about them.

`sonoran.json` (0.3.0) sets it to false. It is the only one of our styles for dry country.

**Lines in open desert.** Without the hedges, the same rule lines get the style's walls and fences, and 260 of the 910 (5.3 km) lie 15 m or more from the nearest building. All come from our plot rule, none from OpenStreetMap. So `sonoran.json` also sets `barrier.rules.reach_m` to 15, where the other styles have 30: a rule line stays within 15 m of a house. Of the rule lines at Catalina, 17.3 of 62.3 km go, and at Tucson 10.0 of 90.2 km. Of 20 dropped pieces, 10 taken at random at each site and compared with the aerial photo, none is a real wall or fence. Mapped barriers don't depend on the reach.

## Amendment, 1 January 2027: rule lines stop at the streams that are drawn

**Problem.** Rule lines are meant to stay clear of water (section 2 above). A stream that the map gives only as a line was used as it is, without a width, so it cut nothing, and the fence crossed the channel that the water stage draws (register row 72, #361).

**Decision.** The rule uses the channel of [ADR 0023](0023-m10-water-channels.md) for each water line: the same function (`water.stage.channels`) and the same setting (`water.channel_width_m`), which now enter this stage's fingerprint, with a version of the function (`CHANNELS_VERSION`). Polygons are used as mapped. Mapped barriers are not cut: they are drawn as the map has them.

**Evidence.** The stage's own rule was run before and after on the finished builds of seven sites. Before, it gave every rule line of the product. Lines more than 1 m over water, without those that run along a bank: 48 before (Catalina 24, Tucson 10, Emmendingen 9, Kaiapoi 5) and none after. Nothing changes at Basel, Burlington and Ottawa.
