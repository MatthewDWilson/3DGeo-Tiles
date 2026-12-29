# Photo colour check: the 25 national Swiss looks (`national/che.json`), combined from seven regional passes (30 Dec 2026)

Sources: `che-mittelland`, `che-romandie`, `che-prealps`, `che-jura`, `che-graubunden`, `che-ticino`,
`che-valais` (each with colours.md, provenance.csv and sheets/). 280 Wikimedia Commons thumbnails, 42 generator
calls and 3 shared category-name checks; no refusal, no STOP. Readings are cell-grid means in linear light
(`cellsel.py`), plus eye counts of fronts and roofs; lightness +-15%.
Graubünden, Ticino and Valais have their own copies of the rendered house, row house, pair and post-war
block; the national looks below matter most for the Mittelland, Romandie, Jura and Pre-Alps.

## What every region shows
- **Clay-tile roofs are weathered**: 10 of 13 readable roofs in the Mittelland, 12 of 16 in Romandie and
  most in the Jura read brown or brown-red #6f605b-#a28372 (cells); fresh orange-red (#8d543b in sun) is
  about 1 roof in 5. Every national clay-tile palette leads with #8a4b38, which matches only fresh tile.
- **Render is not only white**: white or off-white is about half of the fronts in the Mittelland (17/31),
  a third in Romandie (10/31) and the Jura (13/40). Cream, yellow ochre, peach, salmon and pink make up most
  of the rest, rising westward and southward. The palettes have cream and buff but almost no yellow ochre,
  peach or pink.
- **Old timber** in the Pre-Alps, Graubünden and Valais reads lighter on its sunlit side than the
  near-black entries (regional notes); the national timber looks match the Mittelland only.

