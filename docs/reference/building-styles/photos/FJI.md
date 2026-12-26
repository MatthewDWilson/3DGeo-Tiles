# Photo colour check: Fiji (fji-country 0.2.0), second attempt (26 Dec 2026, from 06:41 UTC by the workstation clock)

## What was fetched
- Wikimedia Commons only. Category names checked with two shared `categoryinfo` calls for the six
  Pacific countries (`any/api/cats_01.json`, `cats_02.json`; "Houses in Fiji", "Houses in Suva" and
  "Streets in Lautoka" do not exist). 6 generator calls: Buildings in Fiji (35 files listed),
  Streets in Suva (50), Buildings in Suva (50), Levuka (18), Lautoka (50), Villages in Fiji (4).
  40 thumbnails (800 px). No refusal, no STOP.
- **19 accepted samples from 17 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). First run 32 boxes; 8
  rejected by the rule (corrugation shadow, windows); 7 more dropped on inspection (boxes on sky,
  glass or shade: Ka_tini, Ka_va roof, Suva 08, 18, 22, Lautoka 30, Cumming St). Second run 21
  boxes, 19 accepted. Cell-grid readings (`bin/cells.py`) used where boxes failed: Ka_14, Kalima,
  General Store Levuka.
- Mix (40): 16 houses of one CC0 survey set (Buildings in Suva / Buildings in Fiji: "Ka 1..34",
  "S2 H..", an informal settlement in or near Suva), 1 bure, 1 aerial of a housing area, 2 village
  views, 1 resort-style house, 1 Levuka store, 12 Suva and 6 Lautoka town-centre streets.
- **Caution:** the survey set is phone photos with strong saturation; painted blues and yellows
  measure more saturated than the paint. Town photos are partly overcast. Lightness +-10%.
- Not sampled: the bure (thatch, backlit), village and aerial views (too small or hazy), street
  scenes where every facade was glass, signs or shade.

## By class (measured)
- **Corrugated-iron houses (14 survey photos)**: by count, unpainted or white-painted weathered
  iron 8, blue-painted 3, yellow 1, green-blue 1, mixed patchwork 1. Weathered iron #bbc0b9,
  #bdb6a5, #aab1ba, #bec5c7, #899593 (corrugation shade), #637479 (darker sheet), Ka_14 about
  #b5b5b7 (cells). Strong blue #184971, #174d91 (saturated photos); light blue #71bacd;
  green-blue #5b7876; yellow-ochre #fbd799 (cells #e9d093 to #f6d496). Rust appears as patches,
  not as whole walls.
- **Painted timber house (1 photo)**: mid green weatherboard #879c87, #90a298.
- **Roofs**: rusty iron #736466 (1 photo, Katolu); faded red iron awning #db949e (Levuka store);
  green-grey painted iron #96a29b (resort-style house, sky-lit). By eye on the survey set the roofs
  are mostly bare silver iron; on the aerial housing view (Fijian_Houses) about 6 in 10 roofs are
  white or silver, the rest red-maroon, turquoise or pale blue, and a few green (eye only).
- **Town shops and offices (3 photos)**: cream render #e7e0d3, #e3dcd2; grey-beige concrete
  #938a84 (overcast). Levuka store cream weatherboard about #dccdbf (cells). By eye, Suva and
  Lautoka also show strong turquoise, bright blue and red-orange facades on about 4 of 18 street
  photos (Suva 05, 08, 11; Lautoka 30).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| fji-corrugated-iron-house, fji-farm-iron-house (wall) | #b5b7b6:.30 #c9dbe6:.15 #cfe0c4:.15 #f2ead6:.15 #8a5a44:.13 #3f6b4c:.12 | weathered iron 8 of 14; strong blue 3; yellow 1; green-blue 1 | #b5b7b6:.35 #9ca5a8:.12 #2f5d9a:.15 #8cc0cf:.10 #7a9a90:.08 #f0d79a:.07 #f2ead6:.05 #8a5a44:.08 | blue is missing and common; rust-brown walls not seen; **one settlement only**; blue hex lightened from the saturated readings (eye judgement) |
| fji-corrugated-iron-house (roof) | #b5b7b6:.45 #8a5a44:.35 #9c3b32:.10 #3f6b4c:.10 | bare silver by eye; one rusty roof #736466 | #b5b7b6:.55 #7a6a66:.25 #9c3b32:.10 #3f6b4c:.10 | rust roof is greyer than #8a5a44; **single measured photo**, rest eye |
| block, timber and duplex looks sharing the 5-colour roof | #b5b7b6:.32 #9c3b32:.22 #3f6b4c:.18 #35629b:.10 #8a5a44:.18 | aerial: about 6 in 10 white or silver; red, turquoise, pale blue, a few green | #b5b7b6:.40 #9c3b32:.18 #3f6b4c:.12 #35629b:.08 #6fa8b8:.08 #8a5a44:.14 | **eye judgement only** (one hazy aerial) |
| fji-timber-house-on-piles, fji-timber-duplex-pair (wall) | ... #cfe0c4:.14 ... | mid green weatherboard #879c87 | move .06 from #cfe0c4 to #8fa48e | **single photo** |
| fji-town-shop-with-awning (wall) | #f2ead6:.30 #f4f1e8:.20 #c9dbe6:.15 #f0dd9a:.15 #cfe0c4:.10 #e9c9c0:.10 | cream #e7e0d3 #e3dcd2; strong turquoise or blue on 4 of 18 streets | #f2ead6:.30 #f4f1e8:.17 #c9dbe6:.10 #f0dd9a:.12 #cfe0c4:.08 #e9c9c0:.08 #3f86a8:.10 #c8503c:.05 | cream confirmed (2 samples); strong colours **eye judgement only** |
| fji-roadside-canteen (roof) | #b5b7b6:.50 #8a5a44:.50 | faded red iron #db949e (Levuka store) | no change | **single photo**, a town store, not a canteen |
| fji-rendered-concrete-office (wall) | #f4f1e8:.35 #f2ead6:.30 #d8d2bf:.20 #c9dbe6:.15 | grey-beige concrete #938a84 (overcast) | no change | **single photo** |
| apartments, public rental, industrial, other farm looks | as current | none measured | no change | not covered |

## What the photos cannot settle
- The house evidence is one informal settlement near Suva (one photographer); formal suburbs,
  Indo-Fijian cane-belt houses and villages outside Suva are not measured.
- Block houses, walk-up flats and public rental blocks: no photo usable.
- Roof shares rest on one hazy aerial view, by eye.
- Paint saturation: the survey photos are over-saturated; blue and yellow hexes are uncertain.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
