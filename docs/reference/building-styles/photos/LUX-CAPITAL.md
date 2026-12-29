# Photo colour check: lux-capital 0.1.1 (Luxembourg City and its canton), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in two shared `categoryinfo` calls (`../any/api/cats_*.json`;
  "Houses in Luxembourg City", "Houses in <quarter>" and most "Buildings in <quarter>" do not exist).
  6 generator calls: Bonnevoie, Buildings in Limpertsberg, Buildings in Hollerich, Pfaffenthal, Gasperich,
  Buildings in Bertrange. 40 thumbnails (960 px, the `thumburl` the API returns), all 200; no refusal, no STOP.
  `provenance.csv`; sheets `sheets/g0, g12, g24, g36.jpg` (index = list order in `../bin/lux-capital_dl.txt`).
- Mix: 16 Limpertsberg town houses and villas, 13 Hollerich and Gare rows (route d'Esch, rue de la Semois,
  rue des Jardiniers) plus one office park, 4 Bonnevoie (2 aerial), 3 Pfaffenthal valley views, 3 Bertrange
  (village centre, farm, a 2010s residence). Unusable: Gasperich allotments, one shaded Pfaffenthal view.
  Kirchberg not sampled (no ordinary category); the office park and Bvd Pierre-Dupong are the only offices.
- Readings: `../bin/boxf.py` boxes (linear-light mean after dropping the darkest 25% and brightest 10% of
  pixels; via `bx.sh`) and `cellsel.py` cells. About half the fronts are overcast; lightness +-15%.

## Samples
- **Render and stone fronts** (eye count, 33 fronts): white or off-white 8, cream or pale yellow 5, yellow
  ochre render 4, yellow sandstone ashlar 5, light grey or grey-beige pebble-dash 5, salmon, terracotta or
  pink 3, beige-tan 1, lilac-grey 1, anthracite-painted 1 (route d'Esch "black house").
- Sunlit ochre render #e0b97e (bvd de la Foire villa, box median), trimmed #ccb08a; cream #e0dbc5 (rue de
  Bonnevoie, box); white #ccc7b2 (Bertrange, sunlit, box); grey-beige pebble-dash #97918a-#a09c99 (rue Zinnen,
  rue des Cerisiers, overcast boxes); pale pink #c2b1a3 (Côte d'Eich, box); salmon-terracotta #9a705c (Café
  Bouneweger Stuff, half shade, box), #977568 (rue Léandre-Lacroix, shade); apricot #c8ad86 (Bertrange 2010s).
- **Sandstone fronts** (Luxembourg yellow sandstone): #b7a37d (rue des Glacis 7A, box), #a09469 (rue des
  Girondins, overcast), #877d61 (avenue Victor Hugo, shade): yellow-olive, not grey-beige.
- **Slate roofs** (mansards and gables, 20 readable): all grey slate or zinc; no tile roof except one red-brown
  2010s residence roof edge (Bertrange). Street readings vary with angle: steep mansards reflecting sky
  #85888b-#a1a5ac (rue des Glacis 37, bvd de la Foire, route d'Esch 62; boxes), a sunlit gable #4b504d
  (Bertrange centre, box). Aerial Bonnevoie and route de Thionville means #545147-#6a645b (roofs, streets and
  trees mixed; **not usable as a roof hex**).
- Window surrounds: yellow sandstone or render picked out in ochre on most older fronts (not a palette field).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| capital-quarter-terrace-house, capital-three-storey-town-house, capital-town-apartment-house (wall) | #e6dcc6:.30 #f1efe6:.25 #d2c0a0:.15 #e6d2a3:.10 #cecbc3:.10 #c9a877:.10 | white 8, cream 5, ochre 4, sandstone 5, grey 5, salmon/pink 3 of 33 | #f1efe6:.20 #e6dcc6:.17 #e6d2a3:.15 #d8bc84:.12 #cecbc3:.12 #c9a877:.10 #d9a58e:.07 #d2c0a0:.07 | a stronger yellow ochre and a salmon; less buff; **eye count, 33 fronts**; salmon hex by eye (only shaded boxes) |
| capital-quarter-terrace-house etc. (roof, measured aerial palette) | #92929b:.287 #adafb4:.287 #c7cbd1:.238 #777885:.148 #262530:.04 | street mansards #85888b-#a1a5ac; sunlit gable #4b504d | no change | consistent with the street readings of steep slate; **boxes, 6 roofs** |
| capital-stone-front-town-house (wall) | #c9a877:.40 #cdbf9f:.35 #b5a98f:.25 | yellow-olive sandstone #b7a37d, #a09469, #877d61 | #c9a877:.40 #b8a37c:.30 #cdbf9f:.20 #a09469:.10 | sandstone is yellower and a little darker than #b5a98f; **boxes, 4 fronts** |
| capital-villa (wall) | #f1efe6:.32 #e6dcc6:.25 #d2c0a0:.13 #cecbc3:.12 #e6d2a3:.10 #b8a38a:.08 | villas: white 3, ochre 1, salmon 1, pink 1, beige 1 | #f1efe6:.30 #e6dcc6:.20 #e6d2a3:.12 #d8bc84:.10 #cecbc3:.10 #e0c2b4:.08 #d2c0a0:.10 | an ochre and a pale pink; **eye count, 7 villas** |
| capital-villa (roof) | #3d424b:.45 #33363b:.30 #5a5f66:.15 #7d858c:.10 | grey slate, mansard and pavilion roofs | no change here; see `../lux-national.md` on the slate hexes | |
| capital-stone-clad-office, capital-stone-clad-tower (wall) | #d9d4c7:.60 #eeeeea:.20 #c9c2b0:.20 | Hollerich office park cream-beige #c7baad; Bvd Pierre-Dupong white | no change | fits; **2 photos** |
| gutland-mansard-town-house, lux-mansard-shop-house (as used here) | cream-led | Limpertsberg and Gare mansard rows: cream, pale yellow, sandstone | see `../lux-national.md` | |

## What the photos cannot settle
- Kirchberg glass and stone towers: no ordinary category; the intl-* looks stand.
- Flat-roofed residences with a set-back top floor (gutland-residence-flat-roof, 0.22 of flats): one photo
  (Bertrange, apricot and white) only.
- Salmon and terracotta hex: both salmon fronts are in shade; the share is firmer than the colour.
- The anthracite "black house" is one building; no dark-render share is proposed for the capital.
