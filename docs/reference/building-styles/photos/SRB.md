# Photo colour check: Serbia (srb-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Serbia (50 files), Houses in Belgrade (12),
  Apartment buildings in Serbia (17), Streets in Serbia (50, many distant road views), Houses in
  Vojvodina (0). 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows).
- **32 samples from 22 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule `bin/pickhex.py`; two passes (seven boxes
  re-placed); 26 boxes rejected by the rule, 8 dropped by eye (shade sides, ivy, a mixed box over
  two buildings, a street of houses read far too dark at Karađorđeva).
- Not sampled: road views with houses too small or hidden (Lukićevo, Kolut, Draginje, Bingula,
  Feketić, Pačir, Belgrade outskirts 01 and Dumbovo), a sepia archive photo (Kuća Katića), a
  wooden cabin in a forest (Maljen), a staged hut (Lepote Srbije), a stone hut in Pokrevenik
  (both boxes rejected), the Roditeljska kuća balcony close-up, and two brick blocks (Surdulica,
  Ivanjica) whose boxes fell on balconies.
- Mix (40): **old village houses 13** (Šumadija and the east: Borač, Brgule, Cvetanovac, Brusnik,
  Trstenik; one Vojvodina museum house), **village and suburban streets 15**, **Belgrade and town
  houses 6**, **apartment blocks 6**. Old houses are over-represented against the pack weights.

## By class (measured)
- **Old village houses (8 photos, 13 samples)**: white render #e9e7e5, #c0c8cd (blue sky cast),
  #aaacb8; yellow #aea998 (Borač); violet #5f629e and teal gable #266673 (one photo, Brgule);
  weathered planks #998d82. Roofs: weathered clay tile, grey-brown #7f7674, #7d7162, #615a52,
  #484b48; reed #6d6a69 (one photo, Bački Petrovac).
- **Village and suburban streets (7 photos, 10 samples)**: beige #9d8c6b, pink #95817f, salmon
  wall #9a7458, cream #8a8878 (shade), white #99a1b0 (overcast). Roofs: newer red-orange tile
  #b8765b, #c5857b; weathered #937875, #7f7073, #937f70.
- **Belgrade and town (3 photos, 6 samples)**: grey render #818484 (old shop house), salmon
  #aa9b93, white #b1b9be; roofs dark brown tile #54453a, #786f70.
- **Apartments (4 photos, 4 samples)**: cream render #d7d0c0, beige brick-tile #b19e8b, grey
  panel #8f8d8b (Niš tower), pink-red render #896e6d (Belgrade, overcast).
- No industrial or farm-shed photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| srb-old-village-house (roof) | #b5593c:.40 #a5492f:.30 #c47a52:.20 #7a3b2a:.10 | #7f7674 #7d7162 #615a52 #484b48 | #7d7268:.35 #5e5750:.25 #a5492f:.20 #b5593c:.20 | 4 of 4 old-house roofs (4 photos) weathered grey-brown; none bright red |
| tile roofs of family houses (`#a5492f:.45 #7a3b2a:.25 #6b4a3a:.15 #3d3f43:.15`: small-hip, ground-floor-gable, vojvodina, dvojna, row, shop house and others) | as left | newer #b8765b #c5857b; weathered #937875 #7f7073 #937f70 #786f70 #54453a | #a5492f:.30 #b8765b:.15 #8a7570:.20 #7a3b2a:.15 #6b4a3a:.10 #3d3f43:.10 | 7 roof samples from 6 photos: new tile lighter and more orange, older tile pinkish grey-brown; anthracite not seen (keep a little) |
| srb-old-village-house, srb-small-hip-house (wall) | #f2efe6 #e8dcc0 #ead9a0 #d6d6d2 (#c5d2b8) | white #e9e7e5 #c0c8cd #aaacb8; yellow #aea998; violet #5f629e; teal #266673 | add #8a8fc4:.05 and #3f8a96:.03 (from #f2efe6) | lime-wash blue-violet and teal on old houses: **single photo** (Brgule); white and yellow already fit |
| srb-vojvodina-long-house, srb-vojvodina-street-row (roof) | #a5492f:.45 #7a3b2a:.25 #6b4a3a:.15 #3d3f43:.15 | reed #6d6a69 | no change | reed roof on **a single photo** of a museum house; rare today |
| village render on streets (srb-family-house, srb-ground-floor-gable-house) | creams, #e8c9a0, #e3c1b4 | beige #9d8c6b, pink #95817f, salmon #9a7458 | add #c8a888:.08 (from #f2efe6) | darker warm beige and salmon on 3 photos; light readings are shaded, so the shift is small |
| srb-interwar-apartment-house, srb-old-town-house (wall) | #c9c4b8 #e8dcc0 #d6d6d2 #ead9a0 #e3c1b4 | grey #818484, salmon #aa9b93 | no change | consistent (2 photos) |
| srb-developer-block (wall) | #f4f3ef:.45 #d6d6d2 #8c8c88 #e8c9a0 #3d3f43 #c47a52 | cream #d7d0c0, beige #b19e8b, pink-red #896e6d | add #c08078:.05 (from #f4f3ef) | strong pink-red render on a Belgrade block: **single photo**, overcast |
| intl-precast-residential-tower (srb) | none | grey panel #8f8d8b | no change | **single photo** (Niš); belongs to the shared intl look |
| srb-corn-crib, srb-timber-barn (wall) | #8a7a6a:.40 #9a938a #6b4a3a #3b2e25 | weathered planks #998d82 | no change | consistent (one photo) |

## What the photos cannot settle
- Unrendered hollow-block houses, the pack's second biggest house look: none sampled.
- Vojvodina street rows (weight .36): one museum house only; Houses in Vojvodina was empty.
- Developer blocks, 1950s blocks, city-centre buildings: one photo or none each.
- Industrial halls, cooperative farm halls, byres: no photo.
- Old houses dominate the sample, so the old-roof change should not spread to new-house roofs
  beyond the modest mix above.
