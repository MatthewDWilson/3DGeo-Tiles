# Photo colour check: Sri Lanka (lka-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Sri Lanka (16 files), Streets in Colombo
  (50), Buildings in Colombo (50), Streets in Kandy (24), Streets in Galle (50). 40 thumbnails
  (800 px). No refusal, no STOP.
- **10 samples from 8 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, check sheet `sheets/chk1.jpg`), plus 1 reading from the cell grid
  only (pink house, rule rejected the box). Rule as for Argentina (`bin/pickhex.py`); 2 boxes
  rejected (pink wall, cyan-cast estate bungalow), 2 dropped by eye (box on windows).
- Not sampled: traffic and crowd scenes (most Colombo and Kandy streets), sunsets and backlit
  views (Galle), a tea-estate panorama, a mud-and-thatch tourist hut, forest, a motorway, boundary
  walls, glass and white towers under haze (Wellewatte), dark shop rows.
- Mix (40): 11 houses, 22 city streets (Colombo 14, Kandy 4, Galle 4 of the town), 7 Galle
  suburbs and roads. **Evidence on walls is thin: most photos are of traffic.** Lightness +-10%.

## By class (measured)
- **Houses**: resettlement house white render (side in shade) #bebdbf; Galle fort house white
  #a5a0a3 (overcast); two-storey house pink, cells only #d9b6a7 to #da9c85; old bungalow cream
  band #928165 over a maroon plinth (visual); town house tan-brown #796b58 (Colombo).
- **Colonial and commercial**: Colombo Pettah arcade cream-yellow #fdebc6 (sun); Kandy shop
  yellow-orange paint #bc863c; Kandy and Fort colonial white (visual; boxes failed).
- **Roofs**: clay tile #a27350 (pink house); dark old tile #74584e (bungalow); weathered tile
  #7d7061 (Colombo arcade); asbestos sheet, weathered, sky-lit #bfb2a3 (hill-country house).
- Seen, not measured: bare grey cement block wall (hill-country house), bright shop fronts
  (teal, red, green) in Galle and Kandy, a white walled estate bungalow, an orange-pink shophouse.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| lka-arcaded-shophouse, lka-colonial-commercial (wall) | #f3f0e8:.40 #ecd9a0:.30 ... / #f3f0e8:.40 #ecd9a0:.20 #c9b48a:.20 #a03a30:.20 | cream-yellow #fdebc6; weathered | arcaded: no change; colonial-commercial: no change | 1 photo agrees with #ecd9a0 |
| lka-arcaded-shophouse, colonial (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | weathered tile #7d7061, dark old tile #74584e | add #7a6a5a:.20 (from #a8563a) | 2 photos; old tile has gone grey-brown |
| lka-old-veranda-bungalow (wall) | #f3f0e8:.60 #efe6cf:.30 #ecd9a0:.10 | cream band #928165 (shade side) | move .10 from #f3f0e8 to #d8c8a0 | **single photo** |
| lka-tile-roof-house, lka-two-storey-house, lka-village-farmhouse (wall) | 8-tone pastel palette, pink #e6b8a8 .05 | pink #d9b6a7-#da9c85 | #e6b8a8 .05 -> .10 (from #f3f0e8) | **single photo** (cells only); pink is common in the gallery of views but measured once |
| lka-tile-roof-house (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | clay tile #a27350 | no change | **single photo**, close to #a8563a |
| lka-urban-row-house (wall) | 8-tone pastel | tan-brown #796b58 | add #b8a080:.08 (from #f3f0e8) | **single photo**; a darker earth tone is missing |
| lka-sheet-roof-house, lka-rural-sheet-roof-house (roof) | #9a9892:.50 #7d7b76:.30 #5e5e5a:.20 | weathered asbestos #bfb2a3 (sky-lit) | no change | **single photo**; sky light lifts it |
| lka-two-storey-shophouse (wall) | 8-tone pastel | yellow-orange paint #bc863c; bright fronts | add #d8a050:.08 (from #f3f0e8) | **single measured photo**; strong colours seen in 4 more |
| lka-rehousing-block, flats, towers, offices, estate rows, industry | as current | no usable box | no change | not covered |

## What the photos cannot settle
- Estate line rooms, housing schemes, flats and towers: none measured.
- Bare-block houses: seen once, box fell on a window; the grey stays as written.
- Absolute lightness: 2 of 10 samples are white walls in shade or overcast.
- The sample is small (8 photos); every change above is weak and could be left for a second
  fetch from categories such as "Houses in Kandy" or "Shophouses in Sri Lanka".
- Provenance: `provenance.csv` (40 rows).
