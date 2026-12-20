# ADR 0087: 3D Tiles 2.0: stay on 1.1 output, guard the inputs, make the version a setting

- **Status:** accepted. The owner's task, hub #20, 20 December 2026. The owner asked for "ADR 0086", but that number is taken by instancing phase 1.
- **Scope:** inputs (`sources/tiles3d.py`, `buildings/official.py`) and the output version (`tiles/tileset.py`, `config/pipeline.yml`). No 2.0 output, no glTF 2.1 writing, no 2.0 reader, no new content types.

## Context
- **3D Tiles 2.0** is in the final stage of OGC approval:
  - It is baselined on glTF 2.1 and drops the legacy formats (b3dm, i3dm, pnts, cmpt).
  - It brings vector tiles, Gaussian splats, voxels and time-dynamic content into the core.
  - A 2.0 tileset should use a glTF 2.1 entry document, but may keep a `tileset.json`.
  - Cesium ion offers 2.0 output as a technology preview.
- **Our output** (main at 0.22.1) is GLB only, uses standard EXT/KHR extensions and `EXT_mesh_gpu_instancing` (no i3dm), and writes `asset.version` "1.1".
- **Our inputs:** the `tiles3d` adapter reads official building tilesets (swissBUILDINGS3D, ACT BD-L-BATI3D) as b3dm or GLB.
- **Gaps before this ADR:**
  - A 2.0 tileset would have been walked as if it were 1.x.
  - A glTF entry document failed with an obscure `KeyError: 'root'`.
  - A leaf whose type is not read (`.gltf`, `.pnts`, ...) was skipped silently. Coverage comes from the declared extents of the external tilesets, so its buildings went missing with no warning.
  - A tile's 1.1 multiple `contents`, or a content URI with a query string, was also skipped silently.
  - The GLB reader parsed the 32-bit header without checking the container version. glTF 2.1's 64-bit GLB (container version 3) would have been misread.

## Checks made for this ADR
- **Our viewer, CesiumJS 1.148.1.** Its exact bundle (`Cesium.js`, `VERSION="1.148.1"`, engine 26.7):
  - `Cesium3DTileset.loadTileset` rejects a `tileset.json` whose `asset.version` is not 0.0, 1.0 or 1.1: "The tileset must be 3D Tiles version 0.0, 1.0, or 1.1".
  - `loadTilesetFromGltf` reads a glTF 2.1 entry document (`root.tileset.gltf`): "The glTF asset must be version 2.1".
  - So the viewer loads 2.0 tilesets **only through a glTF entry document**. Writing `"2.0"` into our `tileset.json` would break it.
- **EDDIE's Terria frontend:** image `terriamap:0.4.6`, `terriajs` 8.12.2 with `terriajs-cesium` 23.0.2. Its `Cesium3DTileset` has the same check ("0.0, 1.0, or 1.1"), so it rejects a 2.0 `tileset.json`. Whether its fork has a glTF entry path is not checked here.
- **Validator, pinned 3d-tiles-validator 0.6.1:** the `kaiapoi_small` fixture product, with every `asset.version` set to "2.0", gives 6 errors: `ASSET_VERSION_UNKNOWN`, "The asset version is 2.0, known versions are 0.0,1.0,1.1". The unmodified product has 0 errors.
- **Not checked:** Giro3D and 3d-tiles-renderer.

## Decision
1. **Stay on 3D Tiles 1.1 output.**
2. **Output version is a setting:** `tiles.version` in `config/pipeline.yml`, default `"1.1"`.
   - `tiles/tileset.py:tiles_version(config)` accepts only `SUPPORTED_TILES_VERSIONS = ("1.1",)`. Any other value raises before the first stage runs, with a message pointing here.
   - Every stage that writes a tileset (terrain, buildings, transport, water, barriers, vegetation, tiles; flag `writes_tileset`) passes the setting to `layer_tileset`/`root_tileset`.
   - **Fingerprint:** the version enters these stages' fingerprints **only when it is not the default**. The tiles stage's config section leaves out `version` at its default. So adding the setting kept every fingerprint, product ID and file, and any later value rebuilds every stage that writes a tileset.
