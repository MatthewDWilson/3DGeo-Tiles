# Photo colour check: Zimbabwe (zwe-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../zwe/`): 40 photos from Houses in Zimbabwe, Streets in Harare, Buildings in
  Harare, Streets in Bulawayo, Villages in Zimbabwe, Mbare; 10 cell readings from 9 photos; no
  township house, homestead or bungalow measured.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Buildings in Zimbabwe (25),
  Mutare (27), Masvingo (18), Huts in Zimbabwe (15), Buildings in Bulawayo (13). No first-pass
  category or file reused. 40 thumbnails (800 px). No refusal, no STOP. Skipped: 1890s to 1952
  photographs and prints, Great Zimbabwe ruins, logos, banners, a sepia-toned hut (Magomana,
  downloaded but not used), portraits.
- Mix (40): 17 rural homesteads and huts (Wiki Loves Africa 2022 "Home + Habitat" series: brick
  and mud-brick round huts, plastered kitchens, a modern rural house, homesteads on granite), 9
  Mutare (streets, aerial, Queensway, Bvumba hut), 7 Masvingo (post office, aerial, suburb, school),
  4 small-town (Beitbridge, Chitungwiza, Gweru clock, a rural store), 3 Bulawayo; 6 unused (a
  locomotive, a kitchen interior, dusk, storm-dark compound, mountain views).
- **13 readings from 10 photos, all cell-grid readings only** (`bin/cellsel.py`, the same
  linear-light maths as `bin/cells.py`, on cell blocks checked on `sheets/g0..g36.jpg`). Kept:
  `sheets/accepted.txt`. Lightness +-10%.
- **Combined: 80 photos, 23 readings from 19 photos; every reading is cell-grid.**

## By class (measured; [2] = added by the second pass)
- **Rural brick huts and houses** [2]: face brick round hut #97705a (sun); buff brick round hut
  #bfa088 (sun); sun-dried mud brick #c0a98c (sunlit face). First pass: new burnt brick #cca784.
- **Plastered huts and houses** [2]: daga plaster #aea895 (kitchen hut); cement-mud plaster
  #917760 (flat-roof house, overcast).
- **Thatch** [2]: bleached #cdc7c1 and #cac2c0 (sun, 2 photos); grey #928e8b (Kalanga hut); old
  dark #45322b. First pass: #85765f.
- **Farm store** [2]: dry-stone granite wall #7f7c7c (part shade).
- **Shops** [2]: rural store cream #b6b2a8 and blue paint #7e98a1 (storm light); Mutare salmon-beige
  render #c0ab95 (sun). First pass: town cream #c2b5a5 #ae9f85 #999490.
- Visual only: a modern rural house with white walls under a red IBR roof; homestead houses under
  grey sheet or asbestos roofs beside thatched rondavels (2 photos); red-brown and grey roofs on the
  Masvingo aerial.
- Still no township core house, semi-detached pair, suburban bungalow or tobacco barn.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| zwe-rural-brick-house, zwe-homestead-brick-house (wall) | #a86a48:.33 #b87a54:.25 #94583c:.17 #c48a62:.08 #e8e0cc:.17 | **[2]** #97705a, #bfa088; first pass #cca784 | #a86a48:.22 #b87a54:.15 #94583c:.12 #c48a62:.06 #98705a:.18 #c0a084:.10 #e8e0cc:.17 | 3 of 3 rural brick readings are browner or paler than #a86a48; 3 photos, **cell-grid only** |
| zwe-kitchen-hut, zwe-homestead-round-hut (wall) | #a86a48:.31 #b87a54:.23 #94583c:.15 #c48a62:.08 #b8946e:.23 | **[2]** brick #97705a #bfa088; mud brick #c0a98c; daga plaster #aea895 | #a86a48:.18 #b87a54:.12 #94583c:.10 #98705a:.15 #c0a084:.10 #b8946e:.20 #aca690:.15 | huts in the 2022 series are as often plastered or mud brick as burnt brick; 4 photos, **cell-grid only** |
| zwe-kitchen-hut, zwe-homestead-round-hut, thatch on zwe-rural-brick-house and zwe-farmhouse-veranda (roof) | #9a8660:.60 #7d6c4c:.40 | **[2]** #cdc7c1 #cac2c0 #928e8b #45322b; first pass #85765f | #9a8660:.35 #7d6c4c:.25 #c8c0b8:.20 #8e8a86:.10 #4a3a30:.10 | 4 of 5 readings are bleached, grey or dark, not yellow-brown; 5 photos, **cell-grid only** |
| zwe-pavement-veranda-shop, zwe-general-dealer (wall) | #f0ece0:.25 #c0b4a2:.05 #e4dcc8:.30 ... / pastels | first pass #c2b5a5 #ae9f85 #999490; **[2]** #c0ab95, #b6b2a8 | veranda shop: #f0ece0:.20 #c0b4a2:.10 (rest unchanged) | 5 readings in 5 photos read greyer or warmer than #f0ece0; all **cells**, mixed light |
| zwe-township-shop-row (wall) | pastels incl. #a9c8dc:.17 | **[2]** blue #7e98a1 | no change | fits the blue share; **single photo** |
| zwe-township-flats, zwe-face-brick-flats, zwe-hostel-row (wall) | 0.3.0 brick mix | no new photo | no change | first-pass evidence only |
| zwe-township-core-house, zwe-township-semi and suburban looks | as current | no measurable photo | no change | not covered |
| roofs of homestead houses | #9a9892:.50 #7d7b76:.30 #5e5e5a:.20 (fibre cement) | grey sheet roofs by eye (2 photos); red IBR on one new house | no change | **eye judgement only** |

## What the photos cannot settle
- Township houses (the largest residential share): still no photograph; Mbizo One Extension shows
  them only as a strip at 600 px.
- The 2022 Wiki Loves Africa series favours traditional homesteads; its share of plastered huts
  may overstate them.
- Tobacco barns, farm compounds and suburban bungalows with tile roofs: absent.
- Provenance: `provenance.csv` (40 rows).
