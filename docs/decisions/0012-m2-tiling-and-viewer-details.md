# ADR 0012: M2 details the plan leaves open (tiling, viewer, headless tests)

- **Status:** Accepted (2026-12-09, M2)
- **Plan:** §5.2–5.4, §5.9, §10 (risk: headless WebGL)

## Decisions

1. **Geometric error of content-less nodes.** A quadtree node without content (for example L0 and
   L2 in `buildings`) inherits its parent's `geometricError`. It therefore refines exactly when its
   parent would, and a child never has a larger error than its parent. Nodes are created only for
   content cells and their ancestors.
2. **Bounding volumes.** Layer boxes are axis-aligned in the anchor ENU frame, padded by 1 cm and
   rounded outward to whole millimetres. Root-tileset `region`s are computed from the 8 box corners,
   with a 1 m height margin and about 0.6 m in angle, to cover the curvature between the ENU plane
   and the ellipsoid.
3. **All-empty STRING columns are left out of a GLB's property table.** A glTF bufferView cannot be
   0 bytes long. The schema still declares the property, and the companion layer holds the full
   record. For example, `style_profile` is empty until M9.
4. **Feature-id attribute.** UNSIGNED_SHORT with `byteStride` 4 below 65,535 features, FLOAT above
   that (both allowed by §5.4).
5. **`asset.generator`** is not a 3D Tiles property. The generator string goes in `asset.extras.generator`.
6. **Viewer layer toggles** use a `Cesium3DTileStyle` `show` expression on `feature_type`, so the
   root `tileset.json` stays the single entry point. Each layer maps to its feature types (§5.5).
7. **Waiting for tiles in tests.** `window.__test.waitForTiles` requires `tileset.tilesLoaded` to hold
   for 20 consecutive frames. Right after a camera jump CesiumJS defers requests while the camera is
   moving (`cullRequestsWhileMoving`), so `tilesLoaded` briefly reads true with nothing requested.
   The first version of the test picked empty space because of this.
8. **Headless WebGL in WSL works, but start-up is slow.** Chromium 159 (Playwright 1.65.3) with
   `--use-angle=swiftshader --enable-unsafe-swiftshader` gives WebGL2 on SwiftShader (Vulkan) at the
   first attempt, so the plan §10 fallback is not needed. However, about 1 launch in 3 stalls for
   50–100 s inside the first `getContext('webgl2')`. Stalls were seen with the default flags, with
   SwiftShader, with SwiftShader and Vulkan disabled, with `--disable-gpu`, and with D-Bus disabled
   (`DBUS_SESSION_BUS_ADDRESS=disabled:`). `--use-angle=swiftshader-webgl` did not stall, but was
   tried only twice, which is too few to conclude anything. It happens with an idle CPU, so it is a wait and not computation. Mitigation:
   the viewer tests share one page per module and use 300 s timeouts. The cause is still open.
9. **CesiumJS comes from jsDelivr** (pinned 1.148.1), as §5.9 says. The viewer tests therefore need
   internet access, like CI's package installs. They do not use the `network` marker, which is about
   source data. Vendoring CesiumJS stays optional.
10. **`serve`** binds to `127.0.0.1` by default and serves the viewer at `/` and the product at
    `/tiles/`. It does no per-request logging.

> **Note (2026-12-14):** item 1 no longer holds. Content-less nodes below a layer root are not written: their children are attached to the nearest ancestor with content (see ADR 0016 item 13, kept after the Giro3D check in ADR 0025, and `tiles/tileset.py:_node_json`).
