# Photo colour check: Uganda (uga-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Uganda (50 files), Streets in Kampala (50), Streets in Uganda (50).
  40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: about 22 rural and peri-urban houses (mud and wattle, mud brick, burnt brick, thatch,
  plastered bungalows; Fort Portal, Kabale, Kiteezi, Rubirizi, Lake Victoria), Entebbe apartment
  and gated home, Kampala streets (mostly distant), town streets (Jinja, Mbale, Masaka, Lira,
  Masindi, Kasese, Bundibugyo). Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx*.jpg`, `sheets/b/`;
  spec `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **22 measured samples from 18 photos** kept after checking every box by eye (37 passed the
  automatic rule; boxes in shade, on a sky-lit thatch, on grass, and the dark town-street boxes of
  Mbale and Masaka dropped). Linear-light box means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Mud and wattle, mud brick (7 photos)**: #9b7a67, red mud #734e49 and #c48567, brown #6a421c,
  #58473b (overcast); grey plastered mud #a5989b; grey cement base #816c57. Browner and redder
  than the pack's #a8744a / #c09060, with a grey plastered share.
- **Sheet roofs (6)**: new galvanised #d1dce5 (overcast), #cacfcd; rusted #b67a54, #401f16; green
  painted #6d8074 (**single photo**).
- **Clay tile (2)**: Entebbe #a16847, Jinja #b45c48. Lighter terracotta than the pack's dark
  maroon #8a2f2a.
- **Render (7)**: cream-white #d8c6be, #c4c7c7 (blurred); ochre #9f714c (Kiteezi); Entebbe orange
  apartments #834832 (lower, shaded part); beige arcade #b28e66 (Kampala); grey #8e8980, #696359.
- **Thatch**: granary #ebc58a (**single photo**, new straw). The Rubirizi hut box was rejected.
- **Burnt brick**: every brick box fell in shade and was dropped. Visual: burnt brick on about 8
  houses (Fort Portal, Rubirizi, Kiteezi, Kampala two-storeys), orange-red as in the pack.
- Visual: town shops painted yellow, cream and tan (Mbale, Masaka, Jinja), red tile on Jinja and
  Entebbe; strong yellow/red/blue advert paint on 2 or 3 street photos.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| uga-mud-wattle-house, uga-mud-brick-house, uga-mud-room-row, uga-farm-mud-house, uga-thatched-hut (wall) | #a8744a:.40-.50 #c09060:.30 #8a5a44:.20 | #9b7a67 #734e49 #c48567 #6a421c #58473b #a5989b | #a8744a:.30 #7a5a48:.25 #8a5a44:.20 #c09060:.15 #a5989b:.10 | 6 mud photos darker and browner; grey plaster on 1 (**single photo** for #a5989b) |
| uga-plastered-bungalow, uga-storeyed-villa, uga-estate-town-house (roof, tile) | #8a2f2a:.40 #a03a30:.20 #2f5f9a:.20 ... | terracotta #a16847 #b45c48 | #8a2f2a:.20 #a8604a:.20 #a03a30:.20 #2f5f9a:.20 #3a6a4a:.10 #5a5d61:.10 | 2 tile photos lighter than #8a2f2a |
| sheet-roof looks (#b9bdc1 #8f969c #8a5a42 #6b4a3a) | grey .60-.70, rust .20-.30 | bright new #d1dce5 #cacfcd; rust #b67a54 #401f16 | add #cdd5da:.15 (from #8f969c) | 2 photos of new bright sheet |
| uga-plastered-bungalow, uga-muzigo-row, uga-shop-with-rooms (wall) | #ece4d0 #e8d8a8 #f2efe6 pastels | ochre #9f714c, orange #834832, beige #b28e66, grey #8e8980 | add #b07a50:.10 and #8e8980:.10 (from #ece4d0) | ochre 2 photos; grey 2 photos; orange is shaded |
| sheet roofs (green) | #3a6a4a only on tile looks | green sheet #6d8074 | not proposed | **single photo** |
| brick looks (#a8563a #b86a48 #94482e #c07a56) | as current | about 8 brick houses | no change | **eye judgement only**; no measured brick |
| uga-shop-row-veranda (wall) | #f2efe6 #e8c838 #c83a30 #2f6aa8 #3a8a4a | yellow and cream shops | no change | **eye judgement only** |
| thatch (#9a8660 #7d6c4c) | as current | new straw #ebc58a | no change | **single photo** |
| flats, offices, towers, industry, farm sheds | as current | 0 or 1 photo each | no change | not settled |

## What the photos cannot settle
- Burnt-brick colour: the main rural walling, seen often but never measured.
- Kampala: the street photos are distant; Kampala houses and flats are not measured.
- Northern and eastern Uganda (round huts, Karamoja): absent apart from Lira and Mbale streets.
- Offices, towers, industry and farm buildings: no usable photo.
- Absolute lightness: many photos are overcast or shaded; values read low.
