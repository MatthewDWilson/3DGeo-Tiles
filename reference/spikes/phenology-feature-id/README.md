# Spike: a labelled instance feature-ID set in a CesiumJS CustomShader (ADR 0092)

**Question:** can a CustomShader read a per-instance value from an `EXT_mesh_gpu_instancing` tile? CesiumJS 1.148.1 drops custom instance attributes (`_PHENOLOGY`), as `InstancingPipelineStage.js` shows.

**The test** (2026-12-21):
- `make_tileset.py <dir>` writes one 4 m cube instanced three times, at Christchurch.
- `_FEATURE_ID_0` is 0, 1, 2 (label `tree`). `_FEATURE_ID_1` is 10, 20, 30 (label `phenology`), with no property table.
- `index.html` applies a CustomShader that sets red to `featureIds.phenology / 30`, unlit.
- `render.py <dir> <png>` serves the page with the pinned Cesium build and screenshots it in headless Chromium, with the viewer tests' settings.

**Result:**
- The three cubes render in three reds: mean 155, 209 and 229 (10/30, 20/30 and 30/30 after sRGB encoding).
- The label alias reaches the shader as `fsInput.featureIds.phenology`.
- The 3D Tiles validator reports 0 errors and 0 warnings on the tileset.

**Second test, the same day:**
- A plain, non-instanced copy of the cube sits beside the three.
- The shader body is wrapped in `#ifdef HAS_INSTANCING`, which CesiumJS defines only for instanced models.
- **Result:** the plain cube renders grey and untouched, with no shader error. Without the guard, a primitive that lacks the `phenology` set would fail to compile. CesiumJS checks metadata use per primitive, but not feature-ID use (`CustomShaderPipelineStage.js`).

So a tree's phenology code can travel as a second instance feature-ID set, and the shader can sit on the product's root tileset.

Run it as `3dgeo-heavy pixi run python reference/spikes/phenology-feature-id/render.py <dir> <png>`, after `make_tileset.py <dir>` and copying `index.html` into `<dir>`.
