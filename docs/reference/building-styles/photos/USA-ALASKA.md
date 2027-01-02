# Photo colour check: usa-alaska 0.1.1, regional pass, batch B (30 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (30 Dec, cached in `api/`): Houses in Alaska; Houses in Anchorage,
  Alaska; Buildings in Anchorage, Alaska; Houses in Juneau, Alaska; Houses in Ketchikan, Alaska; Houses in Sitka,
  Alaska. Names checked in one shared call (`../usa-any/api/cats_04.json`); "Houses in Fairbanks, Alaska" does not
  exist. The Sitka category holds only pre-1920 or National Park Service archive photos: none taken.
- 40 thumbnails, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg` ([n] = list order in
  `../bin/usa-alaska_dl.txt`).
- Unusable: [0] winter fog, [2] [8] [13] [23] [34] [36] [37] [38] distant views, [14] aerial, [16] far, [17] a plaza,
  [25] far. [12] Eagle River apartments and [15] a downtown alley counted apart. About 26 photos, 31 houses.
- **Bias:** Anchorage is thin (the Anchorage "Houses" category is mostly historic or scenic), so Southeast Alaska's
  old painted towns (Juneau, Ketchikan, Cordova, Seward) weigh heavily. Overcast light in most; lightness +-20%.

## Samples (box readings)
- Painted siding: navy [31] Juneau #444960, blue-grey [9] Anchorage #587c92 (overcast), grey-blue [35] Juneau
  #98aaba, light blue in shade [32] #5e6979, **yellow [22] Cordova #f3c448** (sun), red [18] harbour shed #fb7065
  (sun, saturated). Grey-green T1-11 [4] Anchorage #a2a69a; brown-stained plywood [1] #765242.
- Roofs: pinkish-grey metal [4] #e2d3cb (sun); dark teal metal [9] #49616f.

## Eye counts (31 houses)
- Walls: blue, light blue, navy or blue-grey 9 (.29), brown or tan stained wood 8 (.26), yellow 3, white or
  cream 3, green or grey-green 3, grey 1, log 1, red 1, purple 1, charcoal 1 ([26] Fairbanks).
- Roofs (22 readable): dark grey 5, mid or light grey 6, brown 4, **red 3** (Juneau metal), **green 3** (metal).
  About 10 of 22 are metal (standing seam or corrugated). All pitched; [27] an A-frame.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sided-two-storey, sided-ranch, sided-townhouse-row, sided-duplex, sided-twin-home, sided-walk-up, ak-fourplex (AK wall override) | 7b6a58:.20 8a8f86:.18 6f7f8a:.14 5f7060:.12 c9b99a:.12 5a4a3a:.08 e9e4d8:.08 7d3a30:.05 3a3d40:.03 | blue .29, brown .26, yellow .10, white .10, green .10 | 6f7f8a:.18 7b6a58:.16 e9e4d8:.10 9fb0c4:.10 8a8f86:.10 d9b04a:.08 3f4660:.06 5f7060:.06 c9b99a:.06 5a4a3a:.04 7d3a30:.04 3a3d40:.02 | blues and a yellow added; grey-green cut; **eye count, 31 houses, Southeast-heavy** |
| AK roof override (same looks) | 4a4a4a:.30 6b5a4a:.18 2e2e2e:.14 4a5a4c:.12 7a2e28:.10 3f5a7a:.08 8a8f93:.08 | dark .23, grey .27, brown .18, green .14, red .14 | 4a4a4a:.22 8a8f93:.18 6b5a4a:.16 4a5a4c:.14 7a2e28:.14 2e2e2e:.08 3f5a7a:.04 b4b2ae:.04 | lighter greys, more red and green metal; **eye count, 22 roofs** |
| ak-split-entry-house, ak-panel-sided-townhouse, ak-shed-roof-house (wall) | 7b6a58:.30 5a4a3a:.20 8a8f86:.18 6f7f8a:.12 5f7060:.12 c9b99a:.08 | Anchorage [1] brown stain, [4] grey-green T1-11, [3] beige and grey frosted houses | no change | fits; **3 photos** |
| ak-log-house, ak-log-roadhouse, ak-log-outbuilding | 9a6a3a-led logs | [28] Fairbanks cabin: weathered brown logs, grey metal roof | no change | **single photo** |
| mobile-home (national; .12 here) | f2f0ea:.37 ... | none | no change | not checked |
| ak-panel-sided-walk-up, ak-block-apartment | wood and block | [12] Eagle River: grey, white and charcoal panels | no change | **single photo**; fits intl-rainscreen better |

## What the photos cannot settle
- Anchorage, Mat-Su and Fairbanks suburbs, where most Alaskans live: about 5 photos. The blue and yellow shares come
  mostly from Juneau, Cordova and Seward; an Anchorage-only copy would lean browner and greyer.
- Rural villages (Barrow [19] [21]: weathered wood, green metal) are two photos.
