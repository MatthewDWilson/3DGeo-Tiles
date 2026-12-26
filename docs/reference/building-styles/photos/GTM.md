# Photo colour check: Guatemala (gtm-country 0.2.0), second attempt (26 Dec 2026, from 00:10 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Guatemala (48 files), Houses in Antigua
  Guatemala (31), Streets in Guatemala City (50; 40 are drone views of zonas 9, 10 and 14).
  40 thumbnails (800 px). No refusal, no STOP.
- **30 samples from 21 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule as for Colombia (`bin/pickhex.py`); 8 boxes
  rejected by the rule, 16 dropped by eye (box on a door, window, hedge or sky, shade).
- Not sampled: sepia (Chimaltenango road), painted image (Mi casa, Écija), distant or green views
  (Laslovarga, Homes with a View, Mataquescuintla, Nentón, Chiquimula, El Petén lake, Mixco estate,
  Zona 9 aerial), plaza (4 Grados Norte), boxes that failed (Ciudad Vieja 2 photos, Antigua
  panoramio 11, Andalusian wall, Atitlán village).
- Mix (40): **15 Antigua Guatemala or Ciudad Vieja colonial streets** (a UNESCO town, over-
  represented), 9 highland town or village houses (Cantel, San Marcos, Xela, Huehuetenango,
  Atitlán), 3 Petén and Caribbean, 4 Guatemala City, 9 distant or other.

## By class (measured)
- **Colonial one-storey houses, Antigua (11 photos, 15 samples)**: yellow #cdae6a, #c6b177, ochre
  #a87b0d; red #aa4b49, #954e45, #9f5451; white #ededeb, #8d918f (overcast); cream #d6d0ae;
  strong blue #097ac3 (1 photo); red-brown plinth #704e4a. Shares by eye on 15 photos: yellow or
  ochre 6, red 5, white 5, blue 1, others 2.
- **Rendered block houses outside Antigua (8 photos, 11 samples)**: orange #e69c63, yellow #dabd85,
  #e3b769, white #cbcac6, cream #847362, mint #94ac9c, turquoise #6ab6c5, yellow-green #9fae5a,
  blue boards #599fb5 (Flores), teal plinth #72c7bc. Bare grey block #a2a5a8 (1 photo).
- **Roofs**: clay tile on 14 of 40 photos by eye, weathered: #4c3b33, #646257, #aa8b80,
  #845f5b. Sheet: rusty #70625a (San Marcos), red-painted #97646a (Flores). Palm thatch #474040
  (Río Dulce, shaded).
- **Towers (1 photo)**: zona 14 tower with brick-orange cladding #734334.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| gtm-casa-colonial, gtm-comercio-colonial (wall) | #e0b04a:.25 #c8503c:.15 #f2efe6:.20 #d98a4a:.15 #e8dcc0:.10 #a9c7dc:.08 #a84a3a:.07 | yellows duller #cdae6a #c6b177, ochre #a87b0d; reds #aa4b49 #954e45 #9f5451; white 2; strong blue 1 | #d0b070:.18 #e0b04a:.08 #a87b20:.05 #a04c48:.17 #c8503c:.05 #f2efe6:.18 #e8dcc0:.10 #d98a4a:.07 #a9c7dc:.04 #2a7ac0:.04 #a84a3a:.04 | measured yellows and reds are duller and darker than #e0b04a and #c8503c; **strong blue rests on a single photo** |
| colonial looks (facade note) | none | red-brown plinth #704e4a, dark plinths on 2 photos (Antigua, Cantel) | note for the facade code: dark plinth band | **2 photos** |
| clay tile roofs (gtm-casa-colonial, gtm-comercio-colonial, gtm-casa-rural-adobe, gtm-casa-adobe-teja) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | #4c3b33 #646257 #aa8b80 #845f5b | #8a5a44:.35 #7a6258:.25 #b4603c:.20 #4c3b33:.10 #aa8b80:.10 | all 4 tile samples (4 photos) browner or greyer than #b4603c |
| sheet roofs (gtm-casa-block-repellada, gtm-casa-lamina-fila, rural looks) | #9a9da0:.45 #b8bcbd:.25 #8a5a44:.15 #a33a2e:.08 #7a3b32:.07 | rusty #70625a, red #97646a | #9a9da0:.40 #b8bcbd:.20 #8a5a44:.15 #70625a:.10 #a33a2e:.08 #7a3b32:.07 | rust common by eye; **2 measured photos** |
| gtm-casa-block-repellada, gtm-casa-de-colonia, gtm-tienda-local, gtm-local-con-vivienda (wall) | 11 colours, #f2efe6:.20 ... #4fa39a:.04 | orange, yellow, white, mint, turquoise, yellow-green | no change | consistent; turquoise lighter (#6ab6c5) than #4fa39a on **a single photo** |
| gtm-casa-block-visto (wall) | #9a9892:.50 #8c8a85:.30 #a8a59e:.20 | #a2a5a8 | no change | **single photo**, consistent |
| gtm-rancho-de-palma (roof) | #8a7a58:.60 #a09070:.40 | #474040 shaded thatch | no change | **single photo**, in shade |
| towers, apartments, offices, industrial, farm | as current | brick-orange cladding #734334 (1) | no change | **single photo** |

## What the photos cannot settle
- The sample leans to Antigua (15 of 40); the colonial palette is settled for Antigua, not for
  other colonial towns.
- Guatemala City colonias, condominios and block houses at street level: none usable (aerials).
- Highland adobe and timber houses: none sampled; tile and sheet roof shares unknown.
- Industrial and farm buildings: no photos.
- Provenance: `provenance.csv` (40 rows).
