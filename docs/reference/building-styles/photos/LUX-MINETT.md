# Photo colour check: lux-minett 0.1.1 (Esch, Differdange, Dudelange, Pétange, Rumelange, Kayl), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the two shared `categoryinfo` calls (`../any/api/cats_*.json`; no
  "Houses in <town>" category exists). 6 generator calls: Buildings in Esch-sur-Alzette, Differdange,
  Dudelange, Rumelange, Pétange, Kayl. 40 thumbnails (960 px, the API's `thumburl`), all 200; no refusal,
  no STOP. `provenance.csv`; sheets `sheets/g0, g12, g24, g36.jpg` (index = order in `../bin/lux-minett_dl.txt`).
- Mix: 10 Esch (town houses, the Belval steelworks office, a 2010s block), 8 Differdange (incl. the
  colourful rue Émile Mark row, Niederkorn, Soleuvre), 8 Dudelange, 6 Rumelange, 4 Pétange and Rodange,
  4 Kayl and Tétange. Unusable: a dormer close-up, a pedestrian street, a church view.
- Readings: `../bin/boxf.py` boxes (linear-light, darkest 25% and brightest 10% of pixels dropped; via
  `bx.sh`). Many photos are sunny spring days; slate roofs then read blue from the sky. Lightness +-15%.

## Samples
- **Fronts** (eye count, 53 fronts in 40 photos): white or light grey 9, cream or pale yellow 9, yellow
  ochre or orange-yellow 8, **salmon, coral, pink or terracotta render 7**, **tan, khaki or brown render 5**,
  sandstone ashlar 5, **red brick 6**, oxblood-red render 2, pale blue 2.
- Salmon and coral render: #bb7960 trimmed, #bd7054 median (Niederkorn, 176 av. de la Liberté, sunlit);
  #c0a391 / #ce9880 (Differdange, 39 av. de la Liberté); #c19f8d (Kayl, rue de Tétange, sunlit pink);
  terracotta #a27051 / #a96f47 (Rodange, rue de Longwy).
- Tan and khaki render: #a28875 (Esch, rue St Antoine), #a08f88 (Esch, rue du Fossé, mauve-tan),
  #7c6d6b (Dudelange, Parkstrooss, half shade); chocolate brown #2b1e18 median (Niederkorn 223, shade).
- Oxblood render #963838 median (Differdange, rue É. Mark row). Pale blue #95a1b1 (Dudelange, rue M. Rodange).
- Ochre and sandstone: #bc9968 (Pétange, route de Luxembourg, sunlit), #d2b689 (Rumelange, rue du Houblon,
  sunlit sandstone), cream #d6cab6 (Rumelange, rue de l'Usine, sunlit), #b7a592 (Dudelange, Gaffelt, overcast).
- **Red brick**: #ca9277 trimmed / #be7952 median (Rumelange, rue des Martyrs, sunlit, mortar included);
  #a75d38 median (Rumelange, Grand-Rue); #653b22 median (Dudelange, Niddeschgaass patterned brick, shade).
  Pale stone or render dressings on every brick front. Both brick fronts in Esch are 1900-1930 town houses.
- **Roofs**: slate on every old roof (mansards common in Esch, Differdange, Kayl, Pétange). Sunny-day medians
  #565c6c (Rumelange 64, blue cast), #6d6f77 (Esch, rue St Antoine). One red-brown tile barn (Bettembourg).
- Old farm (Lamadelaine): dark grey-brown rubble and render #6b5e4f with sandstone surrounds (**single photo**).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| minett-workers-row-house, minett-semi-detached-pair, minett-colony-house (wall) | #e6dcc6:.33 #f1efe6:.24 #d2c0a0:.17 #e6d2a3:.12 #cecbc3:.09 #b8a38a:.05 | rendered rows: white 9, cream 9, ochre 8, salmon/coral 7, tan/khaki 5, oxblood 2, pale blue 2 of 42 | #e6dcc6:.20 #f1efe6:.17 #e6d2a3:.12 #cf9a80:.12 #d8bc84:.08 #a28875:.08 #cecbc3:.08 #d2c0a0:.06 #96403a:.05 #b9c6d8:.04 | the Minett rows are much more colourful than the palette: coral, tan and oxblood are missing; **eye count, 42 fronts; boxes** |
| minett-brick-house, -brick-row-house, -red-brick-flats, -brick-shop-house (wall) | #8e4a3c:.50 #9a5443:.25 #7a3f34:.25 | sunlit brick #be7952 (median), #a75d38; shaded #653b22 | #9a5443:.35 #a65d42:.25 #8e4a3c:.25 #7a3f34:.15 | sunlit brick reads more orange than #8e4a3c; **boxes, 4 brick photos** |
| minett-brick-* (share) | brick about .10-.18 of houses and rows | 6 of 53 fronts (.11) | no change | fits |
| minett-staff-house (wall) | #f1efe6:.30 #e6dcc6:.28 #d2c0a0:.16 #e6d2a3:.11 #cecbc3:.10 #b8a38a:.05 | mansarded villas: white (Rumelange), ochre (Pétange), salmon-pink (Kayl), cream (Tétange) | #f1efe6:.28 #e6dcc6:.22 #e6d2a3:.12 #d8bc84:.12 #cf9a80:.12 #d2c0a0:.09 #cecbc3:.05 | an ochre and a salmon; **eye count, 5 photos** |
| minett-dark-brick-residence (wall) | #55585c:.50 #4a4d52:.30 #6b6d70:.20 | one dark red-violet brick block (Dudelange, rue du Commerce) | no change | **single photo** |
| minett-brick-works-hall (wall) | #7a3f34:.40 #8e4a3c:.35 #6b4a40:.25 | Belval office and Tétange halls are rendered tan or pink, not brick | no change | no works hall in the photos |
| gutland-mansard-town-house, gutland-mansard-flats (as used here) | cream-led | Esch and Kayl mansard rows: cream, light grey, ochre, sandstone | see `../lux-national.md` | |
| slate roofs (all looks) | #3d424b-led | sunny medians #565c6c-#6d6f77 | see `../lux-national.md` | |

## What the photos cannot settle
- Flats from the 1960s on (74% of new dwellings in the canton): one 2010s block (Esch) and one in
  Dudelange only; the flat-roof residence looks stand.
- Industrial halls and the brick works hall: none photographed in these categories.
- Brick hex: sunlit brick plus pale mortar; the shares are firmer than the exact colours.
- Whether the coral and tan renders are as common across all Minett streets as in Differdange and Esch.
