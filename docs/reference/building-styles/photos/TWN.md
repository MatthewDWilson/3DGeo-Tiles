# Photo colour check: Taiwan (twn-country 0.2.0), second attempt (26 Dec 2026, from 05:35 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked first with one shared `categoryinfo` call
  (`api/cats_00.json`, 36 names for the six countries of this batch). 4 generator calls: Houses in
  Taipei (50 of 63 files), Streets in Tainan (50), Houses in Taiwan (10), Streets in Taipei (50 of
  424). 40 thumbnails (800 px). No refusal, no STOP.
- **15 accepted samples from 10 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Boxes placed by eye on the
  grid sheets (`sheets/g*.jpg`) and checked against cell readings; 10 rejected by the rule
  (textured brick and stone fronts, window grilles, signs), 1 dropped on inspection (a lane wall in
  shade). Boxes first placed on sky (two Tainan and Wanhua streets) or on a painted mural (Shuang
  Yuan St) were removed before the final run.
- Not sampled: a strongly saturated, edited field photo (AAA6792), a dark train-window view
  (Yilan line), sign-covered shop streets (most Tainan streets, Wanhua 2008, Shilin), roads
  with no buildings (Anding E Rd, CaoDong St, CuiHua St), heritage dormitories hidden by
  vegetation (Jianguo N Rd lane 11).
- Mix (40): 12 Taipei houses (heritage dormitories, villas, an old brick front, an aerial view of
  low roofs in Shilin), 12 Tainan streets, 5 houses elsewhere (Taoyuan, Yilan, Miaoli), 11 Taipei
  streets of walk-up flats and shop-houses.

## By class (measured)
- **Walk-up flats and shop-houses (5 photos, 5 samples)**: weathered grey tile or render #6a6869,
  #7f7f7b; brown-red tile #714233 (Wanhua); light tile under an arcade #cdc3b3. By eye on 14
  street photos: grey or grey-beige 9, off-white 3, brown or olive tile 2. None as clean and light
  as #e0dcd0 except new fronts.
- **Houses (4 photos, 5 samples)**: white render #ececec (Neihu), grey-white #b6b6be (Da'an gate);
  grey painted render #919094 (Beitou); concrete-block wall #7b7878; red brick-tile garden wall
  #7b443f (Da'an).
- **Roofs (3 photos, 6 samples)**: sheet-metal roofs seen from above in Shilin: red #895c5d,
  grey-white #d7d4bf, light blue #8095b6; red sheet over an old house in Nangang #ba5e54; red clay
  tile #815145 (Nangang); dark grey Japanese-era tile #6f7266 (Taoyuan). By eye in Shilin: about
  12 low roofs, red or faded red 6, grey-white 3, blue 2, rusty 1; no green sheet roof seen in any
  photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| all flat `concrete_slab`/`corrugated_metal` looks (twn-rc-tile-house, toutian-*, walkup-flats, arcade-shop-row, farmhouse-rc ...) (roof) | #a8a8a4:.40 #8a3a30:.20 #3f6a4a:.20 #4a6a9a:.20 | red #895c5d #ba5e54; grey-white #d7d4bf; blue #8095b6; no green | #a8a8a4:.30 #d7d4bf:.15 #8a3a30:.15 #b0605a:.15 #4a6a9a:.10 #8095b6:.10 #3f6a4a:.05 | blue is lighter, red more common, green not seen; **rests on 2 photos** (Shilin aerial, Nangang) plus an eye count on one of them |
| twn-rc-tile-house, twn-toutian-tile, twn-shophouse-arcade, twn-arcade-shop-row, twn-walkup-flats (wall) | #e0dcd0:.30 #c9b8a0:.20 #d8c8b8:.15 #a8846a:.15 #b8b4ac:.10 #c8a8a0:.10 | weathered grey #6a6869 #7f7f7b #7b7878; brown-red tile #714233 | #e0dcd0:.20 #c9b8a0:.15 #d8c8b8:.10 #a8846a:.15 #b8b4ac:.15 #9a9894:.15 #7a4a3c:.05 #c8a8a0:.05 | older fronts read grey and darker; **4 measured photos**, shares **by eye** |
| twn-sanheyuan-house, twn-old-brick-shophouse, brick farm looks (wall) | #b05a3c:.40 #9c4a34:.35 #c06a48:.25 | brick-tile wall #7b443f | #b05a3c:.30 #9c4a34:.25 #8a4a3e:.30 #c06a48:.15 | old brick darker and browner; **single photo** |
| twn-sanheyuan-house, twn-sanheyuan-farmstead (roof) | #9c4a34:.50 #7a4a3a:.30 #5a5a58:.20 | red clay tile #815145 | #9c4a34:.40 #815145:.20 #7a4a3a:.25 #5a5a58:.15 | **single photo** (Nangang, a Japanese-era house, not a sanheyuan) |
| twn-rc-painted-house, twn-toutian-painted (wall) | #e8e4d8:.35 #d8d4c8:.25 #c8c8c0:.20 ... | white #ececec; grey #919094 #b6b6be | add #a8a8ac:.10 (from #e8e4d8) | painted fronts weather to grey; **2 photos** |
| apartments, towers, offices, industrial, farm sheds | as current | 0 to 2 photos each | no change | not settled |

## What the photos cannot settle
- Tile shares on new tile-clad blocks and towers: the Commons street photos are mostly older
  walk-up flats, and signs cover most shop fronts.
- Country villas, sanheyuan farmsteads and sheet-metal factories: not sampled (one distant view
  each at most).
- Lightness: half the street photos are in strong sun with deep shade; values are relative.
- Provenance: `provenance.csv` (40 rows).
