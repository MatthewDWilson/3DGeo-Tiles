# ADR 0021: Base-colour textures on lit layers (§5.4 amendment) and the foliage texture

- **Status:** accepted. The §5.4 amendment was approved by the human on dev issue 16 (2026-12-10); the PR waits for their review of the result.
- **Date:** 2026-12-11
- **Context:** M10 item 2, "vegetation texture: the current version is smooth green shapes". §5.4 allowed a texture only on the unlit terrain. The human approved:
  - base-colour textures on lit layers (buildings, roofs, trees);
  - roofs: a per-tile ortho atlas;
  - walls and foliage: shared procedural tiling textures, marked `synthetic_appearance = 1`;
  - COLOR_0 kept as the fallback; JPEG for now;
  - validator 0 errors, with budgets and determinism still applying;
  - a prototype on one tile first, with before/after screenshots against the vertex-colour version.

## Decisions

1. **§5.4 amended** (`docs/IMPLEMENTATION-PLAN.md`) as approved: on a lit material, TEXCOORD_0 plus a `baseColorTexture`, which glTF multiplies by COLOR_0. COLOR_0 stays on every vertex.

2. **Writer.**
   - **API:** a `MaterialSpec` may carry its own `TextureSpec` (bytes, MIME type, `repeat`).
   - **De-duplication:** images and textures are shared per distinct `TextureSpec`, so one GLB can hold, for example, a clamped roof atlas and a repeating wall texture. There is one sampler per wrap mode: REPEAT, or CLAMP_TO_EDGE as before.
   - **Unchanged:** the terrain path (`textured=True` plus the GLB-wide `texture`).
   - **Guard:** a textured material without texture coordinates is an error.
   - **Tested:** a lit, vertex-coloured primitive with a repeating texture passes the validator with 0 errors, and the output is byte-deterministic.

3. **Foliage texture (`three_dgeo_tiles/textures.py`).**
   - **Content:** a 256 × 256 JPEG (quality 85, about 10 KB) built from wrapped Gaussian-filtered noise at two scales (clumps and single leaves), with sharpened clump edges and a slight warm shift.
   - **Near white:** the mean brightness is 0.81, so COLOR_0, the style's crown colour, stays the colour.
   - **Tiling and determinism:** it tiles seamlessly because every filter wraps. It is deterministic: fixed PCG64 seed, SciPy and Pillow, all pinned.
   - **Style:** set by the style's optional `tree.foliage_texture` (`seed`, `repeat_m`, `contrast`). A profile without it builds vertex-coloured trees as before. `default@1.2.0` enables it with seed 0, 2 m and 0.45.
   - **Trunks** share the material, and the same texture reads as bark on the brown trunk colour.

4. **Texture coordinates in metres, seamless.**
   - **Seams:** with a foliage texture, each lathe ring (trunks, crowns) gets a duplicated seam vertex.
   - **Around the axis:** u runs to the widest circumference rounded to whole repeats, so the seam matches.
   - **Up the axis:** v is metres above the base.
   - **Poles and cap centres:** they get one vertex per segment, at the segment's middle angle.
   - **Canopy patches:** caps use plan x and y; walls use their arc length, with the closing vertex kept.
   - **Units:** UVs are divided by `repeat_m`.
   - **Tried and rejected (seen in close-ups inside a dense stand):**
     - a single pole vertex: each fan triangle near the crown top spanned the whole texture, which showed as zigzag streaks;
     - a repeat count per ring: neighbouring rings with different counts sheared the texture diagonally.
   - **Without a texture** the mesh is exactly the untextured topology, with no seam or pole duplicates, so a profile without `foliage_texture` builds the same vegetation as before.

5. **Picking, metadata, feature IDs and the companion are unchanged.** Vegetation `algorithm_version` is 3.

## Evidence (Kaiapoi POC)

The comparison uses a control built with the same style `default@1.2.0` minus `foliage_texture`, so every tree has the same seed, archetype and colour. The only difference is the texture.

| | Control (vertex colour) | Textured |
|---|---|---|
| Vegetation tiles | 98 | 98 |
| Triangles | 1,322,103 | same |
| Vertices | 744,369 | 1,187,585 (seams, per-segment poles) |
| Vegetation GLBs | 36.0 MB (max 2.50 MB) | 61.4 MB (max 4.71 MB) |
| Product | 207.6 MB | 232.9 MB |
| Validator | 0 errors, 0 warnings | 0 errors, 0 warnings |

- **Size:** the texture costs 25.3 MB across the layer. That is the duplicated vertices (40 bytes each, now with TEXCOORD_0), the texture coordinates themselves, and one 10 KB JPEG per tile. The largest GLB, 4.7 MB, stays inside the 8 MB §5.8 budget. Compression (M10 item 7) is the remedy if size matters.
- **Backward compatibility:** building with `main`'s untextured `default@1.1.0` reproduces all 98 vegetation GLBs of the bridges product `97bb7ffa` byte for byte.
- **Determinism:** after deleting and rebuilding the textured vegetation, all 98 GLBs are byte-identical.
- **Screenshots:** `docs/evidence/m10/vegetation/before-after.jpg`, against the same-seed control:
  - **One L3 tile** (`nztm-q/3/6137/20302`, 913 trees) from 120 m: the stand gains depth and light and shade, where before it was flat pastel shapes.
  - **A tree close-up:** the crowns read as foliage and the trunks as bark.
  - **Inside a dense stand:** no streaks or seams after the two UV fixes in item 4.
