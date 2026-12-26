# Photo colour check: Laos (lao-country 0.2.0), second attempt (26 Dec 2026, from 06:30 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Laos (40 files), Streets in Vientiane
  (47), Streets in Luang Prabang (about 60). 40 thumbnails (800 px). No refusal, no STOP.
- **15 accepted samples from 11 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg` to `bx2.jpg`). Boxes placed with the
  cell grid; 10 rejected by the rule (overexposed white walls in Savannakhet and Luang Prabang, a
  yellow office in Vientiane, balustrades, a small roof), 4 dropped on inspection (two boxes in
  sky or on windows on one Luang Prabang street, a Vientiane box on a window, a box half on
  windows).
- Not sampled: a photo with a strong yellow cast (LAO_7325848144), people in front of houses (Brao
  family, Yang people), traffic, signs and greenery (most Vientiane streets, Luang Prabang 2009 and
  PDR photos, monks), overcast close-ups under eaves (Laos 2015 x2), a half-built villa.
- Mix (40): 16 houses (Savannakhet, Southern Laos, Si Phan Don islands, villages), 12 Vientiane
  streets, 12 Luang Prabang streets (old town, mostly colonial shophouses and timber houses).

## By class (measured)
- **Timber houses (3 photos, 3 samples)**: dark weathered boards #454041 (Savannakhet), #4f3e36
  (Don Det, shaded), #151317 (village house, shaded side). By eye on 9 timber houses: dark
  brown-grey weathered timber 7, warm brown varnished 2. None as light as #8f7658.
- **Masonry and render (4 photos)**: colonial cream #f4e9cd (Don Khon); white #edece9 (Don Det);
  shaded white #b5bcbe (Luang Prabang), #838192 (village ground floor); brick ventilation wall
  #604f47 (Savannakhet, shaded); exposed brick of an unfinished house #82797b (overcast). By eye in
  Luang Prabang: 9 of 10 colonial fronts white, 1 cream-yellow; Vientiane: yellow (1), cream (2).
- **Roofs (6 samples, 6 photos)**: colonial tile dark brown-red #6e4947 (Luang Prabang);
  weathered tile #847973 (Si Phan Don); rusty corrugated #5d4031 (Luang Prabang); weathered
  grey-brown sheet #7b7158 (Luang Prabang); red sheet #cc7168 (Southern Laos); green glazed tile
  #667866 (Vientiane office). By eye: red-orange tile on 3 new villas (Savannakhet, 2 overexposed).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| lao-timber-stilt-house, lao-stilt-house-kitchen-wing, lao-farm-stilt-house, lao-timber-shop-row (wall) | #7a5a40:.36 #5e4634:.27 #8f7658:.18 #4a3a2e:.18 | #454041 #4f3e36 #151317 | #5e4634:.27 #4a4442:.25 #7a5a40:.20 #4a3a2e:.18 #8f7658:.10 | timber reads darker and greyer than the pack; **3 photos, all partly shaded**, so lightness is uncertain |
| same looks (roof) | #b9bdc1:.27 #9a9892:.18 #a03a30:.18 #2f5f9a:.18 ... | rusty corrugated #5d4031; weathered sheet #7b7158 | add #6a4a36:.15 and #7b7158:.10 (from #b9bdc1 and #2f5f9a) | old roofs are rusty or weathered; **one street, 2 photos** |
| lao-colonial-shophouse, lao-colonial-commercial-building (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | dark tile #6e4947; weathered #847973 | #6e4a46:.30 #a8563a:.30 #8a4a36:.25 #847973:.15 | old tile is darker and browner than #a8563a; **2 photos** |
| lao-colonial-commercial-building (wall) | #ecd9a0:.40 #efe6cf:.30 #f3f0e8:.30 | cream #f4e9cd; white #edece9; 9 of 10 white | #f3f0e8:.45 #efe6cf:.35 #ecd9a0:.20 | white dominates; share **by eye only** |
| lao-rendered-villa, lao-l-plan-villa (roof) | #a8563a:.40 #8a3a30:.20 #2f5f9a:.20 ... | red sheet #cc7168; red-orange tile by eye | add #c8665c:.15 (from #a8563a) | lighter, pinker red; **single measured photo** |
| lao-hotel-tiled-roof (roof) | #a8563a:.50 #8a3a30:.30 #b86a48:.20 | green glazed tile #667866 | add #5f7a5f:.20 | **single photo** (a government office) |
| lao-half-masonry-stilt-house (wall) | render palette | brick ventilation wall #604f47; white ground floor (shaded) | add #8a5a48:.10 brick | **single photo**, shaded |

## What the photos cannot settle
- New suburban houses: their white walls were overexposed in all three Savannakhet photos.
- Shophouse and panel-front colours in Vientiane: signs, awnings and traffic cover the walls.
- Bamboo and thatch houses: only two photos, both with people in front.
- Roof shares: no aerial view.
- Provenance: `provenance.csv` (40 rows).
