# Photo colour check: Chile (chl-country 0.2.0), second attempt (25 Dec 2026, from 21:13 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Chile (50 files), Houses in Santiago de Chile
  (50), Apartment buildings in Chile (7), Houses in Valparaíso (50), Streets in Santiago de Chile (34).
  40 thumbnails (800 px). No refusal, no STOP.
- **37 samples from 22 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `bx0.jpg`). Rule as for Argentina (`bin/pickhex.py`: uniform sub-cells
  >= 12/36, else plain mean with spread <= 0.20); 12 boxes rejected by the rule, 4 dropped by eye
  (shade, sky in a tile-roof box).
- Not sampled: ski-resort chalets in snow (2), Pumanque corridor (shade), Casablanca and Vegas de
  Concha (hidden or HDR), Castro palafitos (distant), Purranque and Bustamante towers (box failed or
  landmark), Arquitectura porteña (warm cast), Alvear, El Bosque, Pasaje Dos, Los Héroes (dusk),
  Los Plátanos, Jacarandá (no wall in view), Valparaíso colour row (all 4 boxes failed on windows).
- Mix (40): 14 detached houses (5 timber in the south and Chiloé), 13 continuous-front or paired houses
  (Santiago centre, Puente Alto), 6 Valparaíso hill houses, 3 apartment blocks, 4 street views.
  Linear-light box means to sRGB; lightness +-10%.

## By class (measured)
- **Old continuous-front houses, Santiago (5 photos)**: strong colours, red in 4 of 5: #b9392d,
  #ac6169, #984a45, #6f2f2c (overcast); pale blue #aab9c3, #adc0d5; green #8b9377; salmon #967c75;
  grey #93a1a7. Whitewashed adobe (Nirivilo) #fdfcf9.
- **Timber and weatherboard houses (6 photos)**: red #a2564f, maroon #93746f, blue #6785a5,
  lime-yellow #b6cc85, grey boards #8c9697, weathered alerce shingle #3c4028; Chiloé shingle purple
  #916184 and red-brown #7d4a46 (Dalcahue).
- **Suburban and estate houses (4 photos)**: white #f4eae8, #d8d7d2; apricot #c9ab8a, #cba479
  (Puente Alto estate); peach #ddaf9d, pink #91576d (paired house); dark roof #332f32.
- **Roofs, sheet (4 photos)**: faded red metal #b48079, red awning #b2574f, grey #a7a4a8, blue-grey
  #5b5e6b, dark grey #616064. Clay tile seen (Nirivilo, Bulnes) but not measurable.
- **Valparaíso (6 photos, 2 measured)**: white boards in sky light #8a939a; rusted corrugated iron
  #785e4f; saturated blue, green, yellow, orange fronts visible, not measured.
- **Apartments (4 photos)**: ochre render #c79760, shaded yellow #9f977b, grey concrete #85837c;
  Punta Arenas social blocks red #81454a, green-grey #8b8e82, dark roof #616064.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chl-casa-continua-adobe (wall) | #f2efe6:.25 #e6c25a:.15 #c98a6a:.15 #a33a2e:.12 #5d8fc4:.10 #9cc4a4:.10 #e8dcc0:.13 | red in 4 of 5 photos; pale blue, green, grey | #a83a30:.22 #f2efe6:.15 #e8dcc0:.10 #c98a6a:.12 #aab9c8:.12 #8b9377:.08 #e6c25a:.08 #9aa3a8:.08 #5d8fc4:.05 | red dominant; blues measured pale, not #5d8fc4 |
| chl-comercio-continuo-antiguo (wall) | #f2efe6:.30 #e8dcc0:.25 #e6c25a:.15 #c98a6a:.15 #9cc4a4:.15 | same streets | add #a83a30:.12 #aab9c8:.08 (take from #f2efe6 and #e8dcc0, .10 each) | same building stock; shops not photographed separately |
| chl-casa-madera-tinglado, chl-casa-campo-madera (wall) | #f2efe6:.20 #e6c25a:.14 #a33a2e:.12 #5d8fc4:.12 #9cc4a4:.12 #7a5a3c:.15 #e8dcc0:.10 #4b4d50:.05 | grey boards #8c9697, red #a2564f, purple shingle #916184 | #f2efe6:.12 #e6c25a:.14 #a33a2e:.12 #5d8fc4:.12 #9cc4a4:.12 #7a5a3c:.11 #e8dcc0:.07 #4b4d50:.05 #8c9697:.10 #916184:.05 | grey timber in 2 photos; purple rests on **a single photo** (Dalcahue) |
| shared zinc roof palette | #9a9da0:.40 #b8bcbd:.20 #7a3b32:.20 #3f5a48:.10 #4b4d50:.10 | red sheet faded #b48079 #b2574f | #9a9da0:.40 #b8bcbd:.20 #7a3b32:.10 #a8655a:.10 #3f5a48:.10 #4b4d50:.10 | 2 photos; red sheet lighter than #7a3b32 |
| chl-edificio-hormigon-balcones (wall) | #f2efe6:.35 #e8dcc0:.20 #b5b2ab:.25 #d9cdb4:.10 #4b4d50:.10 | ochre #c79760, yellow, grey #85837c | #f2efe6:.27 #e8dcc0:.20 #b5b2ab:.25 #d9cdb4:.10 #4b4d50:.10 #c99a62:.08 | 2 photos (San Miguel, Bellavista) |
| chl-casa-pareada-*, chl-casa-albanileria-un-piso (wall) | shared render palette | white, apricot #c9ab8a #cba479, peach, pink | no change; candidate #c9a77f:.06 | apricot rests on **a single photo** (Monte Andino estate) |
| chl-block-social (wall) | brick #b8683f:.40 ... | rendered red #81454a and green-grey #8b8e82 | no change | **single photo** (Punta Arenas) |
| chl-casa-moderna-oscura, chl-townhouse-nuevo (roof) | #3d3f41 #5a5d61 | dark roof #332f32 | no change | consistent |
| chl-casa-cerro-calamina (wall) | saturated mix | rust #785e4f; colours seen, not measured | no change | boxes failed |
| brick looks, industrial, farm, offices, towers | as current | 1 bare-brick wall (Curicó), box failed | no change | not covered |

## What the photos cannot settle
- Bare-brick social housing (vivienda social, block social): no measurable photo.
- Valparaíso's saturated colours: seen in 3 photos but every box hit windows.
- Clay tile roof colour: tiles visible in 3 photos but no box passed.
- Industrial, farm buildings, offices and towers: no photos.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
