# ADR 0088: Instanced detail trees, phase 1 (part A2): retuned pine, photo textures from NZ open images, models as data

- **Status:** accepted (Phase 2 next step A, part A2; the owner's decisions are recorded in ADR 0082, hub #9).
- **Builds on:** ADR 0086 (part A1) and ADR 0082 (the spike).
- **Scope:** still opt-in (`vegetation.instancing.enabled: false` by default). No default product changes: with instancing off, every fingerprint and file is unchanged.

## Context
ADR 0082 left two items for A2:
- **Retune the pine.** EZ-Tree's "Pine Medium" read as sparse.
- **NZ leaf and bark textures** from licence-clean open images. Each image needs a record of its source, author and licence, and CC BY-SA images go to the owner first.

The leaf and bark textures in A1 were generated, because the textures bundled with EZ-Tree have no stated source or licence.

During A2 the owner added two points (hub #9, 2026-12-20):
- **Structure first.** Species within one crown shape can look very different, so the pipeline must be extensible: species, then shape, then several model variants per shape, with tint and size per species. New species and models should be data, not code. Later inputs must fit without a redesign: optional user species points matched to crowns, and per-context species weights in the style. Beyond this, A2's scope does not grow.
- **Cabbage tree.** The tī kōuka "doesn't look quite right".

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
6. **Models as data** (`vegetation/tree_models.json`). Each entry gives:
   - `name` and `source`: `exported` (from `models_dir`) or `generated` (`instancing.GENERATED_MODELS`);
   - `leaf` and `bark` kinds;
   - `shapes`: the archetypes (crown shapes) it stands in for;
   - `species`: informational for now, and the key for species input later;
   - optional `height_m` [min, max].

   `DETAIL_MODELS` and `EXPORTED_MODELS` are derived from the file. A new model or species is an entry, not a code change.

   `choose_model` keeps the crown-shape choice and also respects a model's height range: a model whose range excludes the tree is chosen only when no model fits. No current entry has a range, so choices are unchanged.
7. **Tī kōuka rebuilt** (`cabbage_tree`):
   - a stout trunk that branches twice into a candelabra;
   - at each tip, a dense, rounded tuft of about 110 arching strap leaves (bent ribbons that droop outward);
   - a skirt of dead leaves hanging below, as its own material `skirt_cabbage`: straw-coloured and not tinted by the palette.

   It has 6,336 triangles (was 304). A photo strap-leaf texture is a follow-up; the candidates are Te Papa scans.
8. **Fingerprint (the fix).** When instancing is on, the vegetation stage's `extra_fingerprint` (ADR 0054) adds what the library is made from:
   - the resolved version;
   - the sha256 of every model file;
   - the `textures.json` digest;
   - the `tree_models.json` digest;
   - an outputs marker.

   With instancing off it adds nothing, so default fingerprints are unchanged. The algorithm version stays at 15.

## Evidence
Christchurch, whole AOI, Canterbury style, shared library 1.1.0 with the photo textures. Both builds pass the validator (0 errors, 0 warnings) and QA, with no tile over budget.

| Build | Time | Peak memory | Detail tiles | Trees | Max triangles per tile |
|---|---|---|---|---|---|
| Leaf-on | 8:23 | 2.3 GB | 1,342 | 68,001 | 1,989,271 |
| Leaf-off (`tree.season.mode: leaf_off`; 34,543 trees bare; evergreen models excluded) | 8:23 | 3.3 GB | 1,309 | 68,001 | 1,823,807 |

- **Model use (leaf-on):**

  | Model | Trees |
  |---|---|
  | jacaranda | 16,438 |
  | aspen | 11,212 |
  | oak | 9,665 |
  | tī kōuka | 8,793 |
  | ash | 8,027 |
  | narrow pine | 7,010 |
  | mature pine | 6,856 |

  In A1 the 13,866 conifers all used the narrow pine; now they split about evenly.
- **GPU:** Windows Edge on the RTX 5070, uncapped (`measure_windows.py --uncapped`), 16 views over the four L3 cells with the most trees. Median 77.9 fps, minimum 61.8 fps. Each of the library's 13 files was fetched once. A1 had a median of 69.5 and a minimum of 62.7 fps, over cells chosen differently.
- **Attribution:** the product's `ATTRIBUTION.md` has a "Tree library textures" section that credits the four photo textures.
- **Renders:** the catalogue has every detail model, the texture swatches, and leaf-on/leaf-off pairs from the same cameras. Oak, ash, aspen and jacaranda go bare; the pines and tī kōuka stay in leaf.
- **Limitation:** because its crown is now rounder, tī kōuka matches more round broadleaf trees (8,793, up from 6,800). That is more than Christchurch has. Species weights per site (after the approved model batch, hub #22) are the fix; until then the choice is by crown shape alone.

## Layering for later (not built in A2)
How the structure extends, so that the owner's later inputs need no redesign:
1. **A tree gets a species,** from the first of these that applies:
   1. a user species point matched to its crown (new input);
   2. per-context species weights in the style (new style section);
   3. none: the shape alone decides, as now.
2. **The species picks its models:** the `tree_models.json` entries listing it, filtered by shape and height. With no entry for the species, the shape's models are used.
3. **Tint and size per species:** an optional species table (palette, height range), consulted before the archetype palette.
4. **Coverage:** the m12 data scan (hub #22: ALTO, CCC trees, tropical sources) decides which species get models first.

## Consequences
- Tree textures can now come from open images, with the credit carried into every product that uses them.
- Adding an image means four steps:
  1. list it in `texture_sources.json` (with a licence checked on its own page);
  2. run `make_textures.py`;
  3. bump `LIBRARY_VERSION`;
  4. ask the owner first if it is CC BY-SA.
- A change to the library's models or textures now rebuilds the detail tiles, never reuses them.
