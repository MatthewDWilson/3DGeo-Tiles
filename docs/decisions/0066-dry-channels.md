# ADR 0066: wet or dry water features, and dry beds

- **Status:** proposed. The agent's design. It adds one `level_source` value (`dry_bed`) to the companion (plan §5.6), so it waits for the human: Decisions batch 2, P2-15.
- **Date:** 18 December 2026.

## Context
On the Tucson review (#29) the human wrote: "we would need to identify rivers that are dry, and the desert classification might not be reliable for that, so we should use the aerial imagery and LiDAR where available. For locations where those are not available, we'd have to use Sentinel 2 colour."

Before this ADR every mapped water feature was drawn as a water surface: a flat level for polygons and a draped surface for channels (ADR 0023). In Tucson the dry Santa Cruz River became 17 ha of blue water, bank to bank. In the Catalina Foothills the dry washes became blue ribbons.

OSM's `intermittent` tag, which Overture keeps as `is_intermittent`, is only a hint:
- it is absent on some dry washes (one Catalina wash has it as false);
- intermittent says nothing about the state on the day of the imagery.

## Spike (2026-12-18): evidence per feature
The measurements cover the 12 largest water features of each AOI, plus the pools and drains of the Catalina Foothills.

| | NAIP pixels with NDWI > 0.1 | Median NDWI | LiDAR points/m² inside | Class 9 |
|---|---|---|---|---|
| Swimming pools (wet) | 0.57–0.84 | 0.15–0.50 | 2.4–8 | 0 |
| Santa Cruz River, washes, drains (dry) | 0.00–0.07 | −0.24 to 0.01 | 10–34 | 0 |

- **Imagery:** NDWI is McFeeters' (green − NIR) / (green + NIR), from NAIP bands 2 and 4. It separates the two groups with no overlap.
- **LiDAR:** water absorbs or mirrors the pulse, so returns over water are sparse. The 3DEP Pima County survey classifies no water at all (classes 1, 2, 6, 7, 17, 18), so here a missing class 9 proves nothing on its own.

## Decisions
1. **A wet-or-dry decision for every water surface**, in the water stage (`water/dryness.py`), from two kinds of evidence:
   - **Imagery:** the share of the feature's pixels with NDWI above 0.1. It needs the profile to name the green and NIR bands (`prepare.ortho.green_band`, `nir_band`). Prepare then writes `ndwi.tif` at 0.5 m.
   - **LiDAR:** first returns per 1 m cell, counted per LAZ tile in a resumable step. From these come the density inside the feature against a 15 m ring around it, and the class-9 share. First returns count pulses, so trees or walls in the ring, which return several points per pulse, do not inflate the reference.
2. **The rule**, with every threshold in `water.dry`:
   1. Wet if the imagery share is ≥ 0.3, or the class-9 share is ≥ 0.2.
   2. Dry if the imagery share is ≤ 0.1. Sparse returns alone do not overturn this. In Tucson two drains, two plaza water features and two pools had a density ratio of 0.26–0.49 but no open-water pixel at all. The likely cause is occlusion between buildings.
   3. Wet if the imagery is missing or unclear and the returns are sparse (density ratio ≤ 0.5).
   4. Without imagery, dry only if the LiDAR says dry (density ratio ≥ 0.8, class-9 share < 0.02) **and** the source tags the feature intermittent. A narrow stream under trees can look dry to the LiDAR, and the NZ and European sites have RGB imagery only. Those sites therefore keep their wet water unless their own LiDAR agrees with an intermittent tag.
   5. Otherwise wet, as before.
3. **A dry feature is a dry bed:**
   - **Geometry:** the same feature ID and polygon, draped on the terrain at +0.05 m (like a channel, ADR 0023), with an opaque material `dry_bed` instead of water.
   - **Colour:** vertex colours come from the ortho, read at 1 m and blurred by 2 m. Each is blended 80% towards the ortho from a sand colour (`#c9b38a`), so the bed shows the real sand, gravel or concrete.
   - **Companion:** `level_source = dry_bed`; `water_level_m` and `surface_elev_at_point_m` are empty; `confidence_level` is the decision's confidence; `reconstruction_params` holds the evidence and the rule. Wet features keep their fields.
   - **QA:** every decision, wet ones included, goes in `water_qa.json` under `wet_or_dry`.
4. **The bed's look is in `pipeline.yml` (`water.dry_bed`) for now.** The arid style profile in step 4 (D) will take it over, so that no existing style profile changes in this PR.
5. **Sentinel-2 colour** for places with neither NIR imagery nor LiDAR is a later PR, as the human asked. Its 10–20 m pixels fit rivers, not 3 m channels.

## Results
- **Tucson (central), product `209ed93033bff071`:** QA pass.
  - **Decisions:**
    - **66 dry:** 55 on imagery and LiDAR together, 11 on imagery alone.
    - **30 wet:** 23 on imagery (pools), 2 on LiDAR where the imagery was unclear, and 5 small features (3–7 m²) with no usable evidence.
  - **Dry area:** 19.1 ha of dry bed, nearly all the Santa Cruz River and the washes, out of 19.3 ha of mapped water.
- **Catalina Foothills, product `f3cc47b1e699914f`:** QA pass.
  - **Decisions:** 79 dry (77 on imagery and LiDAR, 2 on imagery alone) and 28 wet (22 pools on imagery, 6 small features with no usable evidence).
  - **Dry area:** 4.9 ha of dry bed out of 5.1 ha of mapped water.
- **What the screenshots show:**
  - **Before:** the Santa Cruz River and the washes were blue water.
  - **After:** they are pale sand-and-gravel beds coloured from NAIP, and the pools stay water.
  - The images are in `docs/evidence/dry-channels/`.
- **The other sites:** NZ and Europe (RGB imagery) use only the LiDAR part of the rule, so a feature there turns dry only if its LiDAR says dry and it is tagged intermittent. The fixture integration suite passes unchanged.
- **Every product changes** where it has water: the water stage's algorithm version is now 9. Wet features keep the same geometry and fields.
