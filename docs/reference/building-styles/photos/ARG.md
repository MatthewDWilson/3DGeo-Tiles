# Photo colour check: Argentina (arg-country 0.2.0), second attempt (25 Dec 2026, from 21:13 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Argentina (50 files), Houses in Buenos Aires
  (50, mostly archive TIFF scans of Bustillo houses, not used), Streets in Argentina (2), Apartment
  buildings in Argentina (50), Houses in Córdoba, Argentina (0). 40 thumbnails (800 px). No refusal,
  no STOP.
- **23 samples from 17 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw outputs
  `s1.txt` plain mean, `s2.txt` uniform sub-cells; boxes in `sheets/b/`, `bx0.jpg`, `bx1.jpg`).
  Rule (`bin/pickhex.py`): sample2 hex if >= 12/36 sub-cells uniform, else plain mean if luminance
  spread <= 0.20, else rejected; 2 more dropped by eye (blue cast, overcast shade).
- Not sampled: night (Calamuchita, Av. 24 de Septiembre), black-and-white (Alberdi, Barrio Rawson,
  Bacacay), HDR (Carlos Keen), sunset cast (Diadema), toned (San Justo), blurred (Colonia Videla),
  old scan (Santo Domingo), distant views (Mar Chiquita, Tandil, Los Talas, Rawson 06), busy streets
  (Paraná, Jujuy), boxes that failed the rule (Urdinarrain, Gualeguay, Antigua vivienda, Rosario).
- Mix (40): 22 houses (rendered chalets, old long houses, casas chorizo, Patagonian timber), 4 row
  houses, 12 apartment buildings (6 brick towers in Córdoba), 2 street scenes. No shop, industrial or
  farm photo. Linear-light box means to sRGB; lightness +-10%.

## By class (measured)
- **Houses, render (11 photos, 9 measured)**: grey and greige render is as common as white:
  grey #aa9e93, #9d9eae, greige #76726a, Gualeguay grey (visual); cream #b4a387, pinkish cream #97807f;
  white in sky light #969aa8. Painted beach houses (Camet Norte, 1 photo): saturated yellow #f6c901,
  sky blue #7ecae4.
- **Houses, brick (4 photos)**: sunlit orange brick #c39d7c (Oberá), buff brick #98806e (Allen).
- **Roofs, clay tile (5 measured)**: all weathered, brown or pink-brown: #a68785, #786861, #684a42,
  #60403d. No bright orange tile measured; bright tile seen only on 2 new chalets (Versalles, visual).
- **Roofs, sheet (2 photos)**: Río Gallegos green #406e54 and bright red #ba3723; faded red
  #d48e8a (Camet Norte).
- **Apartments (12 photos, 6 measured)**: brick towers dark and brown: #885a4f, #724e37, #5b443a
  (partly shaded); white render #b6b1b0; salmon render #bf9c89; Rosario stone-coloured render (visual).
- **Stone (1 photo)**: pale grey stone #e6e2c6 (San Luis, over-exposed).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| arg-casa-ladrillo-visto, arg-casa-medianeras-ladrillo, arg-edificio-ladrillo-visto, arg-torre-ladrillo (wall) | #a5523a:.45 #b8683f:.30 #8a4632:.25 | #885a4f #724e37 #5b443a #c39d7c #98806e | #8a5a48:.35 #a5523a:.25 #b8683f:.15 #6e4a38:.15 #a08470:.10 | 4 of 5 brick samples browner and darker than #a5523a; buff #a08470 rests on 1 photo (Allen) |
| arg-chalet-teja, arg-casa-ladrillo-visto, arg-duplex-teja (roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | weathered tile #a68785 #786861 #684a42 #60403d | #8a5a44:.35 #b4603c:.25 #6e4e46:.25 #a07a70:.15 | all 5 tile samples darker or greyer than #b4603c |
| shared render palette (chalet, cajon-losa, chapa, ph-dos-plantas, duplex, locales) | #f2efe6:.30 #e8dcc0:.22 #d9cdb4:.12 #b5b2ab:.12 (+ colours .24) | grey #aa9e93 #9d9eae, greige #76726a in 4 of 9 render samples | #f2efe6:.26 #e8dcc0:.18 #d9cdb4:.12 #b5b2ab:.16 #a8a29a:.08 (+ colours .20, each scaled 5/6) | grey render more common than the pack's 12% |
| arg-casa-chorizo (wall) | #e8dcc0:.30 #f2efe6:.20 #d9cdb4:.15 #b5b2ab:.15 #e6c25a:.08 #c98a6a:.07 #9cc4a4:.05 | old long houses grey (Defensa, Emilio Mitre, Gualeguay) | #e8dcc0:.25 #f2efe6:.15 #d9cdb4:.13 #b5b2ab:.22 #a8a29a:.10 #e6c25a:.06 #c98a6a:.05 #9cc4a4:.04 | 3 old-house photos grey |
| arg-casa-patagonica (roof) | #3f5a48:.30 #7a3b32:.30 #4b4d50:.25 #9a9da0:.15 | green #406e54, bright red #ba3723 | #3f5a48:.30 #7a3b32:.15 #b03c2a:.15 #4b4d50:.25 #9a9da0:.15 | **single photo** (Río Gallegos) |
| arg-casa-chapa (roof) | ... #7a3b32:.12 ... | faded red sheet #d48e8a | no change | **single photo** |
| painted coastal houses | #e6c25a:.07 #9cc4a4:.05 in shared palette | saturated yellow #f6c901, sky blue #7ecae4 | no change | **single photo** (Camet Norte resort) |
| apartments (render), towers (render), offices, industrial, farm looks | as current | white #b6b1b0, salmon #bf9c89 fit the pack; no industrial or farm photo | no change | consistent or not covered |

## What the photos cannot settle
- Hollow-brick (ladrillo hueco) self-built houses: none in the sample.
- Shops, offices, industrial sheds, farm buildings, adobe of the north-west: no measurable photos.
- Regional balance: Córdoba and Buenos Aires province dominate; the north-west and Cuyo are absent.
- Share of flat versus tiled roofs: photos are from the street; roofs mostly hidden.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows: file, title, page URL, image URL, sha1, licence, author).
