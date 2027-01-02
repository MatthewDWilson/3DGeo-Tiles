# ADR 0049: Mid-level canopy surface (standard)

- **Status:** accepted. The human asked on dev issue 52 for the mid-level relief layers to be built and costed. After seeing the cost (below) they decided: "Yes, let's make it standard, with the colour fix" (dev issue 52, 2026-12-14). On by default; `enabled: false` restores the L3-only layer.
- **Context:** beyond the distance where the L3 vegetation tiles load, forest is only the woodland ground texture with a canopy hillshade (ADR 0047), so trees "pop up" out of a flat surface on zoom-in. ADR 0047 offered a coarse 3D canopy at L1–L2 that the trees replace at L3.

## Decision
1. **Config:** `vegetation.mid_canopy`: `enabled` (default `true`), `block_res_m` 2.0, `min_height_m` 2.0, `shade` 0.8, `root_error` 400, and `levels` (L1: 8 m grid, geometric error 100; L2: 4 m grid, geometric error 40). It is in the vegetation fingerprint, and the API exposes it as the `mid_canopy` build option (ADR 0050).
2. **Data:** each L2 cell job also returns 2 m block means of canopy share, canopy height and ground (`vegetation/midcanopy.py`), so no extra LiDAR pass is needed. They are put together into one mosaic and averaged to each level's grid.
3. **Surface:** per L1 and L2 tile, a height field over the cells with canopy, at ground plus the mean canopy height, with walls down to 0.5 m below the ground at the edges. One feature per tile: `canopy:<lidar source>:<tile id>:0`, class `canopy_surface`.
   - **Colour (the fix asked for on dev issue 52):** each vertex takes the crown-area-weighted mean colour of the L3 trees in its level-grid cell and the eight around it, so the surface matches the trees that replace it. Where there are no trees, the style's crown palette is used, keyed by a hash of the node (the mangrove palette inside mangrove areas).
   - The colour is multiplied by `shade` (0.8). The surface faces the sun almost everywhere, while tree crowns are partly self-shadowed, so the unshaded surface rendered paler than the trees.
4. **Layer:** with the option on, the vegetation tileset uses **REPLACE** refinement with errors {L1: 100, L2: 40, L3: 0}, so the trees and patches of an L3 tile replace the surface. With `enabled: false`, the layer is as before (ADD, root error 40, L3 content only).
5. **QA:** `mid_canopy.levels` reports tiles, triangles and canopy area per level.

## Cost (Northland rural, 35 km², the same inputs; product `d4de5a92…` against `8f6cfa6e…`)

| | Default | Mid-canopy | Change |
|---|---|---|---|
| Vegetation tiles (GLB) | 564 | 767 | +203 (44 L1, 159 L2) |
| Vegetation triangles | 24.8 M | 27.3 M | +2.5 M (+10%) |
| Vegetation layer size | 385 MB | 424 MB | +38 MB (+10%) |
| Whole product | 773 MB | 814 MB | +5% |
| Vegetation stage time | 154 s | 171 s | +17 s (+11%; another job was running) |

- **Appearance** (`docs/evidence/northland-rural/mid-canopy-zoom.jpg`):
  - at 1.5 km and 3 km, distant forest stands up in 3D instead of lying flat as ground texture;
  - at 700 m and 300 m the two products look the same, because the L3 trees have loaded.
- **Colour:** the first build used the palette alone, and its surface was paler and greyer than the tree crowns. The colour fix above addresses this.

## Consequences
- **Release:** a change to default products and to the vegetation layer's structure, so a MINOR release under `VERSIONING.md`. It lands before 0.1.0, so it is part of that release.
- An L3 tile's trees replace the L2 surface over its whole extent, so the surface must not cover areas where L3 has no vegetation. That holds: the surface is built only where the 2 m blocks have canopy.
