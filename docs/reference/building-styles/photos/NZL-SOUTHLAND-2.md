# Photo colour check: Southland (nzl-otago-southland 0.3.0), second pass for a thin area (26 Dec 2026)

## What was fetched
- **First pass** (`../nzl-ots/`, the whole Otago-Southland pack): 39 photos, 14 readings from 12
  photos; Southland had **7 Invercargill photos, none of an ordinary house**.
- **Second pass** (this folder, Southland counted as one "country", Invercargill and Gore
  included): Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_09.json` to `cats_12.json`); **6 generator calls (the limit)**: Southland
  Region, Invercargill, Gore NZ, Bluff NZ, Winton NZ, Te Anau. Titles and sha1 checked against
  every `../nzl-*/provenance.csv`. **30 thumbnails** (800 px). Every request returned 200; no
  refusal, no STOP.
- **Wrong place, skipped:** "NZL-russell.JPG" in the Te Anau category shows Russell in Northland;
  not downloaded. Invercargill's own listing was mostly sub-categories and statues.
- Mix (30): 14 Te Anau (12 suburban street panoramas from one photographer, a town park, poplars),
  5 Gore (a Victorian brick restaurant, a lane, the guitar sculpture twice, a street), 4 Bluff
  (school, pilot station, aerial, rail), 3 Southland rural (a woolshed, hills, willows), 2 Lime
  Hills farmhouse (one a 1957 slide with a pink cast), 1 South Invercargill aerial (black and
  white), 1 dairy factory (black and white).
- **12 box readings from 6 photos** plus **cell-grid readings** on 2 brick walls
  (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in `sheets/b/`); 8 boxes dropped
  (brick texture, windows, shade). Sheets `sheets/g0`, `g12`, `g24`. Lightness +-10%.
- **Combined: 37 photos with Southland content (7 + 30); 12 box readings from 6 photos, plus 4
  cell readings from 2 photos.**

## By class (measured; [2] = added by the second pass; houses are all new for Southland)
- **Houses, Te Anau** [2] (about 9 houses in 4 street photos, **eye count**): walls brick 3,
  white or cream 3, grey 2, stained timber 1; roofs charcoal 3, blue 2, grey 2, pale green 1,
  red 1. Measured: cream weatherboard #e6e3db; orange-brown brick (**cell-grid only**) #ca8363
  #ba7658 (Govan Drive), #c68864 #c78661 (Bowen Street); charcoal roofs #656264 #5b5a5b; blue
  roofs #365e79 #506f94; grey-blue #73909f; pale green #adc6bc; red #8a4e46.
- **Dark-clad** [2]: one Te Anau cottage with mid-dark grey board walls #383a39 (front may be in
  shade); a Te Anau shop in dark-brown stained timber #514233. No black-clad house.
- **Brick** [2]: 3 of about 9 Te Anau houses, orange-brown (cells above); Gore, Victorian red
  brick restaurant #63291d (overcast). First pass (Dunedin): sunlit brick #ac7958, cells #b17563.
- **Other** [2]: a rendered store in grey #5d5e57 (overcast); Blackmount woolshed, weathered
  timber and rusty roof by eye (boxes rejected); Bluff aerial roofs mixed red, grey, green, blue
  and charcoal (eye, not counted).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| weatherboard (roof, national, used here) | #c4c7c7:.32 #828686:.30 #a2a2a2:.19 #65696a:.11 #af8777:.08 | **[2]** Te Anau roofs charcoal 3, blue 2, grey 2, green 1, red 1 of 9; charcoal #656264 #5b5a5b; blue #365e79 #506f94 | pack override: #c4c7c7:.20 #828686:.20 #65696a:.20 #4a6a88:.12 #a2a2a2:.10 #9fbcb2:.06 #8a4e46:.06 #af8777:.06 | **[2]** modern steel roofs: charcoal and blue are common; **eye count of one resort town**; 3 photos |
| brick-units, brick-and-tile (wall) | #8c4a36:.40 #b79a7a:.35 #a0604a:.25 / #8c4a36:.35 #a0604a:.20 #b79a7a:.25 #c9a77c:.20 | **[2]** orange-brown brick #ca8363 #c68864 on 2 of 3 brick houses | brick-units: #8c4a36:.30 #b79a7a:.25 #a0604a:.20 #c27f60:.25 | **[2]** later brick is oranger and lighter than #a0604a; **cell-grid readings only**, 2 photos |
| brick-villa (wall) | #a8705a:.15 #8c4a36:.38 #7a3e30:.22 #a0604a:.15 #e3dccb:.10 | first pass Dunedin; **[2]** Gore #63291d (commercial, overcast) | no change | **single photo**, not a house |
| black-vertical-cladding | #26282a:.45 #3d3f41:.35 #4a3f36:.20 | **[2]** 1 grey-board cottage #383a39, may be shade | no change | not settled |

## What the photos cannot settle
- **Dark-clad modern houses: still not settled** (one possible grey cottage). Brick houses are
  common in Te Anau (3 of 9), but colours rest on cell-grid readings.
- Invercargill and Gore suburbs: no street photo; Te Anau is a modern resort town and may not
  stand for Invercargill.
- Provenance: `provenance.csv` (30 rows).
