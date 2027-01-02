# Photo colour check: usa-mountain-west 0.1.1 (CO, ID, MT, UT, WY), regional pass, batch B (30 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (30 Dec, cached in `api/`): Houses in Colorado; Houses in Denver; Houses
  in Salt Lake City; Houses in Boise, Idaho; Houses in Missoula, Montana; Houses in Ogden, Utah. Names checked in
  one shared call (`../usa-any/api/cats_03.json`). Wyoming had too few files and is not sampled.
- 40 thumbnails, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg` ([n] = list order in
  `../bin/usa-mountain-west_dl.txt`).
- Unusable: [0] [2] (houses too far), [3] (distant hillside; mixed white, beige and red), [6] (burn area),
  [13] (mixed urban block), [14] (far). 34 usable.
- **Bias: mostly historic.** Denver Highlands and Baker, Boise Fort Street, Ogden and Salt Lake City NRHP houses,
  Missoula's old 4th and 5th Streets. Post-war ranches: [29] [33] [34]; a 1990s suburb [1]; a mid-century modern
  [37]. No stucco-and-stone new builds, no log houses.
- Readings: `../bin/bx.sh` boxes and eye counts; summer and autumn sun; lightness +-20%.

## Samples (box readings)
- Tan-brown siding [16] Boise #b89f8f (sun). Buff brick [38] Salt Lake City #b69c83. Cream siding [1] #fdfcf7
  (overexposed). White siding in sky-lit shade reads blue [22] #8ba3c2. Grey-green siding in shade [31] #80878a.
- Roofs: dark-mid grey [33] Ogden #5f5d60. Others by eye.

## Eye counts (34 houses)
- Walls: red or red-brown brick 10 (.29: Denver 5, Ogden 3, Missoula 1, Boise 1), buff brick 1, white or light
  grey siding 7 (.21), tan, khaki or beige 5 (.15), blue or blue-grey 3, green or olive 3, painted red 2, grey stone
  1, white stucco 1, dark modern 1.
- Sided fronts only (20): white or light grey .35, tan or khaki .25, blue .15, green .15, red .10.
- Roofs (31 pitched): dark grey or black 12 (.39), mid or light grey 9 (.29), brown 7 (.23), dark green 1, wood 1.
- Roof form: pitched 31, flat 3 ([7] Denver stucco, [18] Boise brick double house, [37] modern). Fits the pack.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sided-ranch, sided-two-storey, sided-townhouse-row (MW wall override) | c9b99a:.20 9a9c98:.18 f2f0ea:.12 7b6a58:.12 8a5a44:.10 6f8597:.10 8a9a7a:.08 4a4f55:.10 | white .35, tan .25, blue .15, green .15, red .10; brown and dark rare | f2f0ea:.26 c9b99a:.18 6f8597:.12 8a9a7a:.12 d3d4d2:.08 9a9c98:.08 7b6a58:.06 7d2f2a:.05 4a4f55:.05 | more white, blue and green; brown and dark cut; **eye count, 20 sided fronts; historic bias** |
| MW roof override (sided, brick-ranch, stucco-stone) | 3a3a3c:.30 5a4a3c:.25 6b6b6b:.25 8a7a66:.08 3d5a45:.07 7a2e28:.05 | dark .39, grey .29, brown .23 | 3a3a3c:.32 6b6b6b:.26 5a4a3c:.18 8a8a88:.08 8a7a66:.06 3d5a45:.05 7a2e28:.05 | fits; small shift to grey; **eye count, 31 roofs** |
| brick-ranch, brick-duplex, brick-garden-walk-up (MW wall override) | b08968:.30 9c4a38:.28 c9b99a:.20 8a5a44:.14 7d3a2c:.08 | red brick 10 of 11 brick fronts, buff 1 | 9c4a38:.34 7d3a2c:.20 8a5a44:.16 b08968:.16 c9b99a:.08 5e3b30:.06 | red leads, not buff; **eye count, 11 brick fronts, mostly pre-war** |
| stucco-stone-two-storey, stucco-stone-townhouse | grey-beige render and stone | none | no change | **not checked** |
| log-house, log-barn, mountain-lodge-hotel | log browns | none ([5] Bailey "cabin" is red-painted siding) | no change | **not checked** |
| dark-sided-modern (national; .05 here) | 33373b-led | [37] Salt Lake City mid-century: dark grey-teal, flat | no change | **single photo** |
| blond-brick-box-walk-up | c9b99a:.30 b08968:.25 9c4a38:.20 ... | [18] Boise double house: red brick, flat | no change | **single photo** |

## What the photos cannot settle
- 1990s-2020s suburbs (Front Range, Boise, Wasatch Front), where stucco-and-stone and vinyl dominate: one photo [1].
- Wyoming and rural Montana: none.
