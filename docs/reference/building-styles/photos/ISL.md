# Photo colour check: Iceland (isl-country 0.2.0), second attempt (26 Dec 2026, from 18:30 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with one shared `categoryinfo` call for all six
  countries of this batch (`any/api/cats_00.json`; "Corrugated iron houses in Iceland", "Houses in
  Akureyri" and "Apartment buildings in Reykjavík" do not exist). 5 generator calls: Houses in
  Iceland (50 files listed), Houses in Reykjavík (21), Streets in Reykjavík (50), Streets in
  Akureyri (50), Buildings in Reykjavík (50). 40 thumbnails (800 px). No refusal, no STOP.
- **25 accepted samples from 18 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`). 38 boxes tried at first; 9 rejected by
  the rule (windows, mixed light); 3 more dropped and 6 moved on inspection (boxes on windows or
  sky; a street photo with a strong blue cast, Colorful_streets). Second run 34 boxes, 26
  accepted; 1 dropped (a lime-green wall partly under a tree).
- Not sampled: 7 rural views with houses far off (Kjalarnes, Hvammstangi, Hofsós, Arngerðareyri,
  Grundarfjörður, Fishing house, Borg kept for its roof only), road and sign views (Mjódd, c30,
  Karastígur, 2014-07-31 05, August 2006), Akureyri streets with mixed light.
- Mix (40): 9 rural, 20 Reykjavík centre houses and streets, 6 Akureyri, 5 other Reykjavík.
  Most Reykjavík photos are of the old centre (Þingholt, Vesturbær); suburbs are nearly absent.

## By class (measured)
- **Corrugated-iron houses (8 photos, 9 samples)**: grey or white-painted cladding #adadb0,
  #b3b4b0, #9e9d9d, #b3b1ab (overcast or side light), #f0f0f0 (sun); dark red #51343e (cool
  light); yellow #e6d37f; dark grey #41494b; orange timber #a66744. By eye on 12 corrugated
  houses: white or light grey 6, red 3, yellow 2, dark 1.
- **Rendered concrete houses (6 photos, 7 samples)**: cream #e4c9ab, strong blue #3f679e (same
  row), ochre #ab8329, light grey #abb2b9, #d8d7d8, grey-beige #cec4c0 (villa), bare concrete
  #7d8483 (modern house), overcast white #aaaea2.
- **Roofs (7 photos measured, about 17 judged by eye)**: red #bd5971 (sunlit, pinkish), #945b5d,
  maroon #422c3a (Borg farm); dark green #4a615e; pale sage #acccc7 (sky-lit); mint #98e7bc;
  light grey #e2e8ec (sky-lit). By eye on about 17 roofs: red or maroon 6, green 4, grey 5,
  dark or black 2.
- **Shops (2 photos)**: white corrugated upper floor #f0f0f0 over grey render #abb2b9; a red
  corrugated grill bar with a sage-green roof.
- **Farm (2 photos, eye)**: white walls, red roofs (Hvammstangi, Kjalarnes); maroon roof at Borg.
- No apartment block, office or industrial building could be sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| isl-corrugated-timber-house, isl-corrugated-town-row, isl-corrugated-shop (wall) | #f2efe6:.25 #9c3a30:.15 #3f5f7f:.12 #e6cf8a:.12 #3f5a48:.10 #b8cbd6:.10 #d5d2c8:.10 #2b2b2b:.06 (house) | neutral grey or white #adadb0 #b3b4b0 #9e9d9d; dark red #51343e; yellow #e6d37f; dark grey #41494b | #f2efe6:.15 #b0b1af:.20 #9c3a30:.10 #6e3a40:.08 #3f5f7f:.10 #e6cf8a:.12 #3f5a48:.07 #d5d2c8:.08 #41494b:.10 | grey-painted iron in 4 of 8 measured houses; warm white under-seen; dark red and dark grey **one photo each** |
| isl-rendered-concrete-house, isl-radhus-concrete, isl-blokk-concrete (wall) | #f2efe6:.45 #e8dcc0:.20 #d5d2c8:.15 #e6cf8a:.08 #b8cbd6:.06 #c5d4b0:.06 | cream #e4c9ab, grey #abb2b9 #d8d7d8 #cec4c0, blue #3f679e, ochre #ab8329 | #f2efe6:.35 #e8dcc0:.15 #d5d2c8:.20 #e6cf8a:.08 #b8cbd6:.06 #c5d4b0:.04 #3f679e:.06 #c49a3a:.06 | greys common; strong blue and ochre fronts in the old centre, **one photo each**; centre-biased sample |
| shared roof palette (concrete, timber, corrugated houses, blokk, shop, workshop) | #9c3a30:.30 #6b6e70:.25 #2b2b2b:.20 #3f5a48:.10 #b8bcbd:.10 #3f5f7f:.05 | reds crimson to maroon #bd5971 #945b5d #422c3a; green 4 of 17 by eye | #9c3a30:.15 #a8505e:.10 #5a3038:.05 #6b6e70:.25 #2b2b2b:.15 #3f5a48:.15 #b8bcbd:.10 #3f5f7f:.05 | red roofs read less orange than #9c3a30 (3 photos); green share **eye judgement only** |
| isl-concrete-farmhouse (roof) | #9c3a30:.55 #3f5a48:.15 #6b6e70:.15 #2b2b2b:.15 | maroon #422c3a; red by eye on 2 farms | #9c3a30:.40 #5a3038:.15 #3f5a48:.15 #6b6e70:.15 #2b2b2b:.15 | **single measured photo** (Borg) |
| isl-flat-modern-house (wall) | #f2efe6:.50 #d5d2c8:.25 #a8a59c:.15 #4b4d50:.10 | bare board-marked concrete #7d8483 | #f2efe6:.45 #d5d2c8:.20 #a8a59c:.15 #7d8483:.10 #4b4d50:.10 | **single photo** |
| isl-steinad-house, isl-steinad-pair, isl-steinad-block (wall) | #8f8d86:.50 #a8a59c:.30 #c2bdb2:.20 | one villa #cec4c0, finish not certain | no change | not shown clearly |
| isl-dark-clad-house, isl-dark-radhus | #2b2b2b #3d3f41 #4b4d50 | dark grey iron #41494b | no change | consistent |
| apartments, offices, industrial, other farm looks | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Suburban Reykjavík (raðhús, blokk, flat-roofed houses of 1960-2000): almost no photos; the
  render proposal leans on the old centre, where colour is brightest.
- Steinað (stone-dash) finish: no clear example; its dark grey palette is untested.
- Several photos are overcast or side-lit: the greys of white-painted iron may be whiter in sun.
- Provenance: `provenance.csv` (40 rows).
