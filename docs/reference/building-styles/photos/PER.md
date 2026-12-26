# Photo colour check: Peru (per-country 0.2.0), second attempt (25 Dec 2026, from 21:13 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Peru (50 files), Houses in Lima (21), Streets in
  Lima (50, mostly news and road-damage photos), Houses in Arequipa (0), Houses in Cusco (13).
  40 thumbnails (800 px). No refusal, no STOP.
- **21 samples from 16 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`). Rule as for Argentina (`bin/pickhex.py`); 5 boxes rejected by the
  rule, 7 dropped by eye (shade, box off target) plus 4 townscape means kept only as context (below).
- Not sampled: sunset cast (2 Hatuncolla photos), harsh contrast (Piura), old print (Limacasa),
  green hillsides with distant houses (La Loma, Los Paltos, Jumbilla), interior (Puno), cane hut (Colca),
  ruinous house (Ernestina), Plaza de Armas (distant), Tudor house (landmark), stone-clad apartment,
  AAHH street, busy roads (Lima 05, Primera de Pro, Panorama).
- Mix (40): 13 highland and Amazonas houses (adobe, rendered, timber), 12 Lima houses and streets,
  5 hillside townscapes, 2 Cusco, 1 Arequipa, 7 other. Lima is overcast in most photos: whites read
  bluish-grey; lightness +-10%, more for overcast shots.

## By class (measured)
- **Self-built brick, coast (5 photos)**: dull, dusty and brown: #817063, #a07a72, #5a4940 (shade);
  facing brick #6d5b4a (Arequipa), #736853 (Cieneguilla). Townscape box means (plain mean, too mixed
  to count as samples): Chorrillos #a4998e, Field of Houses #938a85, Lima outskirts #8f867c,
  Cerro San Cosme #847d7a.
- **Render (8 photos)**: white and grey dominant: #c7cbc8, #ced3db (Lima), #a8afb9, #bcc6cf, #9fb6cc
  (Amazonas, overcast and fog), #9da7aa (Cusco); bare cement render #cabbb3; mint #bbdfe5;
  orange-brown #915e3b; Arequipa salmon #816f62 (partly shaded); old quinta ochre #705c3e (overcast).
- **Roofs (3 photos)**: faded red sheet #a18187 (Amazonas); clay tile dark and grey: #676871 (wet,
  Amazonas), #6e5a49 (Cusco).
- **Adobe and stone (2 photos)**: adobe block #5b4339 (1981 slide, Huaylas); Cusco stone plinth
  #5f574e.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| per-casa-ladrillo-sin-tarrajeo, per-casa-fila-ladrillo, per-edificio-autoconstruido, per-local-con-vivienda-ladrillo (wall) | #b5623f:.40 #a8553a:.25 #c27148:.25 #9a4e38:.10 | brick #817063 #a07a72 #5a4940; townscapes #847d7a-#a4998e | #a07060:.30 #8a6a5c:.25 #b5623f:.20 #a8553a:.10 #9a8a7e:.15 | all 3 self-built brick samples and 4 townscape means duller and greyer (dust, mortar) |
| per-edificio-ladrillo-caravista (wall) | #a8553a:.40 #b5623f:.30 #8f4a36:.30 | facing brick #6d5b4a #736853 | #a8553a:.30 #b5623f:.25 #8f4a36:.20 #7a6050:.25 | 2 photos, both partly shaded |
| per-casa-tarrajeada, per-casa-fila-tarrajeada, per-tienda-barrio (wall) | #f2efe6:.22 #ead9b0:.16 ... #9a9690:.04 | white and grey; bare cement #cabbb3; mint #bbdfe5 | #f2efe6:.17 #ead9b0:.11 #c4bab0:.10 (rest as current) | bare cement render rests on **a single measured photo** (Casa COK), but grey unpainted fronts are common in the townscapes |
| per-casa-adobe-pueblo, per-casa-adobe-sierra (roof) | #b4603c:.40-.50 #8a5a44 ... | clay tile #676871 #6e5a49 | take .20 from #b4603c into #6e5a4e:.20 | 2 photos (Amazonas, Cusco), both darker |
| per-casa-sierra-calamina, per-casa-selva-madera (roof) | #9a9da0:.40 ... #7a3b32:.10 | faded red sheet #a18187 | no change | **single photo** |
| per-casa-adobe-sierra, per-casa-campesina-adobe (wall) | #a58460:.45 #b0906a:.30 #8f7352:.25 | adobe #5b4339 | no change | **single photo**, old slide |
| per-casa-adobe-pueblo (wall) | #f2efe6:.45 ... | Cusco white render on a stone plinth #5f574e | no change; stone plinth is a facade feature | consistent |
| apartments, towers, commercial, industrial, farm | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- Lima's painted self-built houses: colours seen in townscapes (blue, green, yellow) but too small
  to measure.
- Arequipa sillar: the category returned no files.
- Highland adobe colour under even light: the two Hatuncolla photos are in sunset light.
- Apartments, ceramic-tile fronts, commercial and industrial buildings: none measurable.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
