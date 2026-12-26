# Photo colour check: Solomon Islands (slb-country 0.2.0), second attempt (26 Dec 2026, from 06:41 UTC by the workstation clock)

## What was fetched
- Wikimedia Commons only. Category names checked with the two shared `categoryinfo` calls for the
  six Pacific countries (`any/api/cats_01.json`, `cats_02.json`; "Villages in the Solomon Islands"
  does not exist; "Streets in Honiara" has 1 file). 6 generator calls: Honiara (50 files listed),
  Buildings in the Solomon Islands (39), Buildings in Honiara (37), Houses in the Solomon Islands
  (7, mostly 19th-century scans), Auki (12), Gizo (3). 40 thumbnails (800 px). No refusal, no STOP.
- **Wrong place:** the two Gizo files fetched (Gizo1, Gizo3) show pines and a carved rock, not the
  Solomon Islands town; excluded. Two Honiara street photos are old film scans with a yellow cast
  (Honiara.jpg, Main Street); excluded. Market and people photos excluded.
- **11 accepted samples from 9 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`). First run 26 boxes, many misplaced
  (wide panoramas); boxes reset from cell-grid readings (`bin/cells.py`); second run 16 boxes,
  14 accepted by the rule, 3 dropped on inspection (box on sky; wall in awning shade; mixed roof).
- Mix (40): 4 hillside housing views of Honiara (distant), 2 village leaf-house photos, 1 stilt
  house, 10 Honiara street and shop photos, 10 public or office buildings, 6 Malaita village or
  aid-post photos (2007), and the excluded files. Much of it overcast. Lightness +-10%.

## By class (measured)
- **Leaf houses (2 photos)**: weathered sago thatch #8c7571 (Auki); by eye walls of woven palm and
  split bamboo are grey-brown, and new thatch is golden.
- **Block houses and halls (3 photos, overcast)**: grey concrete block #aeaca8, #9f9379; dark green
  painted gable boards #364334; cream render #aeaea0 (Yandina).
- **Hillside housing, Honiara (4 photos, eye only)**: roofs mostly bare silver or white iron, a
  share rust-brown, a few red, turquoise or blue; walls white, pale blue, green, turquoise, a few
  pink, and unpainted timber.
- **Town shops, offices, schools (6 photos)**: saturated blue #315c8f (Chinatown), dull blue
  #4a5d69 (school, overcast), blue-teal #40565b (Yandina, shade); red-orange #843520 (Solomon Post);
  yellow-ochre weatherboard #b29253 (Malu'u office). By eye on 10 street and shop photos: strong
  blue or turquoise on 5, white or cream on 3, yellow on 2, lime green on 1, red-orange on 1.
- **Roofs**: grey-brown iron #827e7a (hospital porch); others by eye as above.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| slb-leaf-house, slb-leaf-kitchen-house (roof) | #8f7a55:.50 #6f5e44:.30 #a8956a:.20 | weathered thatch #8c7571 | #8f7a55:.40 #6f5e44:.25 #a8956a:.15 #8c7a72:.20 | **single measured photo**; old thatch greys |
| slb-leaf-house (wall) | #8f7a55:.45 #74633f:.35 #a8956a:.20 | grey-brown woven walls | no change; consider #8a7f72 for .15 | **eye judgement only** |
| slb-town-shop-with-awning (wall) | #f1ede2:.30 #e3dccb:.20 #cfd8dc:.14 #e6cf9a:.12 #b9c7b0:.12 #e0b9a0:.12 | strong blue 5 of 10, white 3, yellow 2, green 1, red-orange 1 | #f1ede2:.22 #e3dccb:.12 #cfd8dc:.08 #e6cf9a:.10 #b9c7b0:.08 #e0b9a0:.06 #3a6a9a:.18 #4fa3b0:.06 #c8a050:.04 #b84a32:.06 | pastels only; measured #315c8f #843520 #b29253; shares by **eye count** |
| slb-village-store, slb-block-house, slb-block-walkup-flats (wall) | #f2ead6:.24 #d8d2bf:.18 #bcd6b8:.17 #b8d0e0:.15 #f4f1e8:.14 #e6cf9a:.07 #9fb5a0:.05 | grey block #aeaca8 #9f9379; cream #aeaea0 | add #aca79c:.12 (take .06 from #f2ead6, .06 from #f4f1e8) | 3 photos, overcast; bare block is common |
| slb-timber-house-on-stilts (wall) | #d8d2bf:.22 #bcd6b8:.20 #b8d0e0:.16 #f2ead6:.16 #9c8256:.14 #7d8f7a:.12 | white, pale blue, green, turquoise (hillside, eye) | no change | **eye judgement only**; palette already matches |
| shared 5-colour iron roof | #b5b7b6:.34 #8a5a44:.20 #9c3b32:.20 #3f6b4c:.16 #35629b:.10 | mostly silver; rust-brown share; few red | #b5b7b6:.42 #8a5a44:.22 #9c3b32:.12 #3f6b4c:.12 #35629b:.12 | **eye judgement only** (distant views) |
| slb-rendered-concrete-office, offices, industrial, farm | as current | 1 or no photo | no change | not covered |

## What the photos cannot settle
- Ordinary town houses close up: only distant hillside views; walls by eye.
- Leaf-house colours: one measured photo.
- The provinces outside Honiara and north Malaita (Western Province, Gizo, Temotu): no usable
  photo (the Gizo category held wrong-place files).
- Absolute lightness: much is overcast; use as relative evidence.
- Provenance: `provenance.csv` (40 rows, including the 2 excluded Gizo files and 2 cast scans).
