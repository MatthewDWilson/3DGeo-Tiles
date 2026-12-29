# Photo colour check: che-valais 0.1.1 (Rhone valley and side valleys), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. 6 generator calls: Chalets in the canton of Valais, Houses in the canton of Valais,
  Raccard, Buildings in Sion, Buildings in Zermatt, Buildings in Brig. 40 thumbnails (800 px), all 200;
  no refusal, no STOP. This was the last region; the Swiss pass made 42 generator calls (6 a region),
  3 shared category-name checks and 280 thumbnail downloads in all. `provenance.csv`.
- Mix: 21 village and chalet photos (Grimentz x3, Goms, Ausserberg x2, Bellwald x2, Saint-Luc, Chandolin,
  Bister, Ritzingen, Niederwald, Kippel, Picswiss Simplon and Lötschental, Verbier, Dorben, Médières,
  Fiesch, a raccard interior), 7 Sion, 3 Brig and Ried-Brig, 3 Zermatt, Salgesch, Saillon, Gondo, a resort
  block. Unusable: a raccard interior, a flowers close-up, a dark Grimentz lane, a far Dorben view,
  2 snow scenes (lightness only).
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`). Old log fronts are often in deep shade; the
  sunlit faces are the readings below. Lightness +-15%.

## Samples
- **Old larch log houses** (eye count, 22 log fronts): sun-darkened brown 14, warm mid-brown (newer or
  sun side) 5, silver-grey (raccards, barns) 3. Sunlit faces: #816956-#907560 (Ausserberg), #836d66-
  #8b746e (Zermatt old houses), #6c5e56-#776a63 (Kippel), #563e3d-#6a4d48 (Grimentz, red-brown); deep
  shade #2b2928-#504546 (Goms, Bellwald). Newer chalet #9c7a5d-#bb956c (Ritzingen). White rendered
  masonry ground floors on 9 of 12 houses where visible (#d8cdc2-#ddd3c9 Ausserberg).
- **Raccards and barns**: weathered grey-brown #786a5b-#907c6a (Fiesch), #8e7f71-#9f8f78 (Médières),
  silver highlights #b9ad95-#c2af9d.
- **Stone-slab roofs**: Chandolin roofscape #858583-#9f9fa1 (sunlit), Gondo #4f4c45-#54514a (north slope),
  Ausserberg barns #4e4c4e (shade). Grey, not brown.
- **Valley towns** (eye count, 15 fronts in Sion, Brig, Zermatt, Saillon, Gondo): white or off-white 5,
  ochre or yellow 4, salmon or apricot 3, pink or lavender-grey 3. Measured: ochre-orange #b79264-#bf9764
  (Sion, sunlit); yellow #b2a484-#c4b88f and cream #afa58d-#beae98 (Sion old town); apricot
  #b79b83-#d1af93 (Rue de Lausanne); salmon #b5826d-#c08c77 (Brig, overcast); white #d7d2ca-#dfd9d1 (Gondo).
- New blocks (Sion): white and grey with colour accents; chalet-style blocks (resort): brown boards.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-vs-old-larch-log-house, -village-core-log-house, -log-farmhouse, -timber-inn (wall) | #3a2c22:.40 #2a211c:.30 #4a362a:.20 #5c4433:.10 | sunlit faces #563e3d-#907560; near-black only in shade | #5a4438:.30 #4a362a:.25 #7a6252:.20 #3a2c22:.15 #2a211c:.10 | the palette is the shaded colour; lit faces are two to three times lighter; the renderer adds the shade; **cells, 6 photos** |
| che-vs-raccard, -log-barn (wall) | same dark palette | grey-brown #786a5b-#9f8f78, silver highlights | #7a6a5c:.30 #5a4a3e:.25 #8e7f71:.20 #3a2c22:.15 #b0a290:.10 | weathered granaries are grey-brown and silvered; **cells, 3 photos** |
| che-vs-chalet-on-rendered-base, -chalet-l-plan, -chalet-apartment-block, -chalet-shop-building, -chalet-hotel (wall) | #7a5a40:.40 #4a362a:.40 #2e2520:.20 | resort chalets warm brown #9c7a5d-#bb956c, older #5b4439 | #7a5a40:.35 #9c7a5d:.20 #4a362a:.30 #2e2520:.15 | a lighter warm entry for newer boards; **cells, 3 photos** |
| stone-slab roofs (che-vs pack) | #6f6a62:.45 #5a5653:.30 #8b8880:.15 #6e4a3c:.10 | grey slabs #858583-#9f9fa1 sunlit, #4f4c45 north slope | #8b8880:.30 #6f6a62:.30 #9c9c9a:.15 #5a5653:.20 #6e4a3c:.05 | lighter grey; the brown entry is not slab; **cells, 3 photos** |
| che-ml-rendered-gable-house, -rendered-row-house, che-vs-valley-town-street-house (Valais copies) | #efebe0:.50 #ddd5c3:.32 #8f8a80:.18 | white 5, ochre/yellow 4, salmon/apricot 3, pink 3 (of 15) | #efebe0:.35 #ddd5c3:.20 #d4b47c:.12 #d8a88c:.10 #c8b0b0:.08 #e3d3a4:.05 #8f8a80:.10 | warm valley-town colours missing; the grey share is too high; **eye count + cells** |
| che-vs-stone-house, -stone-barn | grey rubble | none close | no change | not seen |

## What the photos cannot settle
- Lower Valais (Monthey, Martigny) and Val d'Illiez farmhouses: none.
- Shade: most old-village photos have deep shade; the proposal assumes the renderer shades the albedo.
- Flat-roof valley blocks and resort residences: one Sion block (white, grey, yellow accents).
