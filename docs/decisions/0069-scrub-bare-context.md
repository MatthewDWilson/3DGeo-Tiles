# ADR 0069: A `scrub_bare` context label for desert scrub and bare ground

- **Status:** accepted (Phase 2 step 4, plan D1–D3: a desert class in the context layer). The context layer is analysis only (ADR 0055), so no product changes.

## Context
- **Desert was labelled `agricultural`.** In Tucson, 80 of 754 cells (10%) were labelled `agricultural`. They are open desert scrub (the 96 cells now `scrub_bare` average WorldCover shrubland 0.63, bare ground 0.22, canopy 0.15), with no farmland mapped. The 11 cells of the dry Santa Cruz riverbed were labelled `water`.
- **The cause:** the `agricultural` rule had a fallback, `0.5 × natural`, for open natural land. "Natural" meant mapped natural land, or WorldCover shrub + bare + moss + wetland. The code comment gave its purpose as "open scrub and grassland too" (ADR 0057). In a desert, the same fallback took all the scrub.
- **Why it matters:** styles (workstream C) are chosen per context. A desert hillside and a dairy paddock need different ground, barriers and trees.

## Decisions
1. **A new label, `scrub_bare`:** open natural ground, such as desert scrub, scree, dunes or regenerating scrub. It is placed after `agricultural` in `LABELS`. Its score is open ground (building cover below 0.02–0.06, canopy below 0.25–0.5) × the larger of:
   - WorldCover shrub + bare + moss, from 0.3 to 0.6;
   - mapped natural land (0.3 to 0.6), where WorldCover does **not** say grass or crop (fades out from 0.3 to 0.6) and does **not** say water, mangrove or wetland (fades out from 0.15 to 0.3).
2. **Wet ground is excluded.** A first version without the wet term moved 117 Northland cells from `water` to `scrub_bare`: tidal mangroves on mud that OSM maps as natural. With the term they stay `water`.
3. **`agricultural` keeps wetland only.** Its open-natural fallback is now `0.5 × WorldCover wetland`. Shrub, bare and moss go to `scrub_bare`.
4. **The LCZ check:**
   - LCZ C (bush, scrub) now also accepts `scrub_bare`.
   - LCZ F (bare soil or sand) also accepts `scrub_bare`.
   - LCZ B (scattered trees) also accepts `scrub_bare`: Northland's mapped scrub is LCZ A or B.
5. **The report colour** is `#e3c99a` (sand). A test checks that every label has a colour; the first run failed without one.
6. **The context stage** is algorithm version 7.

## Results (19 December 2026; cells, 100 m)
`analyze-context` on four AOIs, compared with the runs of 17 December:

| AOI | Cells | Changes | LCZ agreement (label; label or runner-up) |
|---|---|---|---|
| Tucson | 754 | 80 `agricultural`, 11 `water` (dry Santa Cruz riverbed), 4 `sparse_built`, 1 `paved_open` → `scrub_bare` (96, 12.1% of the area); `water` 14 → 3 | 45.0% → 44.9%; 53.2% → 53.2% |
| Catalina Foothills | 750 | `scrub_bare` 51 (6.7%); no earlier run | 30.3%; 39.6% |
| Northland rural | 3,561 | 47 `agricultural` and 12 `woodland` → `scrub_bare` (61); `water` 420 → 420 | 73.1% → 72.9%; 78.7% → 76.8% |
| Christchurch | 2,000 | 1 `agricultural`, 1 `sparse_built` → `scrub_bare` | 61.3% → 61.3%; 71.5% → 71.5% |

- **Northland's scrub cells** are OSM `natural=scrub` that WorldCover calls trees (0.77), with LiDAR canopy 0.28: low regrowth.
- **Why Northland's runner-up agreement fell:** 79 mangrove cells labelled `water` (LCZ D) had `agricultural` as runner-up only through the old fallback, which counted as agreement. They now have no runner-up. That agreement was spurious.
- **Tucson's scrub cells** are mostly LCZ 6, 9 or 8 in the 100 m LCZ map (41, 34, 14 of 96), which takes them as built edges. The map is coarser than our cells, and the scrub lies between and behind houses, so these pairs do not agree.

## Consequences
- **Wetter climates:** OSM-mapped scrub in New Zealand (mānuka and kānuka regrowth, mapped `natural=scrub` but with under 0.35 canopy) is now `scrub_bare`, not `agricultural`. That is closer to what is on the ground.
- **The dry riverbed:** the Santa Cruz riverbed is now `scrub_bare`. The water layer also calls it dry (ADR 0066).
- **Not yet used:** no style reads the label yet. The desert style (workstream C) is the first planned user.
