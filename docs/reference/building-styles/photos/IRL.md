# Photo colour check: Ireland (irl-country 0.2.0), second attempt (26 Dec 2026, from 00:45 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Ireland (50 files), Houses in
  Dublin (50), Terraced houses in Ireland (50), Apartment buildings in Ireland (11), Bungalows in
  Ireland (1), Shopfronts in Ireland (22, mostly sign close-ups). 40 thumbnails (800 px) downloaded.
  No refusal, no STOP. Provenance: `provenance.csv` (40 rows). Archive prints, interiors, castles,
  videos and sign close-ups excluded at selection; "Houses in Ireland" also holds a few Northern
  Ireland photos (Aughnacloy, not selected).
- **48 samples from 30 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule `bin/pickhex.py` (uniform sub-cells, else
  plain mean with spread <= 0.20); two passes; 10 boxes rejected by the rule, 8 dropped by eye
  (sky, shade, green cast, tiny distant house).
- Not sampled: night photo (Cypress Downs), sepia-toned photo (Cork, Phoenix Street), and photos
  where the house is too small or hidden (Darrynane, Clonglash, Cruit Upper, Maas, Keadew, stone
  ruin, Tullamore flats behind trees).
- Mix (40): 13 rural houses and cottages (Donegal, Kerry, Mayo, Cork), 14 town and village
  terraces (Dingle, Eyeries, Cobh, Tralee, Cootehill, Ballinalack, Cashel), 9 Dublin houses and
  terraces, 2 apartment groups, 2 shop rows. Mostly overcast light: whites read grey-blue.

## By class (measured)
- **Rural houses and bungalows (9 photos, 11 samples)**: white render sunlit #f6f7f7; overcast
  #cbd2d5, #a3afae, #848d85, #81857e; grey-beige #94948d; yellow bungalow #aea15f (one photo).
  Roofs: slate #79787a, light weathered slate #c8c4d4, thatch weathered grey #7d8388 (one photo).
- **Estate and suburban houses (4 photos)**: cream render #e9e2c5, white upper #91908c; brown brick
  #4f3d34 (Abby Well); roofs grey tile #7f858f, #6b6e71, brown concrete tile #53463e (one photo).
- **Painted town terraces (8 photos, 14 samples)**: yellow #e0cf8c, #ebd198, #b5a78f; ochre
  #c09e7f, #c7a285; blue #7da2c9, #8ea1b6, dark blue #444a60; mint #aad1c8; dull red #856361;
  tan #7e7366; cream #a89a66, #969888 (overcast); white #bfc7d1, #bbcac5, #cbd2d5; beige #8c877e.
  Roughly half the terrace frontages are a strong colour, half white or cream (count by eye).
  Roofs slate #686e7d, #515e69, #9d9089, #816d74, #31383b.
- **Red-brick houses and terraces, Dublin (6 photos, 8 samples)**: sunlit red #6e2914 (deep),
  #c18e78, #cc9683, orange #f2a470 (Castleknock); shaded #5b3939; roofs slate #9fa0a5.
- **Georgian brick (2 photos, 3 samples)**: dull brown-red #7f6868, #796562, #796662 (overcast).
- **Shops (3 photos)**: brick #9c6858; mint render shop row #aad1c8; cream not measured.
- **Apartments (2 photos)**: orange-brown brick #9d7b5d (yellow cast); white render terrace block
  #cbd2d5 with slate-grey roof #686e7d.
- No industrial or farm-building photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| all render looks with `#4a4f57/#3d3f43/#6b4a3a` roofs (bungalow, two-storey, dormer, semi-d, brick-front, pebbledash) | #4a4f57:.45 #3d3f43:.35 #6b4a3a:.20 | slate and tile #686e7d #6b6e71 #79787a #7f858f #515e69; one brown tile #53463e | #5a6066:.35 #4a4f57:.25 #7d838c:.20 #55473f:.20 | 11 of 12 roof samples lighter than #3d3f43; brown tile darker than #6b4a3a (**brown rests on a single photo**) |
| slate-only roofs (farmhouse, terraces, georgian, shops) | #4a4f57:.60 #3d3f43:.40 | slate #686e7d #79787a #9fa0a5 #816d74 #9d9089 | #5a6066:.45 #4a4f57:.30 #7d838c:.25 | measured slate lighter; purple-brown slate on 2 photos |
| irl-town-terrace-painted, irl-main-street-shop (wall) | #f2efe6:.25 #ead9a0:.15 #e8dcc0:.15 #a8c0cf:.10 #d9a888:.10 #b8cdb0:.10 #c9c6bd:.10 #d98a7a:.05 | yellow, ochre, blue, mint, dull red, dark blue; about half strong colour | #f2efe6:.20 #e8dcc0:.10 #e4cf8e:.14 #c7a285:.08 #8ea6c4:.12 #aad1c8:.08 #b8cdb0:.05 #c9c6bd:.08 #8a5f5c:.07 #4a5068:.04 #d98a7a:.04 | colours stronger and more frequent than the pack's pastels (8 photos); shop keeps its #7a2a26:.05 by taking it from #f2efe6 |
| irl-redbrick-terrace, irl-semi-d-brick-front, irl-brick-front-detached (wall) | #9c4a36:.45-.55 #a8553c:.25 #8a4a3a:.20 (#c9a86a:.10) | sunlit #c18e78 #cc9683 #9c6858; deep #6e2914; orange #f2a470; brown #4f3d34 | #9c4a36:.30 #b57a62:.25 #7a3a2a:.20 #a8553c:.10 #5a4438:.10 #c9a86a:.05 | Dublin brick ranges from orange to deep red and brown; brown estate brick **rests on a single photo** |
| irl-georgian-townhouse (wall) | #9c5a44:.40 #8a4a3a:.30 #a8704e:.30 | dull brown-red #7f6868 #796562 #796662 | #7c6563:.35 #8a4a3a:.30 #9c5a44:.35 | 3 samples, 2 photos, all overcast: greyer than the pack |
| irl-bungalow-render, irl-two-storey-render, irl-dormer-bungalow (wall) | #f2efe6:.35 #e8dcc0:.25 #e6e3da:.15 #d9c9a8:.10 #c9c6bd:.10 #ead9a0:.05 | mostly white; overcast grey-whites; one yellow bungalow | #f2efe6:.40 #e6e3da:.20 #e8dcc0:.15 #d9c9a8:.08 #c9c6bd:.10 #e0cf8c:.07 | white more common than cream on rural photos; yellow **rests on a single photo** (plus village yellows) |
| irl-farm-cottage (roof) | #4a4f57:.60 #7a3b2a:.35 #8a7a5a:.05 | weathered thatch grey #7d8388 | #4a4f57:.60 #7a3b2a:.35 #7d7f80:.05 | thatch reads grey, not brown (**single photo**) |
| pebbledash, apartments, offices, farm buildings | as current | grey-beige render #94948d #8c877e; 2 apartment photos | no change | consistent with the pack or too few photos |

## What the photos cannot settle
- White and cream render: lightness and warmth are dominated by overcast light; the cream versus
  white split rests on eye counts, not samples.
- Pebbledash versus smooth render: not separable at 800 px.
- Apartments, offices, retail sheds, industrial and farm sheds: 0 to 2 photos each.
- Regional balance: west and south coasts and Dublin well covered; the midlands and the north-west
  border counties are thin; Cork city has only a sepia photo.