3. **Input guard** (`sources/tiles3d.py`). Every tileset document fetched, root and external, is checked:
   - **Versions:** `asset.version` 1.0 or 1.1. Anything else is a `CoverageError` such as "`<url>`: 3D Tiles 2.0 not supported yet (ADR 0087)".
   - **Missing `asset.version`:** required by the spec, but read as 1.0 with a warning, as before. CesiumJS rejects such a tileset, so no real publisher omits it.
   - **Not a tileset:** a document without a `root` tile fails. If it looks like glTF, the message says "a glTF entry document (3D Tiles 2.0)". A `.gltf` or `.glb` entry URL fails before it is fetched.
   - **Implicit tiling** (`implicitTiling`) fails: its templated content URIs are not walked.
   - **Leaves:** a leaf content of a type other than `.b3dm` or `.glb` fails instead of leaving a gap. Inner content of any type is still skipped: with REPLACE refinement, the leaves below hold the full detail.
   - **Also read now:** 1.1 multiple `contents`, and URIs with a query string (the suffix is taken from the path).
4. **GLB guard** (`buildings/official.py`): the GLB container version must be 2. Any other value (glTF 2.1's 64-bit GLB is 3) raises `UnsupportedContentError`, which names the tile.
5. **Conditions for adding a 2.0 output mode.** All must hold:
   - **(a)** OGC ratifies 3D Tiles 2.0.
   - **(b)** A 3d-tiles-validator release supports 2.0. The validator is our QA gate, and 0.6.1 rejects 2.0 (above).
   - **(c)** 2.0 loading is confirmed in EDDIE's Terria frontend and in Giro3D / 3d-tiles-renderer. Today Terria's Cesium rejects a 2.0 `tileset.json`.
   - **(d)** We need something only 2.0 gives: glTF 2.1 scene composition, GLBs over 4 GiB, or 2.0-core vector, splat or time-dynamic content.
   - **Form of the output:** CesiumJS reads 2.0 only through a glTF 2.1 entry document. So a 2.0 output mode means writing that entry document (glTF 2.1), not just changing `asset.version`. That is a larger step than a config switch, and it is out of scope here.
6. **Inputs:** swisstopo and ACT may re-tile as 2.0. The guard makes that fail clearly. A 2.0 reader (glTF 2.1 entry documents and 64-bit GLB) waits until a publisher actually switches.
7. **Future content types:** vector tiles, splats and time-dynamic content should use the 1.1 extensions that carry into 2.0 (for example `3DTILES_content_gltf_vector`, the KHR Gaussian splat extensions, `EXT_primitive_voxels`), not custom formats.

## Evidence
- **Unit tests** (`tests/unit/test_tiles_version.py`):
  - 1.0 and 1.1 are read; a 2.0 root tileset and a 2.0 external tileset each fail, naming the document.
  - A glTF entry document fails, by content and by URL (with nothing fetched).
  - A non-tileset fails; `.gltf`, `.pnts`, `.i3dm` and `.cmpt` leaves fail; inner `.pnts` content is skipped.
  - 1.1 `contents` and query strings are read; implicit tiling fails; a missing `asset.version` reads as 1.0.
  - GLB container version 2 is read; version 3 fails, whether bare or inside a b3dm.
  - `tiles_version`: the default, and the rejection of 2.0. `pipeline.yml` names the default. An unsupported version stops the pipeline before any stage runs.
  - Fingerprints are unchanged by the default and changed by another value, for the stages that write tilesets only.
  - The tilesets carry the version, and the EDDIE plugin tests' copy of the default matches.
- **The existing Luxembourg/Zurich b3dm tests are unchanged** and pass.
- **Byte-identity:** the `kaiapoi_small` fixture product built on `main` (0.22.1) and on this branch:
  - Every stage fingerprint in the manifest is identical, so the product ID is the same.
  - Every terrain, transport, water and vegetation file is byte-identical (the fixture has no barriers layer).
  - Only the roofer-built buildings files differ (with their companion rows and the manifest's file hashes). Two runs of the same code differ in the same files (ADR 0016).

## Consequences
- **A 2.0 source fails at `resolve`** with a message naming the document and this ADR, not part-way through a build.
- **Turning on 2.0 output later** means widening `SUPPORTED_TILES_VERSIONS` and writing a glTF 2.1 entry document. The fingerprints already rebuild every stage that writes a tileset.
- **Tests and scripts read the version** from `DEFAULT_TILES_VERSION` or `tiles_version(config)`. The EDDIE plugin, which does not import the core (ADR 0060), keeps a copy that a core test checks.
