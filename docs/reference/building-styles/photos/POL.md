# Photo colour check: Poland (pol-country 0.2.0), second attempt (25 Dec 18:55 UTC)

## What was fetched
- 6 generator calls: Houses in Poland (50 files), Apartment buildings in Poland (50), Tenement houses in
  Poland (45, mostly Lublin), Single-family houses in Poland (0), Barns in Poland (3, two are 1930s
  paintings), Shopfronts in Poland (0). 40 thumbnails downloaded (`provenance.csv`). No refusal.
- Dropped before sampling: 1 ceramic model, 1 sunset street, 1 golden-hour block, 1 distant view, 1
  facade in tree shade. 35 photos sampled, 51 boxes (`sheets/spec3.txt`, `sheets/samples3.txt`;
  boxes drawn in `sheets/b*.jpg`, `c*.jpg`). Lightness +-10% (exposure, overcast in about a third).
- Mix: 12 detached houses (6 since 1990, 3 village brick, 3 timber), 1 semi, 9 tenements and old town
  houses, 11 apartment blocks (6 panel estates, 3 developer blocks, 2 small blocks), 1 farm, 1 outbuilding.

## By class (measured)
- **New detached houses (6)**: render cream #d3c1a3, beige-pink #ae9887; (no pure white seen in sun).
  Roofs: red ceramic or concrete tile 5 of 8 roof samples: #945550, #7a3d3b, sunlit #cf8771, #bc818c;
  dark brown metal tile #846e72, #8a7576 (aerial); graphite #282d46 (semi).
- **Village brick houses (3) and semi (1)**: red brick incl. mortar #ae8b7a, sunlit #dbbca7; cream or
  buff clinker #a29f93, #a39d95 (2 of 4 are cream/buff, not red). Old roofs weathered clay #a88f83,
  #7e5b51.
- **Timber houses (3)**: dark grey or charcoal boards and logs #4c5660, #43444b, #555c56; white or cream
  render ground floor. Roofs: fibre-cement #b2b7bd (sun), #a1a2a4 (overcast), dark slate #525761;
  village sheet roofs grey #808590 and painted green #9ec9b8.
- **Tenements and town houses (9)**: weathered grey #83827a, #686a5d (overcast); ochre-brown #917d61,
  #928874; restored salmon #cfa386; pink #978271; unrendered Silesian brick, buff #bba27e and grey-red
  #ada39b (2 of 9); clay roofs #7e5b51; grey metal #505b77.
- **Panel estates (6)**: insulated pastels: cream #edd4a3, white #e7e8ea, orange #c0a390, pink #bc9e99,
  salmon #a9877b, ochre #968c84; one unrenovated grey slab #868789 (overcast).
- **Small and developer blocks (5)**: yellow-ochre #caa068, #cecfb8; beige #ad9880 with orange-red
  accent panels; white #c4c8ce with red panels (2013); red tile roof #7a3d3b.
- **Farm and outbuilding (2)**: white render #95929c (overcast) with grey sheet roof #847d84; raw hollow
  clay block #7a543f (shaded, orange-brown).
- No shop, office or industrial photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| pol-catalogue-house-gable, pol-blizniak, pol-multi-hip-house (wall) | #f2efe6:.45 #e8dcc0:.25 #ead9a0:.15 #d6d6d2:.15 | cream #d3c1a3, beige-pink #ae9887, beige #ad9880 | #f2efe6:.3 #e8dcc0:.22 #ead9a0:.12 #d6d6d2:.1 #d3c1a3:.14 #c9ab94:.12 | sand and beige-pink renders common; white over-weighted |
| same (roof) | #a5492f:.3-.4 #7a3b2a:.2 #3d3f43:.25-.35 #6b4a3a:.1-.15 | red tile #945550 #7a3d3b; brown metal tile #846e72; graphite | #94504a:.3 #7a3b2a:.15 #6b4a3a:.2 #3d3f43:.25 #c07a64:.1 | measured red darker, less orange than #a5492f; brown metal tile common |
| pol-brick-village-house, pol-brick-barn (wall) | #8e4a36:.45 #a5553c:.3 #7a3b2a:.15 #6b4a3a:.1 | brick+mortar #ae8b7a; cream/buff clinker in 2 of 4 | #9a6a55:.3 #8e4a36:.2 #a5553c:.15 #c9b99a:.2 #6b4a3a:.15 | yellow and cream clinker missing; mortar lightens red brick |
| pol-timber-village-house, pol-timber-barn (wall) | #8a7a6a:.3 #6b4a3a:.2 #c9b98a:.15 #7a8a5a:.15 #e8dcc0:.1 #5a7a8a:.1 | dark grey-charcoal boards and logs (3 of 3) | #4a4e52:.35 #6b4a3a:.2 #8a7a6a:.2 #5a7a8a:.1 #c9b98a:.08 #7a8a5a:.07 | all measured timber is dark grey, near-black |
| pol-timber-village-house, pol-postwar-gable-house (roof) | #8c8c88:.4-.45 #6f7072:.2-.3 #a5492f:.1-.25 #3d3f43:.15 | fibre-cement #b2b7bd #a1a2a4; dark slate #525761; green metal | #a8aaac:.25 #8c8c88:.3 #6f7072:.2 #3d3f43:.1 #a5492f:.1 #5f8a78:.05 | fibre-cement lighter; painted green sheet seen |
| pol-kamienica, pol-small-town-kamieniczka, pol-small-prewar-block (wall) | #c9c4b8:.25 #e8dcc0:.25 #ead9a0:.15 #d6d6d2:.15 #8e4a36:.1 #e3c1b4:.1 | weathered grey and ochre-brown; salmon; buff brick (Silesia) | #c9c4b8:.2 #e8dcc0:.2 #ead9a0:.12 #d6d6d2:.1 #8f8c82:.1 #c9a878:.08 #8e4a36:.07 #bba27e:.05 #e3c1b4:.08 | darker weathered render and buff brick absent from pack |
| intl-precast-slab-block, intl-precast-apartment-block, intl-precast-residential-tower (pol overrides) | pastel #e8dcc0 #ead9a0 #d6d6d2 #f2efe6 #c5d2b8 ... | cream, white, orange, pink, salmon, ochre; one grey | add #e0b48c:.1 (warm orange) and #a9a8a4:.08 (unrenovated grey), scaled from the rest | warm oranges and pinks frequent on renovated estates |
| pol-developer-block, pol-recent-szeregowiec (wall) | #f4f3ef:.6 #d6d6d2:.2 #8c8c88:.1 #3d3f43:.1 | white and beige with red-orange accent panels | #f4f3ef:.45 #e8dcc0:.15 #d6d6d2:.15 #8c8c88:.1 #3d3f43:.08 #b5553c:.07 | beige and coloured accent panels in 3 of 3 |
| pol-kostka, pol-flat-roof-szeregowiec, pol-familok, shops, offices, industrial, cowshed | as current | 0 photos | no change | not settled |

## What the photos cannot settle
- Kostka (1970s cube houses), familoki, shops, offices, industrial halls and farm sheds: no photos.
- Tenements lean to Lublin; Warsaw, Kraków and Łódź are hardly sampled.
- Roofs: 17 usable roof samples; metal roofs often reflect sky (Staniszów #6988ab) and were read as dark.
- Brick values include mortar; sunlit brick reads lighter than its unlit colour.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
