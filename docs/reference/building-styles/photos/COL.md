# Photo colour check: Colombia (col-country 0.2.0), second attempt (25 Dec 2026, from 21:13 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Colombia (50 files), Houses in Bogotá (24),
  Apartment buildings in Colombia (3), Houses in Medellín (50), Streets in Bogotá (50). 40 thumbnails
  (800 px). No refusal, no STOP.
- **34 samples from 23 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`). Rule as for Argentina (`bin/pickhex.py`); 12 boxes rejected by the
  rule, 10 dropped by eye (sky in roof boxes, deep shade, box off target).
- Not sampled: black-and-white (Casa Otero), dusk (Medellín la 45), distant or panoramic (La Sierra,
  Cundinamarca chalet, Mitú, Niza, Calle en el sur), storm light (La Soledad), boxes that failed
  (San Andrés, Jardín, Alfonso López, Carrera 13, Jericó colour fronts, Balcones de Alejandría).
- Mix (40): 13 town houses (Antioquia, Cundinamarca, Santander; colonial or republican), 15 Bogotá
  and Medellín street houses (brick or painted), 4 self-built hillside houses, 4 apartment buildings,
  4 street views. Bogotá photos are often overcast: lightness +-10%, more for overcast shots.

## By class (measured)
- **Town houses, render (10 photos)**: white dominant: #dcdddd, #dce0e4, #dad9d7, #c6c2b5, #bcbcb5,
  #a79f9e, #a1a9ae; cream #b59676, #c9bb9e. Coloured plinths (zócalos) on 5 of 10: blue #596a74,
  navy #2b395f, green #5b6f5d, magenta #923259, blue band #566b97.
- **Painted city houses and shop-houses (6 photos)**: red-orange #c53717, #b26d5d, coral #d86d69
  (apartment), pink #986470, deep blue #1c5784, teal #406b70, mustard #917a43.
- **Brick, bare or facing (9 photos, 10 samples)**: brown-tan, less orange than the pack:
  #97705e, #a79076, #a76345, #856451, #7d685e, #a89082, #a27164, #8f7c68, #a0826c; orange-brown
  social row front #765b4e.
- **Roofs, clay tile (3 measured)**: #877b75 (weathered), #806550 (Medellín), #58321b (Liborina,
  dark old tile). Fibre-cement and zinc roofs visible on hillside houses, not measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| col-casa-ladrillo-a-la-vista, col-casa-barrio-ladrillo, col-casa-conjunto-cerrado, col-edificio-ladrillo, col-local-con-vivienda-ladrillo, col-oficinas-ladrillo, col-torre-residencial-ladrillo, col-establo-ladrillo (wall) | #b8683f:.40 #c47a4a:.30 #a5523a:.20 #d09060:.10 | brick #97705e #a79076 #a76345 #a27164 #a0826c ... | #a0705a:.30 #a76345:.25 #8a6a58:.20 #b8683f:.15 #a89080:.10 | 9 of 10 brick samples browner and duller than #b8683f |
| col-casa-bloque-sin-panete, col-casa-autoconstruida-bloque, col-edificio-autoconstruido (wall) | #c0704a:.60 #b8683f:.25 #a85e40:.15 | self-built brick #856451 #7d685e #8f7c68 #a89082 | #a87058:.35 #8a6a58:.30 #c0704a:.20 #a08470:.15 | 4 photos (Ciudad Bolívar, Caracas, Guayabal, Villa Turbay visual) duller than #c0704a |
| col-casa-panete, col-casa-barrio-panete, col-local-barrio (wall) | #f2efe6:.26 #e8dcc0:.14 #e6c25a:.11 #9cc4a4:.10 #a9c7dc:.10 #edb98a:.09 #e08a3c:.06 #5d8fc4:.06 #d9708f:.04 #9a9690:.04 | white; red-orange #c53717 #b26d5d #d86d69; pink; deep blue | #f2efe6:.26 #e8dcc0:.14 #e6c25a:.11 #9cc4a4:.07 #a9c7dc:.07 #edb98a:.09 #e08a3c:.06 #5d8fc4:.06 #d9708f:.04 #9a9690:.04 #c0442a:.06 | red-orange in 4 photos, absent from the pack; deep blue #1c5784 on **a single photo**, not added |
| col-casa-teja-de-barro, col-casa-colonial-continua, col-comercio-centro-republicano, col-finca-cafetera, col-casa-conjunto-cerrado (roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | weathered tile #877b75 #806550 #58321b | #8a5a44:.35 #b4603c:.25 #7a6458:.25 #5a3a28:.15 | all 3 tile samples darker than #b4603c |
| col-casa-colonial-continua, col-casa-teja-de-barro (wall) | #f2efe6:.60-.80 ... | white #dcdddd ... #a79f9e; coloured plinths | no change to the palette; note: plinth band in blue, green or red is a facade feature (5 of 10 photos), for the facade code, not the palette | consistent |
| col-vis-una-planta (wall) | #f2efe6:.35 ... | white #dcdddd; orange-brown front #765b4e | no change | **single photo** |
| towers (concrete), industrial, farm, timber looks | as current | coral render #d86d69 on 1 tower | no change | not covered |

## What the photos cannot settle
- Caribbean coast and Pacific timber houses: San Andrés box failed; no Pacific photo.
- Roof sheet colours (fibre cement, zinc) on self-built houses: seen from a distance only.
- Industrial, farm and office buildings: no photos.
- Absolute lightness: Bogotá is often overcast; use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
