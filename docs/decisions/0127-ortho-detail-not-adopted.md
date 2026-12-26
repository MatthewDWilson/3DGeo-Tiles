# ADR 0127: Orthophoto detail on paved and bare ground: tried, not adopted

- **Status:** accepted (a record of a spike; no code is merged and no product changes).
- **Date:** 2026-12-27
- **Related:** ADR 0033 (generated ground textures), ADR 0110 (ground detail), ADR 0120 (opt-in budget); backlog item "an ortho-detail option on paved or bare ground" (hub #41, 23 December 2026)

## Context

The ground texture is generated (ADR 0033). The orthophoto gives only a blurred colour, because a photo copied onto the ground shows cars, roofs and shadows lying flat. Paved and bare ground then looks smooth: no painted lines, joints, patches or stains.

The idea was a style option that lays the photo's fine brightness pattern back over the generated texture, only where the ground is paved or bare and nothing stands on it.

## What was tried

A style key `ground.ortho_detail` (branch `h3-ortho-detail`, not merged):

- **Pattern:** the photo's brightness over its own 1.5 m blur, limited to 15% either way. Colour stays generated.
- **Where:** pixels of the listed materials (paved, asphalt, bare, gravel) that pass the existing evidence masks (building footprints, road and water corridors, anything above 1.5 m in the surface model), plus a stricter 0.5 m height mask and a shadow mask.
- **Attempt 1:** also the bare share of unmapped ground and the paved share of gardens.
- **Attempt 2:** only ground mapped as one of the materials, and the pattern fades out over 1.5 m at the edge of each clear patch.

Both were built for the Christchurch 500 m sub-area and Porirua (validator: 0 errors, 0 warnings) and compared with a build without the key.

## Results

| | Christchurch 500 m | Porirua |
|---|---|---|
| Product, attempt 1 | +45 KB (+0.6%) | +1.66 MB (+1.3%) |
| Terrain layer, attempt 1 | +1.7% | +4.6% |
| Terrain layer, attempt 2 | +0.5% | +1.9% |
| Mean frame time, attempt 1 (8 fixed views) | 342 → 352 ms | 827 → 806 ms |

- **Cost is not the problem.** It is far below the 33 to 63% that grain in the texture cost (ADR 0110), because only a small share of the ground takes the pattern.
- **The look is the problem** (`docs/evidence/street-realism/ortho-detail/pairs.jpg`, the ground textures seen from above):
  - **Scraps, not surfaces.** After the masks, clear paved ground is a set of small patches. On Christchurch's cleared lots the pattern arrives as disconnected pieces of rubble, kerb and old markings.
  - **Clutter, not paving.** On open ground the photo's fine pattern is mostly scrub and stones. On a Porirua hillside it shows as a speckle in irregular patches, in both attempts.
  - **Attempt 2 removes most of it.** With mapped materials only and soft edges, the Christchurch texture is almost what it was without the key.
  - **Hardly visible from the street.** In the 8 fixed Christchurch views of attempt 1 the difference shows in two views from 20 m, as faint blotches on open lots, and in none from eye height. The Porirua views were not compared one by one.
- **Not tested:** a site with large, clean, mapped paved areas (an airport apron, a port). The pattern may be worth more there.

## Decision

- **Not adopted.** The key is not merged. The branch stays for reference.
- **Paved-ground detail should come from sources that know what they show:**
  - painted markings from LiDAR intensity, which the spike of 23 December found clear at 21 points/m² (Christchurch);
  - a generated paving pattern from mapped surface tags (`surface=paving_stones`, `sett`, `concrete:plates`);
  - the generated grain of ADR 0110, which is already an option.

## Alternatives considered

- **A third attempt with a larger minimum patch size:** it would remove the scraps and leave almost nothing, as attempt 2 shows.
- **Full photo colour on paved ground:** brings back flat cars wherever the surface model and the photo differ in date.
