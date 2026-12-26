# Photo colour check: Japan (jpn-country 0.2.0), second attempt (25 Dec 18:00 UTC)

## What was fetched
- 5 generator calls (one request each): Houses in Japan, Houses in Tokyo, Apartment buildings in
  Japan, Shopping streets in Japan, Farmhouses in Japan. 40 titles listed; 33 thumbnails downloaded,
  because 7 titles with long or non-Latin names mapped to the same local file name and were skipped
  (they were never requested). No refusal.
- Not usable for colour: 2 interiors filed as apartments (red flower walls), 1 interior, 1 night shot,
  1 abstract facade, 2 close-ups (signs, fence), 1 shopping alley in shade: 8. Usable: 25.
- Mix of usable photos: 11 suburban houses (Tokyo Tama area, Chōfu, Machida), 3 traditional
  houses (Kuroimura, a 1985 mansion, a village street), 6 apartments (danchi, Sapporo, Kobe, tile-clad
  apaato, Mutsumi-so, Gazery), 3 farmhouses (Tōno thatch, a metal-covered minka, Yasaka housing not
  sampled), 1 old Tokyo rooftop view. Sheets `sheets/g*.jpg`, boxes `sheets/b0.jpg`, `b12.jpg`,
  spec `sheets/spec.txt`. Provenance: `provenance.csv`.
- Samples are linear-light box means to sRGB; 20 kept after the box check. Many Tama-area photos are
  overcast or shaded, so light sidings read 10-25% darker than they are.

## By class (measured)
- **Detached houses (14 buildings)**: siding colours by visual count: white or cream 6, beige or tan
  3, grey 2, dark (charcoal, dark brown, navy) 3. Samples: pale siding #bec0c5, white in shade
  #9a9995, grey #787c7e, beige overcast #6a6660, dark brown #4c3531, charcoal #3c3d3e, navy metal
  #5e6572. Roofs: slate-grey cement or metal #6e747b; kawara #6d676a; red-brown glazed kawara #b7a5a8
  (sky-lit, Kuroimura).
- **Traditional and old houses (4)**: dark timber #6a636b; cream plaster #b7ae97; old Tokyo roofs
  rusty corrugated metal #7f695f (about a third of roofs in that view), blue and grey sheet roofs.
- **Apartments (6)**: brown tile cladding sunlit #be926d, in shade #716f6f; danchi beige end wall
  #c9beab; Sapporo concrete #cfcfcf; Kobe beige render #a89971 and off-white #b4baa3; Gazery white.
- **Farm (3)**: thatch #88837a; metal roof over thatch blue-grey #65809c; plaster walls cream.
- Shops, offices and industrial: no usable photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| jpn-siding-house-gable, -hip, -l, jpn-terrace-house-siding (wall) | #e6dfd0:.3 #d8d0c0:.2 #c9c5bd:.2 #f0eee8:.15 #b9a58c:.15 | 3 of 14 houses dark: charcoal, dark brown, navy | #e6dfd0:.25 #d8d0c0:.18 #c9c5bd:.17 #f0eee8:.15 #b9a58c:.13 #4a4644:.07 #5a4438:.05 | dark sidings absent from the pack |
| same (roof) | #4a4a4c:.4 #3a3d42:.25 #5a4a40:.2 #3f4f45:.15 | grey roofs #6e747b, lighter than the pack | #5e646b:.35 #4a4a4c:.3 #5a4a40:.2 #3f4f45:.15 | measured roofs lighter than #3a3d42 |
| jpn-mortar-kawara-house, jpn-farmhouse-kawara (roof) | #5a5e64:.45 #3d4046:.25 #4a5a78:.15 #7a4a34:.15 | kawara #6d676a; one red-brown glazed roof | #64666b:.45 #3d4046:.2 #4a5a78:.15 #8a5a48:.2 | glazed brown share visible in rural photos |
| jpn-mortar-nagaya, jpn-kanban-shop-old (roof) | corrugated share, no rust colour | rusty corrugated metal #7f695f, about 1 in 3 old roofs | add #7f695f:.25 (from #5a5e64) | rust is the common old-roof tone |
| jpn-tile-clad-mansion (wall) | #c9b8a0:.3 #a8846a:.25 #e0d8cc:.2 #8a6a58:.15 #9a9a98:.1 | brown tile #be926d sunlit, #716f6f shade | #c9b8a0:.25 #be926d:.2 #a8846a:.2 #e0d8cc:.15 #8a6a58:.1 #9a9a98:.1 | warm mid-brown tile is common |
| jpn-danchi-slab (wall) | #e4dfd0:.4 #d8d4c8:.3 #efece4:.3 | beige #c9beab, concrete #cfcfcf | #e4dfd0:.35 #d8d4c8:.25 #c9beab:.2 #efece4:.2 | slabs a little warmer and darker |
| jpn-farmhouse-kawara (wall) | #e8e4d8:.4 #d9d2c2:.3 #4a3a2c:.3 | plaster #b7ae97 (lit), dark timber | no change | one sample only |
| jpn-metal-covered-minka (roof) | #7a3a2c:.35 #4a6a8a:.25 #5a5e62:.2 #3f5f4a:.2 | blue-grey metal #65809c | no change | consistent |
| jpn-galvalume-box-house | dark metals | navy #5e6572 | no change | consistent |
| apartments (others), shops, offices, industrial | as current | 0 to 1 photos | no change | not settled |

## What the photos cannot settle
- Shops, offices, pencil buildings, workshops and factories: no usable photograph.
- Regional variation: the sample is mostly Tokyo's Tama area; Kyūshū, Hokkaidō snow-country houses
  and Kansai machiya are thin or absent.
- Absolute lightness of white sidings: most suburban photos are overcast or shaded.
- 7 of 40 chosen titles were skipped because of a local file-name clash; a later run could fetch them.
