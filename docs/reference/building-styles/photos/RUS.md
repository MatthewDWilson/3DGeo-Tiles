# Photo colour check: Russia (rus-country 0.2.0), second attempt (26 Dec)

## What was fetched
- 4 generator calls: Houses in Russia (50 files), Apartment buildings in Russia (50), Wooden houses in
  Russia (50), Brick houses in Russia (50). 40 thumbnails downloaded (`provenance.csv`). No refusal.
- Dropped before sampling (10): forest view, tower seen only through windows and trees, a heavily edited
  photo ("Depopulation"), a hazy aerial (Severodvinsk), a mosaic block with no plain wall (Cheboksary),
  a winter block in shadow (Biysk), a cut-out photo on white (Kazan), a mosaic block (Volgodonsk), a house
  too far away (Ilino), an old sepia print (Guzhavino).
- **30 photos sampled, 50 boxes** (`sheets/spec3.txt`, `sheets/samples3.txt`; boxes checked on
  `sheets/b0.jpg`, `b1.jpg`, `c1.jpg`). Two boxes on shaded faces were replaced after a pixel check.
  Lightness +-10% (exposure, overcast in about a third, 2 winter photos).
- Mix: 9 timber or boarded village houses, 7 brick houses, 5 new or rendered houses, 9 apartment buildings
  (2 panel, 1 tiled panel, 3 brick, 1 rendered, 1 monolith, 1 new low block).

## By class (measured)
- **Boarded and log houses (9)**: painted boards blue-grey #64747d, brown #666057, ochre #b0996c, green
  #8a9770, yellow #917968 (winter); bare logs dark grey #4b4b4a, brown #654027, #635247 (new log siding),
  sunlit #b7977a. Lower storey painted brown-red #784f45.
- **Village roofs (14 boxes)**: grey slate or fibre-cement #716962, #7b7975, #8b8785, #c7c5b8 (sunlit),
  dark #41413d; maroon or brown metal #684b5a, #625e63, #958b7a, #97867f, #765f62 (5 of 14); green metal
  #708987, #8aa380, #8d998d (3 of 14); light grey metal #b3aead. No bright red roof on a house.
- **Brick houses (7)**: red brick incl. mortar #cea080 (sun), #65493c (overcast), #514c3c (part shade);
  buff, yellow or sand-lime brick #caab92, #d3ba9a, #7e796d (overcast): 3 of 7 are pale, not red.
- **New and rendered houses (5)**: render cream-grey #c1b8a7, #b8b6a8, white #ded9d1, #bab9b5 (winter);
  roofs dark grey-blue metal tile #7a8290, #909396.
- **Apartment buildings (9)**: panel grey #8b9198; tiled panel beige #c0b69c, #c0b59d; grey silicate brick
  walk-up #606664 (incl. windows, shaded); red brick walk-up #b08679; orange-buff brick 9-storey #c2aa93;
  recent brick towers buff #b4a490 and red #a87565; yellow render (Mirny) #877759 (in shade); new low block
  white #8d7f76 with red tile roof #866973; monolith tower white and blue, mixed #8591a4; new block light
  #bbc1c1 over a brown base #5b5655.
- No shop, office, industrial or farm photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| rus-brick-house (wall) | #8e4a36:.3 #a5553c:.2 #e4e2dc:.3 #d6d6d2:.1 #d9c08a:.1 | red brick lighter, browner #cea080 #b08679; buff #caab92 #d3ba9a | #9a6a55:.25 #8e4a36:.1 #c9ab8a:.2 #e4e2dc:.25 #d6d6d2:.1 #d9c08a:.1 | 3 of 7 brick houses buff; red reads browner with mortar |
| rus-boarded-izba, rus-dacha (wall) | #7a8a5a #5a7a8a #c9a25a #6b4a3a #8a7a6a #e8dcc0 | blue-grey #64747d, green #8a9770, ochre #b0996c, brown #666057 | #8a9770:.22 #64747d:.22 #b0996c:.18 #6b4a3a:.16 #8a7a6a:.12 #e8dcc0:.1 | measured blues and greens greyer and lighter than pack |
| rus-log-izba (wall) | #5a4030:.3 #3b2e25:.25 #6b4a3a:.2 #8a7a6a:.25 | dark grey weathered logs #4b4b4a (1 photo); brown #654027 | #5a4030:.3 #3b2e25:.15 #6b4a3a:.2 #8a7a6a:.2 #4b4b4a:.15 | grey weathered logs absent; **rests on a single photo** |
| izba, dacha, brick-house, two-flat-house (roof) | #8c8c88:.4 #6f7072:.25 #6b4a3a:.15 #3d3f43:.1 #a5492f:.1 | grey 6 of 14, maroon/brown metal 5, green metal 3, no bright red | #8c8c88:.3 #6f7072:.15 #6b4a5a:.2 #6b4a3a:.1 #7a8f85:.15 #3d3f43:.1 | maroon and green metal roofs common; #a5492f not seen on houses |
| rus-siding-house, rus-kottedzh (roof) | #6b4a3a:.3 #3d3f43:.25 #a5492f:.2 #2f4a3a:.15 #8c8c88:.1 | dark grey-blue metal tile #7a8290 #909396; maroon #684b5a | #6b4a5a:.25 #3d3f43:.15 #5f6672:.25 #6b4a3a:.15 #2f4a3a:.1 #a5492f:.1 | grey-blue metal tile in 2 of 3 new houses |
| rus-brick-walk-up (wall) | #e4e2dc:.4 #d6d6d2:.2 #c9c4b8:.1 #8e4a36:.2 #a5553c:.1 | grey silicate (1), red #b08679 (1), orange-buff #c2aa93 (1) | #e4e2dc:.3 #d6d6d2:.15 #a8a8a4:.1 #c2aa93:.1 #a5553c:.2 #8e4a36:.15 | weathered silicate greyer; orange-buff brick seen; **3 photos, 1 each** |
| rus-recent-brick-block | #d9c08a:.35 #c9a25a:.15 #a5553c:.25 #8e4a36:.15 #e4e2dc:.1 | buff #b4a490, red #a87565 | no change | consistent |
| intl-precast-* (rus overrides) | as pack | beige tile #c0b69c; grey #8b9198 | no change | 2 photos only |
| shops, offices, industrial, farm, stalin-era, towers | as current | 0 to 1 photo | no change | not settled |

## What the photos cannot settle
- Shops, offices, industrial halls, garages and farm buildings: no photos.
- Siberia and the south dominate the village photos; the north-west and Volga are thin.
- Panel estates: 3 photos; mosaics and patterned panels resist a single colour.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
