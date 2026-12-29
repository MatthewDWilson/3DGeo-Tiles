# Photo colour check: che-mittelland 0.2.0 (Zurich, Basel, Bern, the plateau), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in two shared `categoryinfo` calls (`../any/api/cats_*.json`;
  the "Canton of X" spellings are missing, "the canton of X" exists). 6 generator calls: Houses in Zürich,
  Streets in Zürich, Houses in Basel, Houses in the canton of Zürich, Farmhouses in the canton of Bern,
  Streets in Bern. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 9 Bernese farms (Emmental, Wangen a. d. Aare, Frauenkappelen, Leuzigen, Jegenstorf, Huttwil), 8 Basel
  (old-town houses, a 2010s balcony block, villas), 9 Zurich city (Albisrieden, Altstetten, Affoltern,
  Wollishofen, Aussersihl, Friesenberg co-op estate), 11 canton Zurich villages (Andelfingen, Aesch,
  Adliswil, Wetzikon, farmhouses), 3 Bern. Unusable: 2 far landscape views, a Rhine panorama, a sunset
  street, a dark Bern roofscape, a 1900s black-and-white print. Bernese Oberland farm photos skipped (Pre-Alps).
- Readings: `sheets/spec.txt` box pass (8 of 16 boxes kept; the rest hit sky) and a **cell-grid pass**
  (`cells.py`/`cellsel.py` on `sheets/g*.jpg`). About half the photos are overcast or winter: white reads
  #a6a6a7-#bfc1bf there, #ece9dc-#f0ece0 in sun; lightness +-15%.

## Samples
- **Render walls** (eye count, 31 rendered fronts): white or off-white 17, light grey (pebble-dash or
  aged) 5, cream or yellow 4, pink, salmon or peach 4, red (one 2000s block) 1. Sunlit white
  #ece9dc-#f0ece0 (workers' house, canton Zurich, cells); peach #dec6ab-#e9d2b7 (Wollishofen, cells);
  yellow #d8c091 (Wangen, one clean cell); grey pebble-dash #a5a09a (Altstetten, cells, half sun).
- **Clay-tile roofs** (13 readable): weathered brown or brown-grey on 10, fresh orange-red on 2-3.
  Weathered: #8e695c (Wangen farm, box), #8f7368 (Friesenberg estate, cells), #7e7672 (Zurich farmhouse,
  cells), #706560, #6f605b (Wangen, Leuzigen, boxes), #625755 (Andelfingen, north slope, cells).
  Fresh: #8d543b (Emmental, cells), #c47e60 lit ridge (box, highlight). Basel old town: grey-brown
  #99897c-#887b70 (cells).
- **Bernese farmhouse timber**: #463727-#4f3528 (Emmental, sunlit, cells), #54382a (box). Two of the five
  big Bernese farmhouses have a white or yellow rendered house end under the same roof.
- **Riegel (half-timber)**: white infill everywhere; frames oxblood red-brown on 4 (Andelfingen,
  Frauenkappelen, Leuzigen x2), black on 2 (Aesch, Albisrieden). Blend #a19b9a (Andelfingen, cells).
- Painted board barn, ochre #8e7e56 (box, overcast; **single photo**). Shutters: dark green on most, oxblood
  on several, grey-blue on a few (door/shutter palettes are not checked here).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-ml-rendered-gable-house, -row-house, -semi-detached-pair (roof) | #8a4b38:.40 #6e4a3c:.25 #a65a3c:.10 #5a5653:.15 #7b776f:.10 | 10 of 13 tile roofs weathered brown #6f605b-#8f7368, fresh orange-red rare | #8a4b38:.25 #8a6a5c:.25 #6e5a50:.18 #6e4a3c:.10 #5a5653:.12 #7b776f:.10 | the palette is too red and saturated for old tile; **cell-grid + box, 13 roofs** |
| che-ml-interwar-hipped-villa, -interwar-terrace, che-ml-village-inn (roof) | #8a4b38:.40-.45 #6e4a3c:.35-.40 ... | as above | add #8a6a5c:.25, take it from #8a4b38 | same weathering |
| che-ml-rendered-gable-house (wall) | #f2efe6:.32 #e6dfcf:.27 #d8cdb4:.16 #c9c4b8:.11 #e3d2a8:.09 #b9a48a:.05 | white 17/31, grey 5, cream/yellow 4, pink/peach 4 | #f2efe6:.40 #e6dfcf:.20 #c9c4b8:.14 #e3d2a8:.10 #e6cdb4:.08 #d8cdb4:.08 | more white; a peach entry; less buff; **eye count** |
| che-ml-block-edge-tenement (wall) | #e2dccd:.28 #d5cfc2:.22 #e0cfa5:.20 #c2bdb2:.15 #b0aaa0:.15 | Zurich tenements (Badenerstrasse, Cäcilienstrasse): pink, salmon, white, grey | #e2dccd:.25 #d5cfc2:.20 #e0cfa5:.15 #c2bdb2:.12 #b0aaa0:.10 #dcb4a4:.10 #e6cdb4:.08 | pastel pink/salmon city blocks missing; **3 photos, overcast** |
| che-ml-bernese-farmhouse (wall, own) | #6b4f3a:.50 #8a6f55:.25 #4d4038:.25 | sunlit Emmental timber #463727-#54382a | #54382a:.40 #6b4f3a:.30 #4d4038:.20 #8a6f55:.10 | darker than the palette; **1 sunlit photo + 3 shade, cells** |
| che-ml-bernese-farmhouse (roof, own) | #8a4b38:.40 #6e4a3c:.25 #5a5653:.20 #4d4038:.15 | #8d543b fresh, #8e695c and #6f605b weathered | #8a4b38:.35 #8a6a5c:.30 #6e4a3c:.15 #5a5653:.12 #4d4038:.08 | weathered tile share |
| che-ml-riegel-village-house, -riegel-farmhouse, -flarz-row (own) | infill #efeadc:.6 #d9d0bb:.3 #e3d2a8:.1 | infill white; frames oxblood 4, black 2 | no palette change; frame colour #5a2a22:.65 #2a2624:.35 if the material takes one | frames are what reads; the palette has no frame entry |
| che-ml-flat-roof-house, -insulated-flat-roof-block, che-ml-postwar-gable-block | as national | Basel 2010s balcony block cream-white; Friesenberg co-op white | no change | fits |
| che-ml-rendered-farmhouse | #efeadc:.55 #d9d0bb:.30 #c9c4b8:.15 | white or yellow render under the big roof (Wangen) | #efeadc:.50 #d9d0bb:.25 #c9c4b8:.12 #d8c091:.13 | a yellow entry; **2 photos** |
| che-ml-timber-barn | #6b4f3a:.40 #8a6f55:.25 #4d4038:.20 #7a2e22:.15 | one ochre-painted board barn #8e7e56 | no change | **single photo** |

## What the photos cannot settle
- Sandstone arcade houses (Bern old town): the only two Bern street photos are dark or black and white.
- Flat-roof, commercial, tower and industrial looks: almost none in these categories.
- Hex of pink and salmon tenements: low sun and overcast; the shares are firmer than the colours.
- Riegel frame colour needs a field the material may not have; the parent decides.
