# ADR 0027: A provisional Canterbury style profile with an evidence sample

- **Status:** accepted for M10 item 8. The profile itself is **provisional** (`"provisional": true`, confidence `low`).
- **Date:** 2026-12-11
- **Context:**
  - **Item:** M10 item 8, "Canterbury style profile with an evidence sample" (R4, dev issue 16).
  - **What the plan says:** a *calibrated* Canterbury profile is a human-led sampling protocol (plan M13, design §10.3), and design §10.2 says to ship a regional profile only once it is calibrated.
  - **What this item does:** it covers the part of §10.3 that open, lawful, top-down data can support, reproducibly, and leaves the human-led labelling to M13. That labelling covers roof form and material, facades, and a labelled image sample.
  - **The schema:** the style schema had no place for evidence.

## Decision

1. **`3dgeo-tiles style-calibrate`.** The command and the module `three_dgeo_tiles.stylecal`:
   - run the pipeline up to vegetation (reusing up-to-date stages);
   - measure one colour per feature from the AOI's orthophoto: the median of the brighter 75% of pixels, which drops shadows;
   - fit the measured keys and write a profile plus a scoring report and a contact sheet.

   **Rules per layer:**
   - **Roofs:** footprints shrunk by 0.75 m. The result is a **fallback** palette, used only for roofs the ortho does not observe (k = 5).
   - **Roads:** the centreline buffered to 30% of the class width. Pixels are dropped where the DSM stands more than 1.5 m above the DEM (canopy, decks), and also clearly green verge pixels (ExG > 20). Bridges and tunnels are skipped. Each class needs at least 8 calibration features, or it keeps the default.
   - **Trees:** 60% of the LiDAR crown radius, keeping only vegetation pixels (ExG > 0), because the ortho is not true-ortho and crowns lean over roofs and roads (k = 6).
   - **Water:** polygons shrunk by 2 m, nDSM ≤ 1 m. Dry basins and pools are skipped.

   **Sampling:**
   - **Strata:** footprint area for buildings; class for roads; the archetype height bands for trees.
   - **Size:** at most 600 per stratum, chosen by a hash of the feature ID.
   - **Split:** a 50/50 calibration/held-out split by a hash of the feature ID.
   - **Determinism:** k-means in CIELAB with lightness-quantile initialisation. A rerun writes byte-identical outputs (profile, report and contact sheet; checked).
2. **An optional `evidence` block in the style schema** (design §10.2): method, sources (from the source lock, with licences and attributions), sample counts per stratum, what was measured, what was **not observed**, confidence and limits. The generators never read it.
3. **`styles/canterbury.json` 0.1.0**, scope `["NZ", "NZ-CAN"]` (advisory).
   - **Measured:** roof fallback palette, road surface colours (11 of 15 classes), crown palette, water colour.
   - **Kept from `default`:** facade palettes and tree archetype weights, which cannot be observed from above; road widths; every other key.
   - **Not the default:** `styles/default.json` stays the default.

## Evidence (Kaiapoi POC, LINZ 2025 0.04 m urban imagery resampled to 0.16 m)

- **Sample:** 4,738 features measured (`docs/evidence/m10/style/calibration-report.json`):
  - roofs: 1,824 in 4 area strata;
  - roads: 1,149 in 14 classes;
  - trees: 1,760 in 3 height bands (crowns with too few green pixels are skipped);
  - water: 5 river polygons.
- **Held-out scores:** CIE76 ΔE from each held-out feature to the nearest profile colour, median (P90):

| Layer | n held out | `default` | `canterbury` |
|---|---|---|---|
| Roof fallback palette | 895 | 22.7 (44.1) | **5.5 (10.3)** |
| Crown palette | 913 | 20.1 (30.3) | **4.2 (7.8)** |
| Residential roads | 88 | 27.3 | **2.9** |
| Secondary roads | 31 | 35.6 | **2.4** |
| Service roads | 96 | 28.3 | **4.9** |
| Footways | 178 | 13.7 | **5.3** |
| Water (all 5; too few to hold out) | 5 | 15.5 | 2.8 |

  **Unmeasured road classes:** trunk and pedestrian (0 features), steps (3) and track (2) keep the default colours.
- **Contact sheet:** `docs/evidence/m10/style/sample-sheet.jpg` shows held-out crops with the sampled area outlined, the measured colour and the nearest profile colour. Inspected:
  - roofs are a real mix (many light grey and white roofs on commercial buildings and sheds);
  - crowns over roofs measure green once the ExG filter applies;
  - footways that Overture places on a grass verge are the remaining source of road error (P90).
- **What the measurements show:** the ortho shows Kaiapoi's roads as light grey chipseal and concrete (around `#a4a4a2`), not the dark asphalt the default assumes. Roofs are lighter and greyer than the default's fallback palette.

## Render comparison

- **Builds:** the full POC with `default` (`2b976ab7e4ee7f30`) and `canterbury` (`01efb2bd93de6c2b`). Both pass QA with validator 0 errors; the product size is unchanged (207.7 MB).
- **Evidence:** `docs/evidence/m10/style/before-after.jpg` has three viewpoints (town, street, river).
- **What I see:**
  - **Roads:** lighter and closer to the imagery.
  - **Water:** darker and less blue.
  - **Trees:** visibly **greyer and less green** than with the default.
- **Why the trees look greyer:** the viewer is not neutral. A surface with base colour `#a4a4a2` renders as about (99, 109, 124): CesiumJS's lighting scales it by about 0.6–0.75 and adds a blue cast. The muted yellow-green crowns measured from the ortho therefore render as grey-teal.
- **Render-space check:** this compares the rendered colour with the ortho colour. The Canterbury profile is still closer than the default:
  - trees: ΔE 18.8 vs 20.7;
  - roads: ΔE 24.1 vs 35.3.

  Most of the remaining error is the viewer's lighting, which affects both profiles.
- **Decision:** the profile keeps the measured colours. They are the better estimate of surface colour, and compensating for one viewer's lighting inside a data profile would be wrong. Tuning the viewer's lighting (light colour, image-based lighting) is a separate, viewer-only follow-up.
- **Open question for the human:** whether this look is wanted, or whether crowns should stay at the default until the M13 protocol.

## Consequences

- **Colour space:** the measured colours are image colours under the survey's lighting, used directly as base colours. Roof vertex colours (M6) and the roof atlas (M10.3) already do the same.
- **What the profile is:** colour distributions, not materials (design §10.3), taken from one AOI and one survey date. It is not evidence for all of Canterbury. The profile says so in `evidence.limits`.
- **Ingredients for M13:** the command can be rerun for Christchurch (item 9) or any AOI, giving a profile per area that the human-led protocol can compare and merge.
- **Merge note:** dev PR 19 and dev PR 20 add `tree.foliage_texture` and `building.facade_texture` to `default.json`. When they merge, `canterbury.json` should be regenerated (or the keys copied), so that it keeps every non-measured key equal to the default.
