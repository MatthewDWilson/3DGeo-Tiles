# ADR 0084: Structural distributions by context against held-out evidence (E2)

- **Status:** accepted (Phase 2 step 5, item E2; `docs/PHASE2-PLAN.md` §E).
- **Builds on:** ADR 0083 (calibration v2: block split, `unknown` pooling, block bootstrap).

## Context
- **What the plan asks:** "structural distributions (footprint, height, roof form, crown size, road width) by context. Compare output against held-out evidence with histogram distances by class, and no single overall score."
- **Why it matters:** a context-conditioned profile (workstream C) will supply form where evidence is missing: sites without LiDAR (D4), buildings whose reconstruction fails, the archetype weights of trees. Before it does, the evidence has to show that, in each context, a distribution learnt there describes unseen local evidence better than the generic distribution. Where it does not, the generic value or a warning must stand in. A context label alone must not buy false precision.

## Decision
1. **New command** `3dgeo-tiles evaluate-structure <product> --report <json> [--context-dir <dir>]` (module `stylecal.structure`). It reads the product's companion layer.
2. **Attributes:** only those the product *observes*:
   - building footprint area (log10 m²);
   - building height, where the height source is LiDAR or the DSM (footprint-record heights are excluded);
   - tree height, crown radius, and the height to crown-width ratio.

   **Listed as not observed and never scored:**
   - road widths, which come from the style's class table;
   - roof form, which roofer reconstructs but the companion records only as LoD.
3. **Contexts:** the labels each feature already carries (`style_choices.context` for buildings, `vegetation_context` for trees).
4. **Split and blocks:** as in ADR 0083. Blocks are street blocks or 100 m context cells (with `--context-dir`), else 250 m grid cells. Sparse labels (fewer than 30 held-out samples or 5 held-out blocks) are pooled as `unknown` and scored against the generic model only, as a fallback.
5. **Models and distances:**
   - The *context* model is the calibration-block sample of that context; the *generic* model is the calibration-block sample of all contexts.
   - Each is compared with the context's held-out blocks by the 1-Wasserstein distance (attribute units) and the Jensen-Shannon distance between histograms on 20 fixed bins.
   - There is no overall score.
6. **Intervals and verdict:**
   - The block bootstrap (400 resamples, seeded) resamples the held-out blocks *and* the context's calibration blocks. A context model fitted on few blocks therefore carries its own noise; a first version that resampled only held-out blocks overstated the certainty of small contexts.
   - The verdict is "context closer" when the 95% interval of (generic W1 − context W1) is above 0, "generic closer" when it is below 0, and otherwise "no clear difference".

## Evidence
- **Products:** Christchurch (`christchurch-central`, the baseline instancing-spike product, 22,209 buildings and 68,001 trees) and Kaiapoi (`kaiapoi-poc`, D3 product `5a6f6a0c50886edf`). Street-block holdouts throughout.
- **Run cost:** 68 s and about 1 GB for Christchurch.

Christchurch, W1 to held-out blocks (context against generic), with the 95% interval of the gain:

| Attribute | Context (held-out n / blocks) | Context | Generic | Gain interval | Verdict |
|---|---|---|---|---|---|
| Building height (m) | compact_lowrise (786 / 58) | 0.60 | 1.22 | 0.37–0.86 | context closer |
| | compact_midrise (141 / 22) | 2.05 | 8.49 | 3.76–9.35 | context closer |
| | large_lowrise (84 / 32) | 0.34 | 2.59 | 0.70–2.63 | context closer |
| | open_lowrise (10,531 / 241) | 0.29 | 0.55 | 0.07–0.42 | context closer |
| | open_midrise (154 / 19) | 3.32 | 6.93 | −7.07–5.96 | no clear difference |
| | sparse_built (119 / 12) | 3.62 | 3.26 | −1.02–0.42 | no clear difference |
| Footprint (log10 m²) | compact_lowrise, compact_midrise, large_lowrise, open_lowrise | 0.02–0.17 | 0.07–0.90 | all above 0 | context closer |
| Tree height (m) | garden (21,709 / 436) | 0.07 | 1.38 | 1.10–1.38 | context closer |
| | street_tree (6,226 / 439) | 0.12 | 0.72 | 0.27–0.64 | context closer |
| | park, riparian, woodland, other | | | straddle 0 | no clear difference |
| Crown radius (m) | garden, street_tree | 0.01, 0.06 | 0.33, 0.38 | above 0 | context closer |

- **Kaiapoi:** a single small town. One verdict is "context closer": riparian trees' height to crown-width ratio (0.16 against 0.73). Everything else is "no clear difference": its buildings are nearly all `open_lowrise`, and most tree contexts have 5–13 held-out blocks.
- **`unknown` pools:** Christchurch buildings: green_open, paved_open, woodland. Christchurch trees: shelterbelt. Kaiapoi buildings: agricultural, compact_lowrise, green_open, large_lowrise, woodland. Kaiapoi trees: wetland, woodland.

## Findings
1. **Buildings:** in Christchurch, context-conditioned height and footprint distributions are closer to held-out evidence in every built context with enough blocks. The gain is largest where the context is distinctive: compact mid-rise heights fall from 8.5 m to 2.1 m off the held-out distribution.
2. **Trees:** context helps for gardens and street trees, the contexts with hundreds of blocks. Park, riparian and woodland trees are too few or too varied per block to tell.
3. **Small sites:** a small town gives almost no context evidence.
4. **Rule for workstream C:** use a context-conditioned distribution only where this report says "context closer" for that attribute and context. Everywhere else, use the generic distribution and record the fallback (review criterion on sparse evidence). Profiles carry the verdicts with the values.

## Consequences
- **No product or contract change.** The command reads products; it does not write them.
- **Not covered:**
  - roof form (needs roofer's roof type in the companion);
  - road width (needs a measured carriageway width; candidate: kerb-to-kerb from the LiDAR DSM and orthophoto);
  - footprint shape beyond area.
- **Next:** E3 (fixed-camera, fixed-sun render comparisons and a contact sheet per context). Workstream C then writes context-conditioned values under the rule above.
