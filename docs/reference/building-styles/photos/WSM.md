# Photo colour check: Samoa (wsm-country 0.2.0), second attempt (26 Dec 2026, from 06:41 UTC by the workstation clock)

## What was fetched
- Wikimedia Commons only. Category names checked with the two shared `categoryinfo` calls for the
  six Pacific countries (`any/api/cats_01.json`, `cats_02.json`; "Houses in Samoa" and "Streets in
  Apia" do not exist). 6 generator calls: Apia (50 files listed), Buildings in Samoa (50), Villages
  in Samoa (25), Buildings in Apia (27), Upolu (50), Savai'i (50). 40 thumbnails (800 px). No
  refusal, no STOP. 1904 plates, siapo designs, diagrams and waterfalls skipped at selection.
- **13 accepted samples from 10 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`). Boxes set from cell-grid readings (`bin/cells.py`);
  20 boxes, 6 rejected by the rule (louvres, windows, corrugation), 1 more dropped (a roof box that
  may hold sky). **Cell-grid readings only** for blue fale roofs (Lepea) and a blue-grey shop.
- Not sampled: a satellite image (Apia, Samoa.JPG, kept in provenance), landscapes and coast
  views, a dusk photo (Mystery Building), a tree-screened building, a backlit two-storey house.
- Values are the stored pixel values, without colour management; one bright green cafe measures
  darker than it looks on screen (#447230), so treat saturated paints as uncertain. Lightness +-10%.
- Mix (40): 18 houses, fale and villages (Upolu, Savai'i, Manono), 2 coast views, 20 Apia town
  buildings and streets.

## By class (measured)
- **Houses (eye count on 10 photos)**: walls white or cream 5, turquoise 1, green 1, yellow 1,
  red-brown 1, pale blue 1. Measured turquoise #6cadac, red-brown painted timber #ab6d57.
- **Fale and house roofs (eye count on 16 roofs)**: blue, turquoise or aqua 5, red 4, teal-green 3,
  silver 3, rust 2 (thatch 2 more). Measured teal-green iron #3f736a (Lelepa fale); dusty red
  #b78683 (Manono fale, sky-lit); pale aqua #bac5c8 (turquoise house); pale grey #bac6cd (Lepea
  house); rusty roof under overcast #696d6b; Lepea fale blue roofs about #84aab8 (cells only).
- **Town (5 photos)**: store white render #a0a4a8 (shade side) under a dusty red roof #aa7c77
  (Chan Mow); fire station red #954248; dusky rose render #805955 (offices near the hospital);
  cafe green #447230 and gable #79a68e (Dirco's). By eye also pink, cream and blue-grey timber
  fronts (Closed Shop about #7b878c, cells only).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wsm-open-fale (roof) | #9c3b32:.30 #b5b7b6:.25 #3f6b4c:.20 #35629b:.15 #8a5a44:.10 | blue 5, red 4, teal-green 3, silver 3, rust 2 | #a8605a:.20 #b5b7b6:.20 #3f736a:.20 #35629b:.10 #84aab8:.20 #8a5a44:.10 | pale blue fale roofs common; red is dustier (2 sky-lit samples); blue hex from **cell readings only** |
| shared 5-colour iron roof (timber house, fale palagi, duplex, flats, stores) | #b5b7b6:.34 #8a5a44:.20 #9c3b32:.20 #3f6b4c:.16 #35629b:.10 | pale aqua #bac5c8; teal by eye on 2 houses; dusty red | #b5b7b6:.30 #8a5a44:.14 #a8605a:.16 #3f736a:.16 #35629b:.08 #8fb8c0:.16 | **single measured photo** for aqua, rest **eye judgement** |
| wsm-timber-house-on-piles, wsm-block-fale-palagi, duplex, flats, village store (wall) | #f4f1e8:.18 #f2ead6:.16 #8fd0c4:.14 #f0dd7a:.13 #a9d08e:.12 #e8a9b0:.10 #7fb2d9:.10 #f2b27a:.07 | white 5 of 10; turquoise #6cadac; green #447230; red-brown #ab6d57 | #f4f1e8:.24 #f2ead6:.18 #78b8b2:.12 #f0dd7a:.10 #6a9a50:.08 #e8a9b0:.08 #7fb2d9:.10 #f2b27a:.04 #ab6d57:.06 | white under-weighted; turquoise and green stronger than the pastels (hexes set between reading and screen by **eye**) |
| wsm-town-shop-with-awning (wall) | #f1ede2:.30 #e3dccb:.20 #cfd8dc:.14 #e6cf9a:.12 #b9c7b0:.12 #e0b9a0:.12 | white #a0a4a8 (shade); red #954248; dusky rose #805955 | #f1ede2:.30 #e3dccb:.18 #cfd8dc:.12 #e6cf9a:.10 #b9c7b0:.10 #e0b9a0:.12 #9a4a4c:.08 | 3 photos; strong red missing |
| wsm-timber-veranda-shop (wall) | #f4f1e8:.45 #f2ead6:.30 #c9dbe6:.13 #cfe0c4:.12 | blue-grey timber #7b878c | no change | **single photo, cell reading only** |
| wsm-plantation-fale, wsm-staff-quarters-row (roof) | #b5b7b6:.40 #8a5a44:.45 #9c3b32:.15 | rusty #696d6b (overcast) | no change | **single photo** |
| offices, guesthouse, industrial, farm looks | as current | offices not ordinary (domes, colonnades) | no change | not covered |

## What the photos cannot settle
- Ordinary village fale palagi (closed block houses) in close view: few; most village photos show
  open fale or are distant.
- Paint saturation: no colour management; greens and turquoises uncertain.
- Shares rest on eye counts over 10 house walls and 16 roofs.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
