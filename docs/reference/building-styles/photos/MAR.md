# Photo colour check: Morocco (mar-country 0.2.0), second attempt (25 Dec 2026, from 21:50 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Morocco (50 files), Residential buildings in
  Morocco (0), Streets in Casablanca (50), Streets in Marrakesh (0), Streets in Rabat (39).
  40 thumbnails (800 px). No refusal, no STOP.
- **20 samples from 15 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, check sheet `sheets/chk1.jpg`). Rule as for Argentina
  (`bin/pickhex.py`); 10 boxes rejected by the rule, 1 dropped by eye (dappled shade).
- Not sampled: interiors and courtyards (Rif cave house, Amizmiz courtyard), sepia or filtered photos
  (Ancienne maison, Ancienne construction, La maison de mes grands parents), a sideways photo
  (A big house), distant panoramas (Kasba Tadla, IskeTTafen, Irfane, curving streets), a night or
  backlit sky (Random Road), crowded streets.
- Mix (40): 22 rural and mountain houses (High Atlas villages dominate: 11 photos from one area),
  3 old-town (medina, kasbah) houses, 10 Casablanca and Rabat street or apartment views, 5 other.
  **No Marrakesh photo** (its category returned no files), so the red-ochre city is not in the sample.
  Lightness +-10%.

## By class (measured)
- **Earth and rubble houses, mountains (6 photos)**: red-brown earth #7b5d5a, #775a50, #664a43,
  #5f4c47, #837165 (Boumaine, distant); one sunlit pinkish wall #c3a794 (Ikhf n Irhir). Low-sun
  kasbah #cca537 is too warm to use. All are darker and redder than the pack's adobe #b08a62.
- **Rendered village houses (3 photos)**: grey-beige render #b9b0a6; white #d2ced2;
  one strong orange render #81432a (Atlas house, **single photo**).
- **Old-town houses (4 photos)**: white render #d9dadc, #a8a5a0 (soft light), worn #a49387;
  yellow render #bab683 (Casablanca, **single photo**), yellow ochre in shade #855631 (Rabat);
  saturated blue dado #1850a6 (Rabat kasbah, **single photo**).
- **Apartments and offices, Casablanca (2 photos measured, 6 seen)**: white #e2e5f1, shaded side
  #aeb1bc. In all 6 Casablanca street views the blocks are white or cream; no ochre block seen.
- **Villas (1 photo)**: white #f0efea (Rabat Souissi).
- **Boundary walls (1 photo)**: pink ochre #9d807c (Casablanca, **single photo**).
- Roofs: flat roofs are not visible from the street in any photo; a few red tile roofs (Kasba
  Tadla, Green home) seen far off. No shops, industrial or farm buildings measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mar-pise-house, mar-ksar-earth-row-house, mar-pise-farmstead (wall) | #b08a62:.40 #a67c56:.30 #c09a70:.30 | #7b5d5a #775a50 #664a43 #5f4c47 #837165; #c3a794 | #b08a62:.25 #a67c56:.20 #c09a70:.15 #7a5c55:.25 #c3a794:.15 | 6 photos; mountain earth is red-brown and darker; sample leans to the High Atlas |
| mar-stone-mountain-house, mar-stone-farm-building (wall) | #7a6a58:.40 #6b5d4f:.30 #8a7862:.20 #5a5048:.10 | rubble with earth render #775a50 #664a43 | #7a6a58:.30 #6b5d4f:.25 #8a7862:.15 #5a5048:.10 #70554d:.20 | same photos; walls are mud-plastered, redder than grey stone |
| mar-rural-block-house (wall) | #f0ebe0:.30 #e6d8c0:.20 #c9866a:.20 #d9b89a:.12 #e0cf9f:.10 #d19a7c:.08 | grey-beige #b9b0a6, white #d2ced2, orange #81432a | #f0ebe0:.25 #e6d8c0:.15 #b9b0a6:.15 #c9866a:.20 #d9b89a:.10 #e0cf9f:.07 #a0553a:.08 | 3 photos; unpainted grey render common; orange **single photo** |
| mar-villa-rendered, mar-art-deco-block, mar-rendered-residential-tower (wall) | warm whites #f2efe6 #ece4d2 ... | neutral whites #f0efea #e2e5f1 #d9dadc | no change | measured whites are cooler, within camera white balance |
| mar-social-housing-block, mar-rendered-block-with-shops (wall) | ochre #c9866a .20 etc. | white or cream in all 6 Casablanca views | no change for now | Marrakesh absent; Casablanca alone cannot set the national share |
| mar-medina-courtyard-house (wall) | #efe8d8:.45 #e0d2b4:.25 #d9b89a:.15 #c9866a:.15 | white #d9dadc, worn #a49387, yellow #bab683 | #efe8d8:.40 #e0d2b4:.20 #d9b89a:.10 #c9866a:.12 #a8a094:.10 #d8cf8a:.08 | 4 photos; worn grey render and yellow wash missing; yellow **single photo** |
| mar-north-white-blue-house (wall) | #f4f2ec:.60 #cfe0ee:.25 #8fb4d9:.15 | white #d9dadc + strong blue dado #1850a6 | #f4f2ec:.60 #cfe0ee:.20 #8fb4d9:.10 #2a5aa8:.10 | **single photo** (Rabat kasbah) |
| mar-ochre-row-house, mar-ochre-apartment-block, mar-ochre-hotel-office | #c9866a ... | pink ochre wall #9d807c (Casablanca) | no change | **single photo**; Marrakesh not sampled |
| roofs, hollow-brick, shops, industrial, farm sheds | as current | not visible or not measured | no change | not covered |

## What the photos cannot settle
- Marrakesh and the red-ochre towns: no photo; the ochre looks stay as written.
- Flat-roof colours: no roof was visible from the street.
- Unrendered hollow-brick houses, garage-shop rows, workshops, farm sheds: not in the sample.
- Regional balance: 11 of 22 house photos come from one High Atlas valley; the Rif, the Saharan
  south and the Atlantic plains are thin.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
