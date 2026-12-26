# Photo colour check: Côte d'Ivoire (civ-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 4 generator calls: Houses in Ivory Coast (0 files: the category holds only sub-categories),
  Streets in Abidjan (50), Buildings in Abidjan (50), Villages in Ivory Coast (4). 40 thumbnails
  (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: about 22 Abidjan road and motorway views (Plateau towers, bridges, traffic; walls small,
  distant or backlit under overcast sky), 10 Abidjan buildings (blocks of flats, shops, towers),
  1 village house, 1 village sign, 1 night photo (unused), 1 HDR-processed Marcory lane (unused,
  heavily edited). Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **13 readings from 12 of the 40 photos**: 9 box samples from 8 photos passed the automatic rule
  and the eye check, plus 4 **cell-grid readings only** (`cells.py`, 10x10 grid) where boxes failed.
  Most Abidjan photos are overcast, so whites read grey-blue; lightness +-15%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Blocks of flats and shop-houses (overcast)**: white render or tile #c4c2c4, #b4c2c0, #c6c4c0
  (all **cell-grid only**), #788183 (Riviera, dark sky); cream #6c6764, #84796d (Adjamé, dull);
  ochre #5d594f (Plateau, dull). Orange render #d8a86c (**cell-grid only**, sunlit).
  Visual: cream or white on most blocks; orange, ochre or yellow on 3 of about 12 blocks.
- **Balcony facing**: brown tile #7f685a (**single photo**).
- **Towers**: beige concrete #99877f (Plateau, **single photo**); gold-brown panel towers (visual only).
- **Kiosk**: corrugated sheet wall #a79f96 (**single photo**).
- **Village house**: banco wall #7a4623 (**single photo**, strongly saturated photo); rusty-brown
  sheet roof (visual only).
- No measurable sheet roof, thatch, cour commune or industrial building.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| civ-owner-immeuble, civ-flats-over-shops, civ-frame-midrise, civ-shop-with-floor (wall) | #ebe4d0:.30 #e8d8b0:.30 #f0ece0:.20 #dcc8a0:.10 #e6b8a8:.10 | cream/white most; orange #d8a86c; ochre on 3 of ~12 | #ebe4d0:.28 #e8d8b0:.27 #f0ece0:.20 #dcc8a0:.10 #e6b8a8:.08 #d8a060:.07 | orange rests on a **cell-grid reading** plus **eye judgement** of 2 more blocks |
| civ-residence-block, civ-residential-tower, civ-midcentury-flats (wall) | #f6f4ee / #ebe4d0 family | white reads neutral grey-white #c4c2c4 #c6c4c0 | no change | overcast and **cell-grid only**; cannot tell cream from cool white |
| civ-plateau-concrete-tower (wall) | #c9c4b8:.40 #b8b2a6:.30 #d9d0b8:.20 #a39f97:.10 | #99877f; gold-brown panels | no change | **single photo** plus **eye judgement** |
| civ-tiled-immeuble (wall) | #e8e2d2 #c9b89a #b86a48 ... | brown tile #7f685a | no change | **single photo** |
| civ-banco-house-tole, civ-thatched-earth-house, civ-kitchen-hut (wall) | #b0764e:.33-.40 #a0683f ... | #7a4623 | no change | **single photo**, saturated |
| sheet-roof looks (roof) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | rusty brown on the village house | no change | **eye judgement**, one roof |
| all other looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- Ordinary housing: no cour commune, logement en bande or villa photograph was obtained; the
  national houses category has no files of its own.
- Roofs of every kind: sheet, tile-pattern and thatch roofs are absent or too distant.
- The north (round huts, granaries): no photograph.
- White against cream render: overcast light and cell-only readings.
- Absolute lightness: dark rain-season skies in most photos.
