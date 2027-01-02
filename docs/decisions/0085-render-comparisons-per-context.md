# ADR 0085: Fixed-camera, fixed-sun render comparisons per context (E3)

- **Status:** accepted (Phase 2 step 5, item E3; `docs/PHASE2-PLAN.md` §E).
- **Builds on:** ADR 0083 (E1) and ADR 0084 (E2).

## Context
- **What the plan asks:** "fixed-camera, fixed-sun render comparisons and a human-review contact sheet per context."
- **The definition of done for Phase 2's evaluation also asks for:**
  - render comparisons with camera, sun and exposure held fixed;
  - reports that state, per context, the variants drawn and the fallbacks taken, next to the product's size and build time.
- **Why E1 and E2 are not enough:** they measure colours and distributions; neither shows how a style *looks*. A person still has to judge that, so the comparison has to be fair: same cameras, same light, side by side.

## Decision
1. **Views** (`stylecal.review.pick_views`):
   - For each building context and each vegetation context, up to two places are chosen from the companion layer: 200 m cells holding at least 8 features of that context, ranked by a hash of kind, context and cell.
   - The views come from the first product's companion, so both products are seen from the same cameras.
   - Cameras: buildings at 260 m range and −35° pitch; trees at 160 m and −30°; heading north. The target is the features' mean position at their median ground (or base) elevation.
2. **Light and exposure:** the viewer's fixed sun (March equinox, 11:00 local solar time at the tileset's longitude), no HDR (so no tone mapping), and no shadows.
   - **Renderer:** headless Chromium (SwiftShader), the viewer tests' set-up, at 1280×800. The sun time and HDR state are recorded per product in the report.
3. **Contact sheets:** one per context; rows are views, columns are the two products.
4. **Report** (`stylecal.review.summarise`): per product, the style profile, size and build time (the sum of `qa/stages.json` seconds, with each stage listed). Per context:
   - **Features**, and the **variants** drawn (building archetype, facade group, facade variant, roof pattern; tree archetype, detail).
   - **Fallbacks** taken: archetype chosen without evidence, roof colour not observed, geometry fallback, and the catch-all contexts `other` and `unknown`.
5. **Script:** `scripts/evaluate/render_compare.py <before> <after> <out> --labels A B`. It is a heavy job (`3dgeo-heavy`). It writes `views/`, `sheets/`, `report.json` and `report.md`.

## Evidence: Kaiapoi, generic default against Canterbury
- **Default:** product `b52c8d955cd9df8f`, style `default@1.16.0`, 108.0 MB, build 404 s.
- **Canterbury:** product `5a6f6a0c50886edf`, style `canterbury@0.14.0`, 99.0 MB, build 406 s.
- **Output:** 21 views (7 building and 14 tree), 11 contact sheets. Sun time identical in both renders (2026-03-19T23:29:23Z, within 1 ms); HDR off in both.
- **Evidence images:** two sheets in `docs/evidence/e3/` (`kaiapoi-tree-shelterbelt.jpg`, `kaiapoi-building-open_lowrise.jpg`). The others are in the run directory.

What a reviewer sees:
- **Shelterbelts** draw as rows of conifers under Canterbury, whose `shelterbelt-conifers` rule applies to 343 trees, and as mixed round and conifer crowns under the default. Here context conditioning is visible and right.
- **Tree colour:** Canterbury's crown palette, measured from the orthophoto (ADR 0027), renders grey-blue and duller than the default's greens. The viewer lights an already sunlit measured colour a second time. E1 found no held-out gain for tree colour either. Recommendation for workstream C: correct measured crown colours for the viewer's lighting (or calibrate in the rendered space) before relying on them.
- **Roads** render lighter under Canterbury (measured asphalt). **Buildings** barely differ, as expected: both use measured roof colours where observed, and facade groups differ mainly in colour.
- **Variants and fallbacks** (report table): distinct facade groups per context rise from 1–3 (default) to 1–4 (Canterbury; sparse built 1 → 4), because facade groups from the archetype are opt-in per style (ADR 0077) and Canterbury opts in.
  - **Fallbacks are identical** in both, because they come from the evidence, not the style: 216 geometry fallbacks in open low-rise, 11 archetypes without evidence in green open space, and 1,339 trees in the catch-all `other` context.
- **Limit:** views near the AOI edge include the flat globe beyond the product (two of 21 here). Choosing cells away from the edge is a refinement for later.

## Consequences
- **No product or contract change.**
- **Use for P2-R3:** the review gets, per site, before/after contact sheets per context with the report table. They sit beside E1's colour scores (ADR 0083) and E2's structural verdicts (ADR 0084).
- **Next:** run the comparison for the Phase 2 sites at P2-R3, and add a GPU renderer (ADR 0082's Windows harness) if SwiftShader's look proves misleading.
