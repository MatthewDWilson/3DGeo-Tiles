# Photo colour check: Ukraine (ukr-country 0.2.0), second attempt (26 Dec)

## What was fetched
- 6 generator calls: Houses in Ukraine (50 files, many museum farmsteads and Carpathian ruins), Apartment
  buildings in Ukraine (31, several war-damage photos), Rural houses in Ukraine (0), Houses in Lviv (0),
  Houses in Kharkiv (11), Residential buildings in Ukraine (12). National house categories are thin, so
  Kharkiv was tried; Lviv has no files at that level. 40 thumbnails downloaded (`provenance.csv`). No refusal.
- Dropped before sampling (10): 3 more views of the same two architect-designed Krotoshyn houses, an old
  postcard (Dolha), a house in foliage, a winter yard in shade (Kharkiv), a block in tree shade
  (Chernihiv), a hazy distant skyline (Dnipro), a winter view through trees (Kramatorsk), a distant block.
- **30 photos sampled, 38 boxes** (`sheets/spec3.txt`, `sheets/samples3.txt`; boxes checked on
  `sheets/b0.jpg`, `b1.jpg` and with a 10 x 10 cell probe, `bin/cells.py`). Lightness +-10%; about half
  overcast. 2 photos are rooftops after renovation (flat-roof membranes).
- Mix: 9 houses (1 museum khata, 2 new architect houses), 5 old town houses or tenements, 14 apartment
  buildings (6 panel, 5 brick, 1 rendered post-war, 2 new), 2 flat roofs.

## By class (measured)
- **Village and suburban houses (7)**: white or pale silicate and whitewash #d7cbbc, #d2cbc2, #ced2d2
  (museum); pink-beige #bfafa2; mint-green render #7dbd8a; salmon render #f4ccac (burnt house, sunlit).
  Carpathian house dark blue-grey shingle #323941. Roofs: fibre-cement #777878, #76706e, sunlit #d2cdd0;
  green metal #457167, #667e6b (2 of 5 roofs); thatch #948981 (museum). No red roof on a house.
- **New architect houses (2, one project)**: dark grey cladding #8a8e97, red-brown timber #895c47.
- **Old town houses and tenements (5)**: salmon or ochre render, overcast #704f45, #625347; grey render
  tenement #7b7a7a (Kharkiv); light red brick incl. windows #99897d.
- **Panel blocks (6)**: beige tile #cdb19b, #b69c73 (2 of 6); grey #797874, #7a8590, #c1bdb6, #a0a3b8
  (haze; incl. windows in 4).
- **Brick blocks (5)**: light red brick with mortar #baa19d, #b69f8d, #a9988f (3 of 5); grey silicate
  #8f8a85; Bar 9-storey grey-olive #717060 (part shade).
- **Post-war 2-storey block (1)**: brown render #665541 (overcast).
- **New blocks (2)**: orange render #c49b80; red-brown brick #7e6556 with buff #ad8c6f.
- **Renovated block (1)**: white insulation render #fafaf8 over a turquoise base #5b9f89.
- **Flat roofs (2)**: membrane #787782, #5d6e7b.
- No shop, office, industrial or farm photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ukr-block-house (wall) | #f2efe6:.35 #e8dcc0:.25 #d5d2c8:.2 #b8cbd6:.1 #e6cf8a:.1 | white #d2cbc2; pink-beige #bfafa2; mint #7dbd8a; salmon #f4ccac | #f2efe6:.3 #e8dcc0:.15 #d5d2c8:.15 #c9b8a8:.12 #e3b9a5:.1 #b8cbd6:.08 #e6cf8a:.05 #a8d4b0:.05 | coloured renders in 3 of 7 houses; mint **rests on a single photo** |
| silicate, red-brick, block, farmstead, dacha (roof) | #a8a59c:.35 #9c4a34:.2 #6b4f3a:.15 #3f5a48:.1 #3d3f41:.1 #b8bcbd:.1 | fibre-cement grey #777878 #76706e #d2cdd0; green metal #457167 #667e6b; no red | #a8a59c:.3 #7a7a78:.15 #4f7466:.2 #6b4f3a:.1 #9c4a34:.1 #3d3f41:.05 #b8bcbd:.1 | green metal in 2 of 5 roofs; red not seen (5 roofs only) |
| ukr-khata-mazanka (wall) | #f2efe6:.75 #b8cbd6:.15 #e8dcc0:.1 | white #d2cbc2 (with blue trim) | no change | consistent |
| ukr-panel-nine-storey (wall) | #d5d2c8:.35 #c2bdb2:.2 #b8cbd6:.15 #e8dcc0:.15 #c9a98a:.15 | grey #797874 #7a8590 darker; beige tile #cdb19b #b69c73 | #d5d2c8:.25 #c2bdb2:.15 #8a8a86:.15 #b8cbd6:.1 #e8dcc0:.1 #c9a98a:.15 #b69c73:.1 | weathered grey panels darker than pack; ochre tile seen |
| ukr-khrushchovka-brick (wall) | #e6e3d8:.45 #d5d2c8:.2 #a85a3c:.2 #9c4a34:.15 | light red brick #baa19d #b69f8d #a9988f (3 of 5); grey silicate #8f8a85 | #e6e3d8:.25 #c9c4ba:.15 #8f8a85:.1 #b49a8c:.25 #a85a3c:.15 #9c4a34:.1 | red brick with mortar reads pale pink-brown; silicate weathers grey |
| ukr-novobudova (wall) | #f2efe6:.3 #e8dcc0:.2 #d9a860:.15 #d5d2c8:.15 #c98a5a:.1 #4b4d50:.1 | orange #c49b80; red-brown and buff brick | #f2efe6:.25 #e8dcc0:.2 #d9a860:.12 #d5d2c8:.13 #c98a5a:.15 #7e6556:.05 #4b4d50:.1 | orange-brown brick and render in both new blocks; **2 photos** |
| ukr-two-storey-postwar-flats (wall) | #e8dcc0:.35 #e6cf8a:.3 #d5d2c8:.2 #e3b9a5:.15 | brown render #665541 (overcast) | no change | **single photo**, overcast |
| ukr-old-town-house-west, ukr-prewar-tenement | pastels | salmon-ochre #704f45 #625347; grey #7b7a7a | add #a8a59c:.1 (grey render), scaled from the rest | grey render seen in 1 of 5 (**single photo**) |
| flat roofs (membrane, all looks) | #6b6e70:.5 #a8a59c:.3 #3d3f41:.2 | #787782, #5d6e7b | no change | consistent |
| intl-*, shops, offices, industrial, farm, carpathian timber, kotedzh | as current | 0 to 2 photos | no change | not settled |

## What the photos cannot settle
- Kotedzh (post-1991 cottages), dachas, Carpathian timber houses, shops, offices, industrial and farm
  buildings: no or one photo. The two architect houses are one project and say nothing national.
- West (Lviv) and south (Odesa) are absent; the sample leans to Dnipro, Kharkiv and the north.
- Roof colours: 5 pitched-roof samples only.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
