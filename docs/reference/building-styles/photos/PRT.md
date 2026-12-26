# Photo colour check: Portugal (prt-country 0.2.0), second attempt (26 Dec)

## What was fetched
- 5 generator calls: Houses in Portugal (32 files), Apartment buildings in Portugal (10), Streets in
  Lisbon (50), Houses in Porto (50), Houses in Lisbon (50). 40 thumbnails downloaded
  (`provenance.csv`). No refusal.
- Dropped before sampling (6): two interiors (Casa Rosa kitchen and bathroom), a close-up of
  scaffolding with a flag (Lisbon 25), an azulejo close-up with no render visible (Across the street),
  distant rooftops (Lisbon 0013), an unfinished concrete shell (Porto, Emilio Biel).
- **34 photos sampled, 52 boxes** (`sheets/spec3.txt`, `sheets/samples3.txt`; boxes checked with a
  10 x 10 cell probe, `bin/cells.py`). Mostly sunny; shaded and overcast walls read 20-35% darker.
- Mix: 8 rural or village houses, 16 town houses (Lisbon and Porto), 10 apartment or tenement blocks.
  Roof tile: 13 boxes (11 photos).

## By class (measured)
- **Roof tile (13)**: sunlit pale orange-buff #c18f6e, #c8996f, #c59d8c, #d6ac9f, #a88262, #a07160;
  lichen-covered #d3b691; weathered brown #855f4a, #98796f, #99706e, #a79695, #796d57, #68443c (shade).
  Red metal roof #8d6367 (1). Nothing as saturated as #b5583c.
- **Rural and village**: whitewash #afaa9f (sun), #7c7871 (shade), weathered white #bcb9b6, cream
  #c9b8a5, farmhouse ochre #917150 (single photo); rubble stone #9a9284.
- **Town houses (16)**: pink #ceb1a3, #9b817a; rose-red #805659; mauve #75606e (overcast); pink-brown
  #5c4542 (shade); yellow ochre #e6c977, #b37d34, #754f2e (shade); orange #b89a7d; olive #8b8475;
  pale yellow #b7b1a3, villa ochre #cebda2; magenta #b1475e (1); cream #cfc7bc, beige #a69a86, brown
  render #9f9280; white or grey-white #939593, #918b87, #888984. Granite #b8b2a7. Azulejo (blue
  pattern, mean) #63654f (1).
- **Blocks (10)**: pink #b1a2a0, #927a78, pink-beige #6a5c51 (shade); tan #c6af95; white #a5aaa5;
  grey-blue #98a0aa; grey #88878a, #939393; light blue #99a3b0 (1); tenement pale #a3968d.
- About 11 of 16 town houses are clearly coloured; 5 are white, cream or grey.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| all clay-tile looks (moradia-rebocada, casa-terrea, casa-urbana, granito, monte-alentejano, rural) (roof) | #b5583c:.4 #c06a44:.3 #a04e38:.2 #c98a5a:.1 | pale orange-buff #c18f6e #c8996f; weathered brown #855f4a #99706e; lichen #d3b691 | #b5583c:.15 #c06a44:.15 #c08a68:.25 #a07160:.2 #8a6250:.15 #d0b090:.1 | 13 roof boxes; none saturated red-orange; aged Portuguese tile is paler and browner |
| prt-casa-urbana-rebocada, prt-predio-loja (wall) | #f6f3ea:.4 #f0deb0:.2 #e8c8b0:.1 #e0b090:.1 #c8d4dc:.1 #d8d4cc:.1 | 11 of 16 coloured: pink, ochre-yellow, orange, rose-red, olive, mauve | #f6f3ea:.25 #f0deb0:.12 #e6c070:.12 #e8c8b0:.12 #d8a080:.1 #c89090:.08 #8a5a5a:.05 #c8d4dc:.06 #d8d4cc:.1 | Lisbon and Porto town houses are more strongly coloured; rose-red **2 photos** |
| prt-predio-antigo (wall) | #f0deb0:.3 #e8c8b0:.2 #f0ece0:.2 #c8d4dc:.1 #d99a7a:.1 #7fa8c0:.1 | as town houses; magenta 1, blue 1 | #f0deb0:.25 #e8c8b0:.2 #f0ece0:.15 #e6c070:.12 #d99a7a:.1 #c8d4dc:.08 #7fa8c0:.05 #b04860:.05 | ochre-yellow common in Alfama; magenta **rests on a single photo** |
| prt-predio-rebocado, prt-predio-moderno (wall) | #f0ece0:.4 #e8dcc0:.2 #f0deb0:.1 #e0b090:.1 #d8d4cc:.2 | pink 4 of 10 blocks; tan; grey | #f0ece0:.3 #e8dcc0:.15 #d8b0a8:.15 #e0b090:.1 #c6af95:.1 #d8d4cc:.2 | pink-rendered blocks frequent (Coimbra, Caldas, Porto, Lisbon) |
| prt-moradia-rebocada, prt-moradia-terrea-rebocada (wall) | #f6f3ea:.6 #ece6d4:.2 #f0deb0:.1 #e8c8b0:.1 | white, cream; pale yellow; orange (Serafina) | #f6f3ea:.5 #ece6d4:.2 #f0deb0:.15 #e8c8b0:.1 #d8a080:.05 | orange **rests on a single photo** |
| prt-casa-rural-rebocada (wall) | #f6f3ea:.6 #ece6d4:.2 #f0deb0:.1 #e8c8b0:.1 | white and weathered white; ochre farmhouse (1) | add #c8a070:.1 (ochre), scaled from the rest | **single photo** |
| prt-casa-granito, casa-rural-granito, casa-terrea, monte-alentejano (wall) | as current | granite #b8b2a7, rubble #9a9284, whitewash | no change | matches |
| azulejo looks | blue, green, ochre, white | blue azulejo #63654f; red-patterned facade (1) | no change | **single photo** each; tile mean is not a colour choice |
| shops, offices, industrial, farm stores, xisto, towers | as current | 1 tower, grey #88878a | no change | not settled |

## What the photos cannot settle
- Offices, industry, farm stores, schist (xisto) houses: no photos.
- Lisbon and Porto dominate (24 of 34); Alentejo and the interior north are thin.
- Flat or membrane roofs of blocks: no roof views.
- Lightness: strong sun versus shade; hue shifts are the main finding.
