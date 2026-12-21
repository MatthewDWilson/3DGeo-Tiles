# ADR 0106: Smoothed outlines for low vegetation patches (opt-in)

- **Status:** proposed (PR #75)
- **Date:** 2026-12-22
- **Related:** ADR 0097 (modelled sources), ADR 0100 (crown fill), plan §6.8 step 4

## Context

Low vegetation outside tree crowns is drawn as canopy patches. Each patch is the union of
the CHM cells of one region (`chm.canopy_patches`), so its outline follows the 0.5 m raster
grid. On LiDAR sites the patches are small and the steps are hard to see. On Tapajós, where
the CHM is modelled from a smooth 1 m canopy-height raster, low regrowth covers large areas,
and the steps show as blocky patches and chequered fields of small squares
(`docs/evidence/amazon/tapajos-patch-smoothing.jpg`, left).

## Decision

- **New setting:** `vegetation.patch_smooth_m` (default 0, which means off). When set, each patch outline goes through `chm.smooth_outline` before it is clipped to the AOI and buildings:
  1. a morphological closing by the radius (round joins);
  2. then an opening by the same radius;
  3. then a simplify by a third of it.
- **Narrow patches:** a patch the opening would shrink below half its area keeps the closing alone, so narrow strips are not lost.
- **Height and relief:** unchanged; they still come from the raw CHM over the original region.
- **Default products:** unchanged. The stage fingerprint gains `patch_smooth` only where the setting is on.
- **Product record:** the patch's `reconstruction_method` notes the smoothing.
- **Tapajós:** the profile sets `patch_smooth_m: 2.0`.

## Evidence (Tapajós TAP_A03, amazon style, 2026-12-22)

| | Before (0) | After (2 m) |
|---|---|---|
| canopy patches | 1,699 | 1,685 |
| outline vertices (patches and surfaces) | 161,050 | 33,724 (−79%) |
| patch area | 7.025 km² | 7.035 km² (+0.14%) |
| validator / QA | 0 errors / pass | 0 errors / pass |

## Consequences

- The stair-steps are gone, and the tiles carry about a fifth of the outline vertices.
- **Gaps narrower than about 2 × the radius close.** Sparse regrowth that showed as a chequer of small blocks becomes a continuous patch. The area barely changes, but the near view loses that sparseness.
- **Not solved here:** the patches are still flat-topped slabs with vertical sides. Softer edges, or individual shrubs close up (the owner's near/mid/far direction, ADR 0101), are the next step and need their own decision.
