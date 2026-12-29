# Photo colour check: che-ticino 0.1.1 (lakes, town cores, northern valleys), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. 6 generator calls: Houses in the canton of Ticino, Streets in Lugano, Streets in
  Locarno, Valle Verzasca, Streets in Bellinzona, Buildings in Ascona. 40 thumbnails (800 px), all 200;
  no refusal, no STOP. `provenance.csv`.
- Mix: 8 Ascona (old town, lake front, 2 new shop blocks), 9 Locarno, 7 Bellinzona, 5 Lugano, 8 villages
  and valleys (Cugnasco, Melide, Fescoggia, Verdasio, Palagnedra, Morbio Inferiore, a "casa tradizionale",
  Verzasca), 3 Verzasca views. Unusable: 2 aerial valley views, a waterfall, a fresco close-up, a flooded
  street, a lake-front park, a colonnade interior. No rustico close-up except one stone house (Casa della
  Lana) and one riverside rustico at distance.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`); almost all sunny. Lightness +-15%.

## Samples
- **Town render** (eye count, 45 fronts in Ascona, Locarno, Bellinzona, Lugano, Melide): white or cream 13,
  yellow or ochre 11, salmon, peach or apricot 8, rose pink 5, red or oxblood 3, grey (new blocks, stone) 3,
  blue or teal 2. Measured, all sunlit: coral-pink #e07c86-#e88b93 (Ascona Via Borgo 28); red #c96e6a-#d26358
  (Via Borgo 17); yellow ochre #bc9d68-#d1bc9c (Via Borgo 51), #cdb073-#d8c69d (Locarno Torretta),
  #bfa476-#d3bf95 (Bellinzona); orange ochre #bb7840-#cb8e4a (Picswiss villa); cream #e0d8c6-#ede8dd
  (Lugano), #cbbea4-#d3c5a6 (Verdasio); rose #c7a69e (Locarno, half shade); blue #7a9bc0 and #3590c7
  (Ascona); teal #5f93a0-#77adb7 (Locarno).
- **Stone**: gneiss house walls warm grey #9b8c71-#a29379 (Cugnasco), light grey #c4c1bf-#dad6d4 sunlit
  (Verzasca, Casa della Lana), #888585 in shade.
- **Roofs**: barrel tile weathered brown-grey #947d6c-#967667 (Picswiss villa), #a19793-#a79d98 (Lugano,
  sunlit); stone slabs dark grey #3c3f3f-#6f6e69 (Cugnasco, half shade); 2 new flat-roof blocks.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-ti-nucleo-house, -arcaded-town-house, -old-town-palazzo (wall) | #f1e9d8:.28 #e8d5a9:.24 #e3bf9a:.16 #d99f86:.10 #f4f1ea:.12 #c9b79a:.10 | white/cream 13, yellow/ochre 11, salmon/peach 8, rose 5, red 3, blue 2 (of 45) | #f1e9d8:.18 #e8d5a9:.12 #d4b878:.14 #c98f52:.06 #e3bf9a:.12 #d99f86:.08 #d89a98:.10 #c06a60:.06 #f4f1ea:.08 #c9b79a:.03 #7a9bc0:.03 | stronger yellow and ochre, a rose and a red are the Ticino town look; the palette is a pale version of it; **cells, 12 photos** |
| che-ti-rendered-house, -hipped-villa, -house-l-plan, -hipped-palazzina (wall) | #f1e9d8:.30 #e8d5a9:.25 #e3bf9a:.15 #d99f86:.10 #f4f1ea:.20 | villas: cream, ochre, orange-ochre, peach | #f1e9d8:.24 #f4f1ea:.16 #e8d5a9:.18 #d4b878:.12 #e3bf9a:.12 #d99f86:.10 #d89a98:.08 | add yellow ochre and rose; less saturated than the cores; **eye count, 8 villas** |
| barrel-tile roofs (pack-wide) | #a0563c:.35-.45 #8a4b38:.27-.35 #b5714f:.10-.20 ... | weathered brown-grey #947d6c-#a79d98 | #9a7e6c:.30 #a0563c:.20 #8a4b38:.20 #b5714f:.10 #6f6a62:.12 #5a5653:.08 | old barrel tile is much greyer than the fresh-tile hexes; **cells, 2 sunlit roofs + eye on 10** |
| che-ti-stone-valley-house, -stone-nucleo-house, -rustico, -stone-barn, -grotto (wall) | #8c8478:.50 #a39a8c:.30 #6f685e:.20 | gneiss #9b8c71-#a29379 warm, #c4c1bf-#dad6d4 sunlit | #a39a8c:.35 #8c8478:.30 #c4c0bb:.15 #9e8e74:.10 #6f685e:.10 | sunlit gneiss lighter, some warm; **cells, 2 photos** |
| stone-slab roofs (che-ti) | #7a756c:.50 #8f8a80:.30 #6a6259:.20 | dark grey slabs #3c3f3f-#6f6e69 | #6f6e69:.35 #7a756c:.30 #55554f:.20 #8f8a80:.15 | darker; **single photo, half shade** |
| che-ti-postwar-flat-block, -exposed-concrete-block | as pack | Morbio and Ascona new blocks white, grey, blue-grey | no change | **2 photos** |

## What the photos cannot settle
- Rustici and stone barns of Maggia, Verzasca and Blenio: almost none close.
- Leventina log houses: none.
- Ascona's colours may be brighter than the average town; Bellinzona and Locarno are calmer.
