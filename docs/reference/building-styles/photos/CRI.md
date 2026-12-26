# Photo colour check: Costa Rica (cri-country 0.2.0), second attempt (26 Dec 2026, from 04:30 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Costa Rica (30 files), Streets in San José,
  Costa Rica (48), Houses in San José, Costa Rica (19, mostly heritage Barrio Amón villas).
  40 thumbnails (800 px). No refusal, no STOP.
- **28 samples from 21 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`).
  Rule as for Colombia (`bin/pickhex.py`); 4 boxes rejected by the rule, 6 dropped by eye (shade
  under a porch, a bush, a tree, sky at the edge, purple colour cast on the Barrio Escalante photo).
- Not sampled: forest lodges and cabins hidden in vegetation (5), crowd and traffic views (6), a
  log house set, distant views, the heritage villa fronts with windows only.
- Mix (40): 12 houses in Heredia, Alajuela, Guanacaste and Montes de Oca (mostly older timber or
  adobe houses), 17 San José downtown streets, 4 Barrio Amón or Escalante villas, 7 rural or lodge.

## By class (measured)
- **Older houses, timber and adobe (9 photos, 11 wall samples)**: yellow or ochre boards #c3c794,
  #967142, yellow render #a59163; cream boards #b7baac (overcast); beige adobe render #988c69;
  red render #933c36; salmon #c47c6f; mint boards #839481; red-pink plinth #815343. By eye on the 12
  house photos: yellow or ochre 5, red or salmon 3, blue 2 (one strong royal blue, Barva), white 2.
- **Downtown shops (5 photos)**: terracotta render #8d5c4e, #6a4433, #b77f66 (3 photos); light blue
  #81a3ab; teal #416059. White and cream shopfronts common by eye but every box hit windows.
- **Midrise (3 photos)**: yellow #b39e77, #8a683a; cream #b6ae9d.
- **Roofs**: corrugated sheet on 10 of 12 house photos by eye. Painted red sheet #93555f, #956260,
  #ac6871 (3 photos, faded and pinker than the pack red); rusty #52403b; bare grey #b1b5b6; green
  #6b755d (overcast, Monteverde). Clay tile (2 photos) #887973, #7f7374.
- **Walls, other**: weathered grey block #9c9c87 (Turrialba), grey boundary wall #6a6864.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sheet roofs: cri-casa-bloque-zinc and every look that shares its roof (casa-prefabricada, dos-plantas, madera, adosadas, local-comercial, finca) | #a33a2e:.35 #9a9da0:.30 #7a3b32:.12 #b8bcbd:.10 #2f5a3a:.07 #3a4a5a:.06 | faded red #93555f #956260 #ac6871; rust #52403b; grey #b1b5b6; green #6b755d | #9c5a60:.25 #a33a2e:.10 #9a9da0:.25 #b8bcbd:.10 #7a3b32:.08 #5a4038:.08 #2f5a3a:.04 #6b755d:.04 #3a4a5a:.06 | all 3 red roofs are pinker and lighter than #a33a2e; rust seen; **green rests on a single overcast photo** |
| cri-casa-madera, cri-casa-barrio-antiguo (wall) | #f2efe6:.22 #a9c7dc:.16 #b9d4c0:.16 #e6c25a:.12 #edd9a0:.12 #d98a6a:.10 #8a6a4a:.12 | yellow-ochre #c3c794 #967142; red #933c36; mint #839481; strong blue on 1 | #f2efe6:.16 #c8b070:.14 #e6c25a:.10 #a9c7dc:.12 #b9d4c0:.10 #9a3c36:.10 #d98a6a:.08 #2a3a9a:.04 #8a6a4a:.10 #edd9a0:.06 | photographed old houses are darker and more saturated than the pastels; **strong blue rests on a single photo (eye judgement only, box failed)** |
| cri-casa-bloque-zinc, cri-casa-dos-plantas, adosadas, cri-local-comercial (wall) | 10 colours, #f2efe6:.24 ... #d98a6a:.06 | yellow #a59163, salmon #c47c6f, terracotta #8d5c4e #6a4433 #b77f66, teal #416059, light blue #81a3ab | #f2efe6:.20 #e8dcc0:.14 #edd9a0:.08 #f0c9a0:.08 #b9d4c0:.08 #a9c7dc:.08 #e6c25a:.06 #c47c6f:.06 #9a5c4a:.10 #9a9690:.06 #4f7a70:.06 | terracotta on 3 downtown shops (3 photos) is missing from the pack; teal **single photo** |
| clay tile roofs (cri-casa-urbanizacion, cri-casona-guanacasteca) | #b4603c:.05 / #b4603c:.30 #8a5a44:.30 | weathered #887973 #7f7374 | for casona: #8a5a44:.35 #887973:.35 #b4603c:.30 | **2 photos**; tile greyer than #b4603c |
| cri-edificio-centro (wall) | #e8dcc0:.30 #f2efe6:.25 #b5b2ab:.20 ... | yellow #b39e77 #8a683a, cream #b6ae9d | add #c0a070:.10 (from #f2efe6) | 3 photos, 2 of them yellow |
| cri-casa-zocalo, colonial plinth note | none | red-pink plinth #815343 (Alajuela), dark plinth (Jenaro) by eye | note for the facade code: dark plinth band | **1 measured photo** + 1 by eye |
| contemporary, condominio, towers, apartments, industrial, farm | as current | not photographed | no change | not settled |

## What the photos cannot settle
- Suburban urbanizaciones and condominios (the commonest new housing): no usable photo; the white
  and cream shares of cri-casa-urbanizacion cannot be checked.
- The sample leans to older timber and adobe houses in the Central Valley and to downtown San José.
- Caribbean (Limón) timber houses and Guanacaste farms: none.
- Absolute lightness: overcast skies on about half the photos; treat as relative evidence.
- Provenance: `provenance.csv` (40 rows).
