# Photo colour check: the national Luxembourg looks (`national/lux.json`), combined from three regional passes (30 Dec 2026)

Sources: `lux-capital`, `lux-minett`, `lux-gutland-eislek` (each with colours.md, provenance.csv and sheets/).
120 Wikimedia Commons thumbnails, 18 generator calls and 2 shared category-name checks; no refusal, no STOP.
Readings are `boxf.py` boxes (linear-light mean, darkest 25% and brightest 10% of pixels dropped) plus eye
counts of fronts and roofs; lightness +-15%. Shared `intl-*` looks: no clear Luxembourg difference seen.

## What every region shows
- **Render is not cream and white only.** Fronts counted: capital 33, Minett 53, Gutland-Éislek 61 (147).
  White or off-white 32 (.22), cream or pale yellow 22 (.15), yellow ochre or orange 17 (.12), pink, salmon,
  coral or terracotta 16 (.11), grey, grey-beige or pale blue 22 (.15), sandstone ashlar 13 (.09), tan or
  brown 9, red brick 6 (Minett only), oxblood render 5, other 5. The national palettes have no pink or
  salmon at all except moselle's #a8503f, and their yellow is the pale #e6d2a3.
- **Salmon and pink** run from the capital (Bonnevoie, Limpertsberg) through the Minett (Differdange,
  Niederkorn, Kayl) to the Moselle (Remich) and the north (Hupperdange, Marnach). Sunlit #bd7054 (coral) to
  #c19f8d (pink); overcast #a18783-#a28e8a.
- **Yellow ochre** sunlit #e0b97e (capital), #bc9968 (Pétange), #c89a66 (Junglinster farm). The Swiss pass
  used #d8bc84 for the same render; it is reused here so that the two countries stay comparable.
