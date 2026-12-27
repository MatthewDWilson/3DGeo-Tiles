# Photo colour check: chn-south-west 0.1.1 (Chongqing, Sichuan, Guizhou, Yunnan), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Villages in Guizhou/Chongqing", "Houses in Yunnan", "Diaojiaolou",
  "Xijiang", "Dong architecture" missing; "Stilt houses in China" holds 6 files). 6 generator calls:
  Zhaoxing, Stilt houses in China, Old Town of Lijiang, Streets in Chongqing, Streets in Kunming,
  Streets in Chengdu. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 18 Zhaoxing (Dong village, Liping, Guizhou: streets, roofs from above, valley views 2010-2026),
  1 Hongya Cave (Chongqing), 9 Lijiang old town (Naxi; 2 stage-show interiors and 1 close-up of
  plaques unused), 6 Chongqing (Dianjiang, Yongchuan, Xinglong, Jiangnan, Banan), 3 Kunming, 3 Chengdu
  and Huanglongxi (2 street views mostly trees).
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`), lit cells only. Guizhou valley views are
  hazy or overcast; lightness +-15%.

## Samples (cell-grid)
- **Dong timber houses** (added `chn-timber-stilt-house`, `chn-timber-row-house`): fresh oiled fir in
  sun orange-brown #864c1c (cells #733d13-#8f5425, Zhaoxing street) and #794a2c-#7c543d; Zhaoxing1
  #946755-#9d5e3f; weathered walls in sun across the paddies #655549-#705c42; overcast main street
  #574a3f; deep shade #301a10. By eye on the village views: about 2 in 3 houses weathered grey-brown,
  1 in 3 fresh orange-brown (new builds and rebuilt fronts), a few with white-rendered ground floors.
- **Village roofs** (grey clay tile, small "cold" tiles): Zhaoxing from above #888681 (lit cells
  #7a797b-#a0a2a4), lit foreground roof #9c9797, valley views #6b6a6c (2026, overcast) and #727167
  (2015, haze); Lijiang roofs #7d7e7d-#818281. No roof reads as dark as #3a3a3c-#4a4a4c.
- Lijiang: white-rendered gables #a3a9ac, dark lacquered timber fronts in shade.
- **Towns**: Kunming walk-ups salmon and pink #bfab9c-#c6b1a1; Chongqing and Kunming towers white,
  beige and grey (far off); Dianjiang shop street white tile with signs.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-timber-stilt-house, chn-timber-row-house (wall, added) | #7a5a3e:.40 #6a4a32:.30 #8a6a4a:.30 (row: .40/.35/.25) | fresh orange-brown #864c1c in sun; weathered grey-brown #655549-#705c42 | #7a5a3e:.30 #6a5848:.25 #6a4a32:.25 #8a5530:.20 | adds the weathered grey-brown majority and the fresh orange tone; **cell-grid, 1 village (Zhaoxing), 5 photos** |
| chn-timber-stilt-house, chn-timber-row-house (roof, added) | #4a4a4c:.50 #5a5a58:.30 #3a3a3c:.20 | grey tile #888681 lit, #6b6a6c-#727167 overcast | #7a7a78:.35 #6a6a68:.35 #5a5a58:.30 | the draft is near-black; small grey tiles read mid-grey in Zhaoxing and Lijiang; **cell-grid, 6 photos, 2 towns** |
| chn-walkup-slab-painted (wall) | country 0.3.0 | Kunming salmon and pink | no change | the country palette already has #e4c8b8 and #b8846a |
| chn-earth-house, brick houses, sheds | as country | none seen | no change | not covered |

## What the photos cannot settle
- Sichuan basin and Chongqing villages (brick, render and tile self-built houses): no listing;
  Chongqing streets show towers and shop rows.
- Miao villages (Xijiang) and Yunnan Hani or Bai houses: categories missing under those names.
- Stilt-house wall shares: one Dong village, so the fresh-to-weathered ratio is local.
