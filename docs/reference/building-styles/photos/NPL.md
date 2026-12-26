# Photo colour check: Nepal (npl-country 0.2.0), second attempt (26 Dec 2026, from 05:15 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Nepal (50 files), Streets in Kathmandu
  (0 files: no such category, or empty), Houses in Kathmandu (8), Streets in Nepal (50), Buildings
  in Kathmandu (50). 40 thumbnails (800 px). No refusal, no STOP.
- **23 accepted samples from 19 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). 12 boxes rejected by the
  rule (thatch, tin ribs, carved windows), 6 dropped on inspection (a box that fell on a roof
  instead of the white wall, a shaded grey wall, two backlit overcast walls in Dadeldhura, a
  brick wall in deep shade in Dhulikhel, a grey concrete wall instead of brick).
- Not sampled: an HDR-looking photo (House in village), a misty photo (Gorkha), a photo with a
  strong cyan cast (Newari streets), a slum by a river, crowds (Janakpur), glass towers (Baneshwor),
  a hazy town view (Butwal), timber façades (House in Kathmandu, Bhimfedi).
- Mix (40): 20 hill and village houses (Nagarkot, Khanalthok, Kalinchok, Parbat, Taplejung,
  Surkhet, Darchula, Chepang and Terai mud houses), 9 Kathmandu valley old-town brick streets
  (Thimi, Dhulikhel, Bandipur, Kathmandu), 7 Kathmandu concrete streets, 4 Terai and Pokhara streets.

## By class (measured)
- **Hill houses, washed stone and mud (9 photos, 11 samples)**: lower red-ochre or red mud band
  #70433c, #825236; upper white #c5c8c7, limewashed stone #8f8f8e (overcast); ochre-pink wash
  #c79d80; ochre mud #8e7a61; pale yellow #d4ce9d; blue wash #618ea9; shaded mud wall #5f3a22. By
  eye on 20: two-tone red-brown below and white above 6, ochre or yellow 4, blue 3, bare mud 4,
  white 2, brick 1.
- **Old-town brick (6 photos)**: weathered brick #6d5852 (overcast), #604445, #71533c, #5c4131
  (narrow streets, partly shaded), sky-lit brick with stucco trim #9c908c; one sunlit rural brick
  house #c09773 (distant). No sunlit close-up of Newar brick was obtained.
- **Concrete-frame town houses (3 photos)**: pink #847681 (shaded side); orange-red painted
  #715c57 (overcast); city aerial mix #796c65. By eye on 7 Kathmandu concrete streets: cream or
  white 3, brick-red or orange 2, pink 1, blue 1.
- **Roofs (6 samples)**: grey tin #999483; slate #454642; old clay tile #857571, #624d48; thatch
  #856f53. Blue-painted tin, common in the pack, was seen on one Kalinchok house only, by eye.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| npl-hill-stone-house, npl-hill-farmhouse (wall) | #c9764a:.40 #e8e2d2:.30 #d9a56a:.20 #b08a62:.10 | red-brown band #70433c #825236; white #c5c8c7; ochre #c79d80 #8e7a61; blue #618ea9 | #c9764a:.20 #8a4a36:.20 #e8e2d2:.25 #d9a56a:.12 #b08a62:.08 #618ea9:.10 #c5c8c7:.05 | measured red wash is darker and browner than #c9764a (2 photos); blue wash is missing (1 measured, 2 by eye) |
| npl-hill-stone-house, npl-hill-farmhouse (roof) | #b9bdc1:.30 #8f969c:.20 #2f5f9a:.20 #a03a30:.20 #3a7a4a:.10 | grey tin #999483; slate #454642; old tile #624d48 #857571 | #b9bdc1:.25 #999483:.10 #8f969c:.15 #2f5f9a:.12 #a03a30:.13 #3a7a4a:.05 #4a4a46:.10 #7a625a:.10 | slate and old tile roofs are missing; blue and green tin rarely seen; **slate and tile each rest on 2 photos** |
| Newar and brick-face looks (newar-town-house, newar-shopfront-house, rcc-house-brick-face, brick-face-flats, brick-faced-hotel, raised-old-house) (wall) | #a8553a:.50 #934a34:.30 #b8684a:.20 | weathered brick #6d5852 #604445 #71533c #5c4131 (shade or overcast); sunlit #c09773 (one, distant) | #a8553a:.35 #934a34:.25 #8a5a48:.25 #b8684a:.15 | old brick reads browner and less saturated; **lightness rests on shaded and overcast photos only** |
| npl-rcc-house-painted, npl-rcc-street-house, npl-rental-flat-house, npl-shutter-house (wall) | #f3f0e8:.19 #efe6cf:.19 #ecd27a:.14 #e6b8a8:.14 #b9d6b0:.10 #a9c8dc:.10 #e9a56a:.10 #c9a0c8:.05 | pale yellow #d4ce9d; pink #847681 (shade); orange-red #715c57 (overcast) | #f3f0e8:.18 #efe6cf:.18 #ecd27a:.14 #e6b8a8:.14 #b9d6b0:.09 #a9c8dc:.10 #e9a56a:.08 #b8583a:.05 #c9a0c8:.04 | strong orange-red painted fronts **rest on a single photo** (Kathmandu, overcast) |
| npl-terai-mud-house, npl-terai-farmhouse (wall) | #b08a62:.50 #c9a57a:.30 #e8e2d2:.20 | hill mud #825236; Chepang mud #5f3a22 (shaded) | no change | the photos are hill mud houses, not Terai; not settled |
| npl-terai-mud-house (roof, thatch and tile) | #9a8660:.60 #7d6c4c:.40 | thatch #856f53 | no change | **single photo**, agrees |
| towers, glass complexes, malls, industrial, quarters | as current | none measured | no change | not settled |

## What the photos cannot settle
- Sunlit Newar brick at close range: all old-town brick samples are shaded or overcast.
- Terai towns and houses (Janakpur, Birgunj, Biratnagar): one crowded street; brick by eye only.
- Concrete slab roofs (the commonest in towns): only a hazy aerial view of Kathmandu.
- Blue-painted tin roofs (20% in the pack): seen once by eye; not enough to remove.
- Provenance: `provenance.csv` (40 rows).
