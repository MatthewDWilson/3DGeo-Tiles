# Photo colour check: usa-pacific-northwest 0.1.1 (WA, OR), regional pass, batch B (30 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (30 Dec, cached in `api/`): Houses in Seattle; Houses in Portland,
  Oregon; Houses in Spokane, Washington; Houses in Eugene, Oregon; Houses in Tacoma, Washington; Houses in Olympia,
  Washington. Names checked in one shared call (`../usa-any/api/cats_04.json`).
- 40 thumbnails, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg` ([n] = list order in
  `../bin/usa-pacific-northwest_dl.txt`).
- Unusable: [30] (houses too far), [39] (in deep shade); [12] Alki condos and [17] a yellow block are apartments,
  counted apart. 36 houses.
- **Bias: the best-balanced region so far.** Eugene's 12 photos are 1960s-2000s suburban ranches, split-levels and
  two-storeys ([0]-[11]); the rest are Craftsman and older houses in Seattle, Portland (Irvington), Spokane, Tacoma
  and Olympia. Overcast or HDR-processed light in many; lightness +-20%.

## Samples (box readings)
- Slate-blue siding [7] Eugene #314e61 (shade); blue-violet [11] #3f5281 under a grey shingle mansard #87a0af;
  pale mint-grey [4] #8da8b1 (HDR); grey vertical T1-11 [0] #a3a3a4; aubergine shingle [18] Portland #534252;
  olive shingle [16] Seattle #918b79; pale grey-green siding in sun [31] Tacoma #cececb; grey siding [13] #bebab4.

## Eye counts (36 houses)
- Walls: blue, blue-grey or teal-blue 8 (.22), green (dark, teal, olive, sage, mint) 6 (.17), white or light grey
  5 (.14), cream or yellow 4 (.11), tan, beige or brown 4 (.11), grey 2, red or maroon 2, red brick 3, buff brick 2.
- Sided fronts only (29): blue .28, green .21, cream or yellow .14, tan or brown .14, white .10, grey .07, red .07.
- Suburban Eugene alone (12): blue 3, cream 2, beige 2, green 2, white 1, grey 1, brick 2 (one red, one buff).
- Roofs (31): dark grey or black 14 (.45), mid grey 13 (.42), brown 3 (.10), red 1 ([20]). All pitched.
- Apartments: [12] white balconied condos; [17] yellow and beige render; [33] mid-rises behind (grey, dark, yellow).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sided-ranch, sided-two-storey, pnw-craftsman-bungalow, pnw-split-entry, sided-townhouse-row, sided-duplex, sided-twin-home, sided-walk-up (PNW wall override and own looks) | 8a8f86:.18 6f7f8a:.14 5f7060:.13 7b6a58:.12 e9e4d8:.12 c9b99a:.10 4f5f6a:.08 9a8a5a:.05 7d3a30:.04 3a3d40:.04 | blue .28, green .21, cream .14, tan .14, white .10, grey .07, red .07 | 6f7f8a:.18 8a8f86:.14 5f7060:.12 e9e4d8:.12 c9b99a:.10 e6d9a8:.08 4f5f6a:.08 7b6a58:.08 7d3a30:.05 9a8a5a:.03 3a3d40:.02 | cool colours confirmed; blue up, a cream-yellow added, brown cut; **eye count, 29 sided fronts** |
| PNW roof override (same looks) | 4a4a4a:.40 2e2e2e:.22 6b5a4a:.16 6b6b6b:.12 4a5a4c:.06 5a6470:.04 | dark .45, mid grey .42, brown .10 | 4a4a4a:.34 6b6b6b:.26 2e2e2e:.16 6b5a4a:.10 5a6470:.06 8a8a88:.04 4a5a4c:.04 | more mid grey; brown cut; **eye count, 31 roofs** |
| pnw-cedar-shingle-house, pnw-shingled-townhouse (wall) | 7b6a58:.35 8a6a4a:.25 5a4a3a:.20 8c8578:.20 | shingle walls [11] grey (mansard), [16] olive, [18] aubergine, [38] cream: all painted, none natural | 7b6a58:.25 8a6a4a:.15 5a4a3a:.15 8c8578:.15 5f7060:.10 534252:.10 e6d9a8:.10 | painted shingle is common; **4 photos** |
| brick-midrise-apartment, brick-garden-walk-up (PNW override) | 8a4a3a:.40 6e3a2e:.25 b08968:.20 d8d0c0:.15 | house brick: red 3, buff 2 | no change | no brick apartments in the sample |
| pnw-northwest-modern-house, pnw-panel-townhouse, pnw-gallery-walk-up | wood and panel | none | no change | **not checked** |
| dark-sided-modern (national; .06 here) | 33373b-led | [15] Seattle Craftsman in charcoal-green; [7] slate blue | no change | **2 photos**; dark walls do occur on old houses too |

## What the photos cannot settle
- Townhouse and apartment looks: almost no evidence (two blocks).
- Rural and eastern Oregon and Washington beyond Spokane.
