# Photo colour check: Uzbekistan (uzb-country 0.2.0), second attempt (26 Dec 2026, from 05:35 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`twn/api/cats_00.json`; "Mahallas in Uzbekistan" does not exist). 5 generator calls: Houses in
  Uzbekistan (12 files), Streets in Tashkent (50 of 109), Streets in Bukhara (50 of 69), Apartment
  buildings in Tashkent (41), Streets in Samarkand (34). 40 thumbnails (800 px). No refusal, no
  STOP.
- **11 accepted samples from 9 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg` to `bx2.jpg`). Boxes placed with the
  cell grid on 13 photos; 4 rejected by the rule, 6 dropped on inspection (a box on a door, a box
  on dormers and roof, a box on a window and a lamp post, a shaded brick front, a tower box
  mixed with windows, a box on a tree and pole).
- Not sampled: 7 photos of streets at dusk or from a high window (Shoximardon, Iltifot,
  Oydinko'l, Qorasuv, Ohangaron, Muqumiy at night, Keles), 5 tree-lined roads, a shop interior
  (Bukhara 308), a mosque view, and distant or partly shaded apartment views.
- Mix (40): 5 houses and yards, 15 Tashkent streets, 6 Bukhara streets, 9 apartment views,
  5 Samarkand streets.

## By class (measured)
- **Yellow brick (3 photos, 4 samples)**: sunlit Bukhara gate wall #c5b4a3; Karmana hall
  #6f6967 and #5a534f (dusk, grey light); old Bukhara street #755d4f (overcast). By eye in
  7 photos the brick is a pale buff to grey-buff, never the saturated ochre of the pack.
- **Clay plaster and whitewash (3 photos, 3 samples)**: Tashkent old city clay plaster
  #e1d3c2; Samarkand old quarter weathered plaster #aa998c; Fergana courtyard whitewash #c9d1c9
  (in shade under the veranda).
- **Blocks (3 photos, 3 samples)**: panel block grey-green #a1a59a (Aholi yashash joylari,
  diffuse light); new tower yellow render #d6caa2 (Tashkent city); new block red-brown brick
  and render #786962 (47A, shaded side, mixed with window reveals). By eye on 9 apartment
  views: cream or yellow 4, grey panel 3, red or orange brick 2.
- **Roofs (1 photo, 1 sample)**: rusty sheet #835452 (Tashkent old city). By eye on 6 houses:
  grey sheet or fibre-cement 4, red-brown 1, lilac-grey metal 1.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| uzb-hovli-yellow-brick, uzb-new-street-house-brick, uzb-colonial-brick-house, uzb-four-storey-brick-block, uzb-stalin-era-block, uzb-bazaar-shop-row, uzb-brick-workshop, uzb-collective-livestock-shed (wall) | #d8b878:.40 #cfa862:.30 #e0c690:.20 #c49a5a:.10 | #c5b4a3 sunlit; #755d4f overcast; grey-buff by eye | #d8b878:.15 #c8b49c:.35 #d6c4a0:.20 #b8a080:.15 #cfa862:.15 | pack buff far too saturated; **one sunlit measurement**, rest dusk or overcast readings and **eye judgement**; strongest correction |
| uzb-hovli-clay, uzb-mahalla-courtyard-house, uzb-flat-roofed-clay-house, uzb-farm-courtyard-house (wall) | #d8c8a4:.40 #c8b48c:.30 #e8e0cc:.20 #b8a078:.10 | #e1d3c2, weathered #aa998c | #d8c8a4:.30 #e0d2c0:.20 #c8b48c:.25 #e8e0cc:.10 #aa998c:.15 | lighter, pinker plaster and a weathered grey; **2 photos** |
| uzb-four-storey-panel-block, uzb-soviet-panel-hall, uzb-soviet-department-store (wall) | #c8c4ba:.31 #b0aca2:.23 #d8d4cc:.15 #9a968c:.08 #e8dcc0:.23 | #a1a59a | #c8c4ba:.30 #b0aca2:.20 #a1a59a:.15 #d8d4cc:.12 #e8dcc0:.23 | weathered green-grey panels; **single photo** |
| uzb-new-residential-tower, uzb-new-housing-block (wall) | #e8dcc0:.27 #f0e8d4:.20 #d8c8a4:.13 ... | yellow #d6caa2; red-brown #786962 | add #b07058:.10 (from #f4f1e8) | red-brown brick-look new blocks; **eye judgement** on 2 photos (47A, Nukus), one mixed sample |
| uzb-soviet-rendered-house, uzb-two-family-house (wall) | #f2efe6:.50 ... | whitewash #c9d1c9 (shade) | no change | consistent; **single photo** |
| fibre-cement and metal roofs | #9a9a94:.50 #84847e:.30 #b0aea6:.20, red #7a3a30 | rust #835452; grey by eye | no change | **single photo**; rusty sheets could add #835452 if a second photo agrees |
| other looks (new houses, wedding halls, offices, farm) | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- New two-storey houses and their coloured pressed-metal roofs: none sampled; the house
  categories were small (12 files) and mostly yards.
- The pale buff of yellow brick rests on one sunlit wall; the rest of the evidence is in dull
  light. A second sunlit photo (Tashkent or Fergana mahalla) would firm it up.
- Panel sun-screen ornament and blue-grey decoration (Taschkent 79) are patterns, not colours.
- Provenance: `provenance.csv` (40 rows).
