# Photo colour check: Malawi (mwi-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../mwi/`): 39 photos; 19 readings from 12 photos (mud plaster #c29971, cream
  shops, offices, thatch #bba18a). **No burnt brick measured**, though it is the pack's main wall.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Buildings in Malawi, Zomba,
  Malawi, Mzuzu, Dedza, Mangochi. No first-pass category or file reused. 40 thumbnails (800 px).
  No refusal, no STOP. Selection aimed at burnt brick: Dedza district offices, Likangala health
  centre, TA Lamusi, Fort Mangochi, Livingstonia House No. 1.
- Mix (40): 12 Dedza (boma, district offices, court, labour office, police, town hall), 8 Zomba
  (health centre, TA Lamusi, council, villages), 7 Mangochi (Fort Mangochi ruins, a university, a
  bus), 6 rural houses (thatch and mud brick, Salima, lakeshore huts, a shop), 3 Mzuzu, 2 others.
  Unused: two 1890s sepia prints of Zomba villages, a bus, a police meeting, a market wall in shade,
  Fort Mangochi rubble, a dusty road, the Kaso Bible monument; `Matema.jpg` is probably Matema in
  Tanzania (Lake Nyasa shore) and was not used (eye judgement).
- **13 readings from 11 photos, all cell-grid readings only** (`bin/cellsel.py`, linear-light
  cell means as in `bin/cells.py`, cell blocks checked on `sheets/g0..g36.jpg`). Kept:
  `sheets/accepted.txt`. The Dedza office photos are mostly taken against the light, so only some
  readings are sunlit; lightness +-20%.
- **Combined: 79 photos, 32 readings from 23 photos.**

## By class (measured; [2] = added by the second pass, all **cell-grid only**)
- **Burnt brick** [2], the first measurements: sunlit #ac795e (Dedza office), #996652 (Dedza
  court), #8f6552 (Likangala), dusty new wall #a98670; soft side light #775043 (labour office);
  shade #79625d, #5a504c (district offices, boma); old brick in low light #6d574d (Livingstonia).
- **Sun-dried brick and mud** [2]: sun-dried brick #a8733e (sun); mud-brick wall under an eave
  #4b3423 (shade). First pass: ochre plaster #c29971.
- **Thatch** [2]: weathered #978474 (sun). First pass: #bba18a; bleached #d8d5d2.
- **Paint** [2]: TA Lamusi blue dado #5683a6 under a cream upper wall #8f8a83 (haze).
- Visual only: Dedza and Zomba government buildings are unplastered burnt brick under grey or
  rusty corrugated sheets; Likangala has green IBR roofs; Dedza education office has a brown
  concrete-tile roof.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| mwi-burnt-brick-house, mwi-rental-room-row, mwi-staff-line, mwi-hostel-block, mwi-maize-mill and other brick looks (wall; scale the shares where the look adds render) | #a8583a:.40 #b86a48:.30 #c27a55:.20 #8f4a34:.10 | **[2]** sunlit #ac795e #996652 #8f6552 #a98670; side-lit #775043; shaded readings agree in hue | #a8583a:.20 #b86a48:.15 #c27a55:.10 #8f4a34:.10 #aa785e:.25 #946654:.20 | 4 of 4 sunlit brick readings (4 photos) are browner and less saturated than #a8583a; mostly public buildings, **cell-grid only**, no house measured close |
| mwi-mud-brick-house (wall) | #b08a62:.40 #c9a57a:.30 #9a7652:.20 #a8704a:.10 | first pass #c29971; **[2]** sun-dried brick #a8733e | no change | fits #a8704a; single photo |
| thatch roofs (mwi-mud-brick-house, -brick-thatch-house, -brick-kitchen, -granary and others) | #9a8660:.35 #7d6c4c:.23 #b8a08a:.07 #8a8580:.05 (+ sheet shares) | first pass #bba18a #d8d5d2; **[2]** #978474 | no change | 0.3.0 already carries the greyer shares; the new reading sits between them |
| mwi-plastered-house-l and painted looks (wall) | ... #a9c8dc:.10 ... | first pass pale blue #8ed0f4; **[2]** blue dado #5683a6 under cream | no change | blue confirmed, but on a small public block; **single photo** |
| corrugated and IBR roofs | grey, rust and coloured sheet mixes | grey and rust sheets, green IBR by eye (4 photos) | no change | **eye judgement only** |

## What the photos cannot settle
- Ordinary burnt-brick houses and rental rows: the measured brick is on government buildings.
  Hand-fired village brick may be redder and patchier.
- Several Dedza walls are backlit; sunlit readings come from 4 photos only.
- Provenance: `provenance.csv` (40 rows).
