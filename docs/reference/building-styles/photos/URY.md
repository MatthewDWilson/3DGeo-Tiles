# Photo colour check: Uruguay (ury-country 0.2.0), second attempt (26 Dec 2026, from 00:10 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Uruguay (50 files; 45 are one panoramio
  series of a seaside resort), Houses in Montevideo (50), Streets in Montevideo (41). 40 thumbnails
  (800 px): 5 resort houses, 35 Montevideo. No refusal, no STOP.
- **22 samples from 19 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Two passes of boxes (second-pass lines end in
  "b"). Rule as for Colombia (`bin/pickhex.py`); 14 rejected by the rule, 23 dropped by eye (box on
  a door, window or sky, shade).
- Not sampled: sunset (At Montevideo 604), black and white (Casa del balcón de vidrio), trees in
  front (Grito de Asencio, Bulevar Artigas, At Montevideo 002, Pocitos), backlit (Atahualpa 03),
  distant views (Yacaré, Ruta Interbalnearia), boxes that failed (Acosta y Lara, Barrio Sur pink,
  Potosí chalet wall and roof, Piedras, Atahualpa 08 salmon).
- Mix (40): 14 Montevideo standard houses and patio houses, 9 old-town (Ciudad Vieja, Barrio Sur,
  Cordón) facades, 6 1930s houses (Jardín, Atahualpa), 5 resort chalets, 5 apartment and street
  views, 1 other. Interior towns are absent.

## By class (measured)
- **Standard and street-front houses, render (14 photos, 17 samples)**: white #d5d5d4, #fdfefc,
  #fefefe (sunlit); grey and greige #b8b7ac, #c9c7bb, #ae9f8c, #aba99e, granite-chip render
  #9c937e; pink-beige #cab5a5, #9f7872; mauve #8d7a85; lavender-grey #908e95; turquoise #78c7c7,
  #4e777e; orange #f4a26b; peach #feeed3; olive #6d764b; green front #4e6154; green plinth #235e2e.
  Saturated colours (orange, turquoise, mauve, green, olive) on 7 of 19 sampled photos, mostly in
  the old town and Barrio Sur.
- **Brick (2 measured, 5 more by eye)**: tower brick #7f5642 (Pocitos), tan brick or render
  #a88e83 (Cerro Largo tower); brick seen on Espinillo 01, Cufré, Rue Montevideo, Potosí
  neighbour, Espinillo 03 (brown-red, not orange).
- **Roofs**: clay tile on the 5 resort chalets and 2 Montevideo houses by eye; measured #a37653
  only. Flat roofs of standard houses not visible from the street.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ury-casa-estandar, ury-casa-dos-plantas-revocada, ury-local-con-vivienda, ury-almacen-esquina, ury-casa-revocada-azotea (wall) | #f2efe6:.30 #e8e0cc:.20 #d9d4c4:.12 #b5b2ab:.10 #ead9b0:.10 #edc9a0:.06 #c9d6c0:.05 #b9c9d6:.04 #d9a58a:.03 (estandar similar) | white 3; greige 5 incl. granite-chip #9c937e; pink-beige 2; accents 7 | #f2efe6:.24 #e8e0cc:.16 #d9d4c4:.12 #b5b2ab:.08 #a8a090:.08 #ead9b0:.06 #edc9a0:.06 #c9a8a0:.05 #78c0c0:.04 #f0a070:.03 #8d7a85:.03 #6d7a55:.03 #b9c9d6:.02 | darker greige and a small share of strong colours; **orange, mauve and olive each rest on a single photo**; turquoise on 2 |
| ury-casa-art-deco, ury-edificio-renta (wall) | #e8e0cc:.30 #d9d4c4:.25 #b5b2ab:.15-.20 ... | 1930s houses greige #c9c7bb #aba99e #9c937e | no change | consistent |
| ury-casa-ladrillo-visto, ury-casa-fila-ladrillo, ury-duplex-cooperativa, ury-edificio-ladrillo-visto, ury-complejo-habitacional (brick) | #a8553a:.40 #b5623f:.30 #8f4a36:.20 #c27148:.10 | #7f5642, #a88e83; brown-red by eye | #a8553a:.30 #9a6048:.25 #8f4a36:.20 #b5623f:.15 #7f5642:.10 | browner, less orange; **2 measured samples (2 photos)** |
| old-town fronts (ury-casa-estandar in Ciudad Vieja, ury-comercio-centro) | as above | green plinth #235e2e, green front #4e6154 | note for the facade code: dark plinth band on 2 photos | **2 photos** |
| ury-chalet-teja (roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | measured #a37653 | no change | **single photo** |
| towers, offices, industrial, farm, ury-casa-quincho | as current | tan tower #a88e83 (1) | no change | not covered |

## What the photos cannot settle
- Interior towns, estancias, farm and industrial buildings: no photos.
- Roof colours of flat-roofed standard houses (azotea): not visible from the street.
- Montevideo brick share: 7 photos show brick, only 2 sampled.
- The resort series is one photographer's street; most of it is shaded by trees.
- Provenance: `provenance.csv` (40 rows).
