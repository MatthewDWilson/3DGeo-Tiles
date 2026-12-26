# Photo colour check: Haiti (hti-country 0.2.0), second attempt (26 Dec 2026, from 05:10 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Haiti (50 files), Streets in Haiti (41),
  Streets in Port-au-Prince (50, mostly 2010 earthquake damage, not used). 40 thumbnails (800 px).
  No refusal, no STOP.
- **20 accepted samples from 15 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). 6 boxes rejected by the
  rule, 7 dropped on inspection (gingerbread house and a villa arcade in shade, a lattice gallery
  against the sky, a shaded house in Petite Rivière, a shaded pink house and a shaded block wall).
- Not sampled: a black-and-white photo (Jacmel street), crowds and markets (Centre Jérémie, Haiti
  7810871730, Port-au-Prince rubbish and tap-tap scenes), photos through a car window (Nord 11),
  dusk and backlit views (Pignon 5), distant or tree-covered views (Jérémie, Nord 19, Labrousse,
  CP-maison3), people in front of walls.
- Mix (40): 26 houses and villages (Limonade, Jérémie, Jacmel, Corail, Moron, rural Nord and
  Centre), 11 town streets, 3 Port-au-Prince streets. Many Limonade photos are by one uploader.

## By class (measured)
- **Rural and village houses (8 photos)**: pink render #a07066, #8c7482 (hazy); white render
  #d8dded (sky-lit); lime render over rubble #b9b7b9, peeling over mud and stone #8f8582. By eye on
  26: bare grey block or grey render 7, pink or salmon 6, white or lime 6, blue or turquoise 3,
  mud or wattle 3, timber boards 1.
- **Towns (4 photos)**: weathered render, Jacmel old town #8c8a94; overcast cream block building
  #8c8572 (Ouanaminthe); maroon painted metal wall #5a373f (Port-au-Prince). Pétion-Ville hillside
  of block houses, aerial and hazy, #707282.
- **Roofs (11 samples, 10 photos)**: rusty zinc #595045, #5f554c, #847767, #836f60, #b0998a,
  #a08a91 (hazy); faded red paint #df7c7a (sky-lit), #8c7376, #b096a5; red-brown #765543; bright
  blue painted sheet across a whole resettlement quarter (Corail) #4396c6. By eye on 26 house photos (approximate):
  rusty zinc 14, new grey zinc 5, red-painted 4, blue 2, thatch 1.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sheet roofs (kay-blok-tol, kay-klisad, kay-tol, kay-blok-kole-tol, kay-koridor, lotisman, riral-*, kay-roch, kay-planch, tonnel) | #9a9da0:.40 #b8bcbd:.20 #8a5a44:.25 #7a3b32:.10 #a33a2e:.05 | rusty zinc #595045 #5f554c #847767 #836f60 #b0998a; faded red #c07a7a range | #9a9da0:.25 #b8bcbd:.12 #6a5d50:.22 #847767:.15 #8a5a44:.08 #7a3b32:.06 #c07a7a:.07 #4396c6:.05 | rust is browner and greyer than #8a5a44, and the commonest roof by eye (14 of 26); light red-painted roofs are missing |
| hti-kay-lotisman (roof) | as above | blue painted sheet over a whole planned quarter #4396c6 | #4396c6:.30 #9a9da0:.35 #b8bcbd:.15 #8a5a44:.10 #7a3b32:.10 | **single photo** (Corail), but it is exactly this look |
| render looks with #d9708f (kay-blok-tol, de-etaj, galri-vil, lotisman, boutik, magazen, maison-de-ville) (wall) | ... #d9708f:.07 to .12 ... | pink #a07066 #8c7482 | replace #d9708f by #c48a80 (same weight) | Haitian pink is a dull salmon-pink, not a cool rose; **2 photos measured, 6 by eye** |
| hti-kay-roch (wall) | #9a9488:.45 #b0a898:.25 #f2efe6:.30 | lime render over rubble #b9b7b9; peeling over mud and stone #8f8582 | #b9b7b9:.30 #9a9488:.35 #b0a898:.20 #f2efe6:.15 | limewashed stone is greyer than #f2efe6; **2 photos** (same place, Cap-Haïtien area) |
| hti-maison-de-ville (wall) | #f2efe6:.20 #e6c25a:.16 ... #b5b2ab:.05 | weathered Jacmel render #8c8a94 | #f2efe6:.18 #e6c25a:.14 ... #8c8a94:.09 (from #f2efe6 and #e6c25a) | **single photo** |
| hti-maison-de-ville, hti-kay-gingerbread (roof) | #8a5a44:.45 ... / #a33a2e:.40 ... | faded red #8c7376 (Jacmel); red-brown #765543 (Jérémie) | add #8c7376:.15 to maison-de-ville (from #8a5a44) | **2 photos** |
| concrete-block looks (kay-blok-dal, blok-kole, batiman-blok) (wall) | #9a9892:.34 #8c8a85:.14 ... | Pétion-Ville hillside grey block #707282 (hazy); overcast cream #8c8572 | no change | grey block dominates by eye, as the pack has it; lightness not settled |
| apartments, offices, towers, industrial, thatch | as current | no usable photo | no change | not settled |

## What the photos cannot settle
- Port-au-Prince: the street category is dominated by 2010 earthquake damage; only one usable street.
- Concrete slab roofs (very common in cities): no clear view from above.
- Gingerbread houses: one photo, in shade.
- Absolute lightness: haze and overcast in many Limonade and Nord photos; treat values as relative.
- Provenance: `provenance.csv` (40 rows).
