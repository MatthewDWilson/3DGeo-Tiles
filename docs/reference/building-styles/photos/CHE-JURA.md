# Photo colour check: che-jura 0.1.1 (Neuchâtel and Jura), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. 6 generator calls: Buildings in La Chaux-de-Fonds, Buildings in Porrentruy,
  Buildings in Saignelégier, Farmhouses in the canton of Neuchâtel, Farmhouses in the canton of Jura,
  Buildings in Neuchâtel. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 15 La Chaux-de-Fonds (grid streets, 2 roofscapes, blocks, a workshop), 6 Neuchâtel city (lake-front
  stone blocks, shops), 10 Porrentruy (old town, villas, roofscape), 3 Saignelégier, 6 farms (Le Bémont,
  La Rosière, Haut-de-la-Vy, Les Bourquins, Le Soliat, a Franches-Montagnes view). Unusable: a reflecting
  pool, a pub sign close-up, a castle wall, a forest view with one roof, 2 winter street views (snow light).
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`). Snow and overcast photos read grey-blue
  (#9ea3a5 for white); sunlit farm white #e4e3df-#f5f4f2. Lightness +-15%.

## Samples
- **Town walls** (eye count, 40 fronts in town photos): white or off-white 13, cream or buff 9, yellow
  ochre or yellow stone 11, pink or salmon 4, grey 3. Neuchâtel "pierre jaune" stone #b5a27a-#d0b781
  (Beau-Rivage, sunlit) and #ad8f63-#b89b6f (Faubourg du Lac, low sun); La Chaux-de-Fonds limestone ashlar
  #6e5733-#7d663d (overcast, same yellow hue); Saignelégier ochre render #998466-#9f8665 (overcast);
  Porrentruy cream #aea79d-#beb8ab (half shade); a mauve-pink villa (Porrentruy, eye).
- **Farm walls**: all 6 farms white render, sunlit #e4e3df-#f5f4f2 (Le Bémont), #e2e3db-#ebece5
  (Haut-de-la-Vy), with a huge gable of weathered vertical boards #483c37-#5b4e46 (Le Bémont) and
  #5c5149-#6a5b51 (Haut-de-la-Vy) over half or more of the gable end.
- **Roofs** (town, 2 roofscapes + 6 close): weathered brown-red tile, #9a8475-#a18678 sunlit (La
  Chaux-de-Fonds), #807066-#8c7a6e, #856f68-#a3796d (Porrentruy); fresh orange tile about 1 in 6.
  Farms: brown-grey tile or fibre cement, low pitch; one red tile (Le Soliat).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-ju-grid-town-block, -grid-town-shop-block, -old-town-street-house (wall) | #ece6d6:.30 #ded6c2:.25 #d3cbb8:.20 #e3d3a4:.15 #bdb5a4:.10 | white 13, cream 9, yellow ochre 11, pink 4, grey 3 (of 40) | #ece6d6:.28 #ded6c2:.18 #d8bc84:.16 #c8a970:.10 #e3d3a4:.10 #dcb8a8:.08 #bdb5a4:.10 | a real yellow ochre and yellow stone (a quarter of fronts) and a pink are missing; **eye count + cells** |
| che-ju-limestone-village-house (wall) | as above | Porrentruy and Saignelégier cream, ochre, white | #ece6d6:.30 #ded6c2:.22 #d8bc84:.15 #d3cbb8:.15 #e3d3a4:.10 #bdb5a4:.08 | ochre render entry; **cells, 4 photos** |
| che-ml-stone-commercial-house in che-jura | #c9c0a8:.35 #b8b49c:.30 #a9a88f:.20 #d8cdb4:.15 | Neuchâtel lake-front blocks: yellow stone | regional copy: #c8a970:.40 #d0b781:.25 #b89b6f:.20 #c9c0a8:.15 | pierre jaune is the Neuchâtel look; **cells, 3 photos**; national look unchanged |
| che-ju-plateau-farmhouse (wall) | #ece6d6:.45 #ded6c2:.30 #cfc7b2:.25 | white render #e4e3df-#f5f4f2 on all 6 farms; dark board gable | #f0eee8:.50 #ece6d6:.30 #ded6c2:.20 | whiter; the board gable (#504540) needs a gable-material field if the schema has one |
| all che-jura clay-tile roofs | #8a4b38:.40 #6e4a3c:.25 #5a5653:.20 #4d4038:.15 | weathered brown-red #807066-#a18678; orange 1 in 6 | #8a6a5c:.30 #977b6c:.20 #8a4b38:.20 #6e4a3c:.12 #5a5653:.12 #4d4038:.06 | lighter weathered tile; **cells, 2 roofscapes + 6 roofs** |
| che-ju-plateau-farmhouse, -long-stone-farmhouse (roof) | #8a4b38:.35 #6e4a3c:.22 #5a5653:.28 #4d4038:.15 | brown-grey low roofs, one red | no change | fits; **5 farms** |
| che-ju-long-stone-farmhouse, -pasture-barn (wall) | #cfc7b2:.40 #bdb5a0:.30 #d8c690:.15 #a8a190:.15 | no exposed-stone farm in the photos | no change | not seen |

## What the photos cannot settle
- La Chaux-de-Fonds and Le Locle watch factories: one workshop front (white); not enough.
- Exposed rubble farms of the Jura canton: none photographed close.
- Winter light: 3 of 15 La Chaux-de-Fonds photos have snow; hues are reliable, lightness is not.
