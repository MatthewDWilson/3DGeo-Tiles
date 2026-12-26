# Photo colour check: Ecuador (ecu-country 0.2.0), second attempt (26 Dec 2026, from 00:10 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Ecuador (50 files), Houses in Quito (20),
  Streets in Quito (50). 40 thumbnails (800 px). No refusal, no STOP.
- **25 samples from 16 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule as for Colombia (`bin/pickhex.py`); 11 boxes
  rejected by the rule, 18 dropped by eye.
- Dropped whole: 5 scanned 1985 slides (Tumbaco, Cumbayá, Quito; strong green cast), black and
  white or monochrome (10 de Agosto, Centro histórico street scene), street-sign close-ups (Agoyán,
  Pazmiño), a glass office, distant city views (Centro norte, Chimborazo, Centro histórico 2 of 5).
  Boxes that hit doors, windows or shade: Ambato, Cotacachi 655/771, Baños 733/756, Mindo, Araque,
  Quito Suburbs 1 and 2, Yunguilla wall, Limoncocha roof.
- Mix (40): 13 highland town houses (Cotacachi, Baños, El Tambo, Imbabura villages), 10 Quito old
  centre and street views, 5 Amazon timber houses (Baeza, Limoncocha, Oyacachi), 2 Guayaquil
  informal (Bastión Popular), 2 Quito suburban block streets, 8 other. Coast is thin (2 photos).

## By class (measured)
- **Rendered houses and old centres (8 photos, 12 samples)**: white #c2bec5, #abb0b6, #a8a7a6,
  #b9b8b3 (overcast), cream #e8dbd3, #b0a17b, tan #7a6552; pink #947678, #d3918a (2 photos);
  orange #c36e4a (1 photo); pale yellow #fcfcd8 (Amazon, strong sun).
- **Brick (2 photos)**: suburban facing brick #b08281 (pink-red, Nayón); bare brick #736750
  (Oyacachi). Bare grey and red block on Quito Suburbs 1 and 2 by eye; boxes failed.
- **Timber (4 photos)**: weathered grey boards #6e6960, #7b7974; painted boards teal #4a706a,
  yellow #bcb28a. Guayaquil cane: #76523b close, #ac9791 distant.
- **Roofs**: clay tile on 13 of 40 photos by eye, almost all weathered grey-brown; measured
  #a69383, #7d6d59, #876b5c, #837372. New salmon concrete tile #e39e99 (1 photo). Sheet roofs on
  all Amazon and informal houses; red-brown painted sheet #907373; blue sheet seen in Limoncocha.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ecu-casa-ladrillo-teja, ecu-casa-adobe-teja, ecu-casa-centro-historico, ecu-comercio-centro-historico, ecu-casa-campesina-adobe (clay tile roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | weathered grey-brown #a69383 #7d6d59 #876b5c #837372 | #8a6a5a:.35 #7d6d59:.20 #8a5a44:.20 #b4603c:.15 #a69383:.10 | all 4 tile samples (4 photos) greyer and browner than #b4603c |
| ecu-casa-centro-historico, ecu-comercio-centro-historico (wall) | #f2efe6:.55-.60 #ead9b0:.15-.20 #f0d27a:.10 #a9c7dc:.08 #e3a0a0:.07 | white 3; pink 1; orange 1; cream 1 | #f2efe6:.55 #ead9b0:.15 #f0d27a:.08 #a9c7dc:.07 #e3a0a0:.10 #c8704a:.05 | pink seen; **orange #c36e4a on a single photo** |
| ecu-casa-enlucida, ecu-casa-adosada-enlucida, ecu-tienda-barrio (wall) | ... #f2efe6:.25 ... #e3a0a0:.05 ... | white 4; pink #947678 #d3918a (2 photos) | #f2efe6:.22 and #e3a0a0:.08; rest unchanged | small; **2 photos only** |
| ecu-casa-ladrillo-teja, ecu-casa-ladrillo-fila, ecu-edificio-ladrillo-visto (wall) | #b8683f:.40 #c47a4a:.30 #a5523a:.20 #d09060:.10 | #b08281 facing, #736750 bare | #b07a6a:.30 #b8683f:.30 #a5523a:.20 #8a6a55:.20 | pinker and duller than #c47a4a; **2 photos only** |
| ecu-casa-madera-amazonia (wall) | #8a7a66:.40 #7a5a3c:.30 #a9c7dc:.10 #b9d6b0:.10 #f2efe6:.10 | grey boards #7b7974 #6e6960; teal #4a706a; yellow #bcb28a | #8a7a66:.30 #7b7974:.20 #7a5a3c:.15 #4a706a:.10 #bcb28a:.10 #a9c7dc:.05 #b9d6b0:.05 #f2efe6:.05 | grey weathering and deeper paint colours (4 photos) |
| ecu-casa-cana-madera, ecu-casa-cana-costa (wall) | #b5a070:.35-.40 #9c8a5e:.25-.30 #8a7a66 ... | cane #76523b; distant #ac9791 | #9c8a5e:.30 #b5a070:.20 #7a5a3c:.20 #a8978a:.15 #8a7a66:.15 | darker and greyer cane; **2 photos only** |
| ecu-villa-urbanizacion (roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | salmon concrete tile #e39e99 | no change; candidate #d89488:.15 | **single photo** |
| block looks (ecu-casa-bloque-visto etc.), sheet roofs, apartments, towers, industrial | as current | grey block by eye only; red-brown sheet #907373 (1) | no change | not measured |

## What the photos cannot settle
- Coastal cities (Guayaquil, Manabí): 2 informal-settlement photos; no rendered coastal house, no
  soportal shop building.
- Bare grey block and its share: visible on 2 Quito suburb photos, not measured.
- Apartments, towers, offices, industrial, farm sheds: none usable.
- 1985 slides could not be used (colour cast); old-town lightness +-10%, Quito often overcast.
- Provenance: `provenance.csv` (40 rows).
