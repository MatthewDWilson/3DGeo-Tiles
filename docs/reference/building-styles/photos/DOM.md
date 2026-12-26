# Photo colour check: Dominican Republic (dom-country 0.2.0), second attempt (26 Dec 2026, from 00:10 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in the Dominican Republic (13 files),
  Streets in the Dominican Republic (31); Houses in Santo Domingo, Streets in Santo Domingo,
  Streets in Santiago de los Caballeros and Streets in Puerto Plata were empty (0).
  36 thumbnails (800 px), all there were after filtering. No refusal, no STOP.
- **19 samples from 12 of the 36 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule as for Colombia (`bin/pickhex.py`); two
  passes (second pass labels end in " b"); 19 boxes rejected by the rule, 17 dropped by eye (sky,
  shade, hedge, road, distant roofs).
- Not sampled: wide street views with buildings small or in shade (Avenida Duarte, Avenidas, Nagua,
  Cabrera, Monte Plata 2, Plaza bandera, Transporte público, Comendador, Boca Chica, Jarabacoa,
  Presidente Billini, Santa Bárbara de Samaná, Los Charamicos), estate houses (Milenium, Caribe,
  Melisa: boxes on shade or roofs failed), Rancho Español (all boxes rejected), apartment block
  (Calle 30 de Marzo, rejected).
- Mix (36): **22 street views** in provincial towns, 8 houses (rural board houses, estates, batey),
  Santo Domingo only 3 (Ciudad Colonial, Santo Domingo Este, Avenida), Santiago 1, Puerto Plata 1.

## By class (measured)
- **Board houses (5 photos, 6 samples)**: turquoise #679e99 (batey), weathered grey #87959d,
  brown #908377, blue-grey siding #4d5665 (Puerto Plata, partly shaded); pink boards on Sabana Buey
  house by eye (box rejected). Block base #787366.
- **Rendered houses and shops (6 photos, 10 samples)**: salmon #9b6d5a, pink #b4939a, peach #82786c,
  cream #b09d86, white #aba29a, #d6dfe5, colonial beige-grey #a3a8ad, ochre #895e4a; green colmado
  #415e4f, green plinth band #345e5c; red lower wall #996f69 (Las Salinas).
- **Roofs**: zinc sheet #848085 (Sabana Buey), red-painted sheet #923d32 (Santiago old centre);
  yellow-painted sheet #dece53 on a batey shack. Concrete slab roofs on most town photos by eye
  (not measurable from street level); red clay or concrete tile on estate houses (Milenium,
  Caribe, Melisa) by eye only.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| dom-casa-de-tabla (wall) | #7fc4c0:.16 #e88a9a:.12 #e6c25a:.12 #5d9fd0:.12 #8fc47a:.12 #f2efe6:.12 #f2a98a:.10 #a9c7dc:.08 #8a7a66:.06 | turquoise #679e99, weathered grey #87959d, brown #908377, blue-grey #4d5665 | #6aa09a:.16 #e88a9a:.12 #e6c25a:.10 #5d9fd0:.08 #8fc47a:.10 #f2efe6:.10 #f2a98a:.08 #a9c7dc:.06 #908377:.10 #87959d:.10 | turquoise duller than #7fc4c0; bare or weathered boards on 3 of 5 board-house photos, current .06 too low (**cell readings on 5 photos, 2 shaded**) |
| barrio render looks (dom-casa-barrio, dom-colmado, dom-casa-dos-niveles) | 12 colours, #f2efe6:.18 ... #d98a3c:.03 | salmon, pink, peach, cream, white, ochre; strong green colmado | add #3f8a5a:.04 (from #f2efe6, .18 to .14) | green colmado and green plinth on 2 photos; pastels otherwise consistent |
| barrio render looks (facade note) | none | coloured plinth or lower wall (green, red) on 3 photos | note for the facade code: contrasting lower-wall band | **3 photos** |
| colonial looks (Ciudad Colonial, Santiago) | as current | beige-grey #a3a8ad, ochre #895e4a, peach (Santiago) | no change | **single photo each**, in shade |
| zinc roofs | #9a9da0:.45 #b8bcbd:.20 #8a5a44:.15 #a33a2e:.10 #2f5a3a:.05 #3a5a8a:.05 | grey #848085, red #923d32, yellow #dece53 | no change | consistent; yellow-painted sheet on **a single photo** |
| slab roofs, apartments, dom-residencia | as current | not measurable | no change | no usable roof or apartment sample |

## What the photos cannot settle
- Santo Domingo and Santiago barrios: almost no street-level house photos (categories empty).
- Slab roof colours, estate tile roofs, apartments and towers: no usable sample.
- Most changes above rest on few photos; the board-house change is the firmest (5 photos).
- Provenance: `provenance.csv` (36 rows).
