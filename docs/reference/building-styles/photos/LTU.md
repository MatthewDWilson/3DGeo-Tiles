# Photo colour check: Lithuania (ltu-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Lithuania (45 files, many village
  panoramas), Streets in Vilnius (40, many roads), Apartment buildings in Lithuania (10), Wooden
  houses in Lithuania (50), Streets in Kaunas (13). 40 thumbnails (800 px) downloaded. No
  refusal, no STOP. Provenance: `provenance.csv` (40 rows).
- Mix (40): **rural and small-town houses 20**, **village panoramas 7**, **Vilnius and Kaunas 10**
  (3 are roads without facades), **apartment blocks 3**.
- **29 accepted samples from 21 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; boxes re-placed twice. Dropped by
  eye after the first pass: boxes on windows, sky, grass or deep shade (A house, Zalavas,
  Steigviliai brick, Malūnų street, Kaunas courtyard, Krivių street, a Kaunas roof on sky).
- Several walls are in shade or low evening light (Trakai orange, Kęsai ochre); their hexes are
  darker than the paint and are used for hue only.

## By class (measured)
- **Boarded houses (10 photos, 10 samples)**: unpainted grey boards #716e6f, #7d7c7c (Čekiškė,
  Ibutoniai); **dark green or teal paint on 3 photos** #204f35 (Kaunas), #103c3e (Trakai),
  #182f33 (Joniškis, winter); saturated blue #6480be (Kretinga); pale yellow #979183 (Kretinga,
  overcast); orange #853a08 (Trakai, evening); ochre #61430b (Kęsai, shade); near-black
  stained boards #0b090a (Vištytis, high contrast).
- **Rendered walls (3 photos, 4 samples)**: Vilnius old town cream #ceba9f, #9b968d, #a9a08e
  (shaded street); weathered grey render #504d4b (Stragnai, shade side).
- **House roofs (13 photos, 13 samples)**: grey fibre-cement or metal #6c6867, #9994a2, #767774
  (mossy), #a8a4ab; **red, red-brown or rust on 6 photos** #a78c87, #a68d94 (village panoramas),
  #a17a66, #c7948b (rusty painted metal), #a5725d (red metal), #764635 (tile, Palanga); dark
  brown #43352a; dark green #393d36; old Vilnius clay tile #6c5b68 (sky-lit).
- **Apartment blocks (2 photos, 2 samples)**: grey-beige panel #abab9e (Šilutė); burgundy panel
  #523236 (new block, Eišiškės).
- No shop, office, industrial or farm-building photograph was sampled (one ruined shed seen).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ltu-boarded-village-house (wall) | #c9a25a:.25 #7a8a5a:.20 #6b4a3a:.17 #8a7a6a:.14 #5a7a8a:.12 #e8dcc0:.12 | grey #716e6f #7d7c7c; dark green #204f35 #103c3e #182f33; blue #6480be; yellow #979183; orange #853a08; ochre #61430b; near-black | #c9a25a:.18 #2f5a45:.15 #7a8a5a:.05 #7a7878:.14 #6b4a3a:.14 #8a7a6a:.08 #5a7a8a:.06 #4a6aa0:.06 #e8dcc0:.10 #2a2420:.04 | dark green on 3 of 10 board photos, sage on none; grey unpainted boards on 2; the blue and near-black additions rest on **single photos** each, so they get small weights |
| village and boarded house roofs (`#8c8c88:.45 #6f7072:.30 #3d3f43:.15 #a5492f:.10`: ltu-boarded-village-house, ltu-soviet-brick-house, ltu-alytus-house, ltu-paired-house) | as left | grey 4 of 13 roof photos; red, red-brown or rust 6; dark brown 1; dark green 1 | #8c8c88:.30 #6f7072:.20 #3d3f43:.10 #a5492f:.10 #a07060:.20 #764635:.10 | half of the sampled roofs are red-brown or rusty painted metal; the pack has 10% red |
| ltu-old-town-house, ltu-old-tenement (wall) | pastel creams and yellows | #ceba9f #9b968d #a9a08e | no change | 2 photos, one shaded street; consistent with #e8dcc0 once shade is allowed |
| ltu-new-apartment-block (wall) | #f4f3ef:.50 #d6d6d2:.20 #8c8c88:.10 #3d3f43:.10 #8e4a36:.10 | burgundy panels #523236 with white | add #6a3a40:.08 (from #f4f3ef) | **single photo** |
| ltu-small-block-of-flats, ltu-brick-walk-up, intl precast | as current | grey-beige panel #abab9e | no change | **single photo**; within #c9c4b8 |
| ltu-soviet-brick-house (wall: white and yellow brick) | as current | no clear close photo | no change | not settled |
| shops, offices, industrial, farm looks | as current | no photo | no change | not settled |

## What the photos cannot settle
- White- and yellow-brick Soviet houses (weight .25) and paired houses (.40): seen only in distant
  village panoramas, not measured.
- New rendered and clinker houses, row houses (kotedžai): no close photo.
- Farm buildings, cowsheds, halls and shops: none sampled.
- Board colours rest on 10 photos, several shaded or in evening light; the green and roof-red
  shifts are moderate hints, not counts.
