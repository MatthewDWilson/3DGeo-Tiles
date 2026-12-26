# Photo colour check: Armenia (arm-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Armenia (8 files; thin), Streets in Yerevan
  (50), Residential buildings in Yerevan (50), Streets in Gyumri (20), Streets in Armenia (13).
  40 thumbnails (800 px) downloaded. No refusal, no STOP. Provenance: `provenance.csv` (40 rows;
  two Armenian titles are saved under hashed names `ueb7cca5fd4.jpg` and `1_u34c736c5fe.jpg`, see
  the `title` column).
- **Photos sampled: 40 looked at; 18 box samples accepted from 16 photos, plus cell-grid readings
  on 5 more photos** (`sheets/cells.txt`). One box pass (57 boxes, `sheets/spec.txt`, `s1.txt`,
  `s2.txt`); 28 rejected by the rule `bin/pickhex.py`, 11 dropped by eye after drawing the boxes
  (`sheets/b/`, `sheets/bx0.jpg`, `bx15.jpg`, `bx30.jpg`): boxes on shade, porch, trees, a kiosk,
  cloud, haze and snow. Accepted list: `sheets/samples.txt`. Contact sheets `sheets/g*.jpg`.
- Mix (40): **Yerevan apartment blocks and streets 22**, **Gyumri 7**, **village and small-town
  houses 7** (Odzun, Fioletovo, Armavir, Sanahin, a new house, a guest house), **close-ups and
  aerial views 4**. The country's single-family tuff houses are thin; Yerevan blocks dominate.

## By class (measured; "cells" = cell-grid reading only; "visual" = counted on the sheets)
- **Yerevan tuff blocks (Stalin-era and walk-up)**: orange-tan tuff, sunlit, cells #bd9e77
  #c3a785 (Tamanyan area) and #c5a180 #c9a687 (Tamanyan 6); red tuff #9a7a6e (Baghramyan, shade),
  #5e4c3f (Shengavit, overcast); pink-grey felsite tuff #a89d9e #a29597 (close-up, Gurzadyan
  Street); dark pink-grey #867c7c, #8e7d6c; pale grey-pink tuff, cells #c7c1b3 #c8c2b5.
- **New buildings**: cream stone cladding, cells #e5e2d7 #d8d4c9 (tower); yellow tuff #c8ac93
  (Arabkir housing).
- **Old Yerevan houses**: weathered orange render #a47c5c #bc9d82 (Byuzand St.), beige-grey
  render #bfad99 (Avan), stone garden wall #9e978a, rusticated basalt #695a4d, grey basalt #867a67.
- **Gyumri**: black tuff #433a33, #352a1c (shade), red tuff #56473f. Visual: black tuff walls on 5
  of 7 Gyumri photos; red painted metal roofs on 3 (Tumanyan, Gyumri panoramio, Ashtaraketsi);
  a red painted metal shed #a13229. Panel block beige-grey, cells #bfb8ad #c5bdb1.
- **Villages**: red tuff #ad705e (guest house); visual: grey metal or asbestos-cement roofs on 4
  of 5 village roofs, a red-brown tile roof on the one new house.
- No shop, office, industrial or farm building was measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| arm-tuff-walk-up-block, arm-stalin-era-tuff-block, arm-soviet-tuff-office, arm-soviet-tuff-department-store (wall) | #c4866e:.33-.40 #b87a66 #d09a80 #9a6a5a (#d09a6a) | orange-tan #bd9e77–#c9a687 (cells, 2 photos); red #9a7a6e; pink-grey #a89d9e #867c7c | #c4a07e:.30 #c4866e:.20 #b87a66:.15 #a89a98:.15 #d09a80:.10 #9a6a5a:.10 | sunlit tuff on the big blocks reads more orange-tan and less pink; **orange-tan rests on cell-grid readings only** (2 photos); pink-grey tuff on 3 photos |
| arm-tuff-house, arm-two-family-tuff-house (wall) | #c98f78:.36 #d09a6a:.27 #b87a66 #a86a58 #d8a878 | red tuff #ad705e (one house); old Yerevan houses render orange #a47c5c | no change | consistent; only one tuff house measured |
| arm-gyumri-black-tuff-town-house, arm-black-tuff-house (wall) | #3a3838:.50 #4a4644:.30 #2e2c2c:.20 | #433a33, #352a1c (shade); red tuff #56473f | #3a3838:.35 #4a3e36:.30 #4a4644:.15 #2e2c2c:.10 #6a4a40:.10 | measured black tuff is browner (2 photos); red tuff accents seen on Gyumri houses (**single photo** measured) |
| arm-gyumri-black-tuff-town-house (roof) | #8a8f93:.40 #a8aaac:.30 #7a4a3a:.20 #9a9a94:.10 | red painted metal on 3 of 7 Gyumri photos | #8a8f93:.35 #a8aaac:.20 #9a3a30:.25 #7a4a3a:.10 #9a9a94:.10 | brighter red roofs in Gyumri: visual count; the red hue rests on **a single measured surface** (a shed, #a13229) |
| arm-old-quarter-row-house (wall) | creams .69 + #c98f78:.23 | orange render #a47c5c #bc9d82; beige-grey #bfad99 | add #b88a64:.10 (from #f1ead8) | weathered orange render on 2 photos (Byuzand St., Avan is beige-grey) |
| arm-new-stone-clad-tower, arm-new-stone-clad-block (wall) | #e6dcc4 #dccfb0 #efe6d2 #d0c0a0 #c98f78 #d09a6a | cream #e5e2d7 #d8d4c9 (cells); yellow tuff #c8ac93 | no change | consistent (2 photos) |
| arm-five-storey-panel-block (wall) | #c8c4ba:.36 #b0aca2 #d8d4cc #c9a894 | #bfb8ad #c5bdb1 (cells) | no change | consistent (**single photo**, cells only) |
| arm-stone-town-house-balcony, arm-village-balcony-house (wall) | #a89888 #9a8a7a #b8a898 #8a7a6c | grey basalt #867a67, rusticated #695a4d, stone wall #9e978a | no change | consistent (3 photos) |
| village roofs (`#8a8f93:.40 #a8aaac:.30 #7a4a3a:.20 #9a9a94:.10`) | as left | grey metal or asbestos on 4 of 5 village roofs (visual) | no change | consistent |
| shops, offices, industrial, farm | as current | none measured | no change | not settled |

## What the photos cannot settle
- Single-family tuff houses and two-family houses (the largest house weights): one house measured.
- Basalt village houses, farmhouses with the byre below, collective farm sheds: no photo.
- Shops, Soviet department stores, factory halls: none measured.
- Many Yerevan facades were shaded or hazy; the orange-tan shift comes from cell grids on two sunlit
  photos and should be checked against more sunlit blocks before it is applied in full.
