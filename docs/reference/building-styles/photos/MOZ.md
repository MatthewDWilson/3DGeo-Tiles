# Photo colour check: Mozambique (moz-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 5 generator calls: Houses in Mozambique (14 files), Streets in Maputo (14), Buildings in Maputo
  (50), Buildings in Beira (19), Houses in Maputo (22). About a third of the listed files are
  1920s black-and-white "AFDCM" scans or 1900s postcards; all were skipped. 40 modern thumbnails
  (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: 6 rural houses (Zambezia village, Caia, Nampula area thatch and brick, Ribaue colonial),
  3 Chimoio or coastal houses, about 14 Maputo buildings (modernist predios, towers, offices,
  villas), 9 Maputo street or market scenes (little wall), 3 Beira buildings, 2 bairro drainage
  photos with a strong magenta cast (unused), 1 saturated, vignetted street (unused).
  Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1.jpg`, `bx2.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **13 readings from 13 of the 40 photos**: 7 box samples from 7 photos kept after checking every
  box by eye (15 passed the automatic rule; boxes on windows, balconies, fins or shade dropped),
  plus 6 **cell-grid readings only**. Linear-light means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Thatch (3)**: Zambezia grass #907358, Nampula old thatch #7f7b7b, coastal makuti #a49a8c
  (**cell-grid only**). Two of three greyer than #9a8660.
- **Rural walls**: sun-dried brick #974624 (**single photo**). Visual: red-brown earth walls on the
  Zambezia village photo.
- **Sheet roofs**: rusty #7a473d (Ribaue, **single photo**), close to the pack's #8a5a42.
- **Houses**: pale pink render #d3c5c7 (Chimoio; the two pink-house photos show one house);
  white #acb1b9 (Luabo, overcast). Visual: white villas on 4 photos.
- **Modernist predios and towers (Maputo)**: cream #e2d3b9 and white #c4b8b6, both
  **cell-grid only**; school cream #dcc9ac (**cell-grid only**). Visual: heavy grey-black
  weathering on 3 of about 8 predio photos (Glavni grad, Edificio Parque, Maputo 2026); every box
  on them hit balconies or shade.
- **Ochre and yellow**: Beira weathered ochre #efb46f; Maputo workshop yellow #d0b478
  (**cell-grid only**); yellow panels on Edificio Parque (visual).
- **Offices**: white render #d0cdc8 (**cell-grid only**).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| moz-adobe-house, moz-pau-a-pique-house, moz-machamba-house, moz-kitchen-hut, moz-macuti-row-house (roof, thatch part) | #9a8660 + #7d6c4c (.50-.60 / .25-.40) | #907358 #7f7b7b #a49a8c | within the thatch share: #9a8660:.45 #7d6c4c:.30 #858078:.25 | 2 of 3 thatch readings grey (one **cell-grid only**) |
| moz-modernist-predio, moz-predio-tall, moz-walkup-low, moz-modernist-flat-tower (wall) | #e8e2d2:.27 #d9d0b8:.27 #ecd9a0:.09 #e6b890:.09 #a9c8dc:.09 #c9c2b0:.18 | cream #e2d3b9, white #c4b8b6; grey-black weathering on 3 of ~8 | #e8e2d2:.25 #d9d0b8:.25 #ecd9a0:.09 #e6b890:.08 #a9c8dc:.08 #c9c2b0:.15 #8e8c88:.10 | weathering share is **eye judgement only**; cream/white readings **cell-grid only** |
| moz-old-town-house, moz-arcade-shop-building, moz-loja-row (wall) | pale yellow #ecd9a0, no strong ochre | ochre #efb46f; yellow #d0b478 | take .05 from #f2efe6 / #e8e2d2 for #e0b070:.05 | 1 box (**single photo**) + 1 **cell-grid** reading |
| moz-adobe-house, moz-brick-house (wall) | #a8744a #b8865a ... / #a8583a #b86a48 ... | #974624 | no change | **single photo**; between the two palettes |
| moz-plastered-house-veranda (wall) | ... #e6a8a0:.09 | pale pink #d3c5c7 | no change | **single photo** (one house) |
| sheet-roof looks (roof) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | rust #7a473d | no change | **single photo**; confirms the rust tone |
| moz-colonial-geminada, condominiums, villas, offices, warehouses, farm looks | as current | white render visual; office white #d0cdc8 | no change | too few readings |

## What the photos cannot settle
- Reed (caniço) houses, bairro terraces, room rows, barracas: no usable photo (bairro photos had a colour cast).
- Fibre-cement and tile roofs of the colonial pairs: none seen from above or close.
- Northern and coastal towns (Ilha de Moçambique, Pemba, Quelimane): absent.
- Weathered predio colours: visible but not measured.
- Absolute lightness: mixed hard tropical sun and overcast.
