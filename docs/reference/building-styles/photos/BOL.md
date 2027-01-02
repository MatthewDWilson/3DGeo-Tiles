# Photo colour check: Bolivia (bol-country 0.2.0), second attempt (26 Dec 2026, from 00:10 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls: Houses in Bolivia (50 files, many are 1900s museum
  scans), Houses in La Paz (0, empty), Streets in La Paz (2), Streets in Bolivia (50), Streets in
  Sucre (0, empty), Streets in Cochabamba (13). 40 thumbnails (800 px). No refusal, no STOP.
- **24 samples from 18 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule as for Colombia (`bin/pickhex.py`); 6 boxes
  rejected by the rule, 14 dropped by eye (shade, box on the ground or sky, colour cast).
- Not sampled: night (Calle Hoyos, Junín, Tupuraya), dusk or backlit (Calle Sucre, Potosí),
  faded print (Charagua), landmark (Crazy Unfinished House), stone hut (Isla del Sol), cast photos
  (Casa de palos, Calle la Merced), parks and aerials (Cochabamba 16304179226, Cala Cala, Buena
  Vista, Charagua street), boxes that failed (Baptista, Oruro, Santa Cruz avenue, Sena, Villa
  Mercedes wall, Villazón brick, Calle en subida, La Paz hillside).
- Mix (40): 11 valley towns (Tarata 6, Tarija 2, Totora, Vallegrande, Tarabuco), 7 Cochabamba,
  6 lowland (Beni, Pando, Santa Cruz), 3 altiplano rural, 3 Sucre and Potosí, 2 Oruro and
  Villazón, 1 La Paz, 7 other. **La Paz and El Alto are missing** (empty categories).

## By class (measured)
- **Rendered and painted houses (11 photos, 14 samples)**: white #b7b7b7, #bcb9ac, #bbbab4,
  #bcbab6 (Sucre, Vallegrande, Tarija); ochre and yellow-earth in 5 photos: #9a7c57, #947f65,
  #946a41, #ab9a84, #826d46; cream #99877a; tan #a08574 (Cochabamba apartment); red-orange
  #6d3a2a; dark red plinth #582a1d (Vallegrande); blue facade #233960 (Villazón).
- **Adobe and earth (5 photos)**: altiplano #694b39, #74523d (Chipaya, Bolivia-32); valley
  plastered earth #ad9373 (Tarata), #745b51 (Tarabuco, distant).
- **Bare brick and block**: measured only distant #5a4034 (Cochabamba); by eye bare red-brown
  block on 4 photos (Oruro, Villazón, Cochabamba, Tarabuco), none as orange as the pack.
- **Roofs**: clay tile on 14 of 40 photos by eye (valleys and lowlands), measured #9e7861,
  #a17360, #644339, #72574c; thatch #5f4139 (Chipaya). Calamina (sheet) on lowland and
  altiplano houses by eye, not measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| bol-casa-crucena-teja, bol-chalet, bol-casa-urbanizacion, bol-casa-colonial, bol-comercio-galeria-oriente, tile roofs elsewhere | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | #9e7861 #a17360 #644339 #72574c | #8a5a44:.35 #a07360:.25 #b4603c:.20 #6a4a40:.20 | all 4 tile samples (4 photos) browner than #b4603c |
| bol-casa-revocada, bol-casa-fila-revocada, bol-tienda-barrio (wall) | #f2efe6:.24 #ead9b0:.16 #f0d27a:.10 #edb98a:.10 #b9d6b0:.09 #a9c7dc:.10 #e3a0a0:.05 #5d8fc4:.05 #e08a3c:.05 #9a9690:.06 | white 4; ochre 5 (#9a7c57 #947f65 #946a41 #ab9a84); red-orange 1 | #f2efe6:.22 #ead9b0:.14 #f0d27a:.06 #c4a070:.10 #edb98a:.08 #b9d6b0:.08 #a9c7dc:.08 #e3a0a0:.05 #5d8fc4:.05 #e08a3c:.04 #a8503a:.04 #9a9690:.06 | earthy ochre is the commonest painted colour; red-orange **single photo** |
| bol-casa-adobe-altiplano, bol-casa-adobe, bol-deposito-adobe (wall) | #a58460:.45 #b0906a:.30 #8f7352:.25 | altiplano #694b39 #74523d; valley #ad9373 #745b51 | #a58460:.30 #8a6a4c:.30 #b0906a:.20 #74523d:.20 | altiplano earth darker and redder; **2 altiplano photos only** |
| bol-casa-adobe-pueblo (wall) | #a58460:.40 #f2efe6:.30 #b0906a:.20 #ead9b0:.10 | valley plastered earth #ad9373, ochre fronts | no change | consistent |
| bol-casa-colonial, bol-comercio-centro (wall) | #f6f4ee:.75 #ead9b0:.15 #f0d27a:.10 | white Sucre, Vallegrande, Tarija; dark red plinth #582a1d | no change to the palette; plinth note for the facade code | **plinth on a single photo** |
| bol-casa-ladrillo-visto and other hollow_clay_block looks | #c0704a:.50 #b8683f:.30 #a85e40:.20 | #5a4034 distant; 4 photos by eye duller | no change yet; candidate as Colombia (#a0705a, #8a6a58) | **single measured sample, distant** |
| bol-casa-adobe-altiplano (roof) | #9a9da0:.45 #b8bcbd:.20 #9c8a5e:.25 #8a5a44:.10 | Chipaya thatch #5f4139 | no change | **single photo** |
| bol-cholet, apartments, towers, industrial, farm sheds | as current | tan apartment #a08574 (1) | no change | not covered |

## What the photos cannot settle
- La Paz and El Alto: both categories empty or almost; no cholet, no brick hillside close-up.
- Bare clay block (the commonest urban wall by the pack's weights): only distant views.
- Calamina roof colours; the share of tile vs sheet roofs.
- Santa Cruz city: 1 avenue photo, boxes failed. Lowland houses distant.
- Provenance: `provenance.csv` (40 rows).
