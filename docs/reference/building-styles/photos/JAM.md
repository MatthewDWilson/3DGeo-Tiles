# Photo colour check: Jamaica (jam-country 0.2.0), second attempt (26 Dec 2026, from 05:05 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls: Houses in Jamaica (15 files), Streets in Kingston,
  Jamaica (2, both old postcards), Streets in Jamaica (10), Buildings in Kingston, Jamaica (15),
  Falmouth, Jamaica (40, many maps and cruise-ship views), Port Antonio (37, many maps and old
  prints). National categories are thin, hence the two town categories. 40 thumbnails (800 px).
  No refusal, no STOP. The Boundbrook drone view arrived after the sheets were made; it is hazy and
  was read by cell grid only (grey roofs #9a9b9e to #aaa9af), not box-sampled.
- **22 accepted samples from 15 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Boxes placed with the
  cell grid; 6 rejected by the rule (textured boards, tile, louvres), 4 dropped on inspection
  (Falmouth square arcade in shade, Tryall Gardens blurred from a moving car, Kingston waterfront
  louvres, an ochre house wall that read dark under the eave).
- Not sampled: a faded 1988 print (Chelsea Avenue), a filtered photo (Cassava Piece), billboard-
  painted shops (Panadol, Maggi), roads and beaches without buildings, a dim fish-tea shack, Devon
  House (landmark), crowds (Santa Cruz, Ocho Rios 1996).
- Mix (40): 12 houses (estates, board houses, a shack, a suburban house), 16 Falmouth and Port
  Antonio town views (6 aerial), 8 Kingston and Montego Bay streets, 4 other.

## By class (measured)
- **Houses (6 photos)**: white render #f3eee9, plinth #c1c2c3; turquoise boards #669b92;
  weathered blue-grey boards #616b75; stone ground floor #9c9696. By eye on 12: white or cream 5,
  turquoise, blue or green boards 3, ochre-yellow 1, pink 1, bare weathered timber 1.
- **Town shops and Georgian buildings (Falmouth, Montego Bay, Port Antonio; 5 photos)**: cut
  limestone #b0a289, #aea493; cream render #dbc09b; yellow render #8d7f4f (sky-lit); sky-lit brick
  #b08d6e. By eye: pink 2-storey shops in Falmouth and on the Falmouth road; yellow and red piazzas.
- **Roofs (10 samples, 8 photos)**: faded red-painted zinc #ca6969, #c86969, #cb6d68 (one aerial
  photo), #cf7b6d, #bf7672 (rusty), dark red #8a595f; red shingle #724a52; weathered pinkish hip
  roof #b48e84; grey zinc #787770; grey estate roof #676964; white flat roof #bec0c4. By eye on
  the 5 aerial town views: red-painted zinc about half, grey zinc a third, blue-grey or green the
  rest.
- **Zinc fence (Kingston yard)**: #9e9391 weathered.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| zinc roofs (block-house-zinc, board-house, duplex, piazza-shop, farm-block-house, scheme-terrace) | #9a9da0:.38 #b8bcbd:.20 #a33a2e:.14 #7a3b32:.10 #2f5a3a:.08 #3a4a6a:.05 #8a5a44:.05 | red paint faded #c86a68 (5 samples, 3 photos); dark red #8a595f; grey #787770 | #9a9da0:.25 #787770:.10 #b8bcbd:.13 #c86a68:.20 #a33a2e:.10 #7a3b32:.07 #2f5a3a:.06 #6a7a8c:.04 #8a5a44:.05 | red roofs are about half of the aerial views and lighter, pinker than #a33a2e; three of the five light-red samples **come from a single aerial photo** |
| jam-board-house, jam-board-row-house, jam-farm-board-house (wall) | #f2efe6:.20 #a9c7dc:.16 #b9d4c0:.14 #edd9a0:.14 #f2c4b0:.10 #8fc4c0:.08 #8a7a66:.18 | turquoise #669b92; weathered blue-grey #616b75; bare timber by eye | #f2efe6:.14 #a9c7dc:.14 #b9d4c0:.12 #edd9a0:.12 #f2c4b0:.08 #8fc4c0:.06 #669b92:.08 #616b75:.06 #8a7a66:.20 | painted boards are darker and more saturated than the pack's pastels; **each colour rests on a single photo** |
| jam-piazza-shop (wall) | #f2efe6:.25 #f0e2c0:.25 #f0c9a0:.14 #a9c7dc:.12 #edd9a0:.12 #c9c4b8:.12 | cut limestone #b0a289 #aea493; cream #dbc09b | #f2efe6:.20 #f0e2c0:.20 #b0a289:.12 #f0c9a0:.12 #a9c7dc:.10 #edd9a0:.14 #c9c4b8:.12 | Georgian stone fronts in Falmouth; **2 photos, one town** |
| jam-block-house-zinc and the other render looks (wall) | white, cream, peach, pastel mix | white #f3eee9; pink and ochre by eye | no change; consider raising #f2c4b0 to a stronger pink (#e0a0a8) | pink **by eye only** (4 photos) |
| jam-uptown-house (roof) | #7a3b32:.30 #5a5f63:.25 ... | grey #676964 (Goldeneye) | no change | **single photo**, agrees with #5a5f63 |
| jam-zinc-shed (wall and roof) | #9a9da0:.50 #8a5a44:.30 #b8bcbd:.20 | weathered zinc fence #9e9391 | no change | **single photo**, agrees |
| apartments, offices, towers, scheme houses, industrial | as current | no usable photo | no change | not settled |

## What the photos cannot settle
- Scheme houses and housing estates (Portmore, Spanish Town): none in the categories.
- Kingston suburbs and uptown houses: one estate house (Goldeneye) and one 1988 print.
- Concrete slab roofs: one white flat roof in an aerial view.
- Ochre and pink render: seen by eye only.
- Provenance: `provenance.csv` (40 rows).
