# Photo colour check: Slovakia (svk-country 0.2.0), second attempt (26 Dec 2026, from 01:20 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Slovakia (50 files, mostly the heritage
  towns Bardejov and Banská Štiavnica), Apartment buildings in Slovakia (50), Houses in Bratislava
  (14), Single-family houses in Slovakia (0), Streets in Slovakia (50, mostly village streets in
  the Lučenec and Veľký Krtíš districts). 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows).
- **47 samples from 27 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule `bin/pickhex.py`; three passes (two roof
  boxes re-placed with `bin/cells.py`); 16 boxes rejected by the rule, 13 dropped by eye (sky,
  windows, trees, shade, an over-exposed white metal roof).
- Not sampled: distant estates (Giraltovce, Humenné, Rúbanisko), Palisády facade (rejected),
  chalets at Selce, Vrakuňa house (boxes off target), Bardejov old square from the tower (one of
  two views only).
- Mix (40): **16 village streets and village houses** (south-central and east), 9 heritage-town
  views (Bardejov, Banská Štiavnica), 11 apartment estates (panel blocks, a 1950s block),
  2 Bratislava old-town streets, 2 mountain chalets.

## By class (measured)
- **Village houses (14 photos, 27 samples)**: walls cream and yellow #fdeaa3, #f7e6bd, #feecc5
  (peach), #dccdb3, #d2b796; white #f8f7f6; grey-blue #afc0ce (one photo); overcast cream
  #939175. Roofs: orange clay or concrete tile sunlit #dd7a58, #d48d77, #c67d65, #e6aa80, #f4b598;
  brown-red tile #a47057, #926d5b, #76513f, #6e4d46, #7f4d3f; red tile #ae6357; red-painted metal
  #7e3136; old grey tile #a99884; pale fibre-cement shingle #ece3d4; dark #605354 (overcast).
  Counting by eye on the village street photos, about 4 in 5 roofs are orange to brown-red tile,
  1 in 5 grey or dark; dark anthracite tile is rare.
- **Heritage towns (6 photos, 10 samples)**: white gables #c1c0c5, #c6c3c2; strong ochre #dba34e;
  roofs weathered tile #795740, #853b2b, #9f767b, #773f26; red metal #c78f85; grey metal #7e7674;
  log wall #7d6953, dark wood gable #432b2b.
- **Panel estates (5 photos, 11 samples)**: repainted insulated panels in olive yellow #8a8861,
  yellow #a49672, brown #766c63, #797166, red #64332c, red base #885559, pink-grey #918e90, white
  #dfdddf; unpainted grey panel #66646a. 1950s rendered block yellow #9f9780.
- **Chalet**: black-stained boarding #2d313a (one photo).
- Bratislava: orange tile roof #eb9966; facades in shade, not measured.
- No industrial or farm-building photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| tiled-roof house looks (svk-long-village-house, svk-gable-house-eighties, svk-dvojdom, svk-attic-house-recent, svk-brick-block-fifties) | #a5492f:.35 #7a3b2a:.15 #6b4a3a:.15 #3d3f43:.25 #8c8c88:.10 | orange tile #dd7a58 #d48d77 #c67d65; brown-red #a47057 #926d5b #76513f; 1 dark roof in 14 photos | #d27a58:.25 #a5492f:.20 #8a5a44:.20 #6b4a3a:.10 #3d3f43:.12 #8c8c88:.08 #a99884:.05 | bright orange tile missing from the pack; anthracite at .25 not seen on village streets (14 photos) |
| svk-square-house (roof) | #8c8c88:.35 #a5492f:.25 #7a3b2a:.20 #3d3f43:.20 | pale shingle #ece3d4, grey metal #7e7674, tile as above | #8c8c88:.30 #d27a58:.15 #a5492f:.15 #7a3b2a:.15 #3d3f43:.10 #d8d2c4:.15 | pale fibre-cement shingle seen on old houses (**single photo**, Rykynčice) |
| svk-long-village-house (wall) | #f2efe6:.35 #e8dcc0:.20 #ead9a0:.20 #c5d2b8:.10 #d6d6d2:.15 | cream and yellow stronger: #fdeaa3 #f7e6bd #feecc5 #d2b796 | #f2efe6:.30 #e8dcc0:.20 #f3dc9c:.20 #c5d2b8:.07 #d6d6d2:.10 #f5dcc0:.08 #b0c0cc:.05 | yellow and peach washes on 5 photos; grey-blue **rests on a single photo** |
| svk-town-square-house, svk-town-shop-house (wall) | #ead9a0:.25 ... #d9b36c:.10 #b8c7d6:.08 | white gables #c1c0c5; strong ochre #dba34e | #d9b36c -> #dba34e:.12 (from #ead9a0, .25 to .23) | ochre front much stronger than #d9b36c (**single photo**, Banská Štiavnica) |
| intl-precast-apartment-block in svk (no svk panel look) | none in this pack | repainted panels olive, yellow, brown, red, pink-grey; grey bare panel | propose an svk panel look or overlay: #a49672:.20 #8a8861:.15 #786e64:.20 #918e90:.15 #dfdddf:.15 #66646a:.10 #6a3530:.05 | 5 panel photos; colour bands are typical of re-clad paneláks (**schema owner to decide**) |
| svk-log-house (wall) | #3b2e25:.40 #5a4030:.30 #6b4a3a:.20 #8a7a6a:.10 | log #7d6953; gable #432b2b | no change | **single photo** each |
| white and cream render elsewhere; fifties block; farm and industrial looks | as current | #f8f7f6 #dfdddf; #9f9780 | no change | consistent, or no photo |

## What the photos cannot settle
- Village sample leans to the south-central Hungarian-speaking districts (Lučenec, Veľký Krtíš);
  the north-west, Orava, Spiš and the Záhorie lowland are thin or absent.
- Recent catalogue houses, kocka cube houses, row houses: almost no clear photo.
- Industrial halls, cooperative cowsheds, offices: no photo.
- Panel colours: the share of repainted versus bare panels is not countable from 5 photos.
