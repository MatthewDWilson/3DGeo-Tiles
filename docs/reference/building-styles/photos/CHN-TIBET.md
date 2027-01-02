# Photo colour check: chn-tibet 0.1.1 (Tibet AR), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Streets in Shigatse", "Villages in Shigatse", "Houses in Nyingchi"
  missing). 6 generator calls: Villages in Tibet, Houses in Tibet, Streets in Lhasa, Buildings in
  Lhasa, Gyantse, Tsetang. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 12 village and house views (Lhatse 3, Shigatse prefecture, Tingri new village 2, 2 aerial,
  Pala manor, a farm gate, Lhasa valley 1996 2), 11 Lhasa streets (Barkhor, old town, new town
  2008-2014), 6 Lhasa buildings (hostel, temple pavilion, stupas, a mall), 9 Gyantse (fortress,
  streets, a cow, a gateway), 2 Tsetang (a hotel, new towers). The 1999 and 1996 sets are scanned
  film with a warm or green cast; about 12 views are landscape, monuments or interiors and unused.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`), lit cells only; +-15% lightness.

## Samples (cell-grid)
- **Whitewashed stone houses** (added `chn-tibetan-stone-house`, `-stone-farmhouse`): Lhatse lit
  walls #dfdfdb-#f7f7f1, weathered and streaked #c9cac3-#d2d1c6 (mean #cccbbd with window bands),
  Pala manor #d0cdc8-#dcd8d1; stone plinths #747555 (cast). Black window surrounds, red-brown parapet
  band on some.
- **Earth houses** (`chn-tibetan-earth-house`): rammed earth and mud brick in sun #9c8c6e
  (Lhatse road), farm gate rendered earth #b8a68f-#dbcbb5, Shigatse village #968b67-#ab996d (film).
- **Lhasa town houses** (`chn-tibetan-row-house`, `-trader-house`): new-town blocks faced in dressed
  grey granite #777879-#8a8a89 (Lhasa east, 2010s) and #808277; white render #c7c9d1-#aab2b7
  (blue sky cast); ochre-yellow fronts #967432 (shade, one building); red-brown #8e756e-#8d6956.
- **Flat roofs**: aerial village 1999, pale earth roofs #d4d0b9-#e1dbb3 (film, **single photo**).
- Tsetang new towers beige and pale (haze); Gyantse town houses grey-brown #757473, red #9d5e53.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-tibetan-stone-house, chn-tibetan-stone-farmhouse (wall, added) | #f0ece4:.50 #e8e2d6:.30 #ddd6c8:.20 | lit whitewash #dfdfdb-#f7f7f1; weathered #c9cac3-#d2d1c6 | #f0ece4:.35 #e4e2da:.30 #d2d0c6:.25 #c0bcb0:.10 | whitewash weathers to grey streaks; keep white as the leader; **cell-grid, 4 photos (3 film)** |
| chn-tibetan-row-house (wall, added) | as stone house | grey granite facing #777879-#8a8a89, white, ochre, red-brown | #f0ece4:.40 #e4e2da:.20 #8a8a86:.25 #a08a70:.15 | Lhasa new-town rows are often faced in grey dressed stone; **cell-grid, 3 photos, Lhasa only** |
| chn-tibetan-earth-house (wall, added) | #e8e2d6:.40 #c8b090:.35 #b89a6a:.25 | earth #9c8c6e-#b8a68f, lighter render #d6c4a8 | #d0bea4:.30 #b8a68f:.30 #9c8c70:.25 #e8e2d6:.15 | unwhitewashed earth reads greyer and darker than #b89a6a; **cell-grid, 3 photos (1 film)** |
| stone and earth houses (flat roof, added) | #a8987a:.50 #9a8a70:.30 #b8a888:.20 | pale earth roofs #d4d0b9-#e1dbb3 | #c8c0a4:.35 #a8987a:.35 #b8a888:.30 | lighter mud roofs from the air; **single photo, film** - low confidence |
| chn-tibetan-trader-house (wall, added) | whites | ochre-yellow and white fronts in old Lhasa | no change | one ochre building, in shade |
| chn-tibetan-sloping-roof-house (added) | roof #5a5a58 #8a3a2c #6a5a48 | none (no Nyingchi listing) | no change | not covered |

## What the photos cannot settle
- Nyingchi and Chamdo (sloping roofs, timber): no category under those names.
- Modern village houses (Tingri "new village" rows) only far off: white with red bands by eye.
- Roof shares: one aerial film scan.
