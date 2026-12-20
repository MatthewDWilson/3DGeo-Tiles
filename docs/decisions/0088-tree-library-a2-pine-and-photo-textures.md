# ADR 0088: Instanced detail trees, phase 1 (part A2): retuned pine, photo textures from NZ open images

- **Status:** accepted (Phase 2 next step A, part A2; the owner's decisions are recorded in ADR 0082, hub #9).
- **Builds on:** ADR 0086 (part A1) and ADR 0082 (the spike).
- **Scope:** still opt-in (`vegetation.instancing.enabled: false` by default). No default product changes: with instancing off, every fingerprint and file is unchanged.

## Context
ADR 0082 left two items for A2:
- **Retune the pine.** EZ-Tree's "Pine Medium" read as sparse.
- **NZ leaf and bark textures** from licence-clean open images. Each image needs a record of its source, author and licence, and CC BY-SA images go to the owner first.

The leaf and bark textures in A1 were generated, because the textures bundled with EZ-Tree have no stated source or licence.

Building A2 also exposed a cache fault. The vegetation stage's fingerprint did not include the tree library, so a build with library 1.1.0 silently reused A1's detail tiles, which reference 1.0.0.

## Decision
1. **Pine.**
   - **Why it was sparse:** mostly the needle texture, where only 22.5% of each card was opaque, rather than the geometry.
   - **New model, `pine_mature`:** "Pine Medium" with committed overrides (`scripts/spike_instancing/presets/pine_mature.json`; `eztree_export.mjs` now takes overrides). It is shaped toward a mature Monterey pine: a lifted, broad, domed crown, with 16,032 triangles against 19,872.
   - **Model choice:** conifers now choose between `pine_medium` (narrow) and `pine_mature` (broad) by crown shape.
   - **Generated needle card:** now drawn as tufts on twigs, about 30% opaque.
2. **Photo textures** (`scripts/spike_instancing/make_textures.py`, `texture_sources.json`; config `vegetation.instancing.textures_dir`):
   - **Sources:** Wikimedia Commons files. Each licence was read from the file's own page, and each file is checked against its Commons sha1 before it is opened.
   - **Processing:** EXIF orientation first, then the listed crop.
   - **Needle card:** an alpha mask taken from a herbarium sheet, with luminance neutralised as for the generated leaves, so the style palette still sets the colour.
   - **Bark:** lighting gradient removed, made tileable (a half-offset copy cross-faded over the seams), 512 px.
   - **Records:** `textures.json` holds each file's sha256 and its credit. The library checks each file against it and copies the records into `library.json`.
   - **Without `textures_dir`:** the generated textures are used, so builds still need no download.

   | Texture | Source | Author | Licence |
   |---|---|---|---|
   | `leaf_needle.png` | *Pinus radiata*, Auckland Museum Herbarium AK251283, One Tree Hill, Auckland (2000) | Ewen Cameron (collector); Auckland Museum | CC BY 4.0 |
   | `bark_pine.png` | Monterey pine trunk, Burnside Escarpment, Albany, Auckland | Bjankuloski06 | CC BY 4.0 |
   | `bark_cabbage.png` | Cabbage tree bark, Auckland Botanic Gardens | Kahuroa | public domain |
   | `bark.png` (broadleaf) | English oak bark, Weimar, Germany | KaiKemmann | CC BY 4.0 |

   - **No CC BY-SA image was needed.**
   - **Broadleaf bark:** no NZ photo with an acceptable licence was found.
   - **Broadleaf and strap leaves stay generated.** The good candidates are Te Papa herbarium scans (CC BY 4.0), which refuse automated download. They could be added later as listed files.
3. **Bark per kind:** materials `bark` (broadleaf), `bark_pine` and `bark_cabbage`. Leaf-off still draws every non-`leaves*` part.
4. **Credit.** CC BY needs the credit wherever the images go.
   - The vegetation stage outputs `asset_credits`, covering every texture not generated here.
   - The tiles stage adds them to `attribution.json` (`assets`) and to a "Tree library textures" section in `ATTRIBUTION.md`.
   - Products without photo textures get neither, so they are unchanged.
5. **Library 1.1.0.**
6. **Fingerprint (the fix).** When instancing is on, the vegetation stage's `extra_fingerprint` (ADR 0054) adds what the library is made from:
   - the resolved version;
   - the sha256 of every model file;
   - the `textures.json` digest;
   - an outputs marker.

   With instancing off it adds nothing, so default fingerprints are unchanged. The algorithm version stays at 15.

## Evidence
Christchurch, whole AOI, shared library 1.1.0 with photo textures:
- validator 0 errors and 0 warnings; QA pass;
- 1,363 detail tiles holding 68,001 trees;
- at most 1,983,136 triangles per tile, none over budget.

Renders, the seasonal comparison and GPU numbers are in the PR (#63).

## Consequences
- Tree textures can now come from open images, with the credit carried into every product that uses them.
- Adding an image means four steps:
  1. list it in `texture_sources.json` (with a licence checked on its own page);
  2. run `make_textures.py`;
  3. bump `LIBRARY_VERSION`;
  4. ask the owner first if it is CC BY-SA.
- A change to the library's models or textures now rebuilds the detail tiles, never reuses them.
