# Photo colour check: Malta (mlt-country 0.2.0), second attempt (26 Dec 2026, from 18:30 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`any/api/cats_00.json`; "Houses in Gozo" does not exist). 6 generator calls: Houses in Malta
  (10 files), Houses in Valletta (50), Streets in Valletta (50), Balconies in Malta (50), Streets
  in Malta (7), Buildings in Sliema (11). 40 thumbnails (800 px). No refusal, no STOP.
- **20 accepted samples from 18 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`). 28 boxes tried at first; 5 rejected
  by the rule (balusters, joints, shadows), 4 more dropped and 2 moved on inspection (boxes on a
  timber balcony, shutters, windows or trees; a white wall in shade with a blue cast); second run
  23 boxes, 20 accepted.
- Not sampled: dark or shaded Valletta alleys (Triq id-Dejqa, il-Fran, il-Fontana, Windmill,
  South Street), a name plate (Dar Farruġ), washing lines (Melita Street), a demolition site,
  a Sliema seafront in dull light, close-ups of carved balconies.
- Mix (40): 19 Valletta, 15 villages and towns of Malta (Gharghur, Attard, Mosta, Balzan, Gudja,
  Għaxaq, Rabat, Żejtun, Żurrieq, Lija, Birkirkara, Kalkara, Wardija), 4 Sliema and Gżira,
  2 other. No Gozo photo.

## By class (measured)
- **Limestone fronts, all classes (15 photos, 15 samples)**: sunlit #f6efce, #ead0a4, #d4c2b2,
  #be9960, #bca087; side light or overcast #a68e6d, #a48a6d, #a4835c, #b2a899, #a09893;
  weathered or shaded #918b7e, #958e7f, #8f846a, #8a7259, #856642. By eye on about 30 fronts:
  bare limestone 24, painted 6.
- **Painted fronts (5 photos, 5 samples)**: cream paint #a8a19f and pink-cream render #a89071
  (Gharghur, overcast); pale blue paint #adb3b4 (Żurrieq); white-painted stone #a09285 (Valletta,
  side light); white wall #8d9a9d (Kalkara cottage, dull light). By eye also white at Għaxaq and
  Sliema.
- **Balconies (eye)**: closed timber balconies green 5, maroon or red 4, blue 3, brown 2 and
  stone balconies in about 10 photos. These are not wall colours.
- **Apartments (2 photos)**: Valletta blocks of limestone #bca087, #a09893.
- Roofs are flat and not visible from the street; no roof sample.
- No office, industrial or farm building could be sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mlt-old-town-house, mlt-village-core-house, mlt-valletta-tenement, mlt-old-shopfront, mlt-razzett, mlt-working-farmhouse, mlt-field-room (wall) | #d9c08a:.35 #c9b58a:.30 #e2cfa0:.20 #b8a27a:.15 | weathered stone greyer and darker: #a68e6d #a48a6d #918b7e #958e7f #8f846a #b2a899 | #d9c08a:.30 #c9b58a:.25 #e2cfa0:.15 #b8a27a:.15 #a8987e:.15 | 9 of 15 measured fronts are grey-brown weathered stone; lightness depends on light (+-15%) |
| mlt-villa, mlt-bungalow, mlt-terraced-house, mlt-maisonette, mlt-semi-detached-villa, mlt-older-flats, mlt-shop-under-flats, mlt-limestone-office (wall) | #e9d9b0:.40 #e2cfa0:.30 #d9c08a:.20 #c9b58a:.10 | sunlit newer stone #f6efce #ead0a4 #d4c2b2; overcast #bca087 | #e9d9b0:.35 #e2cfa0:.25 #d9c08a:.20 #c9b58a:.10 #cdbb9c:.10 | a little greyer stone for overcast and older blocks; small change |
| mlt-terraced-house, mlt-village-core-house (wall, extra) | no painted colour | white, cream, pale blue paint in 6 of about 30 fronts | add #f0ece4:.08 #c8d4d8:.04 (taken from #e9d9b0 or #d9c08a) | painted fronts exist; pale blue **single photo**; shares **eye judgement only** |
| mlt-modern-villa, mlt-rendered-block-flats, mlt-seafront-block | white render | not sampled | no change | not settled |
| mlt-dark-modern-villa, mlt-modern-terrace | dark or white render | not seen | no change | not settled |
| industrial, farm stores, livestock units | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Gozo and new estates of the 1970s-2000s (maisonettes, flats in Swieqi, Mosta, Naxxar): not in
  this sample; the categories favour Valletta and carved balconies.
- Absolute lightness of limestone: close-ups were often in shade or overcast; the sunlit
  samples agree with the pack's light tones. Treat the proposal as adding a weathered tone, not
  as darkening the whole palette.
- Timber balcony colours (green, maroon, blue) belong to the facade rendering, not to the wall
  palette.
- Provenance: `provenance.csv` (40 rows).
