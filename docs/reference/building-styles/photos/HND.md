# Photo colour check: Honduras (hnd-country 0.2.0), second attempt (26 Dec 2026, from 04:30 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Honduras (50 files), Streets in Tegucigalpa
  (50), Streets in Honduras (47). 40 thumbnails (800 px). No refusal, no STOP.
- **27 samples from 22 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Rule as for Colombia
  (`bin/pickhex.py`); 9 boxes rejected by the rule, 13 dropped by eye (shade, windows, a step,
  clipped white on Ojojona, sky-lit shaded white on Ojojona street 3).
- Not sampled: a heavily edited blue-cast alley (El Pedregal), a dark interior (Garifuna home), a
  painted-over collage (Roatán, The Bight), dusk (Duyure), distant or wooded views (HN049, HN078
  quaint casa and finca, Horse+Casa, Tipical houses north, La Flores), Yuscarán and Santa Bárbara
  (boxes failed), timber shack walls (CasaMadera).
- Mix (40): 13 rural houses (Copán, Lempira, Francisco Morazán), 9 colonial towns (Santa Lucía,
  Valle de Ángeles, Ojojona, Yuscarán, Copán Ruinas), 9 Tegucigalpa streets, 3 north coast and Bay
  Islands, 6 other towns.

## By class (measured)
- **Rural adobe and bahareque (2 photos)**: bare earth #72563b, #7b746f, unpainted. Old clay tile
  #7d715d. By eye 5 of 13 rural photos show bare earth walls, 4 whitewash, 2 timber.
- **Colonial and town houses, whitewash (6 photos)**: white #d1d0d5, #d9dad5, #e4f6fd (blue sky
  cast), #f8f4f1, #a4a5a5 (overcast); cream #fbf4e3, #786c51, #83765e. By eye on 9 colonial-town
  photos: white 7, ochre 1, salmon 1; red-brown plinth band on 3 (San Rafael, Copán Ruinas, Valle
  de Ángeles). Old clay tile #6f6553, #5b534c; new tile #b1896f. Salmon #a06050 (Santa Rita).
- **Tegucigalpa centre (6 photos, 8 samples)**: ochre and yellow #a57c3c, #896f48, #675127 (shaded
  side, colonial library), #c7ba93, #999270, light yellow #fdeb99; pale blue #7b98a6; green
  #3f7c6b; turquoise (La Leona) by eye, box rejected.
- **North coast and Bay Islands (2 photos)**: turquoise two-storey #5f8881 (Nacaome); pale green
  sheet roof #d6f3ce (Roatán); grey weathered boards #9c9799 (Armenia Bonito shack).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| clay tile roofs: hnd-casa-adobe-teja and sharers (colonial-centro, comercio-centro-antiguo, rural-adobe, rural-bahareque) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | old tile #7d715d #6f6553 #5b534c; new #b1896f | #8a5a44:.30 #6f6252:.30 #b4603c:.15 #a87e66:.15 #a04a34:.10 | 3 of 4 tile samples brown-grey; red-orange only on new tile |
| hnd-casa-rural-adobe, hnd-casa-rural-bahareque (wall) | #b89a78:.40 #c8ad8a:.25 #f2efe6:.35 / #b89a78:.50 #a88c6a:.30 #f2efe6:.20 | bare earth #72563b #7b746f; whitewash on 4 of 13 by eye | #b89a78:.25 #8a7058:.25 #c8ad8a:.10 #f2efe6:.40 / #b89a78:.30 #8a7058:.30 #a88c6a:.20 #f2efe6:.20 | unpainted earth darker than #b89a78; **2 measured photos** |
| hnd-casa-colonial-centro, hnd-comercio-centro-antiguo (wall) | #f2efe6:.22 #e0b04a:.20 #e8dcc0:.12 #c8503c:.10 #a9c7dc:.10 #d98a4a:.10 #9cc4a4:.08 #5d8fc4:.08 | towns: white 7 of 9; Tegucigalpa centre: ochre and yellow 6 of 8 samples, blue, green | #f2efe6:.32 #e8dcc0:.12 #e0b04a:.10 #a57c40:.10 #c8503c:.06 #a06050:.04 #a9c7dc:.08 #d98a4a:.06 #3f7c6b:.06 #5d8fc4:.06 | small colonial towns are whitewashed; Tegucigalpa ochres darker than #e0b04a |
| colonial looks (facade note) | none | red-brown plinth band on 3 photos (eye) | note for the facade code: plinth band | **eye judgement only** (plinth boxes failed) |
| hnd-casa-bloque-repellada and sharers (wall) | 11 colours, #f2efe6:.20 ... #4fa39a:.04 | turquoise #5f8881 #3f7c6b, pale blue #7b98a6, cream | no change | consistent |
| hnd-casa-madera-costa (roof via bloque-repellada) | #9a9da0:.45 #b8bcbd:.25 ... | pale green sheet #d6f3ce | no change; note pale green sheet | **single photo** |
| hnd-casa-rural-madera (wall) | #8a7a66:.50 #7a5a3c:.35 #9a9690:.15 | weathered grey boards #9c9799 | #8a7a66:.45 #7a5a3c:.30 #9a9690:.25 | **single photo** |
| residencial, apartments, towers, offices, industrial, galera | as current | none | no change | not settled |

## What the photos cannot settle
- San Pedro Sula, the north coast cities and Tegucigalpa colonias: almost no usable photos; block
  house colours in hnd-casa-bloque-repellada stay unchecked.
- Sheet roof colours: no accepted sample apart from Roatán.
- Garifuna and Bay Islands timber houses: one usable photo.
- Several rural photos are 1990s to 2000s snapshots; colour balance varies.
- Provenance: `provenance.csv` (40 rows).
