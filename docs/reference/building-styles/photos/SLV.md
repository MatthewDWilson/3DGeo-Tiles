# Photo colour check: El Salvador (slv-country 0.2.0), second attempt (26 Dec 2026, from 04:30 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in El Salvador (22 files), Streets in San
  Salvador (50; many are blurred phone shots of Colonia Santa Lucía), Streets in El Salvador (50).
  40 thumbnails (800 px). No refusal, no STOP.
- **21 samples from 13 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Rule as for Colombia
  (`bin/pickhex.py`); 8 boxes rejected by the rule, 16 dropped by eye (shade, sky, signs, a bush).
- Not sampled: blurred, backlit or flare-damaged phone shots of San Salvador colonias (9), traffic
  views (Calle 1, Calle 4), forest adobe hidden in trees, Linda Vista villa behind trees, rainbow
  dusk (Arco iris), San Ignacio and Ciudad Victoria (boxes in shade), Pepsi-painted shop (advert),
  a tower (PICT0019).
- Mix (40): 13 rural or village houses, 13 San Salvador streets and colonias, 14 town streets
  (Ataco, Cojutepeque, Zaragoza, San Antonio Pajonal, Perquín, Corinto, Ciudad Victoria).

## By class (measured)
- **Painted block houses, towns (6 photos)**: one estate row (PICT0023) of strong yellow #bf9c1b,
  orange #bb4701, deep red #550703, green #6d8f6d; ochre two-storey #8b6033; white with dark red
  bands #949292 (overcast); beige #a99080 with yellow plinth #a88647; pale green #7d8a60; blue
  #395976 with dark red plinth #3b2426 (Ataco). By eye on 14 town photos: white or cream 5, pastel
  (blue, green, pink) 5, strong colour 3, bare block 1; painted plinth band on 5.
- **Exposed brick (2 photos)**: #744b51 (column), #675244 (long wall, San Antonio Pajonal).
- **Bare block (2 photos)**: warm #c9bba4 (Nueva Granada remittance house), grey #9d9591 (Corinto).
- **Adobe (1 photo)**: bare earth #5b3217 (Salcoatitán, overcast); whitewashed adobe lilac-grey by
  eye on 2 more (boxes rejected).
- **Roofs**: clay tile #a98a7d, #676a76 (2 photos). Tile on 9 of 13 rural or village photos by eye;
  sheet (rusty, Salcoatitán; pale, La Ronda) by eye, boxes rejected.
- **Walls, colonias**: San Salvador perimeter wall painted blue #495b89 over white block #c9cfe7.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| slv-casa-ladrillo-visto (wall) | #a8583c:.45 #b86a48:.30 #8f4a36:.25 | brick #744b51 #675244 | #a8583c:.30 #8f4a36:.25 #70504a:.25 #b86a48:.20 | both brick samples browner and darker; **2 photos** |
| clay tile roofs: slv-casa-adobe-teja and sharers (de-pueblo, comercio-portal, condominio, rural-adobe, rural-bahareque) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | #a98a7d #676a76 | #8a5a44:.35 #b4603c:.25 #9a8478:.20 #6a6a70:.10 #a04a34:.10 | weathered tile greyer; **2 photos** |
| slv-casa-bloque-visto (wall) | #9a9892:.50 #8c8a85:.30 #a8a59e:.20 | #9d9591, warm #c9bba4 | #9a9892:.45 #8c8a85:.25 #a8a59e:.15 #c4b8a2:.15 | warm light block on remittance houses; **single photo** for the warm tone |
| slv-casa-mixto-pintada and sharers (wall) | 11 colours, #f2efe6:.20 ... #e08a3c:.06 #c8503c:.03 | strong yellow, orange, deep red, green on one estate; ochre #8b6033 | #e08a3c:.06 -> .07, #c8503c:.03 -> .05, add #8b6033:.03 (from #f2efe6 and #e8dcc0) | strong colours **rest on a single photo** plus 2 by eye |
| slv-casa-de-pueblo, slv-comercio-portal (wall) | #f2efe6:.22 #e0b04a:.20 ... #5d8fc4:.08 | blue #395976, pale green #7d8a60, beige #a99080 | #5d8fc4:.08 -> #4a6a90:.08 | Ataco blue darker; **single photo** |
| town looks (facade note) | none | painted plinth band on 5 town photos (dark red #3b2426, yellow #a88647); decorative red bands on 2 | note for the facade code: plinth band, and banded trim on corner houses | measured on **2 photos**, rest **eye judgement only** |
| slv-casa-rural-adobe (wall) | #b89a78:.40 #c8ad8a:.25 #f2efe6:.35 | bare earth #5b3217 | #b89a78:.35 #7a5a40:.10 #c8ad8a:.20 #f2efe6:.35 | **single photo**, overcast |
| residencial, apartments, towers, offices, industrial, galera | as current | none usable | no change | not settled |

## What the photos cannot settle
- San Salvador colonias and urbanizaciones: the photos are blurred or backlit; the main suburban
  palettes (slv-casa-de-urbanizacion, slv-casa-de-colonia) stay unchecked.
- Sheet roof colours: no accepted sample.
- The western Ruta de las Flores towns (Ataco, Salcoatitán) are muralled tourist towns.
- Provenance: `provenance.csv` (40 rows).
