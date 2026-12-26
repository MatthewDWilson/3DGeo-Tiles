# Photo colour check: Rwanda (rwa-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 4 generator calls: Houses in Rwanda (50 files), Streets in Kigali (0; the category holds only
  sub-categories), Buildings in Kigali (50), Villages in Rwanda (14). 40 thumbnails (800 px)
  downloaded. Every request returned 200; no refusal, no STOP. Skipped: the royal palace museum
  interiors and replicas, the 1972 stamp, US Navy photos, DPLA prints.
- Mix: 18 house photos (8 rural mud-brick or mud-plaster houses, 2 under clay tiles in one village,
  1 Belgian-era workers' estate, 1 thatched replica, 1 fired-brick house, 1 lodge, 1 hillside
  village, 1 black-and-white yard, 2 Kinyarwanda-style garden houses), 17 Kigali photos (villas,
  offices, towers, a hillside settlement in Kacyiru, a bar, the yellow MTN shop), 5 village and road
  scenes. Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1.jpg`, `sheets/b/`; spec `sheets/spec.txt`;
  kept `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **24 readings from 18 of the 40 photos**: 16 box samples from 12 photos passed the rule and the
  eye check (12 dropped or rejected: boxes on roof edges, windows, sky or trees); 8 are **cell-grid
  readings only** (`cells.py`). Linear-light means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Rural mud-brick houses**: grey-brown sun-dried brick #997f67, #847671 (Bugesera), #62553e,
  #655945 (one village, overcast); red-earth brick or plaster #b17358, #a56e4c (Kirehe area);
  sunlit orange mud #dea877 (**cell-grid only**); ochre mud plaster #d5ae78 (**cell-grid only**);
  pale plastered mud #d3c2b2. Visual: unplastered mud brick on 8 of 11 rural houses.
- **Plastered houses**: grey-beige cement render #9b917e (**single photo**); Kigali villa cream
  #766f60 (shaded side); turquoise render on the Belgian-era workers' estate #53a6a4 (**single
  photo**), #2e9696 (**cell-grid only**).
- **Fired brick**: sunlit #c2aa92, shaded #7b695c (**cell-grid only**, **single photo**).
- **Roofs**: weathered clay tile, grey-buff with lichen, #a89579 and #af9c7f (2 photos of one
  village); faded red sheet #a96f6a (box), #ce9381 (estate) and #cc9478 (Kacyiru aerial, hazy) (both
  **cell-grid only**); dark grey or black sheet on a Kigali villa #303034 (**single photo**).
  Visual: red sheet the most common roof colour on the Kacyiru aerial, then grey and blue; weathered
  grey-brown tile also on 3 more rural photos.
- **Shops and offices**: MTN yellow paint #d0aa7e; office beige #6c6251 (overcast); orange-ochre
  render #8f5c26 (cybercafe, shade, **cell-grid only**). Visual: glass and panel towers in the CBD.
- No measurable room row, umudugudu standard house, model-village block, warehouse or cow shed.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| rwa-adobe-house-sheet, rwa-adobe-house-tile, rwa-farm-adobe-house, rwa-farm-tile-house, rwa-kitchen-block (wall) | #b08458:.40 #c49a6c:.30 #9a7048:.20 #d9c8a0:.10 | grey-brown #997f67 #847671 #62553e #655945; red earth #b17358 #a56e4c | #b08458:.25 #c49a6c:.20 #9a7048:.15 #d9c8a0:.10 #8a7462:.15 #a86a4c:.15 | grey-brown brick on 3 photos (4 boxes) and redder earth on 3 (2 boxes, 1 **cell-grid only**) |
| rwa-adobe-house-tile, rwa-farm-tile-house (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | weathered tile #a89579 #af9c7f | #a89579:.30 #8a6a54:.20 #a8563a:.30 #8a4a36:.20 | both measured tile roofs are grey-buff (2 photos, one village); 3 more by **eye judgement** |
| rwa-plastered-house (roof) | #b9bdc1:.30 #8f969c:.20 #2f5f9a:.15 #8a2f2a:.10 #a8563a:.25 | faded red sheet #a96f6a #ce9381 #cc9478 | #b9bdc1:.25 #8f969c:.15 #2f5f9a:.15 #8a2f2a:.10 #a8605a:.15 #a8563a:.20 | faded red on 3 photos (1 box, 2 **cell-grid only**); dominance on Kacyiru is **eye judgement** |
| rwa-pole-mud-house, rwa-farm-pole-mud-house (wall) | #a8744a:.50 #c09060:.30 #8a5a44:.20 | red earth #b17358 #a56e4c #dea877 | no change | within the palette |
| rwa-brick-* (wall) | #b05e3c:.40 #c0704a:.30 #9a4e32:.20 #c8825a:.10 | #c2aa92 sun, #7b695c shade | no change | **single photo**, **cell-grid only** |
| rwa-villa (roof) | #2f5f9a:.40 #8a2f2a:.30 #3a6a4a:.10 #b9bdc1:.20 | dark grey #303034 | no change | **single photo**; dark grey noted for later |
| rwa-plastered-house, rwa-village-house (wall) | creams and buffs | grey-beige #9b917e; turquoise #53a6a4 on one estate | no change | each on **a single photo** |
| rwa-shop-row (wall) | #f2efe6:.30 #e8c838:.20 #c83a30:.20 #2f6aa8:.20 #3a8a4a:.10 | MTN yellow #d0aa7e | no change | branded paint, **single photo** |
| all other looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- Rented room rows (the largest attached look) and umudugudu standard or model-village houses:
  none identifiable.
- Roof-colour shares: one hazy aerial; most rural roofs seen edge-on.
- Apartments, warehouses, cow sheds and craft workshops: absent.
- The north and west (Musanze, Rubavu, Rusizi): absent.
- Absolute lightness: many rural photos are overcast; the Kirehe set is bright and saturated.
