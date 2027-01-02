# Photo colour check: Romania (rou-country 0.2.0), second attempt (26 Dec)

## What was fetched
- 5 generator calls: Houses in Romania (50 files, many old paintings, details and interiors), Apartment
  buildings in Romania (11), Streets in Bucharest (50), Houses in Bucharest (30), Rural architecture in
  Romania (0). 40 thumbnails downloaded (`provenance.csv`). No refusal.
- Dropped before sampling (18): 8 Bucharest street views with no usable wall (trees, roads, crowds), a
  golden-hour street (Bacau), a mosaic gable (Timisoara), a stone house and a fence (Huedin), an old
  glass-plate photo (Gorj), 2 backlit houses (Prislopu Mare 01, Huedin 05), a backlit street (Erie Eroul),
  2 Bucharest houses hidden by trees or half demolished.
- **22 photos sampled, 35 boxes** (`sheets/spec3.txt`, `sheets/samples3.txt`; boxes checked with a
  10 x 10 cell probe, `bin/cells.py`). Lightness +-10%; about a third overcast or in shade.
- Mix: 8 village and small-town houses, 6 Bucharest town houses, 2 roof-only (Sinaia villa, Bucovina),
  6 apartment-block photos (Busteni, Ramnicu Valcea x2, Bacau, Sibiu x2).

## By class (measured)
- **Village and small-town houses (8)**: strong renders in 5 of 8: orange #c98d67, ochre #c1834d, blue
  #697d7c, blue-grey #576373, pink-mauve #745759 (part shade); white or grey-white #ede6e2, #96999a
  (shade); weathered render #93755a; unrendered block #a19882 (new house).
- **Bucharest town houses (6)**: cream #d7cebc, white #b8b7b7, #a2a39e; beige #898668; ochre #bda57b;
  grey-brown weathered #575047.
- **Roofs (13 boxes)**: clay tile #834d32, weathered #998388, #a37a66, #857a71, overcast #916652, dark
  brown-grey tile #43434b; red metal tile #8d3444, #ab9697 (block); near-black metal #1e2323; grey or
  rusty sheet metal #a2988c, #959090, #b9bbbd; shingle #636465; blue-green metal #a8cbd7 (one block).
- **Apartment blocks (6 photos)**: white render incl. windows #b7c0be; beige panel incl. windows #bab3ad;
  mixed blocks #94959d; brick block incl. windows #8f8279; Sibiu blocks white #90949b (overcast), beige
  #b7afa1 with weathered clay roof #857a71.
- No shop, office, industrial or farm-building photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| rou-casa-taraneasca, rou-casa-anii70 (wall) | white, cream, pastel blue #b8cbd6, green #c5d4b0, yellow #e6cf8a, pink #e3b9a5 | orange #c98d67, ochre #c1834d, blue #697d7c, blue-grey #576373 | rou-casa-taraneasca: #f2efe6:.25 #e8dcc0:.15 #b8cbd6:.1 #7d929a:.1 #c5d4b0:.1 #e6cf8a:.08 #c98d67:.1 #e3b9a5:.07 #a8a59c:.05 | measured colours stronger and darker than the pastels; 5 of 8 houses |
| rou-vila-noua (wall) | #f2efe6:.25 #e8dcc0:.25 ... #c98a5a:.04 | orange #c98d67 (Baia), unrendered block | raise #c98a5a to .1, take .06 from #f2efe6 | **rests on a single photo** |
| rou-casa-taraneasca, -anii70, -gospodarie (roof) | #b5683c:.3-.35 #9c4a34:.25 #a8a59c:.25 #6b4f3a:.15 | clay tile darker and browner: #834d32 #a37a66 #998388 #857a71; dark #43434b | #9c4a34:.2 #8a5a45:.2 #b5683c:.1 #8a7a72:.15 #a8a59c:.2 #4a4648:.1 #6b4f3a:.05 | weathered clay brown-grey; bright orange #b5683c not seen |
| rou-vila-noua, rou-duplex-nou (roof) | #9c4a34:.35 #6b4f3a:.25 #3d3f41 ... | red metal tile #8d3444; near-black metal #1e2323 | #8d3444:.25 #9c4a34:.15 #6b4f3a:.2 #3d3f41:.2 #1e2323:.1 + rest | red metal tile reads crimson, not brick-red; **2 photos** |
| rou-casa-vagon, rou-casa-negustor (wall) | cream, yellow, ochre, pastels | cream #d7cebc, ochre #bda57b, beige #898668, grey-brown #575047 | add #8a8060:.08 (weathered beige), scaled from the rest | weathered old-town renders darker |
| rou-casa-negustor, rou-cladire-eclectica (roof) | #6b6e70:.35 #9c4a34:.35 ... | grey and rusty sheet metal #a2988c #959090 #b9bbbd | #6b6e70:.25 #9a958f:.2 #9c4a34:.3 #b5683c:.15 #3f5a48:.1 | sheet-metal roofs lighter than #6b6e70 |
| rou-bloc-p10, rou-bloc-p8 (wall) | #a8a59c:.45 #c2bdb2:.25 #d5cfc2:.15 #e8dcc0:.15 | beige-white #bab3ad #b7c0be, overcast white #90949b | #a8a59c:.3 #c2bdb2:.25 #d5cfc2:.2 #e8dcc0:.15 #bab3ad:.1 | panels paler and warmer than #a8a59c; incl. windows |
| rou-bloc-caramida (wall) | renders only | brick block #8f8279 (incl. windows) | add #9c5a3c:.15, scaled from the rest | **single photo** (Bacau) |
| shops, offices, industrial, farm, timber looks | as current | 0 photos | no change | not settled |

## What the photos cannot settle
- Shops, commercial buildings, industrial halls, farm buildings and timber houses: no photos.
- The south (Wallachian plain villages) and Moldavia are thin; Transylvania and Bucharest dominate.
- Several renders were measured in shade; pink and blue values may be 10-20% too dark.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
