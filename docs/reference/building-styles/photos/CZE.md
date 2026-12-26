# Photo colour check: Czechia (cze-country 0.2.0), second attempt (26 Dec)

## What was fetched
- 6 generator calls: Houses in the Czech Republic (2 files), Apartment buildings in the Czech Republic
  (50), Family houses in the Czech Republic (0), Single-family houses in the Czech Republic (0), Houses
  in Prague (50), Farmhouses in the Czech Republic (40). National house categories are almost empty, so
  Prague was used for houses. 40 thumbnails downloaded (`provenance.csv`). No refusal.
- Dropped before sampling (8): a dim, vignetted village photo (Lany), a hillside with graffiti garages
  (U plynarny 71), an ivy-covered house, a backlit farmhouse in trees (Krivosin), a block in shade
  (Holesov), a far-off Prosek slab, a Prague tenement row where boxes hit windows (Praha kamienice), and
  a modern house seen only as a corten box behind a gate (Klanovice).
- **32 photos sampled, 51 boxes** (`sheets/spec3.txt`, `sheets/samples3.txt`; boxes checked with a
  10 x 10 cell probe, `bin/cells.py`). Lightness +-10%; about half overcast.
- Mix: 16 houses (13 in Prague suburbs and villages, 1 Ostrava tenement, 2 modern), 11 panel or
  recent blocks, 5 farmsteads.

## By class (measured)
- **Houses (16)**: white or grey-white render #9ea0ad, #a3b4c9 (sky-lit), #808686, #cfc4bf, grey #888b8d,
  beige-grey #8f8a8b; ochre or yellow #9f9285, #876e50, #c1a87a, #baae99 (villa); pink-mauve #8a7982,
  old red render #846a5d, brown-red #63453b; buff brick #776957 (villa), red brick #a48477 (functionalist
  villa); Ostrava tenement grey-beige #ad9e89; timber cladding #afa5a4 (new).
- **Pitched roofs (13 boxes)**: clay or concrete tile, sunlit orange #b96e5a, #c28785; overcast or shade
  brown-red to mauve #7f6d74, #766d77, #746369, #9b867d, #886458, #9d7d6a, #77655f; dark brown #61544d,
  #786657; grey-brown #746c51 (Radomilice, uncertain box).
- **Panel and recent blocks (11)**: 7 of 11 strongly coloured: mint #b8cdcb, ochre #b07e35, yellow
  #917e61 (winter), red #e25050, blue #4c6a7b, pale yellow #878274 (shade), pink-mauve #827779, #a79799;
  tan brick-faced end wall #a47c60; beige end wall #a69d8f; grey #838d8b, #858380, #bbbabb, white #a9aba7.
- **Farmsteads (5)**: white render #c1c4bf; baroque yellow #e4ce80; salmon #bc987f; weathered render
  #a9977c; farm shed grey #858381; yard wall ochre #ab9972; roofs #77655f, #886458, #9d7d6a, #61544d.
- No shop, office or industrial photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| all clay-tile looks (rodinny-dum, village-house, statek, old-town-house, small-house, interwar villa, dvojdomek) (roof) | #a5492f:.35-.45 #7a3b2a:.15-.25 #6b4a3a:.15 #3d3f43:.15-.25 | sunlit orange #b96e5a #c28785; weathered brown-red to mauve #7f6d74 #9b867d #886458 | #a5492f:.2 #b96e5a:.15 #8a6a62:.25 #7a3b2a:.1 #6b4a3a:.15 #3d3f43:.15 | 9 of 13 roof boxes weathered brown-mauve; bright #a5492f only fresh tile |
| cze-village-house (wall) | #f2efe6:.35 #ead9a0:.25 #e8dcc0:.2 #c5d2b8:.1 #e3c1b4:.1 | white-grey, ochre #c1a87a, pink-mauve #8a7982, old red #846a5d | #f2efe6:.3 #ead9a0:.2 #d9b36c:.1 #e8dcc0:.15 #c9c4b8:.1 #e3c1b4:.1 #c5d2b8:.05 | ochre stronger than #ead9a0; weathered grey white common |
| cze-rodinny-dum-gable, cze-small-house-attic (wall) | #e8dcc0:.4 #c9c4b8:.3 #b8b2a6:.2 #ead9a0:.1 | grey-white #808686 #888b8d; pink #8a7982; brown-red #63453b | #e8dcc0:.3 #c9c4b8:.3 #b8b2a6:.15 #ead9a0:.1 #c9a8a0:.1 #8a5a48:.05 | pink and brown-red renders in 2 of 9 suburban houses; brown-red **single photo** |
| cze-interwar-half-hip-villa (wall) | #e8dcc0:.35 #ead9a0:.25 #d6d6d2:.2 #d9b36c:.2 | buff brick #776957; red brick and white #a48477 | add #a08a70:.15 (buff brick), scaled from the rest | **2 photos** |
| intl-precast-slab-block, intl-precast-apartment-block, intl-precast-residential-tower (cze overrides) | as pack (pastel) | 7 of 11 strongly coloured: mint, ochre #b07e35, red #e25050, blue #4c6a7b, yellow, pink-mauve | add #c9a060:.1 (ochre), #b8cdcb:.08 (mint), #5a7a8c:.06 (blue), #c86060:.04 (red), scaled from the rest | renovated panel estates are boldly coloured; red **rests on a single photo** |
| cze-zdena-bytovka, cze-brick-block-fifties | as pack | tan brick-faced end wall #a47c60 (1) | no change | **single photo** |
| cze-statek (wall) | #f2efe6:.4 #ead9a0:.3 #e8dcc0:.2 #e3c1b4:.1 | white, baroque yellow #e4ce80, salmon #bc987f, weathered #a9977c | #f2efe6:.35 #ead9a0:.25 #e8dcc0:.15 #e3c1b4:.12 #b8a888:.13 | weathered farm render in 2 of 5 |
| cze-collective-cowshed (wall) | #c9c4b8:.35 #d6d6d2:.3 #e8dcc0:.2 #a5553c:.15 | grey render #858381 (1) | no change | **single photo** |
| shops, offices, industrial, row houses, flat-roof houses, timber barn | as current | 0 photos | no change | not settled |

## What the photos cannot settle
- Shops, offices, industrial halls, flat-roof "kostka" houses and row houses: no photos.
- Houses lean to Prague suburbs (Hostivar); Moravian and Silesian villages are thin.
- Panel colours come from renovated estates; unrenovated grey panels may be under-sampled.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
