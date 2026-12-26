# Photo colour check: Slovenia (svn-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Slovenia (50 files; several 1954 black and
  white farm photos, skipped), Streets in Ljubljana (0 files; sub-categories only), Apartment
  buildings in Slovenia (44, mostly 1958-1963 black and white, skipped), Streets in Slovenia (50:
  Kropa, Vipavski Križ, roads), Houses in Ljubljana (20). 40 thumbnails (800 px) downloaded. No
  refusal, no STOP. Provenance: `provenance.csv` (40 rows).
- Mix (40): **houses 21** (3 snow scenes, 1 distant, 1 modular-home site), **town and village
  streets 14** (Kropa, Vipavski Križ, Postojna, Ajdovščina, Lemberg; 4 roads or crossings),
  **Ljubljana 4**, **apartment block 1**.
- **27 accepted samples from 20 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; boxes re-placed twice. Dropped
  after inspection: 17 boxes on windows, balconies, sky or shade (Kompolje, Da Branka, Kočevje,
  Moravske Toplice, Kropa 01, Ljubljana squares, a canal house).
- **Roof tile fails the rule** (texture spread above 0.20) on most photos. Three further roofs
  were read from `bin/cells.py` 5x5 grids only and are marked "(cells)" below.

## By class (measured)
- **Recent and self-built houses (5 photos, 6 samples)**: white #eaeeed, #efefed; cream #d8d3bb;
  dark red-brown timber balcony #402a29 (Kočevje). Roofs: red-brown tile #b58872 (Dresinja);
  dark brown-red #47423e (Kočevje); light red tile #c6b5b2 (Da Branka, cells, sky-lit).
- **Old farmhouses and village houses (5 photos, 7 samples)**: ochre render #dcc798 (Letuš);
  lichen-grey weathered render #b9bc9d (Gorenja Trebuša); weathered beige #bfa590 (Polhov
  Gradec); cream #c1b8a3 (Begunje); beige-grey #8d7b68 (Zdenska vas, side light). Roofs: red
  tile #b17a69 (Polhov Gradec); dark grey #383e4c (Begunje); weathered grey-brown tile #7f776e,
  #82898b (Letuš, cells) and #8f847f, #968c86 (Zdenska vas, cells).
- **Old towns and streets (8 photos, 12 samples)**: Kropa yellow #9b8864, beige #a28c67,
  #9a7c56 (narrow streets, side light); Vipavski Križ grey weathered render #757a83, limestone
  wall #a69c87; Ajdovščina grey #787a7b (overcast); Lemberg white #adb6bc (sky-lit) under grey
  roof #4f585c; Ljubljana embankment pink #e1d1c5, pale green #d5dbc5, cream #e1d9c9; Postojna
  tile roof #90666a (side light).
- **Apartment block (1 photo)**: cream render #ebecdf (Radenci).
- **Farm (1 photo)**: grey weathered barn boards #828483.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| svn-old-farmhouse (wall) | #f2efe6:.50 #e8dcc0:.25 #ead9a0:.15 #d6d6d2:.10 | ochre #dcc798; weathered #b9bc9d #bfa590; cream #c1b8a3; beige-grey #8d7b68 | #f2efe6:.25 #e8dcc0:.20 #ead9a0:.15 #dcc798:.10 #bfa590:.15 #b9b8a0:.10 #d6d6d2:.05 | 5 old-house photos: none bright white; older render is beige, ochre or lichen-grey |
| svn-old-farmhouse (roof) | #a5492f:.45 #7a3b2a:.25 #6b4a3a:.15 #3d3f43:.15 | red tile #b17a69; dark grey #383e4c; grey-brown old tile on 2 photos (cells) | #a5492f:.25 #a87060:.15 #857a72:.20 #7a3b2a:.10 #6b4a3a:.10 #3d3f43:.20 | the grey-brown share rests on **cell-grid readings only** (2 photos); keep it modest |
| svn-self-built-house, svn-recent-house (roof) | #8c8c88:.35 #a5492f:.30 #7a3b2a... / #a5492f:.40 #7a3b2a:.15 #3d3f43:.30 #8c8c88:.15 | red-brown #b58872; dark brown-red #47423e; light red (cells) | no change | 3 photos only (one by cells); the measured red tile is lighter and browner than #a5492f but the sample is too small |
| svn-self-built-house, svn-recent-house (wall) | whites and creams | #eaeeed #efefed #d8d3bb | no change | 3 photos agree with the pack |
| svn-old-town-house, svn-town-shop-house (wall) | #ead9a0:.25 #e8dcc0:.20 #f2efe6:.15 #e3c1b4:.12 #c5d2b8:.10 #d9b36c:.10 #b8c7d6:.08 | Kropa yellow and beige; Ljubljana pink, pale green, cream; grey #757a83 #787a7b | add #8a8a88:.06 (weathered grey; from #f2efe6) | grey unpainted or weathered fronts on 2 photos (Vipavski Križ, Ajdovščina, both overcast) |
| svn-littoral-village-row, svn-karst-stone-house | stone and warm render | limestone #a69c87 | no change | **single photo**; within #c9c4b8 once shade is allowed |
| svn-barn-with-timber-loft (wall) | #5a4030:.35 #3b2e25:.25 #8a7a6a:.25 #6b4a3a:.15 | grey weathered boards #828483 | no change | **single photo** |
| svn-alpine-house (timber) | timber gable implied by material | dark red-brown balcony #402a29 | no change | **single photo** |
| apartment, office, industrial looks | as current | cream block #ebecdf | no change | **single photo**; matches #f2efe6 |

## What the photos cannot settle
- Self-built houses (weight .34) and row houses: only 3 close photos; roof red shares unsettled.
- Karst and coastal stone villages: one limestone wall only.
- Socialist-era blocks: the category is almost all 1958-1963 black and white photos.
- Farm buildings (toplarji, cowsheds, zidanice) and industrial halls: none sampled.
- Narrow-street photos are side-lit; Kropa values are darker than the paint.
