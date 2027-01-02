# ADR 0083: Calibration v2: spatially blocked holdouts and per-context scores (E1)

- **Status:** accepted (Phase 2 step 5, item E1; `docs/PHASE2-PLAN.md` §E).
- **Extends:** ADR 0027 (style calibration from open data).

## Context
- **The v1 split:** the calibrator (`stylecal`) split features 50/50 by a hash of the feature ID. Neighbouring roofs, trees and road segments are often near-copies (one developer's roofs, one street's planting, one resurfacing job), so v1 put near-twins on both sides and overstated held-out accuracy.
- **No per-context results:** v1 also reported one number per layer, so it could not say whether a palette suits a given context (ADR 0072's labels).
- **What the plan asks:** "spatially blocked holdouts (by context cell or block, not by feature ID); per-context sample counts with confidence intervals; an `unknown` class for sparse strata."

## Decision
1. **Block split:** each feature's block is the street block holding a point inside it, else its 100 m context cell, else a 250 m grid cell. The 50/50 split hashes the block key, not the feature ID.
2. **Intervals:** every held-out median ΔE comes with sample and block counts and a 95% interval from a block bootstrap: 400 resamples of whole blocks, seeded per layer and context, so runs are reproducible.
3. **Per context:** roofs, trees and each road class are scored per context label.
   - **`unknown`:** a label with fewer than 30 held-out samples, or from fewer than 5 held-out blocks, is pooled as `unknown`. The pooled labels are listed in the report.
4. **Context-fitted palette, measured not applied:** where a context has enough calibration samples (at least max(5k, 30)), a palette fitted to it alone is scored too. The written profile is unchanged in form: still one region-wide palette per layer. Whether to write per-context palettes into profiles (workstream C) is decided on this evidence, not assumed.
5. **Bounded sample windows:** the colour sampler reads at most 4 M orthophoto pixels per feature (a square around a point inside it), and at most 100 m of each road centreline. The nDSM lookup is separable, with no per-pixel coordinate arrays.
   - **Why:** v1 never ran on Christchurch. There, one river polygon and the long road windows pushed the process to about 20 GB, which starved the shared workstation. It now peaks at 2.8 GB.
   - **Limit:** big features are now sampled on a 320 m square at 0.16 m, not over their whole extent. This is acceptable, since the measure is a sunlit median.

## Evidence
- **Inputs:** both runs use the `canterbury` style as the base; the run IDs are throwaway, and the profiles are not committed.
- **Kaiapoi** (`kaiapoi-poc`): 4,742 features, 182 calibration and 214 held-out blocks.
  - **Pooled as `unknown`:** compact_lowrise, large_lowrise, open_midrise, paved_open, scrub_bare and woodland, all too sparse in a small town.
- **Christchurch** (`christchurch-central`): 7,717 features, 921 calibration and 932 held-out blocks.
  - **Pooled as `unknown`:** agricultural, compact_highrise, green_open and scrub_bare.

Held-out median ΔE [95% block-bootstrap interval]:

| | Base | Calibrated (region-wide) | Fitted to the context |
|---|---|---|---|
| **Kaiapoi roofs, all** | 7.2 [6.8–7.8] | **5.7 [5.4–5.9]** | |
| open_lowrise (792 / 31 blocks) | 7.4 [6.9–8.0] | 5.7 [5.2–5.9] | 5.7 [5.4–6.0] |
| **Kaiapoi trees, all** | 4.1 [3.9–4.6] | 4.1 [3.9–4.5] | |
| **Christchurch roofs, all** | 7.9 [7.6–8.4] | **6.3 [6.1–6.6]** | |
| compact_lowrise (158 / 41) | 6.0 [5.4–6.7] | 5.0 [4.2–5.7] | **2.6 [2.4–3.3]** |
| compact_midrise (49 / 19) | 6.7 [6.0–7.3] | 4.8 [4.2–6.4] | **3.6 [2.8–4.6]** |
| large_lowrise (55 / 29) | 6.0 [5.4–6.7] | 5.4 [4.6–6.2] | **2.6 [2.3–3.2]** |
| open_lowrise (872 / 198) | 8.8 [8.2–9.1] | 6.7 [6.5–7.0] | 6.8 [6.5–7.1] |
| **Christchurch trees, all** | 15.7 [15.2–16.4] | **4.7 [4.4–5.3]** | |
| **Christchurch roads, residential** | 21.6 [20.9–22.4] | **4.8 [4.2–5.2]** | |

## Findings
1. **Calibration helps roofs at both sites,** with intervals that don't overlap, now on a split that no longer lets near-twins leak.
2. **The Kaiapoi-calibrated profile does not carry to Christchurch.** Trees and roads are 3–5× further from the Christchurch imagery than the Kaiapoi-calibrated base (ΔE 15.7 and 21.6), and recalibrating removes most of the gap.
   - **Likely cause:** a different survey (date, sensor and processing) as much as a different place.
   - **Consequence:** a calibrated profile should be read as calibrated to its imagery, not to a region.
3. **Context conditioning pays for roofs in the denser contexts:** compact low-rise, compact mid-rise and large low-rise roughly halve their held-out ΔE with their own palette.
   - **Where it doesn't:** in open low-rise, which is most of both sites, the context palette equals the region-wide one. That is why one region-wide palette looked adequate before.
   - **For trees:** context palettes give no gain.

## Consequences
- **Report format:** `--report` now carries a `split` block and `by_context` per layer and per road class. The old per-layer `held_out.base` and `held_out.calibrated` keys gain `blocks` and `median_de_ci95`.
- **Held-out numbers:** v2 numbers are not comparable with v1's feature-ID split. v1 was optimistic.
- **Next:**
  - workstream C: write context-conditioned roof palettes into profiles, for the contexts where the evidence clears the bar;
  - E2: structural distributions per context;
  - E3: render comparisons and contact sheets per context.
- **Not available:** the external review's seven acceptance criteria (the plan adopts them as Phase 2's definition of done). The review file is in neither repository, so they are asked for in the decisions batch.
