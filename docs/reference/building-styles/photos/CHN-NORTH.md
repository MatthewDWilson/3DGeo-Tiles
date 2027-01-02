# Photo colour check: chn-north 0.1.1 (Beijing, Tianjin, Hebei, Shanxi, Inner Mongolia, Shandong, Henan), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Houses in Hebei", "Villages in Hebei/Shanxi" are empty or missing).
  6 generator calls: Streets in Pingyao, Buildings in Pingyao, Hutong, Villages in Shandong, Villages
  in Henan, Streets in Kaifeng. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 13 Shandong villages (2 drone views over Yishui County, 8 Dongping/Pengji village streets),
  7 Henan villages (Tanghe, Dengzhou, Chimei hill village), 6 hutong or lane views (Beijing Qingta
  Hutong, a Beijing hutong 2021, Baoding, Handan 3), 10 Pingyao (old town streets, alleys, a view from
  the wall, 2 Ming courtyards, 1 modern street), 4 Kaifeng streets. Unusable: 2 trees-only views, a
  dusk field, a stone tablet, 2 heavy-shade alleys (blue cast).
- Readings: `sheets/spec.txt` box pass (5 of 9 kept; the aerial roof boxes mix roof, wall and gap
  and were rejected) and a **cell-grid pass** (`cellsel.py` on `sheets/g*.jpg`). Village views are
  overcast (white reads #737377-#7c7c7d); lightness +-15%.

## Samples
- **Village roofs, Shandong** (eye count on the Yishui drone view, about 300 roofs): red or
  terracotta tile on nearly all (over 9 in 10), small blue steel sheds; a second Shandong drone view
  likewise red with some grey flat roofs. Haze lifts the cells to pink #bca39d-#c0aca3
  (**cell-grid, haze**): direction certain, hex not.
- **Village houses, Henan hills** (3 views, about 20 houses): white or pale grey render with flat
  roofs on most (#c5beaf, #bab6aa lit cells), 2-3 buff brick. Shandong village streets: white and
  pale grey render, flat or low roofs (#7b7b7f overcast).
- **Red brick, Henan**: sunlit house wall #c2977e (box) - lighter and pinker than #a8523a, as at
  country level (#aa8b83); small red brick wall #88705b in part shade.
- **Grey brick (hutong and old towns)**: Qingta Hutong (Beijing) sunlit grey brick #aaa8a5
  (cells #a4a0a1-#b3afab); Pingyao grey brick overcast #555141-#605b4c, brown-grey alley brick
  #6c5f5a; Baoding and Handan lanes grey brick in shade. Pingyao earth plaster #786359 (box).
- **Roofs, old towns**: Pingyao grey tile from the wall #56514f (box, overcast), fits #5a5a58.
- Beijing hutong wall painted oxblood red #7a3e28 (lit stripe, **single photo**).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-hutong-row (wall, added) | #7a7a78:.50 #6a6a6c:.30 #8a8884:.20 | sunlit Beijing grey brick #aaa8a5; overcast Pingyao #5a5648 | #a4a29e:.30 #8a8884:.25 #7a7a78:.30 #6a6a6c:.15 | sunlit hutong brick is lighter than any current entry; **1 sunlit photo, cell-grid**, overcast photos agree on hue |
| chn-hutong-row (roof) | #6a6a6c:.50 #5a5a58:.30 #4a4a4c:.20 | grey tile #56514f (Pingyao) | no change | fits |
| chn-north-brick-house, chn-farmhouse-north-l (roof) | #9c4a34:.35 #6a6a6c:.25 #8a3a2c:.15 #4a6a9a:.15 #7a7a78:.10 | Shandong villages: red tile on over 9 in 10 roofs | #9c4a34:.45 #8a3a2c:.20 #6a6a6c:.15 #4a6a9a:.12 #7a7a78:.08 | the country pass moved roofs toward grey from southern villages; the north's villages are red; **eye count on 2 drone views of one province** |
| chn-flat-roof-courtyard-house (wall) | #d8d0b8:.35 #e0d8c8:.30 #c8b898:.20 #f0eee6:.15 | flat-roof village houses mostly white or pale grey | #f0eee6:.30 #e0d8c8:.30 #d8d0b8:.25 #c8b898:.15 | white leads in the Henan and Shandong views; **eye count, 4 photos** |
| chn-north-brick-house (wall) | country 0.3.0 palette incl. #b07a6a | sunlit red brick #c2977e | no change | supports the country correction; **single photo** |
| chn-earth-house | as country | Pingyao earth plaster #786359 | no change | #8a7060 already present |
| apartments, shops, towers, sheds | as country | Kaifeng shop streets: tile and render as country | no change | nothing new |

## What the photos cannot settle
- Hebei, Tianjin, Inner Mongolia and Beijing suburbs: no village or estate photo.
- Steel-shed roof colours: only small blue sheds in a drone view.
- The red-tile hex: haze; the share is solid, the colour is the country's #9c4a34.
- Painted hutong walls (red, grey): one photo.
