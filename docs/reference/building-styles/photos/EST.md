# Photo colour check: Estonia (est-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Estonia (0 files; sub-categories
  only), Streets in Tallinn (7, mostly roads), Apartment buildings in Estonia (50, small towns and
  villages), Wooden houses in Tallinn (0 files), Supilinn (Tartu wooden district, 50), Kalamaja
  (Tallinn wooden district, 50). 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows).
- Mix (40): **Kalamaja 17** (several are roads, a port view, a night and a snow photo),
  **Supilinn 9** (three are dusk or night), **apartment blocks 11**, **village houses 3**.
- **29 accepted samples from 20 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; boxes re-placed twice with
  `bin/cells.py`. Dropped: a shaded board wall (Kroonuaia), an overcast-dark board wall
  (Beginning of Kopli), Narva panel tower (backlit) and Kunda block (shade side).
- Not sampled: night and dusk photos (Building on Soo, Meloni 24, Maja Meloni ja Selleri, Herne ja
  Piiri, Kauna tänava majad), roads and views without facades, a demolition site (Soo 17).

## By class (measured)
- **Wooden houses, Kalamaja and Supilinn (7 photos, 13 samples)**: ochre-yellow boards #a78d4a
  (sunlit), #87765a, #796e5d (overcast); cream boards #e5dcc9; pale cream #fdfae0 (over-exposed);
  grey-white boards #7f8188 (overcast); dark brown boards #4b4640 (winter), #493e2e (overcast).
  Blue-grey render on a Kalamaja house #687e97. Roofs: painted red metal #b16b88 (sky-lit
  sheen), red-brown #5e4741, dark grey metal #494b43, #3e3a3c.
- **Village and suburban houses (3 photos, 4 samples)**: white sand-lime brick #cbc9c5; cream
  render #f7f3ea; new dark-brown boards #483c30 (Haabneeme); red-brown tile roof #b18b7f
  (Kumna).
- **Apartment blocks (10 photos, 12 samples)**: panel beige #b4a78a, #b1a8a6; silicate grey tower
  #8d928d; white end wall #d8d2c7; painted yellow #e7d895, #9b835e (two towns); worn grey
  render #777266; light grey render #d8d7d2; pale green render #758e91 with painted red metal
  roof #b88ba3 (sheen); new block red render #987977. Limestone low building #9b8e78.
- No shop, office, industrial or farm photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| boarded and rendered house roofs (`#8c8c88:.40 #6f7072:.25 #6b4a3a:.15 #3d3f43:.10 #a5492f:.10`: est-old-boarded-house, est-postwar-boarded-house, est-individual-house-fifties, est-paired-house, est-wooden-apartment-house) | as left | painted red metal 2 photos, red-brown 1, red-brown tile 1, dark grey metal 2 | #8c8c88:.25 #6f7072:.20 #3d3f43:.15 #6b4a3a:.15 #8e4a52:.15 #a5492f:.10 | 4 of 6 roof samples (6 photos) are red or red-brown; the pack has 10% red. Sheen lifts the measured reds, so the new #8e4a52 is a darker base than #b16b88/#b88ba3 |
| est-old-boarded-house, est-wooden-apartment-house, est-wooden-shop-house (wall) | #c9a25a:.20 #7a8a5a:.18 #8a7a6a:.18 #6b4a3a:.14 #e8dcc0:.12 #5a7a8a:.10 #8e4a36:.08 | ochre #a78d4a #87765a; cream #e5dcc9; dark brown #4b4640 #493e2e; grey-white #7f8188 | #c9a25a:.12 #a88d4c:.12 #7a8a5a:.12 #8a7a6a:.14 #5a4a3a:.12 #e8dcc0:.16 #5a7a8a:.10 #8e4a36:.06 #9a9a98:.06 | ochre measured darker than #c9a25a; dark brown boards darker than #6b4a3a; cream and pale grey boards common. Rests on 7 photos from two districts |
| est-new-timber-house (wall) | #2f3033:.14 ... | dark brown boards #483c30 | add #3b2e25:.06 (from #2f3033) | **single photo** (Haabneeme) |
| est-brick-walk-up, est-two-storey-brick-block (wall) | #e4e2dc:.40 #d6d6d2:.20 #c9c4b8:.10 #8e4a36:.20 #a5553c:.10 | small blocks rendered: grey #d8d7d2, worn #777266, cream #f7f3ea, green #758e91 | #e4e2dc:.30 #d6d6d2:.20 #c9c4b8:.10 #8e4a36:.15 #a5553c:.05 #8a867c:.10 #b9c8b4:.05 #f2efe6:.05 | 4 photos show render, not brick, on two- and three-storey blocks; class assignment is uncertain |
| est-silicate-brick-house (wall) | #e4e2dc:.50 #d6d6d2:.30 #c9c4b8:.20 | #cbc9c5 | no change | **single photo**; within #c9c4b8 to #d6d6d2 |
| intl-precast-slab-block, intl-precast-apartment-block | shared intl looks | beige #b4a78a #b1a8a6; yellow #e7d895 #9b835e; grey #8d928d; white #d8d2c7 | no change here | shared looks; note that 2 of 7 Estonian panel photos are painted yellow |
| est-old-town-house, est-city-stone-building, shops, industrial, farm looks | as current | no photo | no change | not settled |

## What the photos cannot settle
- Tallinn Old Town, city-centre stone buildings, shops and offices: no photo (Old Town sub-categories
  were not listed within the call cap).
- Farmhouses, byres, barns, granaries, cowsheds and industrial halls: no photo.
- Wooden houses come from two city districts (Kalamaja, Supilinn); rural boarded houses are absent.
- Exposure varies (many overcast, some winter); treat lightness as +-10% and the ochre shift as a
  moderate hint. Roof red shares rest on 6 roof samples only.
