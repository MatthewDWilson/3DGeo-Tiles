# Photo colour check: Wellington (nzl-wellington 0.1.0), 26 Dec 2026

## What was fetched
- Wikimedia Commons only (`bin/wm.py`), no refusal. Categories checked in the two shared `cats`
  calls (`any/api/cats_05.json`, `cats_06.json`): "Houses in Wellington" 141 files; "Houses in
  Wellington City", "Mount Victoria", "Thorndon", "Kelburn", "Newtown", "Aro Valley", "Petone",
  "Island Bay", "Lower Hutt", "Upper Hutt", "Porirua" houses do not exist.
- 2 generator calls: Houses in Wellington (first 50 of 141), Streets in Wellington (first 50 of 34
  files plus subcats; 34 returned). "Houses in New Zealand" listing reused from `nzl-akl` (no new
  request; 1 photo used). 40 thumbnails (800 px).
- Mix (40): 9 photos of one Te Aro villa (Arthur Street; counted as one house), 15 other houses
  (cottages, villas, Arts and Crafts houses in Thorndon and Kelburn, Crofton Downs suburb), 1 Kelburn
  hillside view of about 20 houses, 1 Aro Valley roofscape, 1 corner shop, 13 street or other
  views with no measurable house (night, rain, a supermarket, bush). Skipped in selection: 1880s
  photographs, 1930s street scans.
- **19 samples from 14 of the 40 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; 11 boxes rejected by the rule,
  4 dropped by eye (roof box on trees, box on a window, roof box on sky, wall box on a roof).
  Many photos are overcast; sunlit corrugated red reads faded (#c78584).

## By class (measured or counted)
- **Timber cottages and villas (about 20 houses, Kelburn view counted once; counted by eye)**:
  white or cream 9 (off-white #bfc0bd, cream #a9a8a5 overcast, shaded white #818176); blue or
  blue-grey 4 (#46648c, sky-lit #75a0b2, dark grey-blue #434e53); grey 3 (#5b666b, roughcast);
  red 3 (#933c3a, modern red-orange #e16042); yellow or ochre 2; beige 1 (#7c7d78); green 1 (shop).
  Black 0.
- **Roofs (about 16 visible)**: red corrugated 5 (#c78584, #c3848b, dull #79516a; Kelburn by eye);
  terracotta tile 3 (#b88c7e; Bolton and Hobson Streets by eye); pale grey or white corrugated 4
  (#a4b6c2, #a4bbc7); mid or dark grey 3 (brown-grey #8b8987); rusted 1.
- **Arts and Crafts houses (3 photos)**: orange shingle (#5a3e30 in shade), dark shingle #524f4d,
  red brick; all with tile roofs.
- Apartments, offices, state flats, industrial, farm: no measurable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| villa, hillside-timber-house, timber-row-house (roof) | #797976:.22 #96928d:.20 #d1d1cf:.17 #f1f1f0:.15 #b2ada5:.13 #5a5f61:.13 (Porirua) | red corrugated 5 of 16 roofs in the inner suburbs | #797976:.19 #96928d:.17 #d1d1cf:.15 #f1f1f0:.13 #b2ada5:.11 #5a5f61:.10 #b0706c:.08 #8a3b2e:.07 | 3 sampled photos, 2 by **eye**; the Porirua product is one post-war suburb |
| hillside-timber-house (wall) | #f2efe6:.26 #e3dccb:.16 #cfd6da:.12 #9aa7a0:.10 #c9b38c:.06 #7f95a3:.06 #6b6e70:.10 #3d3f41:.09 #26282a:.05 | red 3/20, blue 4/20, black 0/20 | #f2efe6:.26 #e3dccb:.16 #cfd6da:.10 #9aa7a0:.08 #c9b38c:.06 #7f95a3:.08 #6b6e70:.10 #3d3f41:.06 #26282a:.02 #933c3a:.08 | shares **counted by eye**; red rests on **one sampled photo** (Holloway Rd) plus 2 by eye |
| weatherboard (roof) | Porirua palette | post-war suburb (Crofton Downs) grey-brown #8b8987 | no change | fits; 1 photo |
| brick-and-tile (roof, national) | #8a4a38:.35 #6a4a3e:.20 ... | terracotta tile #b88c7e on 3 older houses | no change | weathered tile is paler, but 3 photos only |
| other looks | as current | 0 to 1 photo each | no change | not settled |

## What the photos cannot settle
- The share of dark-clad and black modern houses: none was photographed.
- Post-war suburbs (Hutt Valley, Porirua, Johnsonville): 2 Crofton Downs photos only.
- Apartments, offices and towers: none measurable.
- Absolute lightness: most photos are overcast; Arthur Street (9 photos) is one house.
- Provenance: `provenance.csv` (40 rows).
