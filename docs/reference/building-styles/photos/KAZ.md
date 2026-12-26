# Photo colour check: Kazakhstan (kaz-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Kazakhstan (26 files; several merchant-house
  monuments and snow scenes, skipped), Streets in Almaty (50), Residential buildings in Almaty (5),
  Streets in Kazakhstan (29), Streets in Astana (18). 40 thumbnails (800 px) downloaded. No refusal,
  no STOP. Winter and snow photos were left out. Provenance: `provenance.csv` (40 rows; most
  Cyrillic and Kazakh titles are saved under hashed names such as `u47b3775e56.jpg`; two Almaty
  street titles collided as `2026.jpg`, so the second is `2026_hdcc320b3.jpg`; see the `title`
  column).
- **Photos sampled: 40 looked at; 15 box samples accepted from 12 photos.** One box pass (37 boxes,
  `sheets/spec.txt`, `s1.txt`, `s2.txt`); 14 rejected by the rule `bin/pickhex.py`, 8 dropped by
  eye after drawing the boxes (`sheets/b/`, `sheets/bx0.jpg`, `bx15.jpg`): sky, trees, shaded
  tower sides, an underexposed overcast wall, a shaded porch. Accepted list: `sheets/samples.txt`.
  Contact sheets `sheets/g*.jpg`.
- Mix (40): **Almaty streets 20** (private-house quarters and new blocks), **villages and small
  towns 13** (Karaganda region, East Kazakhstan, Almaty region, Balkhash, Konyrat), **Astana 4**,
  **close-ups 3**. Many are road views where houses are small or behind fences and trees.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Village and private houses, walls**: blue painted planks #6386a0 and lilac #c1b9db (one house,
  Osakarov), vivid green painted planks #087805 (Raiymbek), grey render #9b9397 (Zhanaturmys),
  white #a8a19b (Dauletkerey St., overcast). Visual: white or pale walls on 6 house photos,
  painted colour walls (blue, green, lilac) on 3, a pink new house wall (Qoyandy).
- **House roofs**: bright red metal tile #b34a4b (Almaty cottages), #b45566 (Zhanaturmys
  neighbours); galvanised metal, sky-lit #a8b2c5; dark brown shingle #644d52 (Karaganda). Visual
  count over 15 roofs: grey metal or asbestos 8, bright red metal tile 6, dark shingle 1.
- **Apartments and new blocks**: white #b7afab and beige #89837f (Zhuldyz, overcast), five-storey
  sand-lime brick block #7f7c7c (overcast), new block brick #7d757b (shade).
- **Other**: concrete-block building #a69990, cream-ochre render #d6b48f (Almaty service yard).
- No industrial, farm or Soviet panel block was measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| kaz-kottedzh-brick, kaz-stone-faced-cottage, kaz-townhouse-new, kaz-brick-duplex-new (roof) | #7a3a30:.40 #5a3028:.20 #3a4a3a:.20 #3f4a5a:.10 #6a4a3a:.10 | bright red metal tile #b34a4b #b45566; dark shingle #644d52 | #b04a4c:.30 #7a3a30:.20 #5a3028:.10 #644d52:.10 #3a4a3a:.15 #3f4a5a:.10 #6a4a3a:.05 | new-house red metal tile is much brighter than #7a3a30 (2 photos measured, 6 seen) |
| kaz-silicate-brick-house (roof) | #9a9a94:.38 #84847e:.23 #b0aea6:.15 #7a3a30:.23 | as above | replace #7a3a30:.23 by #b04a4c:.15 + #7a3a30:.08 | same evidence |
| village roofs (`#9a9a94:.50 #84847e:.30 #b0aea6:.20`: whitewashed, adobe, two-flat, four-flat, farmstead) | as left | galvanised metal #a8b2c5 (sky-lit); grey on 8 of 15 roofs (visual) | #9a9a94:.45 #84847e:.25 #b0aea6:.20 #b04a4c:.10 | grey dominates as in the pack; red tile also on village and suburban houses (visual, 3 photos) |
| kaz-whitewashed-house, kaz-village-farmstead-house (wall) | #f2efe6:.50 #e8e4d8:.30 #dfe6ea:.10 #e6dcc0:.10 | white walls; blue #6386a0, lilac #c1b9db, green #087805 painted | #f2efe6:.45 #e8e4d8:.25 #dfe6ea:.10 #e6dcc0:.08 #8aaac4:.06 #c8c0dc:.03 #4a9a50:.03 | painted plank walls on 3 photos; **lilac and green each rest on a single photo** |
| kaz-timber-house-north (wall) | #6b5a48:.30 #8a7460:.20 #5f7a8a:.20 #6a8a6a:.20 #4a4036:.10 | blue #6386a0 (Osakarov) | no change | the pack already has painted blue and green; one photo |
| kaz-dark-brick-cottage (roof) | #3a3838:.50 #4a3a34:.30 #5a3028:.20 | dark brown shingle #644d52 | no change | close enough (**single photo**) |
| kaz-khrushchevka-brick, kaz-four-flat-row (wall) | #d9d6cc:.42-.50 #c8c5bb #e4e1d8 (#a8563c) | sand-lime brick #7f7c7c (overcast) | no change | consistent in hue; overcast lightness (**single photo**) |
| kaz-new-frame-block, kaz-new-residential-tower (wall) | creams, #d8d4cc, #b0aca2, #c98a5a | white #b7afab, beige #89837f, brick #7d757b, cream-ochre #d6b48f | no change | consistent (3 photos) |
| shops, offices, industrial, farm | as current | none measured | no change | not settled |

## What the photos cannot settle
- Two-flat state-farm houses (attached weight .58) and adobe houses of the south: seen only at a
  distance on village roads, not measured.
- Soviet panel blocks, factory halls, livestock sheds, sheep-wintering sheds, grain stores: no
  measured photo.
- The north and the west (Aktobe, Atyrau, Petropavl) are missing; the sample leans to Almaty.
- Many walls were small, shaded or overcast; lightness is uncertain (treat as +-15%).
