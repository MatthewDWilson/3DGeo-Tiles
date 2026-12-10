# ADR 0025: Empty tileset nodes in Giro3D (keep the collapse)

- **Status:** accepted. The collapse is kept as it is, so nothing in the output changes.
- **Date:** 2026-12-11
- **Context:**
  - **M10 item 6:** the Giro3D empty-node check.
  - **Background:** buildings have content at L1 (LoD1.2 blocks) and L3 (LoD2.2) only. ADR 0016 item 13 collapsed the empty L2 nodes, so L3 tiles hang directly under L1. The reason was a CesiumJS failure. An empty L2 node with the same geometric error as its L1 parent (4.0), but a box farther from the camera, fell below the screen-space-error threshold while its parent did not. CesiumJS then stopped at the empty node, and the parent's buildings vanished.
  - **The question (R3, dev issue 11):** the human wanted to know how Giro3D handles empty intermediate nodes before deciding whether the strict quadtree should come back.

## Method

- **Library:** Giro3D 3.0.0 (MIT) does not traverse tiles itself. Its `Tiles3D` entity wraps NASA-AMMOS 3d-tiles-renderer 0.5.3, so that library's traversal decides what is drawn. Giro3D sets `errorTarget` (default 8) and the camera resolution; everything else is library defaults.
- **Variants:** three variants of the POC buildings tileset (product `d95d3674`, 11 L1 tiles, 83 L3 tiles):
  - **collapsed:** as built;
  - **strict:** an empty L2 node per occupied quadrant, with geometricError 4.0, equal to its L1 parent; 27 empty nodes in total;
  - **stricthalf:** the same with geometricError 2.0, as a control that ought to fail.
- **Runs:**
  - **Headless sweep:** the library ran headless in Node, with tile content stubbed out because only the traversal matters. The camera was placed at 41 distances (100–420 m, the band where an L1 tile's error crosses the threshold) and 4 headings around the Kaiapoi Domain viewpoint target. That is 164 positions, at `errorTarget` 16 (as CesiumJS) and 8 (Giro3D's default).
  - **Browser:** a load of both variants in Giro3D itself at the viewpoint: 9 L3 tiles and 34,188 triangles in each, with no errors.
- **Reproducing:** `tools/spikes/giro3d-empty-nodes/` (not part of the build).

## Results

| Variant | Positions | Visible tiles differing from collapsed |
|---|---|---|
| strict (empty L2, error 4.0), target 16 | 164 | **0** |
| strict (empty L2, error 4.0), target 8 | 164 | **0** |
| stricthalf (empty L2, error 2.0), target 16 | 164 | 102 (up to 9 L3 tiles missing) |

- **Why the strict tree works in Giro3D:**
  - **The rule:** since NASA-AMMOS/3DTilesRendererJS#1304, a tile whose geometric error is at least that of its nearest ancestor that can stop refinement is marked "unconditionally refine". The traversal never stops at such a tile (`traverseFunctions.js`, `resetFrameState`).
  - **Our empty L2 nodes** have the same error as L1, so they are always passed through, and their L3 children are displayed.
  - **CesiumJS** has no such rule, which is why ADR 0016 needed the collapse.
- **Why the control fails:** with half the error, the L2 nodes become ordinary stopping points. An empty leaf counts as "ready" (`!hasContent`), so the L1 parent hides its blocks while the leaf draws nothing. This is the CesiumJS failure, reproduced in Giro3D.

## Decision

1. **Keep the collapse.** The collapsed tree works in both CesiumJS and Giro3D. A strict quadtree would work in Giro3D only because of that library rule, and would still break CesiumJS. It would also depend on the empty nodes keeping exactly their parent's error. There is nothing to gain by restoring it.
2. **Rule for future layers:** an empty intermediate node, if one is ever needed, must carry its parent's geometric error and must not be shown in CesiumJS without the collapse. The unit test that asserts no empty node exists below the layer root stays.
3. **Two integration notes for Giro3D users** (to the viewer README when a Giro3D viewer is added):
   - **Use an absolute tileset URL.** With a relative one (`collapsed.json`), Giro3D 3.0.0 resolved content URIs as if the JSON file were a folder (`collapsed.json/bld/tiles/…`), and every tile request returned 404. `new URL(url, location.href).href` fixes it.
   - **Far views show no buildings.** Beyond about 3 km at `errorTarget` 16 (about 5 km at 8), the buildings root (geometricError 60, no content) meets the target. The layer then shows nothing in both variants and in CesiumJS alike. This follows from the root's geometric error, not from the empty nodes.
