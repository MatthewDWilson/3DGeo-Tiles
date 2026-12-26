# Photo colour check: Hungary (hun-country 0.2.0), second attempt (25 Dec 2026, from 20:36 UTC)

## What was fetched
- Wikimedia Commons only, 4 generator calls: Houses in Hungary (50 files), Houses in Budapest (8),
  Apartment buildings in Hungary (50), Peasant houses in Hungary (0). 40 thumbnails downloaded
  (800 px); Fortepan archive scans, interiors and 1986 slide scans excluded at selection.
  No refusal, no STOP.
- 24 of the 40 photos were sampled (28 samples, `sheets/samples.txt`, `sheets/spec.txt`, boxes in
  `sheets/b/`). Not sampled: a night photo (Szeged), an evening-lit Budapest view, distant estate
  views, boxes that hit windows, sky or shade (many small boxes on single-storey houses failed).
- Mix: 22 single-storey or one-and-a-half-storey village and small-town houses (Pilismarót,
  Budakeszi, Kőszeg, Gyula, Sátoraljaújhely, Pécel, Balaton), 3 Budapest houses or tenements,
  4 housing estates or blocks, 1 farm view. Kádár-era cube houses are not clearly represented.
- Linear-light box means to sRGB; lightness +-10%.

## By class (measured)
- **Village and town houses, wall (22 photos)**: white or off-white 8 (#d4d5ce, #848996 and #9096b2
  sky-lit, plus 5 visual); cream or beige 5 (#a5886f, #8d8d7b, #7b787a grey-beige, Vác visual);
  yellow or ochre 5 (#aa985c, #b0986d, #8d8686 overcast, Pilismarót and Sátoraljaújhely visual);
  salmon, pink or orange 3 (#967872, #916645, Gyöngyös pink visual); grey-green 1 (#777b72);
  stone 1 (#847f7d).
- **Roofs (15 measurable)**: old brown-grey or plum-brown clay tile 9 (#6e6667, #807173, #5f5357,
  #745958, #4b4750, #817c82, #9c8380, #ab9181, #a68a90); dark grey 3 (#54454b, #6e6d74, #66696a);
  new orange-red tile 1 (#e08976); mossy 1 (#bba76a). Bright red appears only on new roofs (2 of ~30
  visible roofs, Felsőtárkány and Acsa).
- **Blocks (4)**: peach render #9e7662 (Kőszeg); textured beige, pink-beige, white (visual).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| all house, row and farm looks with roof #a5492f:.40-.45 | #a5492f:.45 #7a3b2a:.25 #6b4a3a:.15 #3d3f43:.15 | weathered brown-grey tile, centre about #7a6866 | #7a6462:.35 #8c6f68:.15 #a5492f:.15 #6b4a3a:.15 #5a5558:.20 | 9 of 13 tile samples brown-grey; bright red only on new roofs |
| hun-kockahaz, hun-postwar-gable-house (roof) | #a5492f:.40 #7a3b2a:.25 #8c8c88:.20 #6b4a3a:.15 | as above | #7a6462:.30 #a5492f:.15 #8c8c88:.20 #6b4a3a:.15 #5a5558:.20 | same; cube houses themselves not seen |
| hun-long-peasant-house, hun-tanya (wall) | #f2efe6:.60-.75 #e8dcc0 #ead9a0 #c5d2b8 | white dominant; ochre and salmon variants | #f2efe6:.55 #e8dcc0:.15 #d6bf78:.12 #d9a594:.08 #c5d2b8:.10 | ochre/salmon peasant houses (Pilismarót, Dobozi) 3 of 9 |
| hun-town-street-house, hun-old-town-house (wall) | #ead9a0:.25-.35 #d9b36c ... | yellow-ochre, cream, grey-green, salmon | add #b8bdb0:.07 (grey-green) from #e8dcc0 | grey-green rests on a single photo |
| hun-recent-* (white and anthracite) | as current | 0 recent houses measured | no change | not settled |
| hun-berhaz, apartments, industrial, farm buildings | as current | 1-2 photos each | no change | not settled |

## What the photos cannot settle
- Kádár cube houses (hun-kockahaz, the heaviest detached look): no clear photo; the roof change for
  this look is inferred from village houses of the same areas.
- Budapest courtyard tenements, panel estates, industrial halls and collective-farm stables.
- The Great Plain (tanya) and the east are thin; the sample leans to the Pilis hills and the west.
- Absolute lightness: use as relative evidence.
