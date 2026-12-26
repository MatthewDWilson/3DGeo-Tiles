# Photo colour check: Nicaragua (nic-country 0.2.0), second attempt (26 Dec 2026, from 04:30 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Nicaragua (50 files, about 10 of them 1950s
  to 1980s scans, not used), Streets in Granada, Nicaragua (24), Streets in León, Nicaragua (empty).
  40 thumbnails (800 px). No refusal, no STOP.
- **19 samples from 13 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Rule as for Colombia
  (`bin/pickhex.py`); 5 boxes rejected by the rule, 22 dropped by eye (shade, windows, a balustrade,
  leaves, sky, steps, evening light in Calle Real Xalteva).
- Not sampled: interiors and a courtyard (León colonial 1 and 2), Managua squatter camp, Bluefields
  from the water, Los Cedros group portrait, dusk (Calle central), a farm in trees (BAWISA), a 1980s
  film scan (Ciudad Sandino), crowds (Calle Calzada, Atravesada), the Granada arcade.
- Mix (40): **20 Granada colonial streets** (over-represented; 3 photos show the same palace), 2
  León, 10 rural or small-town houses, 2 Managua residenciales, 6 other.

## By class (measured)
- **Colonial houses, Granada and León (7 photos, 9 samples)**: yellow or ochre #a4823e (palace),
  cream-yellow #c9b998; faded red-pink #d79d91, pink #cda69a, #b78c7e; blue #3b5b85; white
  #e2e3dd (León); orange-red plinth #dd7446 (León). By eye on 22 colonial photos: yellow or ochre 8,
  red or pink 5, white or cream 4, blue 3, green 2; painted plinth band on 6.
- **Small-town and rural houses (4 photos)**: grey-beige render #7d7668; hot pink #a14f65; green
  #6fa866; stone veneer #858275 (Matagalpa). By eye on 10: white or cream 4, strong colours 3, bare
  render or stone 3; tile roofs on 8.
- **Clay tile roofs (6 photos)**: #82736f, #675247, #5f5450, #4c3f3c, #845342, #896754; all brown
  or grey-brown, none orange.
- **Residencial (1 photo)**: pink-beige render #b48c7e (Managua).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| clay tile roofs: nic-casa-colonial and sharers (comercio-colonial, rural-adobe) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | #82736f #675247 #5f5450 #4c3f3c #845342 #896754 | #6a564c:.30 #86685a:.30 #8a5a44:.20 #b4603c:.12 #a04a34:.08 | all 6 tile samples (6 photos) brown or grey-brown, far darker than #b4603c |
| nic-casa-colonial (wall) | #e0b04a:.18 #f2efe6:.16 #c8503c:.13 #d98a4a:.12 #5d8fc4:.10 #a9c7dc:.09 #9cc4a4:.09 #d9708f:.07 #e8dcc0:.06 | yellow #a4823e #c9b998; pink-red #d79d91 #cda69a #b78c7e; blue #3b5b85; white | #e0b04a:.10 #b08a48:.10 #d0bc98:.06 #f2efe6:.14 #c8503c:.06 #d09888:.10 #d98a4a:.08 #3b5b85:.08 #a9c7dc:.06 #9cc4a4:.08 #d9708f:.06 #e8dcc0:.08 | measured yellows and reds duller and lighter (faded) than #e0b04a and #c8503c; blue darker than #5d8fc4; **blue rests on a single measured photo** (3 by eye) |
| nic-comercio-colonial (wall) | #f2efe6:.22 #e0b04a:.20 ... | as above | same shifts: #e0b04a:.20 -> #e0b04a:.10 #b08a48:.10; #c8503c:.10 -> #d09888:.06 #c8503c:.04 | same evidence |
| colonial looks (facade note) | none | orange-red plinth #dd7446 (León); plinth band on 6 photos by eye | note for the facade code: plinth band | **1 measured photo**, rest **eye judgement only** |
| nic-casa-bloque-repellada, nic-casa-minifalda (wall) | ... #9cc4a4:.11 #d9708f:.05 ... | hot pink #a14f65, green #6fa866 | add #a14f65:.04 and #6fa866:.04 (from #f2efe6) | **2 photos**, one each |
| nic-casa-piedra-cantera (wall) | #b8a58a:.40 #a8957a:.25 #c9b89c:.15 ... | stone veneer #858275 | #b8a58a:.30 #a8957a:.25 #8a8676:.10 #c9b89c:.15 ... | **single photo**, a veneer house, not cantera blocks |
| nic-casa-de-urbanizacion (wall) | #f2efe6:.40 #e8dcc0:.25 #b5b2ab:.15 #edb98a:.10 #a9c7dc:.10 | pink-beige #b48c7e | no change; note | **single photo** |
| apartments, towers, offices, industrial, farm, timber, Caribbean | as current | none usable | no change | not settled |

## What the photos cannot settle
- Managua repartos and barrios (the commonest housing): one residencial photo; block-house shares
  unchecked. León: 1 usable street photo (its category was empty).
- Caribbean coast timber houses (Bluefields, Puerto Cabezas): no usable photo.
- The colonial palette is settled for Granada, which is a tourist centre with repainted fronts.
- Provenance: `provenance.csv` (40 rows).
