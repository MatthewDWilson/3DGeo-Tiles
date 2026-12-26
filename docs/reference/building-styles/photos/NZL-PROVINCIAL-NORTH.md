# Photo colour check: provincial North Island (nzl-provincial-north 0.1.0), 26 Dec 2026

## What was fetched
- Wikimedia Commons only (`bin/wm.py`), no refusal. Categories checked in the two shared `cats`
  calls (`any/api/cats_05.json`, `cats_06.json`): "Buildings in Whanganui" 51 files, "Palmerston
  North" 78, "New Plymouth" 38, "Hamilton, New Zealand" 33, "Thames" 24, "Rotorua" 41, "Tauranga"
  10, "Gisborne" 10; "Buildings in Napier" and "Whangarei" have no files; "Houses in" Hamilton,
  New Plymouth and Gisborne hold 1 to 2 files; "Houses in" Napier, Hastings, Tauranga, Rotorua,
  Whangarei, Waikato, Northland, Hawke's Bay, Taranaki do not exist.
- 6 generator calls (the limit): Buildings in Whanganui (first 50), Palmerston North (first 50 of
  78), New Plymouth (38), Hamilton (33), Thames (24), Rotorua (41). "Houses in New Zealand" listing
  reused from `nzl-akl` (no new request; 6 photos used: Havelock North, Mokau, Durie Hill, Foxton,
  Milson, Ashhurst road). 40 thumbnails (800 px).
- Mix (40): 10 Hamilton (suburbs, roofscape, apartments, a mall lane), 7 Thames (villas, shops),
  6 Palmerston North, 5 Whanganui, 2 New Plymouth, 4 Rotorua, 6 from the national listing.
  Northland, Gisborne and Hawke's Bay are represented by **one photo** (Havelock North) between them.
  1 photo turned out black-and-white (Ashhurst road shed) and 2 are dark or backlit; none sampled.
- **10 samples from 9 of the 40 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; 8 boxes rejected by the rule,
  7 dropped by eye (sky, windows, shade).
- **Cell-grid readings only** (`bin/cells.py`): Les lis blancs (New Plymouth villa), red corrugated
  roof #a37269 #b3857d #bd8979; Hayes Paddock (Hamilton state house), pale weathered tile roof
  #d6bcae #d0baae #cab9a8, white walls in shade #6d8b8f.
- **Caution:** the 4 Thames villa photos are the same processed Flickr series as in `nzl-akl`.

## By class (measured or counted)
- **Houses (about 22; counted by eye)**: white or cream weatherboard 16 (shaded #687f7a; beige
  #6b716a overcast); brick 3 (brown brick units #44392c in shade, Rototuna; Western Heights,
  Beerescourt by eye); stained timber 1 (#89735f, Whitiora); yellow 1 (Mokau); grey roughcast 1.
  **Dark-clad: 0.**
- **Roofs (about 22)**: red corrugated 6 (#4c4246 overcast, sunlit #fab3a5 processed, cells
  #b3857d; Milson, Durie Hill, Foxton by eye); terracotta tile 4 (#7d4943; cells #d6bcae; 2 by
  eye); grey-green or green 3 (#848981, #a9cdc8; 1 by eye; all Thames); dark tile or charcoal 4
  (eye); grey 4 (#aeadab).
- **Shops (Palmerston North, Whanganui, Thames)**: rendered fronts white, cream, orange and blue
  (eye only); Victorian rendered blocks white; red brick 1.
- Apartments, offices, industrial, farm: no measurable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| villa (roof) | #b8bcbd:.25 #6b6f72:.25 #8a3b2e:.25 #3a3d40:.15 #4a5a48:.10 | red 5/10 (measured lighter), grey-green 3/10 (paler than #4a5a48) | #b8bcbd:.25 #6b6f72:.25 #8a3b2e:.15 #a8706a:.10 #3a3d40:.10 #7d8a80:.15 | grey-green rests on **3 photos of one processed series**; red partly **cell-grid only** |
| weatherboard (wall, national) | #f2efe6:.30 #e3dccb:.19 #cfd6da:.12 #9aa7a0:.12 #6b6e70:.12 #3d3f41:.10 #26282a:.05 | white or cream 16/16 weatherboard houses, dark 0/16 | #f2efe6:.36 #e3dccb:.25 #cfd6da:.12 #9aa7a0:.12 #6b6e70:.08 #3d3f41:.05 #26282a:.02 | **eye judgement**; heritage bias in the sample |
| brick-and-tile (roof, national) | #8a4a38:.35 #6a4a3e:.20 #65696a:.25 #4a4d50:.20 | tile #7d4943; pale weathered state-house tile #d6bcae | take #c8a898:.10 from #8a4a38 (.35 to .25) | pale tile on **cell-grid only**, **single photo** |
| brick-units | #8c4a36:.40 #b79a7a:.35 #a0604a:.25 | brown brick #44392c (shade) | no change | **single photo**; fits |
| farm-shed, hay-barn, farmhouse (roof, Northland product) | measured palette | not photographed | no change | not settled |
| art-deco-shop and other looks | as current | 0 photos (no Napier files) | no change | not settled |

## What the photos cannot settle
- Northland, Gisborne, Hawke's Bay (Napier art deco) and Bay of Plenty houses: no or one photo each.
- The share of dark-clad modern houses: none photographed.
- Apartments, offices, industrial and farm looks: no measurable photo.
- Absolute lightness: several photos are processed or backlit; the Milson photo is at sunset.
- Provenance: `provenance.csv` (40 rows).
