# Photo colour check: Zambia (zmb-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 4 generator calls: Houses in Zambia (11 files), Streets in Lusaka (50), Buildings in Lusaka (50),
  Villages in Zambia (2). 40 thumbnails (800 px) downloaded. Every request returned 200; no refusal,
  no STOP.
- Mix: 8 Lusaka house photos (most show houses behind high boundary walls, small and far), about
  20 Lusaka road and street views, 6 compound or market scenes (Chawama, Chainda, Kalingalinga,
  Missini, a household yard, a community block), 3 town-centre shops and towers, 1 village, 1 lodge,
  1 sepia aerial (unused). Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **11 readings from 10 of the 40 photos**: only 2 box samples (2 photos) survived the automatic
  rule and the eye check, so 9 are **cell-grid readings only** (`cells.py`). Linear-light means to
  sRGB; lightness +-10%. Roads and boundary walls fill most frames.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Compound houses (high-density)**: grey cement render #8d9799 (box), grey block #9e9d98 and
  #989489 (**cell-grid only**), white render #cccac6 (**cell-grid only**). Visual: unplastered or
  grey-rendered block on 4 of 6 compound photos; one green dado (household yard).
- **Suburban houses**: white render #dcd2d2 (box, overcast), yellow render #bca856 (**cell-grid
  only**, **single photo**). Visual: white or cream houses behind walls on 5 photos.
- **Roofs**: blue sheet #627896 (Chipata compound, **single photo**, **cell-grid only**); faded red
  sheet #c8aca8 (**cell-grid only**, **single photo**). Visual: green roof on 1 house (Freedom
  Avenue), grey sheet on about 6, red tile on 1 (Zambia Lusaka).
- **Shops**: cream render #c6b89c (Kalingalinga) and #dbd0b9 (Cairo Road upper floor), both
  **cell-grid only**.
- **Thatch**: #6c6359 (Kunda village, overcast, **single photo**, **cell-grid only**).
- No measurable burnt-brick house, council terrace, face-brick flats or industrial building.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| zmb-block-house-iron, zmb-flatlet-row (wall) | #e8e0cc:.30 #ecd9a8:.20 #e6c8a0:.20 #d9d0b8:.20 #c8d6c0:.10 | grey cement #8d9799; white #cccac6; yellow #bca856 | #e8e0cc:.28 #ecd9a8:.18 #e6c8a0:.17 #d9d0b8:.17 #c8d6c0:.10 #9a9c98:.10 | grey cement render on 1 box + **eye judgement** of 3 more compounds |
| zmb-compound-house, zmb-rented-room-row (wall) | #9a9a96:.50 #8a8a86:.30 #a8a6a0:.20 (row adds #e8e0cc) | #9e9d98 #989489 | no change | confirms the block palette (**cell-grid only**) |
| zmb-block-house-iron, zmb-suburban-bungalow-l (roof) | #b9bdc1:.40 #8f969c:.20 #3a5a4a:.20 #7a3a30:.10 #4a4e52:.10 | blue sheet #627896; faded red #c8aca8; green on 1 | no change | each colour on **a single photo**; blue (not in the pack) noted for later |
| zmb-mud-thatch-house, zmb-thatched-hut (roof) | #9a8660:.60 #7d6c4c:.40 | #6c6359 | no change | **single photo**, overcast, **cell-grid only** |
| zmb-shop-row-veranda, zmb-two-storey-shop (wall) | mixed pastels / #e8e0cc family | cream #c6b89c #dbd0b9 | no change | within the palette (**cell-grid only**) |
| all other looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- Burnt-brick village houses (the largest rural looks): no photograph; the village category held 2 files.
- Council and township terraces, flats, offices, towers, factories: absent or too far.
- Roof colour shares: houses are mostly hidden behind boundary walls.
- The Copperbelt, Livingstone and rural provinces: absent; every photo but one is from Lusaka.
- Absolute lightness: overcast rainy-season photos dominate.
