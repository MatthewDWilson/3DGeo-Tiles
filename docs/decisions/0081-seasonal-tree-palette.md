# ADR 0081: Seasonal tree palette (`tree.season`)

- **Status:** accepted (Phase 2 plan D3). Styles stay opt-in (#40): no default changes.

## Context
- **Plan D3:** "seasonal palette from the imagery date and MODIS phenology (leaf-on/off)".
- **The problem:** the trees are drawn from the LiDAR (shape) and a palette, while the terrain is draped with the orthophoto. Where the photo was flown in winter, its deciduous trees are bare. Green crowns then disagree with the ground beneath them.
- **What the lock knows:** the LINZ imagery entries record `capture_start` and `capture_end`. The NAIP, SWISSIMAGE and Luxembourg entries do not.

| Site | Capture window | Middle | Leaf state |
|---|---|---|---|
| Kaiapoi | 2025-02-08 to 2025-02-16 | February | leaf-on |
| Christchurch | 2020-12-14 to 2021-02-11 | January | leaf-on |
| Franz Josef | 2017-02-07 to 2017-03-08 | February | leaf-on |
| Auckland | 2024-01-31 to 2025-03-05 | (398 days) | none: spans seasons |
| Northland rural | 2023-11-12 to 2025-03-24 | (498 days) | none: spans seasons |
| Zurich, Luxembourg, Tucson, Catalina | not recorded | | none |

So every current NZ site was flown in summer. The feature matters for winter flights, and for a style that wants a winter look on purpose (`mode: leaf_off`).

## Measured phenology: spikes
Three candidate sources were checked for the leaf state, beyond the calendar.

1. **MODIS phenology:**
   - The Planetary Computer STAC has no MCD12Q2 (land cover dynamics).
   - Its MODIS NDVI collections (`modis-13Q1-061`, `modis-13A1-061`) list their licence as "proprietary".
   - LP DAAC and AppEEARS need an Earthdata login, which is a new credential.
   - Not pursued; it would be a "stop and ask" case (§8.4).
2. **Sentinel-2 greenness over the AOI:**
   - **Source:** the open L2A series already used for water (ADR 0067; Earth Search, no keys). Its 2023 series was resolved over Christchurch into a scratch lock; the profile was not changed.
   - **Index:** green NDVI, `(NIR - green) / (NIR + green)`, read where the scene classification is vegetation or bare soil.
   - **Tool:** `scripts/spike_season_s2.py`.
   - **Vegetation pixels of each scene (first attempt): biased.** A bare deciduous tree is classed as soil, so it leaves the sample in winter.
     - Over Tucson, the vegetation pixels were mostly 250-425 per scene from August to November, and 55-132 in January and February.
     - Their median stayed within 0.49-0.61 all year, with no winter drop.
   - **A fixed set at 20 m** (pixels classed vegetation in any scene; Christchurch: 20,644 pixels, 14 scenes): the curve follows lawns, not trees.
     - The year's lowest scene is late summer: 0.458 on 27 February, when Canterbury grass browns (then 0.488 on a half-clear 5 September, and 0.505 on 14 March).
     - Winter stays near the high: 0.533-0.539 from June to August, a ratio of 0.93-0.94.
   - **LiDAR crowns at 10 m** (pixels at least 75% covered by the stage's tree crowns; Christchurch: 10,638 pixels from 68,001 trees): a real winter drop, but weak and thinly sampled.
     - Summer and autumn: 0.70-0.76 (19 December, 29 December, 28 April).
     - Winter: 0.587-0.592 (2 June, 17 July, 31 August), a ratio of 0.79-0.80 to the year's high.
     - Only 10 of the 14 scenes (cloud cover up to 30%) were clear over at least half the crowns. No month had more than 2 scenes within 20 days of its middle, and November had none.
     - The series is of another year than the photo, so at best it is a one-year climatology.
   - **Tucson (fixed set, 20 m, 53 of 59 scenes):** the green peak follows the monsoon (September to December, ratio 0.93-0.98; 0.77-0.89 from January to August), not a temperate summer. A desert's cycle is not a deciduous one.

## Decisions
1. **`tree.season` in the style schema** (optional):
   - `mode`: `imagery`, `leaf_on` or `leaf_off`;
   - `transition_as`: how autumn and spring are drawn, `leaf_on` by default;
   - `deciduous_share`: the share of each archetype's trees that are deciduous, 0-1 (archetypes not listed are evergreen);
   - `leaf_off_palette`: weighted colours, validated like the other palettes.
2. **`mode: imagery` reads the calendar at the capture date:**
   - **Date:** the middle of the lock's capture window.
   - **Calendar:** temperate deciduous months by hemisphere:

     | Hemisphere | Leaf-off | Transition |
     |---|---|---|
     | South | June to September | April, May, October |
     | North | December to March | April, October, November |

   - **Tropics:** always leaf-on within 23.44° of the equator.
   - **Otherwise leaf-on:** a missing window, or one longer than 92 days (it spans seasons).
   - **Why not Sentinel-2 or MODIS:** see the spikes. Neither can date a leaf state per site with open data and no keys today. The calendar is transparent and right for the temperate sites in scope. The spike stays in `scripts/` for a denser series (for example several years) to revisit.
3. **Drawing:** a tree is deciduous by its own draw, from the seed `<feature_id>/season`, against its archetype's share. A deciduous tree drawn leaf-off takes a colour from `leaf_off_palette`.
   - **Determinism:** every other choice (archetype, crown colour, shape) is drawn as before, so leaf-on output is unchanged.
   - **Shape:** the crown shape stays. A bare crown is drawn as a grey-brown crown, not as branches.
4. **Recorded:**
   - The tree's `style_choices` gets `leaf_off: true`.
   - `vegetation_qa.json` gets a `season` block: mode, capture window, state, source (`calendar`, `no_capture_date` or `window_too_long`), the state drawn, and `leaf_off_trees`.
   - The coarser canopy levels follow each tree's recorded crown colour.
5. **Canterbury 0.14.0 opts in** with `mode: imagery`:
   - deciduous shares: round broadleaf 0.6, columnar 0.8 (Lombardy poplars);
   - leaf-off palette: four grey-browns.
   - **Provisional:** these values are set by hand, not measured, and listed with `context_rules` in `styles/README.md` as kept by hand.
   - **Seeds:** the version is part of every seed (§5.10), so all Kaiapoi and Christchurch features redraw, as with every earlier Canterbury change.
6. **Versions:** the vegetation stage is algorithm version 14. The shared Sentinel-2 band reader moved to `water.satellite.read_bands`; water output is unchanged.

## Results
Two Kaiapoi builds with the Canterbury style, and the same seeds:
- **A:** `canterbury.json`, mode `imagery`;
- **B:** the same file with `mode: leaf_off`.

- **Build A:** capture 2025-02-08 to 2025-02-16, calendar leaf-on, 0 trees leaf-off.
- **Build B:** 8,336 of 16,761 trees leaf-off. The shares predict 0.6 × 10,092 round broadleaf + 0.8 × 2,768 columnar ≈ 8,269. The 3,901 conifers are unchanged.
- **Cost:** a style change re-runs the style stages only. Each build took 3 min 26 s wall, vegetation 16.4-16.6 s, peak RSS 1.28 GB. QA passed on both.
- **Screenshots** (`docs/evidence/season/`: leaf-on on the left, leaf-off on the right):
  - **Kaiapoi Domain:** about half the broadleaf crowns turn grey-brown, while the conifers stay dark green. The park reads as winter.
  - **Forrest Lane:** the change is subtler. The street and garden trees go greyer, and the crowns stay solid shapes.

## Limits
- **The calendar is temperate:** Mediterranean, monsoon and desert cycles are not modelled; a style for those sites should not opt in.
- **Deciduous shares are by archetype, not by species:** no open species map covers the sites.
- **Leaf-off is a colour, not a branch structure:** a bare crown still occludes what is behind it.
