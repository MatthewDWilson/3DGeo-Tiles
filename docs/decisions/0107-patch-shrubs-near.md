# ADR 0107: Low vegetation patches as instanced shrubs close up (opt-in)

- **Status:** proposed (PR #75). The owner chose this option on hub #24 (2026-12-22): "(a) shrubs up close as recommended".
- **Date:** 2026-12-22
- **Related:** ADR 0101 (detail distance, near/mid/far), ADR 0100 (global lattice), ADR 0106 (smoothed outlines)

## Context

Even with smoothed outlines (ADR 0106), low regrowth is drawn as flat slabs with vertical sides. These look wrong close up. The owner's direction for vegetation (hub #24) is individual plants close up and a surface from a distance, with a gradual switch.

## Decision

- **New setting:** `vegetation.instancing.patch_shrubs` (off unless `models` is set). It applies only when instancing is on.
- **Where shrubs replace the slab:** in the near detail tiles (ADR 0101: within `near_distance_m`, 150 m by default), each `canopy_patch` is drawn as instanced shrubs instead of its slab. With the twins (the default), the mid-range level carries the same shrubs (`mid_range`, default true), so the switch to the slab moves out to the detail distance (1 km by default), as for the trees. The far levels keep the smoothed slab.
- **Placement:**
  - Shrubs stand on the global jittered lattice (ADR 0100, `chm.lattice`) at `spacing_m` (3 m on Tapajós), inside the patch outline.
  - Each point is taken by exactly one tile (half-open bounds), so a patch split across tiles has no doubles or gaps.
  - Ground and height come from the patch's relief grid (`canopy_relief`), or from its single height. Points lower than `min_height_m` are skipped.
- **Form:**
  - The model is chosen from `models` by a hash of the lattice index. By default (`form: twin`) a shrub is that model's opaque low-poly twin from the mid range (ADR 0101), whose colour already matches the far form; this needs `mid_range` on. `form: detail` draws the full model.
  - The scale follows the height. Crowns are widened to `crown_overlap` × spacing, up to 2.5 × a tree's width at that height, so the cover reads as the patch.
  - The colour comes from the style's crown palette.
- **Not new features:** each shrub carries its patch's properties, so picking it shows the patch. The companion and feature counts are unchanged.
- **Default products:** unchanged. The fingerprint gains `patch_shrubs` only where it is set.

## Evidence (Tapajós TAP_A03, amazon style, instancing on, 2026-12-22)

| | value |
|---|---|
| regrowth patches | 1,685, 0.234 km² |
| shrubs (3 m lattice; the four canopy-filler twins) | 26,042 |
| near detail tiles | 401; largest 0.20 M triangles (budget 2 M), none over |
| near tiles, total | 56.8 MB |
| mid-range tiles with the same shrubs | 88; largest 0.27 M triangles; 25.2 MB in all |
| validator / QA | 0 errors / pass |

`docs/evidence/amazon/tapajos-patch-shrubs.jpg` shows the same view at 140 m:
- **Left:** the smoothed slab, from a build without instancing, so its background trees are the merged form.
- **Centre:** the shrubs as full models. They read dark slate. Screen pixels averaged (62, 81, 56) against the palette's (64, 96, 47): darker, and bluer than red.
- **Right:** the twins (the default). They give rounded green crowns in the tone of the surroundings, and the near view's mean moves from (65, 83, 56) to (71, 90, 59). The largest near tile falls from 1.35 M to 0.20 M triangles.

**What was tried:**
- **Sparser and narrower:** a 4 m lattice with tree-width crowns (14,679 shrubs) looked far too sparse beside the slab it replaced.
- **Bent leaf-card normals** (out from the crown centre and lifted up, as on the twins): this changed the screen colour by only about 2 levels, so it was reverted. The darkness comes from the models: a canopy filler's crown is 316 triangles of leaf cards with a texture 32% opaque. At shrub size, the view goes through them to bark and shaded interior.
- **Açaí palm:** dropped from the shrub mix, because its twin keeps its cutout fronds and showed as dark specks.

## Consequences

- Close up, regrowth is made of plants, at a small cost: the patches cover a small area.
- **Colour:** settled for shrubs by using the twins. The full Amazon models still render darker close up, for the same reason (sparse leaf cards); that belongs to the models (ADR 0101, 0096).
- **The switch:** shrubs and slab now meet at the detail distance, as the trees do. `docs/evidence/amazon/tapajos-patch-shrubs-mid.jpg` shows 450 m: the slab's pale outlines (left) against shrubs continuous with the forest (right). The cost is about 26 k twins over the whole AOI.
