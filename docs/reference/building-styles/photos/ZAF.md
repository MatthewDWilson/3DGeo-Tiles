# Photo colour check: South Africa (zaf-country 0.2.0), second attempt (25 Dec 2026, from 21:13 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in South Africa (50 files), Houses in Cape Town
  (34), Houses in Johannesburg (30), Apartment buildings in South Africa (9), Houses in Pretoria (4).
  40 thumbnails (800 px). No refusal, no STOP.
- **42 samples from 28 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `bx0.jpg`). Rule as for Argentina (`bin/pickhex.py`); 13 boxes rejected
  by the rule, 13 dropped by eye after checking the box overlays (sky, shade, windows). Boxes for 13
  lines were moved once after the overlay check; 3 face-brick boxes were placed from a 10x10 colour
  grid (`bin/cells.py`).
- Not sampled: black-and-white (Struisbaai), distant townscape (Khayelitsha), person in front
  (Fish Hoek), purple-toned sky (Studland), haze (Melville), boxes failed (Havelock, Bethelsdorp,
  Gomery brick, Parkhill, Clevedon cyan cast, Waterfront flats).
- Mix (40): 16 detached houses (Cape Dutch, Karoo, Victorian, suburban), 9 township and subsidy
  houses, 9 Cape Town terraces and Bo-Kaap rows, 4 apartment blocks, 2 other. Lightness +-10%.

## By class (measured)
- **White and whitewash (8 photos)**: #cdd1d4, #c0c0c5, #afaea9, #afb8b4, #a3acac, #eef2f2, #eee6de;
  Cape Dutch whitewash #dddcd8.
- **Cream and sand render (7 photos)**: #b2afaa (subsidy house), #97908b, #d1c096 (village), #a59882
  (Victorian), #c1a982 (Pageview), #a19784 (wall); RDP beige #ebc792, green-grey #999d7f.
- **Township pastels (2 photos)**: pink #d3aebf, salmon #ddb5a9 (Soweto).
- **Cape Town terraces and Bo-Kaap (5 photos)**: grey-blue #7b8e97, dark grey #6a6c65, grey #72727c,
  red #7c4f5e; Bo-Kaap lilac #c6b7d1, tan #e6c69d, green #71a789, pink-red #d64c5a.
- **Karoo and rural (3 photos)**: turquoise #348270, pale turquoise #758586, rondavel pale blue
  #6e919c.
- **Bare block and face brick (4 photos)**: concrete block #919596; face brick #85654e, #855345,
  #b78d6a; Gomery townhouses lighter (plain mean #ac9387, rejected for spread).
- **Roofs (10 measured)**: new galvanised sheet #dadada, #dfe4e2; grey sheet #7f919c, #8c92a3;
  dark sheet #514b43; fibre cement #d8cdc6; grey concrete tile #8f94a4; Cape grey roof #525151;
  thatch #373835. Red and green sheet roofs seen (Somerset East, Potchefstroom, Parsonage), boxes failed.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| zaf-face-brick-house, zaf-townhouse-face-brick, zaf-face-brick-walkup, zaf-office-park-face-brick, zaf-face-brick-office, zaf-face-brick-factory (wall) | #a0553a:.35 #8a5a44:.30 #b88a62:.25 #8a4a30:.10 | #85654e #855345 #b78d6a; lighter Gomery brick | #8a5a44:.30 #a0553a:.20 #b88a62:.25 #856048:.15 #8a4a30:.10 | 3 photos, all browner than #a0553a |
| zaf-subsidy-house, zaf-village-house (wall) | #e8dcc0:.30 #f2efe6:.20 #e8b890:.15 #a8a59c:.15 #e6c25a:.10 ... | cream #b2afaa #d1c096; pink #d3aebf, salmon #ddb5a9 | #e8dcc0:.28 #f2efe6:.20 #e8b890:.15 #a8a59c:.15 #e6c25a:.05 #d8b0b4:.07 (rest as current) | pink or salmon in 2 Soweto photos |
| zaf-victorian-terrace (wall) | #f2efe6:.30 #e8dcc0:.25 #a9c7dc:.10 #e3b0a8:.10 #e6c25a:.10 #9a9690:.15 | grey-blue #7b8e97, greys #72727c #6a6c65, lilac #c6b7d1 | #f2efe6:.25 #e8dcc0:.20 #a9c7dc:.10 #e3b0a8:.10 #e6c25a:.08 #9a9690:.15 #7b8e97:.07 #c6b7d1:.05 | grey and grey-blue in 3 Cape Town photos |
| zaf-township-four-room, zaf-township-semi (roof) | #8e8e8a:.50 #6f6f6f:.30 #b9bdc1:.20 | fibre cement #d8cdc6, grey tile #8f94a4 | #8e8e8a:.35 #6f6f6f:.30 #b9bdc1:.20 #d8cdc6:.15 | **single photo** for fibre cement (Soweto 0015) |
| zaf-cape-farmhouse (roof) | #7a6a50:.70 #8e8e8a:.30 | thatch #373835 (dark, weathered); grey roof #525151 | #7a6a50:.45 #4a4842:.25 #8e8e8a:.30 | **single photo** (Tulbagh) each |
| zaf-farmhouse-stoep, zaf-cape-farmhouse (wall) | #f2efe6 dominant | whitewash #dddcd8, white #afaea9 | no change | consistent |
| zaf-shack-corrugated, zaf-subsidy-house (roof) | #b9bdc1:.45 ... | galvanised #dadada #dfe4e2, grey #7f919c | no change | consistent |
| Bo-Kaap rows | no look | saturated lilac, green, pink-red, tan | no change in the country pack | Cape Town only; a regional pack question |
| Karoo town houses | zaf-plastered-house palette | turquoise #348270, pale turquoise #758586 | no change | 2 photos, regional |
| apartments (render), towers, industrial, farm sheds | as current | white social housing #eef2f2 | no change | not covered |

## What the photos cannot settle
- Suburban plastered houses with concrete-tile roofs (Gauteng): only 3 photos, boxes mostly in shade.
- Red and green sheet roofs: seen in 4 photos, no box passed.
- Shacks, backyard rooms, spaza shops, industrial and farm sheds: no measurable photos.
- Regional balance: Cape Town and Eastern Cape heritage houses are over-represented.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
