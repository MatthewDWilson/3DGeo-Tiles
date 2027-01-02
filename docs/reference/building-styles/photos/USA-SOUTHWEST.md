# Photo colour check: usa-southwest 0.1.1 (AZ, NM, NV), regional pass, batch B (30 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (30 Dec, cached in `api/`): Houses in Tucson, Arizona; Houses in Phoenix,
  Arizona; Houses in Albuquerque, New Mexico; Houses in Tempe, Arizona; Houses in Nevada; Houses in Santa Fe, New
  Mexico. Category names were checked first in one shared call (`../usa-any/api/cats_03.json`).
- 40 thumbnails, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg` ([n] = list order in
  `../bin/usa-southwest_dl.txt`); zooms `z14.jpg`, `z18.jpg`.
- Unusable: [7] wall close-up only, [13] 1973 aerial (sepia), [37] house too far; [36] is a mobile home. 36 usable.
- **Bias: mostly historic.** Tucson barrios and NRHP districts (Armory Park, Barrio Anita, El Encanto, Colonia
  Solana), Phoenix 1900-1960 houses, Tempe 1939 houses. Post-1970 stucco tract houses with tile roofs, the pack's
  commonest look (sw-stucco-tile-house .32), appear in **no** photo; 1960s-80s block ranches in Tempe [29]-[31].
- Readings: `../bin/bx.sh` boxes and eye counts; mostly hard desert sun; lightness +-20%.

## Roof form (the styles agent's question)
- **Pitched 27, flat with parapet 9** (one per photo; [7] [13] [36] [37] not counted).
  - Tucson 13 photos: pitched 8 ([0] [1] [3] [4] [5] [6] [8] [9]), flat 4 ([2] Sonoran row, [10] [11] [12]).
  - Phoenix and Tempe 13: pitched 13 ([14]-[21], [29]-[33]), flat 0. Nevada 2: pitched.
  - Albuquerque and Santa Fe 9: pitched 4 ([22] [25] [26] [39]), flat 5 ([23] [24] [27] [28] [38]).
- The pitched roofs are low hip or gable roofs, **mostly light or mid grey asphalt, several bluish-grey in sun**
  ([14] North Garfield #d9e2ed overexposed, [16] #90a2b1, [30] #b6babb, [31] #d0d0d6): the grey-blue pitched
  roofs seen in the styled Tucson build are what older Tucson and Phoenix streets look like. Flat parapet roofs
  are a Sonoran, Pueblo and Territorial minority in Arizona and about half in New Mexico.

## Samples (box readings)
- Tan or earth stucco: [24] Albuquerque #c19874 (sun), #9c7f63; [23] Manzano Court #ccaf8c; [27] new pueblo
  house #73594d (overcast); [28] brown stucco #834c4e (overcast), its red tile pent #a76269.
- White or off-white stucco [5] #cbc8c6; white block [16] #c2c2c1. Orange-red brick [15] #c9906c, [18] #b07a5e.
- Roofs: light grey [31] #d0d0d6, [30] #b6babb, pale grey-green [32] #e3e4d6, blue-grey [16] #90a2b1, grey-brown
  [19] #a69a94, red-brown shingle [29] #c0917c, metal [25] #b0b3c6.

## Eye counts (35 houses)
- Walls: white or off-white stucco or painted block 12 (.34), tan or earth stucco 8 (.23), red or orange brick 7
  (.20), pale yellow or cream 2, blue-grey 3, grey 1, painted red 1, tan brick 1.
- Pitched roofs (27): light or mid grey 14 (.52; bluish 4), dark grey 4, metal 4, brown 3, red tile 2 ([15] [26]).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sw-block-ranch (wall) | e6d8c0:.22 d9c3a3:.20 f0ebe0:.16 c2b8a8:.12 b98b68:.10 a8785a:.08 9c5a40:.07 c9a58a:.05 | Phoenix and Tempe ranches: white 7, brick 4, blue-grey 2, cream 1 | f0ebe0:.30 e6d8c0:.16 d9c3a3:.12 9c5a40:.12 c2b8a8:.08 b07a5e:.07 8f9aa6:.06 b98b68:.05 c9a58a:.04 | white leads; brick ranches are common in Phoenix; **eye count, 14 ranches** |
| sw-block-ranch, sw-block-duplex (roof) | 6b6b6b:.25 5a4a3c:.25 dcdcd8:.20 8a7a66:.20 a8553a:.10 | grey .52, dark .15, metal .15, brown .10, tile .07 | b4b8bc:.26 6b6b6b:.20 8f9aa6:.12 3a3a3c:.12 a9adb0:.12 8a7a66:.08 a8553a:.06 5a4a3c:.04 | light and blue-grey lead; brown cut to .12; **eye count, 27 roofs** |
| sw-stucco-tile-house, sw-stucco-two-storey, sw-stucco-townhouse, sw-patio-home | tan-led stucco; tile roofs a8553a-led | no tract tile houses in the sample | no change | **not checked**: a later pass needs suburb categories (Mesa, Chandler, Henderson) |
| pueblo-revival-house, pueblo-townhouse, pueblo-style-apartments (wall) | b98b68:.30 a8785a:.25 c8a882:.20 8f5f48:.10 d9c3a3:.10 c2a58a:.05 | [23] [24] [27] [28] [38]: #ccaf8c, #c19874, #9c7f63, #73594d | no change | fits; **box, 5 photos** |
| pueblo-revival-house (weight) | detached .13, territorial .04 | flat .25 of houses; NM .55, AZ .15 | .13 to .17, from sw-block-ranch .24 to .20 | only if no NM split; **eye count, 36 photos, historic bias** |
| territorial-adobe-house, tin-roof-adobe-farmhouse | adobe browns | [25] Barelas brown stucco under metal gable | no change | **single photo** |
| mobile-home (national; .11 here) | f2f0ea:.37 ... | [36] white and silver | no change | **single photo** |

## What the photos cannot settle
- The 1970s-2020s stucco tract house with a concrete-tile roof (Phoenix, Las Vegas, Tucson suburbs): not in the
  Commons categories reached. Its tan palette and tile roofs stay unchecked.
- Las Vegas and Reno are almost absent (2 Nevada photos).