## Proposal (national looks; the parent decides national vs regional copy)
| national look | regions using it | current (short) | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|---|
| che-ml-rendered-gable-house, -rendered-row-house, -semi-detached-pair (roof) | ML, PA, JU, RO (+own copies GR, TI, VS) | #8a4b38:.40 #6e4a3c:.25 #a65a3c:.10 #5a5653:.15 #7b776f:.10 | weathered brown #6f605b-#a28372 on 3 of 4 roofs (ML, RO, JU) | #8a4b38:.22 #8a6a5c:.25 #957563:.12 #6e5a50:.12 #6e4a3c:.09 #5a5653:.12 #7b776f:.08 | weathered tile; **cells, 30+ roofs in 3 regions** |
| che-ml-rendered-gable-house, -rendered-row-house, -semi-detached-pair (wall) | as above | #f2efe6:.32 #e6dfcf:.27 #d8cdb4:.16 #c9c4b8:.11 #e3d2a8:.09 #b9a48a:.05 | ML: whiter; RO, JU: ochre, apricot, pink | #f2efe6:.34 #e6dfcf:.20 #c9c4b8:.12 #e3d2a8:.10 #d8bc84:.08 #e6cdb4:.08 #d8cdb4:.08 | a yellow ochre and a peach; regional packs may weight them up (RO, JU) or down (ML); **eye count, 100 fronts** |
| che-ml-interwar-hipped-villa, -interwar-terrace, -village-inn (roof) | ML, RO, JU, PA (inn) | #8a4b38:.40-.45 #6e4a3c:.25-.40 ... | as above | move .20-.25 from #8a4b38 to #8a6a5c | same weathering |
| che-ml-block-edge-tenement (wall) | ML .18, RO .17, JU .12, GR, PA .06 | #e2dccd:.28 #d5cfc2:.22 #e0cfa5:.20 #c2bdb2:.15 #b0aaa0:.15 | Zurich: pink, salmon; La Chaux-de-Fonds: ochre, salmon; Neuchâtel yellow stone | #e2dccd:.24 #d5cfc2:.18 #e0cfa5:.14 #c2bdb2:.10 #b0aaa0:.08 #dcb4a4:.10 #d8bc84:.10 #e6cdb4:.06 | pastel and ochre city blocks; **cells, 8 photos in 2 regions** |
| che-ml-old-town-shop-house (wall) | all 7 (.20-.30) | #f0ede4:.25 #e2dccd:.25 #e0cfa5:.20 #d9b9a0:.10 #c9d0c0:.10 #c2bdb2:.10 | old towns (Basel, Aubonne, Porrentruy, Chur, Sion, Bellinzona): white, cream, ochre, pink, a few red | #f0ede4:.22 #e2dccd:.20 #e0cfa5:.16 #d8bc84:.10 #d9b9a0:.10 #dcb4a4:.07 #c9d0c0:.07 #c2bdb2:.08 | add ochre and pink; Ticino may want its own copy (much stronger colours); **eye count** |
| che-ml-old-town-shop-house (roof) | all 7 | #6e4a3c:.40 #8a4b38:.35 #56514d:.25 | old-town roofscapes (La Chaux-de-Fonds, Porrentruy, Basel, Chur) brown-red weathered | #8a6a5c:.30 #6e4a3c:.30 #8a4b38:.20 #56514d:.20 | weathered; **cells, 4 roofscapes** |
| che-ml-rendered-farmhouse (wall) | RO .32, ML .27, JU .12, TI, PA, VS | #efeadc:.55 #d9d0bb:.30 #c9c4b8:.15 | ML: white or yellow; JU: bright white (#e4e3df-#f5f4f2 sunlit); RO: white, cream | #efeadc:.50 #d9d0bb:.25 #c9c4b8:.12 #d8c091:.13 | a yellow entry; white is right; **cells, 10 farms** |
| che-ml-timber-barn (wall) | ML .19, JU .16, RO .14 | #6b4f3a:.40 #8a6f55:.25 #4d4038:.20 #7a2e22:.15 | Bernese and Jura barns dark brown #463727-#5b4e46; one ochre-painted barn | no change | fits; the oxblood share is unconfirmed (no red barn seen) |
| che-ml-dark-timber-house (wall) | ML, PA, RO, JU, TI | #4a3a2e:.35 #3a3632:.30 #2e2c2b:.15 #6b4f3a:.20 | Fribourg farm grey-brown #6a6257 (shade); Pre-Alps warm brown | #4a3a2e:.30 #3a3632:.25 #6b4f3a:.25 #84664f:.10 #2e2c2b:.10 | a warm sun-side entry; **cells, 3 photos** |
| che-ml-timber-clad-row-house (wall) | PA .12, GR, VS .10, ML .09 | #8a6f55:.30 #8f8a80:.25 #6b4f3a:.20 #4a3a2e:.15 #7a2e22:.10 | Pre-Alps and Davos board fronts warm brown #84664f | #8a6f55:.30 #84664f:.15 #8f8a80:.20 #6b4f3a:.20 #4a3a2e:.10 #7a2e22:.05 | warm brown; **cells, Pre-Alps** |
| che-ml-stone-commercial-house (wall) | JU .17, ML .15, RO .15 | #c9c0a8:.35 #b8b49c:.30 #a9a88f:.20 #d8cdb4:.15 | Neuchâtel yellow stone #b5a27a-#d0b781; Geneva and Lausanne grey-beige | national: no change; Jura copy: #c8a970:.40 #d0b781:.25 #b89b6f:.20 #c9c0a8:.15 | the yellow is Neuchâtel's, not national |
| che-ml-new-residential-tower (wall) | all 7 | #d5cfc2:.35 #a09a90:.25 #f0ede4:.20 #4a4b4d:.20 | Chur towers cool grey-white #99a0a2 (2 photos) | no change | too few towers |
| che-ml-flat-roof-house, -flat-roof-row-house, -insulated-flat-roof-block, -postwar-gable-block, -pitched-block-1980s, -postwar-shop-and-flats, -rendered-office, -rendered-trade-building, -new-gable-house-l-plan, -interwar villas (wall) | all | white-led palettes | new blocks white, grey, cream (Basel, Zurich co-op, Sion, Davos, Morbio) | no change | fits; few photos |
| che-ml-granary, -sawtooth-brick-factory | ML, RO / all | as is | none seen | no change | not seen |

## What the photos cannot settle
- Flat roofs (gravel, green): no photo shows one from above; the Zurich roof product (survey che-55) stands.
- Industrial, office and tower looks: a handful of photos only.
- Frame colour of Riegel (oxblood or black), white masonry bases under log houses, and the board gables of
  Jura farms need fields the palettes do not have; flagged in the regional notes.
