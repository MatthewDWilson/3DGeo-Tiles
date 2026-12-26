# Photo colour check: Oman (omn-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../omn/`): 40 photos from Houses in Oman, Streets in Muscat and others; 4 box
  samples from 4 photos plus 9 cell readings. White read as neutral grey in haze; cream #d4c1a5;
  beige #a59889 #aa9b7f; plastered mud #e7caa8; mountain rubble #ba9077.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Villages in Oman, Salalah,
  Sur, Oman, Nizwa, Sohar. No first-pass category or file
  reused. 40 thumbnails (800 px). No refusal, no STOP.
- Mix (40): 17 Sur and the Sharqiyah coast (town views, waterfront, Ja'alan, Al Ayjah, Ras al Hadd
  villages), 7 Nizwa, 4 Sohar, 5 villages (Al Raka, Al Batin, Khasab Mukhi, Jebel Akhdar, Bat), 1
  Salalah. Unused (about half): taxis, people, food, dhows, sunset, a mural, a black-and-white
  Sohar street, a backlit Sohar market, the Al Sogara cliff village (too dark), landscapes. The
  selection leaned on titles; many category members turned out to be people and boats.
- **14 readings from 12 photos, all cell-grid readings only** (`bin/cellsel.py`, linear-light
  cell means as in `bin/cells.py`, cell blocks checked on `sheets/g0..g36.jpg`). Kept:
  `sheets/accepted.txt`. Lightness +-15%; two photos in low sun.
- **Combined: 80 photos, 27 readings from 23 photos.**

## By class (measured; [2] = added by the second pass, all **cell-grid only**)
- **Sand-coloured render, towns and villages** [2]: Sur house rough render #bc947d (sun);
  Ja'alan #b4956a (low sun); Sur town #ab8f6e, sunlit end #c8a988; Al Raka #83634d (side light);
  Nizwa souq cream-pink #d2b8a1; Khasab beige #beb7aa. First pass: cream #d4c1a5, beige #a59889
  #aa9b7f.
- **White villas and towns** [2]: Al Ayjah #dfd6c9 (sun, warm white); Jebel Akhdar #b9b0a7
  (distance); Sur waterfront #908e88 (haze). First pass: #cccecf, #b5b6b8 #babcbd.
- **Mud and stone** [2]: Bat mud-plastered garden wall #c2a585 (sun); Khasab stone-and-mud
  houses #988a7a; Nizwa souq stone plinth #847054 (shade). First pass: #e7caa8, #ba9077.
- Visual only: the Sharqiyah coast towns (Sur, Ja'alan, Al Ayjah) mix white and sand-coloured
  houses about evenly; the interior villages (Al Raka, Al Batin) are mostly sand and beige.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| omn-single-floor-house, -older-courtyard-house, -town-attached-house, -older-balcony-block (wall) | #e4dccc:.37 #d8ceb8:.26 #ccc0a8:.21 #ece8e0:.11 #d6c2a4:.05 | first pass #d4c1a5 #a59889 #aa9b7f; **[2]** #bc947d #b4956a #ab8f6e #c8a988 #83634d #d2b8a1 #beb7aa | #e4dccc:.27 #d8ceb8:.20 #ccc0a8:.16 #ece8e0:.10 #d6c2a4:.12 #c8a888:.10 #bc947d:.05 | 6 of 7 pass-2 readings (6 photos) are warmer sand than any pack colour except #d6c2a4; **cell-grid only**, two in low sun |
| omn-mud-brick-house, -mud-brick-quarter-house, -mud-brick-farm-store (wall) | #b09468:.45 #9c8058:.28 #c0a478:.17 #dcc09c:.10 | first pass #e7caa8; **[2]** #c2a585 #988a7a | no change | both new readings sit inside the palette (#c0a478, #9c8058) |
| omn-white-villa, -modern-villa, -twin-villa, -row-villas, -flats-over-shops, -white-office-block, -white-tall-block (wall) | #f4f2ec:.50 #ece8dc:.30 #e4dcc8:.20 | **[2]** #dfd6c9 (sun); hazy readings neutral | no change | consistent with both passes |
| omn-cream-arched-villa, -complex-townhouse, -rendered-apartment-building, -shops-with-flats (wall) | #ece4cc:.40 #e4d8b8:.30 #f2eee2:.20 #d8c8a4:.10 | **[2]** Nizwa cream-pink #d2b8a1 | no change | single photo, soft light |
| omn-stone-trim-apartments, -stone-clad-office, -dark-modern-villa, workshop and farm looks | as current | nothing measurable | no change | not covered |

## What the photos cannot settle
- Muscat suburbs (most of the villa share) are not in this pass; the sand-coloured share may be a
  Sharqiyah and interior trait.
- Roofs: flat and not visible in any photo.
- Provenance: `provenance.csv` (40 rows).
