# Photo colour check: che-prealps 0.1.1 (Uri, Schwyz, Obwalden, Nidwalden, Glarus, both Appenzell), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. 6 generator calls: Houses in the canton of Schwyz, Houses in the canton of
  Glarus, Farmhouses in the canton of Appenzell Ausserrhoden, Buildings in Appenzell, Houses in the canton
  of Uri, Farmhouses in the canton of Schwyz. ("Chalets in Switzerland" was not needed: the farm and house
  categories are full of timber houses.) 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 9 Appenzell Innerrhoden (painted town fronts, Hauptgasse, farms), 10 Ausserrhoden (Gais, Kaien
  farms, 2 village views), 12 Glarus (Elm log houses, Schwanden, Glarus town row and villa, Picswiss farms),
  8 Schwyz (Einsiedeln, Hurden, Ingenbohl, Rothenthurm, Feusisberg, Schwyz farm), 1 Uri.
  Obwalden and Nidwalden: none (their categories are thin). Unusable: 3 far views, a garden lane, a fog view.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`); most photos sunny. Lightness +-15%.

## Samples
- **Timber walls** (eye count, 24 timber fronts): sun-weathered warm mid-brown 10, dark brown-black
  (old logs) 7, fresh honey-coloured boards 3, painted (orange, oxblood, red-brown stain) 3, grey-silver 1.
  Warm brown: #836a56-#907053 (Glarus Picswiss), #857461 (Glarus), #7b5846-#80604a (Rothenthurm),
  #836a50 (Gais), #816458 (Appenzell farm). Dark: #4c3831-#5c4038 (Elm, sunlit), #342c28-#3b2d27
  (Elm 1826, overcast). Fresh boards #caad8f-#d8b58c (Ausserkaien barn). Painted orange #c09869
  (Glarus), red-brown stained barn #8d5235-#ab6445 (Glarus, sunlit). Most log houses stand on a white
  rendered masonry ground floor (7 of 10 where visible).
- **Appenzell houses**: shingled or panelled fronts painted white, cream or light grey (Gais village views,
  about 15 houses; Restaurant Bödeli grey-white #6d6f6d overcast); Appenzell town fronts white or cream
  with red ornament, one oxblood (Hauptgasse).
- **Render** (valley towns): Glarus terrace cream-white #c3c5bc (half shade); Hurden white #a6a29b overcast;
  Einsiedeln town white, cream and pink.
- **Roofs** (19 readable): orange-red clay tile 9 (Appenzell farms, Gais; #a47f70-#b58b79 sunlit,
  Ballmoos), brown or brown-grey tile or fibre cement 6 (#857473-#887977 Roterkaien, #7d7070 Einsiedeln
  barn, #594a42 Appenzell barn), grey slate, fibre cement or metal 4 (Elm #6a6565, Glarus).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-pa-log-farmhouse, -log-house-klebdach, -timber-inn (wall) | #5c4433:.35 #3f3128:.25 #4a3a2e:.20 #6b4f3a:.20 | warm brown #7b5846-#907053 on 10 of 17 log/board fronts, dark #4a362e on 7 | #84664f:.30 #6b4f3a:.20 #5c4433:.18 #4a362e:.20 #3f3128:.08 #c9a882:.04 | the sun side of old logs is lighter and warmer than every entry; **cells, 8 photos** |
| che-pa-log-hay-barn (wall) | #3f3128:.40 #5c4433:.35 #4a3a2e:.25 | barns warm brown or fresh | #6b4f3a:.30 #5c4433:.30 #84664f:.20 #3f3128:.20 | same |
| che-pa-stall-barn (wall) | #5c4433:.35 #8a6f55:.25 #3f3128:.20 #7a2e22:.10 #8f8a80:.10 | fresh boards, warm brown, one red-brown stain #9a5a3c | #8a6f55:.30 #5c4433:.25 #84664f:.15 #c9a882:.10 #9a5a3c:.10 #8f8a80:.10 | lighter; the oxblood entry reads too dark beside the photo; **cells, 4 photos** |
| che-pa-appenzell-shingled-house, -appenzell-farmhouse, -village-row-timber-house (wall) | #efeadc:.30 #e0d8c6:.20 #8a6f55:.20 #5c4433:.15 #c9b79a:.10 #7a2e22:.05 | painted fronts white, cream, light grey; farm fronts warm brown | #efeadc:.30 #e0d8c6:.18 #c8c8c0:.10 #84664f:.20 #5c4433:.10 #c9b79a:.07 #7a2e22:.05 | a light-grey painted entry; the brown share is the warm brown; **eye count, 2 village views** |
| che-pa-appenzell-farmhouse (roof) | #8a4b38:.35 #6e4a3c:.22 #5a5653:.28 #4d4038:.15 | orange-red tile on most Appenzell farms | #a27464:.30 #8a4b38:.25 #6e4a3c:.15 #5a5653:.20 #4d4038:.10 | lighter, more orange tile; **cells, 3 sunlit roofs** |
| che-pa pack, other roofs | as above | tile 9, brown-grey 6, grey 4 of 19 | no change | fits |
| che-pa-timber-clad-chalet, -chalet-style-block | #6b4f3a:.35 #8a6f55:.30 #4a3a2e:.20 #c9b79a:.15 | warm brown, one orange-painted Glarus house #c09869 | #6b4f3a:.30 #8a6f55:.28 #84664f:.15 #4a3a2e:.15 #c9b79a:.12 | warm brown |
| che-pa-valley-town-street-house | #f0ece2:.50 #e0d8c6:.35 #c9b79a:.15 | Glarus and Einsiedeln white, cream, a pink | no change | fits |

## What the photos cannot settle
- Obwalden, Nidwalden and Uri (one photo): not covered.
- The white masonry ground floor under log houses: a base field, not a wall palette; flagged for the parent.
- Alp huts, textile mills, lakeside hotels, blocks: none in these categories.