- **Sandstone** (Luxembourg yellow sandstone) reads yellow-olive #b7a37d, #a09469, sunlit #d2b689.
- **Slate**: 52 of 55 readable roofs. Sunlit pitched slate reads #424c58-#555f6b, sky-lit mansards and
  overcast roofs #717276-#a1a5ac. #3d424b (the darkest common entry) fits sunlit pitched roofs; mansards read
  lighter. The national data use two slate bases: most looks use the street palette (#3d424b-led), while
  lux-mansard-shop-house and the capital's own looks use the aerial `luxembourg` palette (#92929b-led).
  The parent should pick one basis.

## Proposal (national looks; the parent decides national vs regional copy)
| national look | regions using it | current (short) | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|---|
| gutland-village-house, gutland-village-row-house (wall) | GE .16/.28, CAP .08/.03 | #f1efe6:.38 #e6dcc6:.30 #e6d2a3:.14 #d2c0a0:.10 #cfccb9:.08 | GE villages: white 15, cream 8, grey/blue 8, pink 6, ochre 5 of 51 | #f1efe6:.32 #e6dcc6:.20 #e6d2a3:.12 #cecbc3:.10 #d2c0a0:.07 #d9b2a6:.08 #d8bc84:.06 #b9c6d8:.05 | pink, ochre and pale blue; **eye count, 51 fronts** |
| gutland-long-farmhouse, -half-hip-farmhouse, -courtyard-farm (wall) | all three (.36-.38, .20-.22, .12-.13) | #f1efe6:.35 #e6dcc6:.28 #e6d2a3:.12 #d2c0a0:.10 #b8a38a:.10 #cecbc3:.05 | 13 farms: white/cream/grey 8, terracotta 2 (Holzem; Bertrange), raspberry 1, ochre 1, green 1 | #f1efe6:.30 #e6dcc6:.24 #e6d2a3:.10 #d8bc84:.08 #d2c0a0:.08 #cecbc3:.06 #a96749:.06 #b8a38a:.04 #803839:.04 | big farms are often strongly coloured; **eye count, 13 farms; boxes** |
| gutland-long-farmhouse etc. (roof) | all three | #3d424b:.55 #33363b:.25 #5a5f66:.20 | slate on 9 of 10 farms; one fresh orange tile (#c37c5e) | no change | fits; the clay_pantile share (.10) is about right |
| gutland-mansard-town-house, gutland-mansard-flats (wall) | MIN .22/.18, CAP .20/.15, GE .08/.05 | #e6dcc6:.40 #f1efe6:.30 #e6d2a3:.20 #cecbc3:.10 | Limpertsberg, Gare, Esch, Kayl mansard rows: cream, white, ochre, sandstone, salmon | #e6dcc6:.30 #f1efe6:.22 #e6d2a3:.16 #d8bc84:.10 #cecbc3:.10 #cf9a80:.06 #c9a877:.06 | ochre, salmon and a sandstone tone; **eye count, ~20 fronts in 2 regions** |
| gutland-older-town-flats (wall) | all (.15-.17) | #e6dcc6:.35 #f1efe6:.25 #d2c0a0:.20 #cecbc3:.20 | older blocks: cream, white, tan, salmon | #e6dcc6:.30 #f1efe6:.22 #d2c0a0:.15 #cecbc3:.15 #d8bc84:.08 #cf9a80:.06 #a28875:.04 | as above, plus Minett tan; **eye count** |
| moselle-main-street-shop-house (wall) | GE .40, CAP .28, MIN .28 | #e6dcc6:.28 #f1efe6:.24 #e6d2a3:.14 #d2c0a0:.12 #cecbc3:.10 #a8503f:.07 #b9c6d8:.05 | shop streets (Remich, Echternach, Mersch, Esch, Dudelange, Bonnevoie): pink, ochre, pale blue, oxblood beside cream | #e6dcc6:.24 #f1efe6:.22 #e6d2a3:.13 #cecbc3:.09 #d8bc84:.08 #d9b2a6:.08 #d2c0a0:.06 #a8503f:.05 #b9c6d8:.05 | a pink and an ochre; **eye count, 3 regions** |
| moselle-sandstone-shop-house (wall) | CAP .16, GE .15 | #c9a877:.45 #cdbf9f:.35 #b5a98f:.20 | sandstone fronts #b7a37d, #a09469, sunlit #d2b689, #bc9968 | #c9a877:.40 #b8a37c:.25 #d2b689:.15 #cdbf9f:.10 #a09469:.10 | yellower; less grey-beige; **boxes, 13 fronts** |
| lux-mansard-shop-house (wall) | MIN .24, CAP .16 | #e6dcc6:.40 #f1efe6:.25 #d2c0a0:.15 #e6d2a3:.10 #cecbc3:.10 | as the mansard town house | #e6dcc6:.30 #f1efe6:.22 #e6d2a3:.13 #d8bc84:.10 #cecbc3:.10 #cf9a80:.07 #d2c0a0:.08 | same evidence |
| gutland-postwar-house, -estate-house-l, -postwar-row-house, -hipped-bungalow (wall) | all (.22-.32 of houses) | white-led | few post-war houses in these categories (Mersch row: blue-grey, grey-beige, tan, white; Lieler, Eschweiler white) | no change | **too few photos**; the Mersch row suggests a pale blue entry later |
| slate roofs (gutland-*, moselle-*; #3d424b-led) | all | #3d424b:.50 #33363b:.30 #5a5f66:.15 #7d858c:.05 (typical) | sunlit pitched #424c58-#555f6b; sky-lit mansards and overcast #717276-#a1a5ac | #3d424b:.40 #4a5260:.15 #5a5f66:.20 #33363b:.15 #7d858c:.10 | add a sky-lit blue-grey and lift mid-greys; or adopt the aerial basis; **boxes, 12 roofs** |
| gutland-timber-board-barn (wall) | all (.05-.07) | #7a6a55:.40 #8a8478:.35 #5a4a3c:.25 | one Bettembourg barn: near-black weathered boards | no change | **single photo** |
| gutland-residence-*, -rendered-slab-block, lux-postwar-flat-roof-block, lux-infill-flat-roof-house, gutland-flat-roof-dark-house, offices, workshop | all | white/grey-led | Bertrange 2010s apricot and white; Eschweiler white; Esch 2010s white | no change | few photos |

## What the photos cannot settle
- Post-war houses, flat-roofed residences, offices and sheds: almost none in these categories.
- Pink, salmon and pale blue hexes: most readings are overcast or shade; shares are firmer than colours.
- Which slate basis (street or aerial) the renderer expects; the two differ by about 2.5x in lightness.
