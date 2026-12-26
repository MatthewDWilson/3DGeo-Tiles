# Photo colour check: chn-north-west 0.1.1 (Shaanxi, Gansu, Qinghai, Ningxia, Xinjiang), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Villages in Gansu/Ningxia/Shaanxi/Xinjiang", "Streets in Kashgar"
  are empty or missing). 6 generator calls: Kashgar Old City, Buildings in Turpan, Yaodong, Streets
  in Xining, Streets in Xi'an, Buildings in Xinjiang. 40 thumbnails (800 px), all 200; no refusal,
  no STOP. `provenance.csv`.
- Mix: 15 Kashgar old city (streets, close-ups, a drone view, a night view), 5 Turpan and Tuyoq oasis
  villages, 3 Turpan/Apandi, 5 Xinjiang towns (Beitun, the 181st Regiment farm town, Wuqia),
  4 loess cave dwellings (Gansu Ningxian, Shaanxi Yan'an; 1 old black-and-white), 4 Xining, 3 Xi'an.
  Unusable: 1 night view, 1 Turpan night, 1 B/W cave view, 3 close-ups of goods and people.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`), lit cells only. Strong desert sun:
  earth walls clip toward cream; lightness +-15%.

## Samples (cell-grid)
- **Earth and mud-brick walls**: Tuyoq (Turpan) sunlit adobe #e6c69a (cells #dcbc92-#f1d5aa),
  half-lit #b39572; Tuyoq village from above #bca591; Apandi (Turpan) earth #b8a07d; loess cave face
  (Gansu) #bfa281; Kashgar plastered mud wall half-lit #896b5e.
- **Kashgar old city** (renovated since 2010): pinkish-tan render and brick #b39c8a (lit) and
  #9b7a63 (shade, Back Street), buff brick #c2a08c, red-brown brick facade #845d49; drone view of flat
  roofs and walls #c0a798 (pinkish buff, **single photo**).
- **Xinjiang towns**: 181st Regiment walk-ups painted salmon #d8b797 (very even), pale yellow
  #e6dfb0 and light blue #b9dfe5 with bands, white tile #d2d7d7 (shop); Wuqia frontier houses cream
  #d6c2a1 with red steel roofs (eye). Beitun: brick and render under snow, not sampled.
- Stone-faced cave fronts (Yan'an) #866f54 (shaded). Xi'an village street: buff and yellow brick in
  shade. Xining: grey brick and timber old street (shade); towers beige and pink far off.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-adobe-courtyard-house (wall, added) | #b89a6a:.35 #a88858:.25 #c8a878:.25 #8a7060:.15 | sunlit adobe #e6c69a, half-lit #b39572, Kashgar pinkish #b39c8a-#c2a08c, Turpan #b8a07d | #c8a880:.30 #d8bc94:.20 #b89a6a:.20 #c0a090:.15 #a88858:.15 | oasis earth reads lighter and, in Kashgar, pinker than the draft; **cell-grid, 6 photos** |
| chn-adobe-courtyard-house (roof, added) | #a8987a:.50 #9a8a70:.30 #b8a888:.20 | Kashgar flat roofs pinkish buff #c0a798 | #b8a48c:.40 #a8987a:.30 #c4ac98:.30 | **single photo** (drone view, haze); direction only |
| chn-flat-roof-row (wall, added) | #d8d0b8:.35 #e0d8c8:.30 #c8b898:.20 #f0eee6:.15 | Kashgar rows: tan-pink render and buff brick; town rows salmon | #d8d0b8:.25 #e0d8c8:.20 #c8a890:.20 #c2a08c:.15 #d8b797:.10 #f0eee6:.10 | the draft is the north's grey-cream; Xinjiang rows are warmer; **cell-grid, 4 photos, two towns** |
| chn-walkup-slab-painted (wall) | #e8dcc0:.20 #d8c8a8:.20 #e4c8b8:.15 #e0c890:.10 #c8b898:.15 #d8d4cc:.10 #b8846a:.10 | salmon #d8b797, pale yellow, light blue bands | add #d8b797:.10 and #b8d8e0:.05 (take .05 from #d8c8a8 and #c8b898 each, .05 from #e8dcc0) | colourful farm-town blocks; **one town, 2 photos**: low weight |
| chn-earth-house, chn-earth-farm-store (wall) | country 0.3.0 | loess cave face #bfa281; Turpan earth #b8a07d | no change | within the current palette |
| brick houses, towers, shops, sheds | as country | nothing close up | no change | not covered |

## What the photos cannot settle
- Gansu, Ningxia, Qinghai and Shaanxi villages (brick and adobe courtyard houses): no listing held
  them; the Yaodong category shows cave fronts only.
- Roof colours outside Kashgar: flat roofs seen once from above; red steel roofs once (Wuqia).
- How much of the old Kashgar look survives the post-2010 rebuild (render tinted to imitate earth).
