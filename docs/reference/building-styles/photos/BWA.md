# Photo colour check: Botswana (bwa-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 4 generator calls: Houses in Botswana (37 files), Streets in Gaborone (20), Buildings in Gaborone
  (50), Villages in Botswana (1, a map). 40 thumbnails (800 px) downloaded. Every request returned
  200; no refusal, no STOP.
- Mix: 24 house photos, of which 11 are heavily edited (desaturated to near black-and-white, or a
  strong teal cast) and were not measured; 13 usable: 4 thatched rondavel or homestead scenes
  (Mahalapye, Barolong Farms, Domboshaba area, a village street), 2 ochre or yellow block houses,
  2 small block houses in fields, Kasane, a Mochudi garden, a staff house on an old print. 16
  Gaborone photos: 6 street views, 5 houses and shops from a 2010 series (low evening sun), face-brick
  flats, a bank, a glass ministry, the old Gaberones hotel, a black-and-white street (unused).
  Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1.jpg`, `sheets/b/`; spec `sheets/spec.txt`; kept
  `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **19 readings from 13 of the 40 photos**: 9 box samples from 7 photos passed the rule and the eye
  check (7 rejected: mixed or shaded boxes); 10 are **cell-grid readings only** (`cells.py`).
  Linear-light means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Rondavels and homesteads**: red-earth mud plaster #873516 (Barolong Farms, **single photo**);
  white-washed rondavel #e7e2f6 (Mahalapye, sky-lit, **single photo**); pinkish-beige mud plaster
  #d3b8a4 (**cell-grid only**, **single photo**); lelapa courtyard wall #a5837c (box). Thatch:
  weathered grey #918985 (box) and #8a7d7a (**cell-grid only**). Visual: grey, not golden, thatch on
  all 4 homestead photos.
- **Block houses**: yellow render #bd8c54 (overcast) and dark ochre #6a4827 (Mogoditshane, shaded);
  white render #d1d2cb and #b0b1ad (**cell-grid only**). Visual: small white or bare block houses in
  fields on 2 photos; grey sheet roofs on most.
- **Face brick (flats, shops, offices)**: shop #c88b4f (box, low sun); flats #dbb178 in sun and
  #a88152 in shade (**cell-grid only**); buff office #c5ad92 (**cell-grid only**). Visual: face
  brick on 5 of 16 Gaborone photos, with red-brown or dark tile roofs.
- **Plastered shops and offices**: beige #bbb49e (bank, box); cream #dfdcc7 and #cbcab6 (village
  pub, **cell-grid only**); colonial white #bdbab2 (old hotel, overcast, box).
- **Roofs**: dark grey concrete tile #557487 (sky-lit, **cell-grid only**, **single photo**).
- No measurable SHHA house, rental-room row, industrial shed or farm building.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| bwa-rondavel, bwa-lands-rondavel (wall) | #b8946e:.40 #a88462:.30 #c4a47e:.20 #ebe4d0:.10 (lands: no white) | red earth #873516; white-wash #e7e2f6; pinkish #d3b8a4 | #b8946e:.30 #a88462:.20 #c4a47e:.15 #ebe4d0:.15 #8a4a2a:.10 #c8ae98:.10 | red and white each rest on **a single photo**; pinkish is **cell-grid only** |
| bwa-rondavel, bwa-lands-rondavel (roof, thatch) | #9a8660:.60 #7d6c4c:.40 | grey thatch #918985 #8a7d7a | #9a8660:.40 #7d6c4c:.25 #8e8580:.35 | 2 measured photos; grey on all 4 by **eye judgement** |
| bwa-block-house-iron (wall) | #ebe4d0:.25 #e6d0a8:.25 #d9b088:.17 #c8a078:.08 #f0ece0:.17 #b8b4aa:.08 | yellow #bd8c54; ochre #6a4827 | #ebe4d0:.20 #e6d0a8:.25 #d9b088:.17 #c8a078:.08 #f0ece0:.12 #b8b4aa:.08 #b88a50:.10 | ochre or yellow on 2 of 5 measured houses |
| bwa-face-brick-house, bwa-face-brick-flats, bwa-factory-shell (wall); brick part of bwa-face-brick-office | #a8664a:.40 #b87a5a:.30 #94583e:.20 #c49070:.10 | #c88b4f #dbb178 #a88152 #c5ad92 | #b87a5a:.30 #c4925e:.25 #a8664a:.20 #c5ad92:.15 #94583e:.10 | all 4 readings (3 photos) lighter and yellower than #a8664a; low evening sun on 2 may add warmth |
| bwa-housing-corporation-house, bwa-corporation-walkup, bwa-office-slab, bwa-mall-office-block (wall) | creams and whites | #d1d2cb #bbb49e #dfdcc7 #bdbab2 | no change | within the palettes |
| bwa-tiled-house-l, bwa-double-storey-villa-l (roof) | #8a4a3a:.40 #6b4a3a:.20 #5a5e62:.30 #4a4c4e:.10 | dark grey #557487 | no change | **single photo**, **cell-grid only** |
| all other looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- SHHA self-help houses and rental-room rows (the largest urban looks): not identifiable on any photo.
- Roof sheet colours and shares: few roofs visible at a measurable size.
- 11 of the 24 house photos come from one photo contest set and are heavily edited; they show form
  (white block houses, tiled hip roofs, grey sheet) but no colour.
- Francistown, the Kalahari and the Okavango: absent apart from Kasane.
- Absolute lightness and warmth: the 2010 Gaborone series was shot in low evening sun.
