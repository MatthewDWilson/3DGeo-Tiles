# Photo colour check: Otago and Southland (nzl-otago-southland 0.1.0), 26 Dec 2026

## What was fetched
- Wikimedia Commons only (`bin/wm.py`), no refusal. Categories checked in the two shared `cats`
  calls (`any/api/cats_05.json`, `cats_06.json`): "Houses in Dunedin" 25 files, "Streets in Dunedin"
  11, "Buildings in Invercargill" 33, "Buildings in Oamaru" 5; "Houses in Otago", "Southland",
  "Invercargill", "Oamaru", "Queenstown", "Arrowtown", "Port Chalmers", "Mosgiel" do not exist.
- 4 generator calls: Houses in Dunedin (25), Streets in Dunedin (11), Buildings in Invercargill
  (first 50 of 33 files plus subcats), Buildings in Oamaru (5). "Houses in New Zealand" listing
  reused from `nzl-akl` (no new request; 2 photos used: Ophir, a Queenstown-area cottage).
  **39 thumbnails** (800 px); the region has too few suitable files for 40.
- Mix (39): 22 Dunedin and Port Chalmers houses (many heritage-listed), 4 Dunedin street views,
  7 Invercargill photos (shops, a barn, a shed, a wrecking yard), 4 Oamaru (stone town, shop,
  carriage house), 2 Central Otago houses. Skipped in selection: 1870s photographs, interiors,
  scanned book plates, a Marseilles-tile advertisement.
- **14 samples from 12 of the 39 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; 6 boxes rejected by the rule,
  12 dropped by eye (boxes on sky, window trim, foliage or shade).
- **Cell-grid readings only** (`bin/cells.py`): Dunedin House (Victorian brick villa), sunlit brick
  with mortar #b17563 #b5806f #bd8572 #c49681; Playfair Street (South Dunedin) brick bungalow, dark
  brick #82655a #937468 and terracotta tile roof #b38c75 #b68c75.

## By class (measured or counted)
- **Houses (24; counted by eye)**: red brick 6 (sampled #ac7958, shade #5f4131; cells above);
  weatherboard 6 (white, cream, beige, taupe; no dark); white or cream render or roughcast 5
  (#929aac, #7d8e9c, both sky-lit); ochre-rendered terraces 2 (#5f5243 in shade; yellow by eye);
  stone 3 (bluestone #7c7568, Port Chalmers; Ophir stone in shade); dark-clad modern 0.
- **Roofs (about 20)**: terracotta tile 7 (#a06347, sunlit #d69d8a, #af907d; cells #b38c75);
  grey or slate 7 (#7f7d7b, #647287, brown-grey #72675e); red corrugated 2 (eye); rusted 1.
- **Farm (Invercargill barn)**: red corrugated walls #5a4042 (shade), rusted roof #99868b.
- **Shops (Invercargill, Oamaru)**: rendered Victorian fronts, cream and white with green or red
  trim; Oamaru limestone, cream (eye only; boxes not taken).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| brick-and-tile, roughcast-bungalow (roof) | brick-and-tile #8a4a38:.35 #6a4a3e:.20 #65696a:.25 #4a4d50:.20; roughcast #8a4a38:.35 #6b6f72:.30 #3a3d40:.20 #4a5a48:.15 | terracotta tile 7 of 20 roofs, measured paler and more orange: #a06347 #af907d #d69d8a | brick-and-tile: #a0634a:.30 #8a4a38:.15 #6a4a3e:.15 #65696a:.22 #4a4d50:.18; roughcast: replace #8a4a38:.35 by #a0634a:.20 + #8a4a38:.15 | 3 sampled photos and 1 **cell-grid only** |
| brick-villa, victorian-brick-terrace (wall) | #8c4a36:.45 #7a3e30:.25 #a0604a:.20 #e3dccb:.10 | sunlit brick and mortar #ac7958, cells #b17563 #bd8572 | #a8705a:.30 #8c4a36:.30 #7a3e30:.20 #a0604a:.10 #e3dccb:.10 | 1 sampled photo, 1 **cell-grid only**; same lighter brick as the France check |
| victorian-brick-terrace (wall, extra) | brick and cream only | 2 of 2 terrace photos are ochre or yellow render | take #c8a060:.15 from #e3dccb (.30 to .15) | **eye judgement**; one shaded sample |
| schist-cottage, stone-farm-building | #8a8478:.35 #9a9488:.30 #6f6a60:.20 #a39a86:.15 | bluestone #7c7568 | no change | **single photo**; fits |
| weatherboard (roof), farm-shed | as current | red and grey corrugated; rusted | no change | fits; 1 to 2 photos |
| other looks | as current | 0 to 1 photo each | no change | not settled |

## What the photos cannot settle
- Southland: 7 Invercargill photos, none of an ordinary house; Gore, Queenstown and Central Otago
  towns are nearly absent.
- The share of dark-clad modern houses: none photographed.
- Apartments, offices, industrial: no measurable photo.
- Heritage bias: most Dunedin houses are listed buildings, so brick and tile may be over-represented.
- Provenance: `provenance.csv` (39 rows).
