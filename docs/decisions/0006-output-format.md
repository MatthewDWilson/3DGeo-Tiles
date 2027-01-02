# ADR 0006: Output format: own GLB writer, explicit quadtree, no POC optimisation

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D9, D10, D13, §5.2–§5.4

## Decision
- GLB content written by our own module on pygltflib, with `_FEATURE_ID_0`, `EXT_mesh_features` and `EXT_structural_metadata`.
- `tileset.json` by our own writer: explicit quadtree, external tileset per layer under one root.
- No mesh optimisation in the POC. gltfpack is forbidden on metadata tiles; glTF Transform (M10) only with the 8-byte realign step and the validator gate.
