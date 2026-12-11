# ADR 0026: Compression in our GLB writer

- **Status:** accepted on dev PR 24 (2026-12-11): option **B** (quantization + meshopt, MIT dependency), **falling back to A** (quantization only) if the dependency breaks.
- **Date:** 2026-12-11
- **Context:**
  - **Item:** M10 item 7, "compression in our GLB writer" (R4, dev issue 16).
  - **What the plan says:** plan D13 and §7 M10 planned compression as a post-process: glTF Transform 4.5.1 (`weld`, `draco`) plus our 8-byte realign step, with "meshopt waits until realign supports it".
  - **Why that was the route:** the post-process was needed because gltfpack strips our metadata extensions (C14), and glTF Transform breaks the 8-byte alignment.
  - **What the R4 wording asks:** compression **in our writer**, which avoids both problems. Our writer keeps the metadata and alignment, because it writes them.
  - **The hygiene rule:** the M1 repository-hygiene test also forbade the conda `meshoptimizer` package alongside gltfpack.

## What was built (this PR)

1. **`GltfEncoding(quantize, meshopt)`**, set by a new top-level `gltf` section in `pipeline.yml` and part of the fingerprint of every stage that writes GLBs (`writes_glb`). The code default is plain, so `GltfEncoding()` writes exactly what was written before; `config/pipeline.yml` turns both options on (option B below).
2. **`quantize`: `KHR_mesh_quantization`.**
   - **POSITION:** SHORT, with one uniform scale and an offset on the node. The step is the primitive's largest extent / 65,534: about 4 mm on a 256 m L3 tile and 16 mm on a 1 km L1 tile. A uniform scale keeps normals correct under the node transform.
   - **NORMAL:** normalized BYTE. Both attributes are padded to 4-byte elements.
   - **Unchanged:** texture coordinates (metric, repeating), colours and feature IDs.
   - **Terrain keeps FLOAT positions.** Its texture coordinates must stay an exact affine function of its positions: the alignment QA allows 0.01 px, and quantization gave 0.0128 px. Quantization would save about 1% on a layer that is mostly JPEG anyway.
3. **`meshopt`: `EXT_meshopt_compression`.**
   - **What is encoded:** every vertex-attribute bufferView (`ATTRIBUTES` mode) and every index bufferView (`TRIANGLES` mode) is encoded into buffer 0, with a data-less fallback buffer, as the extension specifies.
   - **What stays plain:** images and property tables. The metadata extensions are untouched.
   - **Encoder:** the conda-forge `meshoptimizer` 1.3 library (MIT), called through `ctypes`. Vertex codec version 0 and index codec version 1 are set explicitly, as `EXT_meshopt_compression` defines them.
   - **Packing:** GLBs with a fallback buffer are packed by our own code, because pygltflib merges buffers.
4. **Both extensions go in `extensionsRequired`.**
5. **The package's reader** (QA and tests) decodes meshopt views and applies the node transform, so every downstream check reads the same mesh as before.

## Evidence (Kaiapoi POC, textured product of item 3)

| Layer | Plain | Quantized | Quantized + meshopt |
|---|---|---|---|
| Buildings | 74.9 MB | 59.8 MB (0.80) | 38.0 MB (0.51) |
| Terrain (FLOAT positions in the final build) | 99.3 MB | 98.4 MB (0.99) | 94.7 MB (0.95) |
| Transport | 18.1 MB | 12.8 MB (0.71) | 4.0 MB (0.22) |
| Vegetation | 61.3 MB | 47.1 MB (0.77) | 22.1 MB (0.36) |
| Water | 3.2 MB | 2.3 MB (0.73) | 0.6 MB (0.20) |
| **Product** | **262.3 MB** | **226.0 MB (0.86)** | **165.2 MB (0.63)** |

The quantized column quantized terrain too. The last column is the final build (`42ee3c4e94b4b7e2`), with terrain positions FLOAT.

- **Largest GLB per layer (final build):** buildings 1.00 MB, terrain 1.19 MB, transport 0.31 MB, vegetation 1.39 MB, water 0.08 MB.
- **Determinism:** after deleting the terrain, transport, water and vegetation work dirs, all 289 GLBs were rebuilt byte-identical. Buildings are excluded because of roofer (ADR 0016).
- **Viewer suite:** 13 of 13 passed against the final product. Screenshots of the bridge and town-centre views look like the uncompressed product.

- **Validator:** 0 errors and 0 warnings for all three.
  - **Quantized:** the glTF validator fully checks `KHR_mesh_quantization`.
  - **The gap:** the validator **cannot decode `EXT_meshopt_compression`**. It reports the extension as unsupported (INFO) and the compressed views as "may be unused". So with meshopt, the geometry inside the compressed views is not checked by the validator.
  - **What covers it:** our reader decodes it, and the round-trip test checks it for every encoding, and the product QA and the viewer suite read it.
- **CesiumJS:** at three building viewpoints the compressed product renders like the plain one, with a mean absolute difference of 0.15–0.22 grey levels and 0.01–0.04% of pixels differing by more than 30. Quantization moves vertices by millimetres.
- **Unit tests:** a round trip for each encoding (indices up to triangle rotation, feature IDs, colours, texture coordinates exact; positions within half a step); property tables unchanged; deterministic; validator 0 errors.

## Options for the human

- **A. Quantization only:** −14% product, no new dependency, fully validated.
- **B. Quantization + meshopt (this PR's default):** −37% product (buildings −49%, vegetation −64%, transport −78%).
  - **New dependency:** the MIT `meshoptimizer` library.
  - **Hygiene rule:** narrowed from "no meshoptimizer" to "no gltfpack": the `gltfpack` package stays forbidden in the lock, and a new test asserts no `gltfpack` binary is on the path.
  - **Validation:** partly unvalidated by the glTF validator (see above).
  - **Clients:** CesiumJS and three.js (Giro3D) decode it.
- **C. Plan D13 as written:** glTF Transform `draco` plus a realign post-process. Draco sizes were not measured here. The post-processing step has to be realigned and re-validated, and a decoder (Draco WASM) must be shipped with the viewers.

The recommendation is B, or A if an extension that the validator cannot check is unacceptable.

## Decision (dev PR 24, 2026-12-11)
The human chose **B, with a fallback to A in case the dependency breaks**.

**Self-test.** `meshopt.available()` loads libmeshoptimizer once per process and round-trips a small vertex buffer and index buffer. It returns the reason if any of these fails:
- the library is missing or does not load;
- a symbol is missing;
- an encode or decode fails;
- the round trip comes back different.

**Effective encoding.** `gltf.writer.effective_config` turns `meshopt` off when the self-test fails, and logs one warning: `meshopt unavailable, writing quantization only`. `GltfEncoding.from_config` and the stage fingerprints (`pipeline/runner.py`) both use the effective config. So a fallback build is byte-for-byte option A, and it never reuses or mixes with cached meshopt tiles; when the library works again, the stages rebuild with meshopt.

**Visible in QA.** `qa-report.json` → `output.encoding` counts the GLBs that use `EXT_meshopt_compression` and `KHR_mesh_quantization`, and `qa-report.md` prints them. A fallback build shows `meshopt: 0`.

**Tests:**
- `test_meshopt_self_test_passes`;
- `test_meshopt_falls_back_to_quantization_only`: a simulated broken library gives exactly option A's bytes;
- `test_encoding_census`.
