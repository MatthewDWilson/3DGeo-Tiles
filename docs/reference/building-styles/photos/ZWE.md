# Photo colour check: Zimbabwe (zwe-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 6 generator calls (the cap): Houses in Zimbabwe (2 files), Streets in Harare (26), Buildings in
  Harare (31), Streets in Bulawayo (5), Villages in Zimbabwe (5), Mbare (7). 40 thumbnails (800 px)
  downloaded. Every request returned 200; no refusal, no STOP.
- Mix: about 24 Harare and Bulawayo town-centre views (offices, towers, colonial blocks, traffic),
  4 Mbare photos (hostel flats, drainage, dumpsite, farmland), 3 photos of one dog kennel (unused),
  1 market portrait (unused), 2 rural (pole-and-thatch huts, a brick latrine being built),
  1 village group (unused, colour cast), 1 sunset (unused), 1 jacaranda street (no wall).
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv`
  (40 rows).
- **10 readings from 9 of the 40 photos, all cell-grid readings only** (`cells.py`, linear-light
  cell means to sRGB). After box placement proved unreliable on the other five countries, boxes were
  not used here; each reading is the mean of cells checked on the sheet to lie on one surface.
  Lightness +-10%.

## By class (measured; all **cell-grid only**)
- **Township hostel flats (Mbare, 1 photo)**: face brick #b48864 (sunlit end wall), #ae7b61
  (front); concrete frame #b2aba8.
- **Brick building, Mbare (overcast)**: #734835.
- **Roofs from above (Harare centre and Mbare, 1 photo)**: rust-terracotta sheet #b98a78; the
  photo is strongly saturated, so the hue is doubtful.
- **Rural**: thatch #85765f; new burnt brick #cca784 (dusty, hard sun). One photo each.
- **Town-centre colonial and mid-century buildings**: cream #c2b5a5 (Bulawayo), #ae9f85
  (Bulawayo office), #999490 (Harare, overcast). Visual: dark red face brick on 3 Harare office
  blocks, buff face brick on 1 (Telecel); windows made them unmeasurable.
- No township core house, semi-detached pair, suburban bungalow, tobacco barn or farm photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| zwe-township-flats, zwe-face-brick-flats, zwe-hostel-row (wall) | #a05e44:.31-.40 #b06a4c:.23-.30 #8e5038:.15-.20 #c08060:.08-.10 (+ #c9c2b0) | face brick #b48864 #ae7b61 sunlit; #734835 overcast | within the brick share: #a8704f:.30 #b48864:.25 #a05e44:.25 #8e5038:.20 | sunlit Mbare brick browner and lighter than #a05e44; **single photo**, **cell-grid only** |
| zwe-pavement-veranda-shop, zwe-modernist-office (wall) | #f0ece0:.30 #e4dcc8:.30 #d9c8a0:.20 ... / concrete #c9c4b6 ... | cream #c2b5a5 #ae9f85 #999490 | add #c0b4a2:.10 (from #f0ece0) to the shop look | 3 photos read greyer cream; **cell-grid only** and mixed light |
| zwe-township-core-house, zwe-township-semi (roof) | #9a9892:.50 #7d7b76:.30 #5e5e5a:.20 | rust-terracotta from above #b98a78 | no change | **single photo**, saturated; asbestos roofs not seen close |
| zwe-rural-brick-house, zwe-homestead-brick-house (wall) | #a86a48:.33 #b87a54:.25 #94583c:.17 #c48a62:.08 #e8e0cc:.17 | new brick #cca784 | no change | **single photo**, fresh brick |
| zwe-kitchen-hut, zwe-homestead-round-hut (roof) | #9a8660:.60 #7d6c4c:.40 | #85765f | no change | **single photo**; between the two pack tones |
| all other looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- Township houses (the largest residential share): Commons gave no township-house photograph.
- Suburban bungalows and their tile roofs; rural homesteads; tobacco barns; farm compounds.
- The Avenues flats: one distant view only.
- Roof colours: one saturated aerial view.
- Every number here is a cell-grid reading; treat the brick shift as a pointer, not a measurement.
