# Photo colour check: che-romandie 0.1.1 (Geneva, Vaud, Fribourg, lake shore and farm country), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. 6 generator calls: Houses in the canton of Vaud, Farmhouses in the canton of
  Vaud, Streets in Lausanne, Houses in the canton of Fribourg, Houses in the canton of Geneva, Streets in
  Geneva. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 13 Vaud villages and small towns (Aubonne x2, Coppet, Arzier, Martherenges, Bretonnières, Yverdon x2,
  Chexbres, Blonay), 5 Lavaux wine villages (Rivaz x2, Riex, St-Saphorin, Lutry), 9 Vaud farms (Bettens,
  Etagnières, Bournens, Bursins, Daillens, 3 Jura-foot farms), 9 Fribourg (Sarine farm-inn, Rechthalten,
  Tafers, Haus Tscharner, a Gruyère house, Place d'Armes), 4 Geneva (Onex, 2 villas, a street corner), 3 Lausanne.
  Unusable: a pen drawing, a parked-car street, a lakeside garden, 2 far farm views, a dim Lausanne street.
  Lausanne and Geneva apartment blocks are thin: only one stone-faced block corner and one city street.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`); most photos are sunny. Lightness +-15%.

## Samples
- **Render walls** (eye count, 31 fronts): white or off-white 10, cream, buff or yellow ochre 11,
  grey stone or grey render 6, apricot or peach 2, faded red 1, sage green-grey 1. Measured: white
  #dad2c8-#e3dfd4 (Aubonne, sunlit); cream #c6bbab-#e1d8c8 (Bettens); yellow ochre #c2b079 (Onex, sunlit,
  16 cells agree) and #907d54 (Yverdon, half shade); apricot #f9dbb4 (Chexbres, sunlit); grey render
  #bcb6ac-#c7bbae (Riex); sage #8d927f, lit #a1a689 (Blonay); faded red #99786d-#a1857c (Coppet arcades).
- **Roofs** (16 readable, nearly all plain or flat clay tile): weathered red-brown 12, fresh orange 3,
  brown-grey 1. Weathered: #977964-#9b7e74 (Yverdon, sunlit), #987d6b-#a28372 (Bettens), #866054
  (Arzier), #8e6a60 (Martherenges), #7e6e68-#83726d (Rivaz, overcast), #6d605a (Tscharner, shade).
  Fresh: #c08164-#c28c6c (Picswiss farm), #dc8c70 (Rechthalten, lit).
- **Stone**: Jura-limestone farm walls buff-brown #836e5f-#9f816f (Bursins, cells); Geneva grey rusticated
  stone and Lausanne beige stone block (eye only).
- **Fribourg German-speaking farms** (Rechthalten): dark brown-grey timber #6a6257 (shade), orange new tile.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-ro-hipped-house, -village-street-house, -vigneron-house (wall, own) | #f2efe6:.30 #ece4d0:.26 #e3d2a8:.16 #d8cdb4:.14 #c9c4b8:.09 #d9b9a0:.05 | white 10, cream/ochre 11, grey 6, apricot/peach 2, red 1, sage 1 (of 31) | #f2efe6:.24 #ece4d0:.20 #e3d2a8:.14 #c9b27c:.10 #c9c4b8:.12 #f2d8b4:.08 #d9b9a0:.05 #a8a690:.04 #a8867a:.03 | a real yellow ochre and apricot are missing; the lake-shore palette is warmer than the Mittelland; **eye count + cells** |
| che-ml-rendered-gable-house (Romandie copy, own) | national wall palette | as above | as the row above, with #f2efe6 at .30 | same evidence |
| all Romandie clay-tile roofs (pack-wide palette) | #8a4b38:.42 #6e4a3c:.25 #a65a3c:.13 #5a5653:.12 #7b776f:.08 | 12 of 16 weathered red-brown #866054-#a28372; 3 fresh orange | #8a4b38:.20 #957563:.30 #7e6458:.20 #b87a5c:.12 #6e4a3c:.10 #5a5653:.08 | weathered tile is lighter and browner than #8a4b38; grey shares too high here; **cells, 16 roofs** |
| che-ro-stone-farmhouse (wall, own) | #b3ab98:.45 #c9c0a8:.30 #9a9484:.25 | Jura-foot limestone farm buff-brown #8e7964-#9f816f | #b3ab98:.35 #c9c0a8:.25 #9a8470:.25 #9a9484:.15 | warmer, browner rubble; **single photo, cells** |
| che-ro-half-hipped-farmhouse (wall, own) | #efeadc:.45 #e3d2a8:.25 #d9d0bb:.30 | Vaud farm fronts white or cream | no change | fits |
| che-ro-stone-front-block, -stone-shop-house | grey-buff ashlar | one Geneva corner, grey-beige rusticated | no change | **single photo** |
| che-ml-dark-timber-house (Fribourg farms) | #4a3a2e:.35 #3a3632:.30 ... | grey-brown #6a6257 in shade | no change | consistent |

## What the photos cannot settle
- Geneva and Lausanne apartment blocks (post-war slabs, 19th-century stone blocks): too few photos.
- Shutters (green, red, grey) and painted window frames: not palettes here.
- Fribourg German-speaking area looks more like the Mittelland; its farms are not Romandie looks.
