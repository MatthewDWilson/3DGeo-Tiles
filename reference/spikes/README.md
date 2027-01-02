# Research spikes (2026-12-08)

Throwaway scripts written during the plan review to test the 3D Tiles toolchain by hand.
They are **reference material, not production code**. See `claude-implementation-plan.md` §5.4.

| File | What it showed |
|---|---|
| `make_glb_with_metadata.py` | pygltflib can write a GLB with `_FEATURE_ID_0`, `EXT_mesh_features` and an `EXT_structural_metadata` property table (UINT32, FLOAT32, STRING columns), plus a `tileset.json` whose root `transform` is an ENU->ECEF frame. Passed `3d-tiles-validator` 0.6.1 with 0 errors. Usage: `python make_glb_with_metadata.py <pygltflib_path> <out_dir> [featureCount]` (expects `<out_dir>/content/`). The coordinates in it are a test location in central Christchurch, not the AOI. |
| `realign_glb_bufferviews.py` | glTF Transform 4.5.1 output packs property-table bufferViews tightly, so the validator reports `METADATA_INVALID_ALIGNMENT`. This script moves every bufferView to an 8-byte boundary. It fixed `weld`/`draco` outputs. It does **not** handle `EXT_meshopt_compression` (meshopt output was still invalid). |

Key lessons (also in the plan): gltfpack strips both metadata extensions; trimesh round-trips corrupt them;
integer vertex attributes need 4-byte element alignment (byteStride 4 for UINT16 `_FEATURE_ID_0`).
