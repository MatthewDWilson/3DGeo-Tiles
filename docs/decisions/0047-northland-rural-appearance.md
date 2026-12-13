# ADR 0047: Northland rural, a non-urban site: distant bush, mangroves, open water and river mouths

- **Status:** accepted (the human, dev issue 52, 2026-12-13: "adding a little relief would be good", "for the mangroves, we should create a new class", water "shading from lighter blue-green close to shore, darker blues away from it, some light browns close to river outlets").
- **Site:** `aois/northland-rural.geojson` (35.05 km², as given on dev issue 52), profile `nz-northland-rural`: Northland LiDAR 2018–2020 (OpenTopography `NZ18_North`), LINZ Northland DEM and DSM, 0.3 m rural imagery 2023–2025, Overture, and optional LINZ parcels. Viewpoints confirmed on dev issue 52.

## Decisions
1. **Distant bush (correction).** The flat olive areas in the overview are the woodland *ground texture* (ADR 0033), seen beyond the distance where the L3 vegetation tiles load. They were flat because the nDSM masks the photo evidence under the canopy.
   - A ground material's optional `canopy_shade` brightens or darkens it by a Lambertian hillshade of the DSM (sun from the north, 40° up), relative to flat ground. Default and Canterbury: woodland 0.8 (plus an 8 m noise octave), wetland 0.4. Terrain algorithm 9.
   - **Not done (offered on dev issue 52):** a coarse 3D canopy surface at L1–L2 that the trees replace at L3. It changes the layer design (§5.3).
2. **Canopy patches** (`vegetation.canopy_relief.res_m`, 3 m): the cap follows ground plus smoothed CHM, with the walls to 85% of the local height, instead of one flat level. Patches are small at Northland rural (0.02 km²) but follow slopes everywhere.
3. **Mangroves:** a tree whose trunk lies in a land polygon tagged `wetland=mangrove` (or `natural=mangrove`) gets the new archetype `mangrove`: short trunk, broad flattened dome, crown radius × 1.15, with the style's `crown_palette_by_archetype.mangrove` (grey-green). The archetype draw happens first, so other trees keep their choices. Northland rural: 15,518 mangroves. `class` carries it; no contract change.
4. **Water** (optional style keys; water algorithm 7):
   - `far_colour` over `far_gradient_m` beyond `gradient_m`: open water darkens away from the shore (default `#2b4d66`, 400 m).
   - `sediment` {colour, reach_m, strength}: a tint near the points where river and stream lines or river polygons meet a water body other than a river, fading as (1 − d/reach)^1.5. Default `#9a8a62`, 400 m, 0.7. Not in the Swiss style: the Limmat flows *out* of the lake, and mouths have no direction.
5. **Attribution:** the tiles stage credits the sources of every layer, even an empty one. Northland rural locks LINZ parcels but has no residential blocks, so no barriers; QA blocked publish until then. Tiles algorithm 8.

## Results
Product `c09ef582758e82dc`: QA pass, validator 0 errors, 962 s from cached prepare. Evidence: `docs/evidence/northland-rural/review-*.jpg`.
