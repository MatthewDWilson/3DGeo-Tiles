# Photo colour check: Canterbury (nzl-canterbury 0.2.0), 26 Dec 2026

## What was fetched
- Wikimedia Commons only (`bin/wm.py`), no refusal. Categories checked in the two shared `cats`
  calls (`any/api/cats_05.json`, `cats_06.json`): "Houses in Christchurch" 56 files, "Streets in
  Christchurch" 63, "Houses in Akaroa" 23, "Buildings in Timaru" 19; "Houses in Canterbury, New
  Zealand", "Timaru", "Lyttelton", "Kaiapoi", "Rangiora" houses do not exist.
- 4 generator calls: Houses in Christchurch (first 50 of 56), Streets in Christchurch (first 50 of
  63), Houses in Akaroa (23), Buildings in Timaru (19). "Houses in New Zealand" listing reused from
  `nzl-akl` (no new request; 1 photo used, Cheviot). 40 thumbnails (800 px).
- Mix (40): 21 houses (villas and cottages, 3 modern), 15 street views in St Albans, Richmond,
  Dallington and New Brighton (houses mostly hidden behind fences and trees), 1 bach (Timaru), 1
  Akaroa cottage, 1 foggy Timaru street, 1 mall. Skipped in selection: 1850s to 1890s photographs,
  earthquake-damage photos, a 1913 tram scan.
- **16 samples from 13 of the 40 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; 8 boxes rejected by the rule,
  8 dropped by eye (boxes on sky, grass, shade or bush).

## By class (measured or counted)
- **Timber villas and cottages (16 houses; counted by eye)**: white or off-white 9 (shaded white
  #7c97a9), cream 3, pale grey or lilac 2, pink 1 (#645c61 overcast), taupe 1 (#777277). Dark: 1
  (a dark cottage with teal trim, Barbadoes Street).
- **Modern houses (4 photos)**: black cladding #101a26 (Desmond Street); white render #8a95a0
  (shade) with cedar boards #2f211f and charcoal roof #3d4052; off-white render #e4e0d1 (townhouse);
  cream render with red tile roof (Aidanfield, by eye).
- **Roofs (17 visible)**: red 5 (#9a757d, #91535b; 3 by eye); green 3 (#91ae92, #a4b3ae sunlit;
  1 by eye); charcoal 4 (#31394a, #3d4052, dark blue-grey #637fa9 sky-lit; 1 by eye); grey or galv
  4 (#aeb3b7, #4d4f56; 2 by eye); blue-grey 1 (Akaroa, eye).
- **Brick houses: none photographed**, although the pack (from a BRANZ survey) gives brick about
  half of the houses. Commons' Christchurch house photos are heritage-listed timber houses.
- Apartments, shops, offices, industrial, farm: no measurable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| villa (roof, national) | #c4c7c7:.25 #828686:.25 #a2a2a2:.15 #65696a:.15 #8a3b2e:.20 | green corrugated 3 of 17, none in palette | #c4c7c7:.20 #828686:.25 #a2a2a2:.08 #65696a:.15 #8a3b2e:.20 #8fa896:.12 | 2 sampled photos (Timaru bach, Cheviot), 1 by **eye**; sunlit green, so lightness uncertain |
| weatherboard (wall, national) | #f2efe6:.30 #e3dccb:.19 #cfd6da:.12 #9aa7a0:.12 #6b6e70:.12 #3d3f41:.10 #26282a:.05 | white 9/16, cream 3/16, sage 0/16, dark 1/16 | #f2efe6:.34 #e3dccb:.22 #cfd6da:.12 #9aa7a0:.06 #6b6e70:.10 #3d3f41:.08 #26282a:.05 #d8c3c0:.03 | shares **counted by eye**; pink on a **single photo**; heritage bias |
| black-vertical-cladding | #26282a:.45 #3d3f41:.35 #4a3f36:.20 | #101a26 (shade, overcast) | no change | **single photo**; fits |
| brick-and-tile, brick-and-longrun, brick-units | as current | not photographed | no change | not settled |
| other looks | as current | 0 to 1 photo each | no change | not settled |

## What the photos cannot settle
- Brick and post-war houses: the BRANZ survey behind the pack is stronger evidence than these photos.
- The share of dark-clad houses: 2 modern dark houses in 40 photos; street views hide houses.
- Apartments, shops, offices, industrial and farm looks: no measurable photo.
- Absolute lightness: many street photos are low autumn sun; Timaru photo is fog.
- Provenance: `provenance.csv` (40 rows).
