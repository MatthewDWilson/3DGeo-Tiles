# Photo colour check: Cameroon (cmr-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Cameroon (50 files), Streets in Yaoundé (50), Streets in Douala (50).
  40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: 21 house photos (western highlands: Baham, Belo; south: Mengong; centre villages; far north:
  Mora, Pette, Zina; 2 plank houses, 1 black-and-white, 1 colonial ruin), 14 Yaoundé streets,
  5 Douala streets (crowded or overcast, little usable wall). Sheets `sheets/g0..g36.jpg`; boxes
  `sheets/bx1.jpg`, `bx2.jpg`, `sheets/b/`; spec `sheets/spec.txt`; kept samples
  `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **17 readings from 15 of the 40 photos**: 11 box samples from 10 photos kept after checking
  every box by eye (21 passed the automatic rule; boxes on sky, shutters, posters or mixed
  wall/thatch dropped), plus 6 **cell-grid readings only** (`cells.py`) where boxes failed.
  Linear-light means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Thatch (3 photos)**: highland grass #c8bdaa, northern #c1ac96 (overcast), raffia #aca5a1
  (**cell-grid only**). All paler and greyer than the pack's #9a8660 / #7d6c4c.
- **Earth walls**: highland mud brick #87532f (**single photo**), southern poto-poto #a98460,
  northern mud #867060 (**cell-grid only**).
- **Sheet roofs**: rusty, mauve-brown #7c666c and #92868c (**cell-grid only**); aluminium #bfbcb6
  (**cell-grid only**); new aluminium reflecting sky #b0bbd6 (**cell-grid only**); faded red
  sheet #c9ac9d (**single photo**). Visual: rusty roofs on 4 photos, red or maroon sheet roofs on
  4 (Buea, Adamaoua, Yaoundé), bright aluminium on 4.
- **Yaoundé render**: cream #bcaa91; terracotta compound wall #8b563f; pink #62525b (overcast);
  orange #dfa470 in the north (**cell-grid only**). Visual: salmon, pink or terracotta walls on
  5 of 14 Yaoundé photos (Etetag, Cité Verte, Biyem-Assi, Nkol-Eton, Pavement street).
- **Bare block**: #9e9893, matching #9a9a96. **Plank wall**: weathered grey #867b71 (**single photo**).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| cmr-northern-hut, cmr-raffia-shelter, cmr-northern-granary (roof, thatch) | #9a8660:.60 #7d6c4c:.40 | #c8bdaa #c1ac96 #aca5a1 | #b8ac98:.35 #9a8660:.30 #aca5a1:.15 #7d6c4c:.20 | all 3 thatch readings pale grey; raffia rests on a **cell-grid reading** |
| cmr-poto-poto-house, cmr-rented-room-row, cmr-street-shop-house, cmr-plank-* , cmr-kitchen-hut (roof) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | rust mauve-brown #7c666c #92868c; rusty on 4 photos | #b9bdc1:.30 #8f969c:.25 #7e6862:.25 #8a5a42:.10 #6b4a3a:.10 | measured rust browner-grey than #8a5a42 (1 box + 1 **cell-grid**) |
| cmr-block-house-tole, cmr-highland-earth-block-house, cmr-estate-row-house (roof) | #c4c8cb:.50 #a8adb1:.30 #8f969c:.20 (no rust) | aluminium #bfbcb6; rusty roofs on village houses | #c4c8cb:.45 #a8adb1:.25 #8f969c:.15 #7e6862:.15 | old aluminium rusts; rust share is **eye judgement** |
| cmr-rented-room-row, cmr-street-shop-house, cmr-shop-row (wall) | #ebe4d0 #e8d8b0 #f0ece0 #ecd9a0 #d9a56a #a8a498 | salmon/pink/terracotta on 5 of 14 Yaoundé photos; #8b563f #62525b | take .10 from #ebe4d0 for #c98a6a:.10 | 2 measured plus **eye judgement**; pack has no salmon |
| cmr-northern-hut, cmr-northern-granary (wall) | #c4a070:.40 #b08a5c:.30 #d4b488:.30 | #867060 | no change | **single photo**, **cell-grid only** |
| cmr-highland-earth-block-house (wall) | #b0704a:.40 #a0623c:.30 #c4845a:.20 #8a5436:.10 | #87532f | no change | **single photo** (supports the darker #8a5436 end) |
| cmr-poto-poto-house (wall) | #b0704a:.33 #a0623c:.25 #c4845a:.17 #8a5436:.08 #e8d8b0:.17 | #a98460 | no change | **single photo**; within range |
| cmr-villa-l, cmr-storey-villa (roof) | #8a3a30:.30 #2f5f9a:.30 #3a6a4a:.20 #b9bdc1:.20 | red/maroon sheet on 4 photos; faded #c9ac9d | no change | supports red; blue and green roofs not seen (**eye judgement**) |
| concrete_block, plank, apartments, offices, towers, industry | as current | #9e9893 confirms block | no change | not settled |

## What the photos cannot settle
- Blue and green sheet roofs (.30 and .20 in villa looks): none seen; too few villa photos to drop them.
- Douala: overcast and crowded; no measurable wall.
- Offices, towers, mini-cités, warehouses: no usable photo.
- Northern colours: one mud-wall reading and one orange shop, both cell-grid only.
- Absolute lightness: rainy-season overcast in most Yaoundé photos.
