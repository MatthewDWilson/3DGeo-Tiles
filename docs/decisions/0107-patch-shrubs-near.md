# ADR 0107: Low vegetation patches as instanced shrubs close up (opt-in)

- **Status:** proposed (PR #75). The owner chose this option on hub #24 (2026-12-22): "(a) shrubs up close as recommended".
- **Date:** 2026-12-22
- **Related:** ADR 0101 (detail distance, near/mid/far), ADR 0100 (global lattice), ADR 0106 (smoothed outlines)

## Context

Even with smoothed outlines (ADR 0106), low regrowth is drawn as flat slabs with vertical sides. These look wrong close up. The owner's direction for vegetation (hub #24) is individual plants close up and a surface from a distance, with a gradual switch.

## Decision

- **New setting:** `vegetation.instancing.patch_shrubs` (off unless `models` is set). It applies only when instancing is on.
- **Where shrubs replace the slab:** in the near detail tiles (ADR 0101: within `near_distance_m`, 150 m by default), each `canopy_patch` is drawn as instanced shrubs instead of its slab. The mid and far levels keep the smoothed slab.
- **Placement:**
  - Shrubs stand on the global jittered lattice (ADR 0100, `chm.lattice`) at `spacing_m` (3 m on Tapajós), inside the patch outline.
  - Each point is taken by exactly one tile (half-open bounds), so a patch split across tiles has no doubles or gaps.
  - Ground and height come from the patch's relief grid (`canopy_relief`), or from its single height. Points lower than `min_height_m` are skipped.
- **Form:**
  - The model is chosen from `models` by a hash of the lattice index.
  - The scale follows the height. Crowns are widened to `crown_overlap` × spacing, up to 2.5 × a tree's width at that height, so the cover reads as the patch.
  - The colour comes from the style's crown palette.
- **Not new features:** each shrub carries its patch's properties, so picking it shows the patch. The companion and feature counts are unchanged.
- **Default products:** unchanged. The fingerprint gains `patch_shrubs` only where it is set.

## Evidence (Tapajós TAP_A03, amazon style, instancing on, 2026-12-22)

| | value |
|---|---|
| regrowth patches | 1,685, 0.234 km² |
| shrubs (3 m lattice) | 26,042 |
| near detail tiles | 401; largest 1.35 M triangles (budget 2 M), none over |
| near tiles, total | 54.4 MB |
| validator / QA | 0 errors / pass |

`docs/evidence/amazon/tapajos-patch-shrubs.jpg` shows the same view at 140 m:
- **Left:** the smoothed slab, from a build without instancing, so its background trees are the merged form.
- **Right:** the shrubs, which read as continuous low regrowth. The slabs start beyond the near range.

A first try at 4 m with tree-width crowns (14,679 shrubs) looked far too sparse beside the slab it replaced.

## Consequences

- Close up, regrowth is made of plants, at a small cost: the patches cover a small area.
- **Open: colour.** The instanced shrubs render darker and bluer than the slab and the merged trees. This is the same instanced-leaf colour mismatch ADR 0101 records for the Amazon trees. Fixing it there fixes both.
- **Open: the switch at 150 m** is still a jump from shrubs to slab. The mid level could carry low-poly shrubs as it does for trees (ADR 0101), at the cost of more instances out to the detail distance.
