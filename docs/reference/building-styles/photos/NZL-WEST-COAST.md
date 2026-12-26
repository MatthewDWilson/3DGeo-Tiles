# Photo colour check: West Coast (nzl-west-coast 0.1.0), 26 Dec 2026

## What was fetched
- Wikimedia Commons only (`bin/wm.py`), no refusal. Categories checked in the two shared `cats`
  calls (`any/api/cats_05.json`, `cats_06.json`): "Buildings in Greymouth" 57 files, "Buildings
  in Hokitika" 25, "Buildings in Westport, New Zealand" 16; "Houses in Greymouth", "Westport",
  "Hokitika", "West Coast, New Zealand" and "Buildings in Reefton" do not exist.
- 3 generator calls: Buildings in Greymouth (first 50 of 57), Buildings in Hokitika (25), Buildings
  in Westport, New Zealand (16). Listings of "Houses in New Zealand" and "Corrugated iron buildings
  in New Zealand" reused from `nzl-akl` (no new request; 4 photos used: Blacks Point, Granity,
  Charleston, Inangahua; 1 mine shed). 40 thumbnails (800 px).
- Mix (40): 8 houses or lodgings (Hokitika, Granity, Charleston, Inangahua, Blacks Point), 2 railway
  signal boxes (timber), 15 shops, hotels and offices, 4 motels, 9 main-street views, 1 night
  restaurant view (not sampled), 1 mine shed. Skipped in selection: 1970s and 1980s scans of
  Greymouth businesses, 1870s photographs, flood photos.
- **14 samples from 13 of the 40 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; 6 boxes rejected by the rule,
  10 dropped by eye (most roof boxes fell on sky; some wall boxes on windows).

## By class (measured or counted)
- **Houses and lodgings (8; counted by eye)**: cream weatherboard 2 (#b1a68a; with navy gables
  #101414); white 1; pale blue 1; weathered unpainted timber 1 (#8d7b62, Granity); red corrugated
  iron walls 1 (#3c251c in shade, Charleston); dark aubergine or black cladding 1 (#130f15, Hokitika
  hostel); grey 1. Roofs: grey 4, green 1, blue-grey 1 (#aec3cf sky-lit), rusted 1.
- **Timber signal boxes (2)**: cream weatherboard #9b9488; red roof (eye).
- **Shops and hotels (19; counted by eye)**: white or cream render 7; beige or tan 3 (#675d4f
  motel); strong colours 5: red-orange render #fa9d63, teal #275f78, blue, bright green, a red big
  box; red brick 2 (#805142, motel #46342c); brown-grey timber 1 (#4a3d31). Roofs: red 5, grey 6
  (eye; roof boxes mostly hit sky).
- **Industrial (1)**: galvanised iron shed #8ca0bd (sky-lit).
- Apartments, offices, farm: no measurable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| rendered-shop (wall, national) | #f2efe6:.35 #e3dccb:.35 #c9b38c:.30 | strong colours on 5 of 19 fronts (orange-red, teal, blue, green) | #f2efe6:.30 #e3dccb:.28 #c9b38c:.22 #e0855a:.08 #4a8fc0:.06 #3f8a7a:.06 | 2 sampled (orange #fa9d63, teal #275f78), blue and green by **eye**; shares **counted by eye** |
| timber-shop (roof, West Coast) | #a19283:.25 #b3afa3:.20 #d5d2c8:.20 #817b6e:.19 #f1efea:.09 #5d605c:.07 | red on 5 of 11 older roofs | #a19283:.22 #b3afa3:.17 #d5d2c8:.17 #817b6e:.17 #f1efea:.07 #5d605c:.05 #8a3b2e:.15 | **eye judgement only** (red roof boxes fell on sky) |
| miners-cottage (wall) | #f2efe6:.35 #e3dccb:.25 #b9c9b4:.10 #c3d0d8:.08 #c9b38c:.08 #8a3b2e:.07 #3d3f41:.07 | weathered unpainted timber #8d7b62 | take #8d7b62:.08 from #f2efe6 (.35 to .27) | **single photo** (Granity) |
| corrugated-iron-house (wall) | ... #8a3b2e:.15 ... | red iron walls #3c251c (shade) | no change | **single photo**; fits |
| fibre-cement-house, weatherboard | as current | cream, white, pale blue, one black hostel | no change | fits; 8 photos in all |
| brick-shop, motel-block | as current | red brick #805142; tan motel #675d4f | no change | fits |

## What the photos cannot settle
- Houses: only 8 in 40 photos; Commons has no house category for any West Coast town.
- Roof colours: most roof boxes hit sky; the Franz Josef measurement behind the pack is better evidence
  for house roofs than these photos.
- Apartments, offices, farm buildings: no measurable photo; Reefton and Buller towns are absent.
- Provenance: `provenance.csv` (40 rows).
