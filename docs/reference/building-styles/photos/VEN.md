# Photo colour check: Venezuela (ven-country 0.2.0), second attempt (26 Dec 2026, from 00:10 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Venezuela (50 files), Houses in Caracas (0,
  empty), Streets in Caracas (50), Streets in Venezuela (36), Streets in Maracaibo (50). 40
  thumbnails (800 px). No refusal, no STOP.
- **31 samples from 22 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule as for Colombia (`bin/pickhex.py`); 5 boxes
  rejected by the rule, 8 dropped by eye (box on a door or window, shade, colour cast).
- Not sampled: black-and-white (Casa cantaura, Barrio de Petare, Cumanagoto), night (Calle de
  Caracas), colour-edited (Capatarida), monuments (Casa del maestro), distant or blurred (Caricuao,
  Calles zulianas 03, Av. Venezuela 9), stone and brick detail (Balcones, Mérida), construction site
  (Concrete Housing), Punto Fijo, Los Corredores (sky in roof box), Calle del Centro (red office,
  box failed).
- Mix (40): 14 colonial or old-town street houses (Caracas centre, El Hatillo, Petare, Pampatar,
  San Felipe, Lara, Falcón), 8 Caracas barrio streets, 4 Llanos rural houses (2 bahareque),
  6 Maracaibo street views, 3 apartment views, 5 other. Lightness +-10%; several Caracas photos
  are overcast.

## By class (measured)
- **Rendered houses, painted (17 photos, 21 samples)**: white #eff0f5, #edeef1, #dcdcd7, #acadad
  (weathered), #9ba3a6 (sky-lit); yellow and ochre in 6: #c49a3b, #aa9972, #ae8f66, #8f751b,
  #989972, #e7b921; pink or salmon in 4: #b29891, #fae7e1, #995e4a, magenta #c34b85; blue in 2:
  #2a7e9c, #498daf; lime green #435501; brown-orange #5c3525; grey unpainted render #6a7273.
  Painted plinths (blue or dark) on 3 of 14 old-town photos, e.g. #1c4d6d.
- **Bare clay block and brick (2 samples, 4 more by eye)**: #67443a (El Hatillo), facing brick
  #786558; hillside barrios in 4 photos read red-brown and dull, none as orange as the pack.
- **Bahareque and earth (2 photos)**: #675d40, #716763 (grey-brown earth between poles).
- **Roofs**: clay tile on 12 of 40 photos by eye, weathered brown; measured #614225 only.
  Sheet roofs dark: #4a4855 (rusty corrugated), #423a37 (red-brown painted).
- **Apartments (1 photo)**: brick-red block #742721, pale pink tower #a09c93.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ven-casa-frisada, ven-casa-popular-frisada, ven-local-comercial, ven-local-con-vivienda (wall) | #f2efe6:.24 #e8dcc0:.14 #e6c25a:.10 #9cc4a4:.10 #a9c7dc:.10 #edb98a:.10 #e08a3c:.06 #5d8fc4:.06 #d9708f:.05 #9a9690:.05 | white 5; yellow-ochre 6 (#c49a3b #aa9972 #ae8f66 #8f751b); deep blue #2a7e9c #498daf; salmon #995e4a | #f2efe6:.22 #e8dcc0:.12 #e6c25a:.08 #c49a50:.08 #9cc4a4:.08 #a9c7dc:.07 #edb98a:.08 #e08a3c:.05 #5d8fc4:.04 #3a86a8:.05 #d9708f:.05 #c0705a:.04 #9a9690:.04 | ochre (browner than #e6c25a) is the commonest colour after white; blues are deeper than #a9c7dc |
| ven-casa-colonial-continua, ven-comercio-casco (wall) | #f2efe6:.40 #e6c25a:.15-.20 #a9c7dc ... | white 5 of 11; ochre 3; pink, lime, salmon 1 each | replace #e6c25a by #e6c25a:.08 + #b8955a:.07 (casco: .10 + .10); rest unchanged. Note for the facade code: painted plinth on 3 of 14 old-town photos | ochre old-town fronts |
| ven-casa-zuliana, ven-casa-zuliana-continua (wall) | ... #d9708f:.12 ... | magenta #c34b85, yellow #e7b921, blue #498daf (3 Maracaibo photos) | #d9708f:.06 + #c04a80:.06; rest unchanged | Zulian pink is a saturated magenta |
| ven-rancho-bloque, ven-rancho-adosado, ven-edificio-autoconstruido (wall) | #c0704a:.55 #b8683f:.25 #a85e40:.20 | #67443a, brick #786558; 4 barrio hillsides by eye | #a8705a:.35 #c0704a:.25 #8a6a58:.25 #7a5040:.15 | duller and browner; **rests on 2 samples (2 photos) plus distant views** |
| ven-quinta-tejas, ven-casa-colonial-continua, ven-comercio-casco, ven-townhouse, ven-casa-de-hato (roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | weathered brown tile on 12 photos by eye; measured #614225 | #8a5a44:.40 #b4603c:.30 #6a4a35:.15 #a04a34:.15 | **single measured sample**; by eye no bright new tile seen |
| sheet-roof looks (ven-rancho-*, ven-vivienda-rural, ven-casa-interes-social, ven-casa-campo-bloque, farm sheds) | #9a9da0:.45 #b8bcbd:.25 #8a5a44:.15 #7a3b32:.15 | #4a4855 rusty, #423a37 red-brown | #9a9da0:.35 #b8bcbd:.20 #8a5a44:.20 #5a4a45:.15 #7a3b32:.10 | old sheets darker; **2 photos only** |
| ven-rancho-bahareque (wall) | #b89a78:.50 #c8ad8a:.30 #f2efe6:.20 | #675d40, #716763 | #a08868:.35 #b89a78:.30 #8a7a66:.15 #c8ad8a:.10 #f2efe6:.10 | greyer earth; **2 photos only** |
| apartments, towers, offices, industrial, farm (other) | as current | brick-red block #742721, pink tower #a09c93 (1 photo) | no change | **single photo** |

## What the photos cannot settle
- Barrio (rancho) walls at close range: hillside views only; Petare barrio photo is black and white.
- Roof shares: tile vs sheet vs slab cannot be counted from street level; no aerial photo.
- Apartments, superbloques, offices, industrial and farm buildings: one photo or none.
- The Andes (Mérida) and Guayana are thin (one or two photos each); Llanos rural is 4 photos.
- Absolute lightness: overcast Caracas shots; use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
