# Photo colour check: chn-north-east 0.1.1 (Liaoning, Jilin, Heilongjiang), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in three shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Houses in/Villages in Heilongjiang, Jilin, Liaoning" do not exist).
  6 generator calls: Streets in Changchun, Streets in Harbin, Buildings in Harbin, Buildings in
  Qiqihar, Buildings in Shenyang, Buildings in Liaoning. 40 thumbnails (800 px), every request 200;
  no refusal, no STOP. `provenance.csv` (40 rows).
- Mix: 19 Changchun street views (2002-2023), 11 Harbin (streets, snow, 2 historic), 5 Qiqihar
  (villa estate, walk-ups; `ufe5a2e0aa1` and `uee2a461135` are the same photo under two titles),
  2 Shenyang, 1 Liaoning farmhouse (Hujia), 1 Liaoning old brick block. Unusable: 1 newspaper scan,
  1 smog view, 2 snow-glare or dusk views, 1 purple-cast block.
- **No rural house with a steel roof** in any listing: the two added steel-roof looks are not
  covered. Commons holds north-east China mainly as city streets.
- Readings: `sheets/spec.txt` box pass (16 of 28 kept by `pickhex`, several boxes off target on
  inspection) and a **cell-grid pass** (`cellsel.py`, 10x10 cells read off `sheets/g*.jpg`);
  the hexes below are the cell readings. Lightness +-15% (summer haze, overcast in Harbin).

## Samples (cell-grid readings, lit cells only)
- Painted walk-ups (5-7 storeys): peach #dfb695 (er_you_jie, Changchun), salmon pink #d2b09f
  (Wanbao Hutong), pale cream #c4c1af (Qiqihar), cream #b0a99b (er_you_jie), beige #b5ada4 and tan
  #a0968e (Yongchun Rd), grey render #9b9287 (Dong Si Tiao), grey-beige tile #6f7575 (overcast).
- Red-brick walk-ups and blocks: brick with mortar reads mauve-brown #8a7a7a (lit, 丙十七路 tower),
  #74605d (3-storey brick office), #643e2b (shaded block), never the orange #a8523a.
- Eye count of walk-up and mid-rise blocks on 16 street views: painted or tiled 15 (beige or cream
  8, pink/salmon/peach 4, grey 2, white 2), red brick 5.
- Old Russian-era shop (Harbin): pale yellow #bdb791. Qiqihar villa estate: dark red brick and
  cream walls, red-brown tile roofs (eye); cream #9c9b8b under snow light. Farmhouse (Hujia, Liaoning):
  white tile wall #b1a79e, roof not visible (**single photo**).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-seven-storey-slab (wall, added) | #a8523a:.45 #9a4a38:.30 #b8684a:.25 | brick blocks read mauve-brown #74605d-#8a7a7a; about 1 in 4 blocks brick, the rest painted | #8a5e52:.35 #a8523a:.25 #7a5e58:.20 #b8684a:.20 | mortar and soot darken NE brick; **3 photos, cell-grid**; the painted majority is already carried by the painted walk-up look |
| chn-walkup-slab-painted (wall) | #e8dcc0:.20 #d8c8a8:.20 #e4c8b8:.15 #e0c890:.10 #c8b898:.15 #d8d4cc:.10 #b8846a:.10 | peach and salmon in 4 of 15 painted blocks, beige/cream 8 | #e8dcc0:.20 #d8c8a8:.20 #e4c8b8:.10 #dcb294:.10 #e0c890:.05 #c8b898:.15 #d8d4cc:.10 #b8846a:.10 | Changchun peach (#dfb695) and salmon (#d2b09f) are stronger than #e4c8b8; **cell-grid, 2 photos** for the hexes, share by eye |
| chn-steel-roof-brick-house, chn-steel-roof-brick-row (added) | as drafted | no rural photo | no change | not covered by any listing |
| chn-north-brick-house, farm looks | as country (photo-checked) | no rural house close up; one white-tile farmhouse | no change | **single photo** |
| towers, offices, shops, sheds | as country | tan and pink-grey towers far off | no change | nothing that differs from the country check |

## What the photos cannot settle
- The two added steel-roof looks (red and blue steel roofs on brick houses): no village photo.
- Roof colours in general: flat roofs on blocks; pitched roofs seen only in the Qiqihar villa estate.
- Industrial sheds (many in Changchun and Shenyang): only far glimpses of blue roofs.
- Lightness: haze and snow light; use the readings as relative evidence.
