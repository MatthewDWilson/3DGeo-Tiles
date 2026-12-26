# Photo colour check: Paraguay (pry-country 0.2.0), second attempt (26 Dec 2026, from 05:00 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Paraguay (25 files), Streets in Asunción (50),
  Houses in Asunción (0 files: no such category, or empty), Streets in Paraguay (50), Residential
  buildings in Paraguay (0 files). 40 thumbnails (800 px). No refusal, no STOP.
- **21 accepted samples from 16 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes drawn in `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Rule as for Cuba
  (`bin/pickhex.py`). Boxes were placed from the 10x10 cell grid (`bin/cells.py`) after a first pass
  missed; 5 boxes rejected by the rule, 3 dropped on inspection (Emboscada: box took in doors and
  arches; Pedro Juan Caballero: box took in the street; Quiindy: box took in a pilaster and window).
- Not sampled: a photographed print with a colour cast (Casa de Irene Oviedo), a duplicate view
  (Antigua construcción, same house as Antigua casona en Arroyos y Esteros), blurred or tree-shaded
  streets (Call, Carmelitas, Borja x2, Mariscal Estigarribia street, La Pastora), overcast avenues
  (Avenida Brasilia, Cnel. Oviedo, Assunção x2), a stilt shack (Casa pendiendo de un hilo).
- Mix (40): 17 houses (mostly small towns: Arroyos y Esteros, Quiindy, Belén, Quyquyhó, Loma Plata),
  14 Asunción streets and aerial views, 9 streets in other towns.

## By class (measured)
- **Houses and old town houses (9 photos, 10 samples)**: peach #b68c66; rose-pink #b88590, #75515e
  (shaded side); cream #efe6ce; warm white limewash #d7c0af; pale blue #87b4d0; oxblood painted
  gallery wall #653825. By eye on 17 house photos: white or cream 7, pink or rose 4, peach or salmon
  3, blue 1, yellow 1, red-brown 1; exposed brick on 1 new house (Irene Oviedo, not measured).
- **Old city houses, Asunción (3 photos, 4 samples)**: ochre #ad7e40; red #6b2125; white #d1d6d9;
  overcast cream #a99e82 (San Lorenzo). Cell grid only: pale yellow #b7a683 to #c7af82.
- **Apartments and towers (3 photos)**: facing-brick tower #6a473c; white tower, shaded side
  #888680; maroon render block #442b30 (overcast).
- **Roofs (7 samples, 6 photos)**: clay tile #705e50, #835c43, #8a6447, #9d6e50, #766b62 (aerial),
  #856356 (aerial), #645954. All old tile is brown or grey-brown; no roof near #b4603c was seen.
  Cell grid only: pale corrugated sheet on a Mennonite house in Loma Plata #c8c49c.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| all clay-tile roofs (revocada-tejas, ladrillo-visto, corredor, chalet, duplex, popular-pareada, italianizante, casco-estancia) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | #705e50 #835c43 #8a6447 #9d6e50 #766b62 #856356 #645954 | #8a6447:.35 #745e52:.25 #9d6e50:.20 #b4603c:.20 | all 7 samples browner and darker than #b4603c; aerial views of Asunción agree |
| pry-casa-revocada-tejas, pry-casa-fachada-continua, pry-departamentos-bajos, pry-local-* (wall) | #f2efe6:.30 #e8dcc0:.18 #e6c25a:.10 #edb98a:.10 #9cc4a4:.08 #a9c7dc:.08 #d98a6a:.06 #c8503c:.04 #9a9690:.06 | pink #b88590 #75515e; peach #b68c66; cream #efe6ce; blue #87b4d0 | #f2efe6:.24 #e8dcc0:.18 #c48a92:.08 #e6c25a:.08 #edb98a:.10 #9cc4a4:.06 #a9c7dc:.04 #87b4d0:.04 #d98a6a:.06 #c8503c:.04 #9a9690:.04 #b68c66:.04 | rose is 4 of 17 house photos by eye (2 measured) and missing from the pack; the saturated blue **rests on a single photo** |
| pry-casa-italianizante (wall) | #e8dcc0:.30 #f2efe6:.25 #e6c25a:.15 #edb98a:.12 #d98a6a:.10 #a9c7dc:.08 | ochre #ad7e40; red #6b2125; white #d1d6d9; pale yellow (cell grid) | #e8dcc0:.28 #f2efe6:.25 #b07f45:.10 #e6c25a:.07 #edb98a:.10 #d98a6a:.08 #7a2a2a:.05 #a9c7dc:.07 | ochre and red are darker than the pack's yellow and terracotta; **each rests on a single photo** |
| pry-casa-corredor (wall) | #f2efe6:.45 #e8dcc0:.20 #e6c25a:.10 #edb98a:.10 #a9c7dc:.08 #9cc4a4:.07 | warm limewash #d7c0af; oxblood gallery wall #653825; pale yellow under gallery (cell grid #b2ae8a to #cbc69a) | #f2efe6:.40 #d7c0af:.10 #e8dcc0:.15 #e6c25a:.10 #edb98a:.10 #a9c7dc:.05 #9cc4a4:.04 #6e3a2a:.06 | oxblood **rests on a single photo** (Casa Viola) |
| pry-edificio-ladrillo-visto, pry-casa-ladrillo-visto (wall) | #b0603c:.40 #c07248:.30 #9c5236:.20 #c98a5c:.10 | facing-brick tower #6a473c | no change | **single photo**, partly sky-lit |
| pry-casa-popular-chapa, pry-casa-rural-ladrillo (roof) | #9a9da0:.45 #b8bcbd:.25 #8a5a44:.15 #7a3b32:.15 | pale beige corrugated sheet #c8c49c | no change | **single photo, cell-grid reading only** |
| apartments (revocado), towers, offices, industrial, farm sheds, timber houses | as current | white tower shaded #888680; maroon block #442b30 overcast | no change | not settled |

## What the photos cannot settle
- Sheet-metal and fibre-cement roofs (common on small houses): only one Mennonite roof, by cell grid.
- Exposed-brick houses and public-housing rows: one tower sample; brick fences seen by eye only.
- Asunción suburbs (Villa Morra, Lambaré), the Chaco beyond Loma Plata, Ciudad del Este, Encarnación:
  no usable photos.
- Absolute lightness: exposure and sky light vary; treat values as relative (+-10%).
- Provenance: `provenance.csv` (40 rows).
