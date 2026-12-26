# Photo colour check: Ghana (gha-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Ghana (50 files), Streets in Accra (50), Buildings in Kumasi (50).
  40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: about 16 northern mud or compound houses (Tamale area, Gulahagu, Kunfabala, Kparsaga,
  Gbanyemini), Accra residential (Airport Residential, Dzorwulu) and streets, Kumasi houses
  (Ahodowo, Adum). Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx*.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **24 measured samples from 18 photos** kept after checking every box by eye (34 passed the
  automatic rule; boxes on trees, grass, hedges, eaves, sky or shade dropped). Linear-light box
  means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Mud walls, north (7 photos)**: #60594c, #9d694f, #895a41, #766250, #603d35, #72625a (overcast).
  All darker and browner than the pack's #a8744a / #c09060; none is as light or orange as #c09060.
  Painted orange mud #fa9146 (**single photo**); white plastered mud #fcf4dd (**single photo**).
- **Thatch (3)**: old #68564a, #504241 (overcast); new #c88d4b. Old thatch is grey-brown.
- **Metal sheet roofs (5)**: new aluminium #c7d7e3, #c4cbcb; overcast #7b93a8; brown pre-painted
  #998580 (**single photo**). Little rust in the northern photos (visual: rust on 2 of about 10
  sheet roofs).
- **Accra and Kumasi render (6)**: cream #c7a775, #ae966f, #e7cca0; white or grey-white #d4d3cb,
  #b2bec8, #b6b9b0, #999f99 (overcast); mauve-grey #84746c (**single photo**).
- **Office**: Kumasi concrete band #8a7760 (**single photo**).
- Visual: green sheet roofs on 2 or 3 Kumasi photos; bright painted shop fronts in Accra streets
  (not measured, mostly shaded).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| gha-mud-house-zinc, gha-village-mud-house (wall) | #a8744a:.50 #c09060:.30 #8a5a44:.20 | #60594c #9d694f #895a41 #766250 #603d35 #72625a | #a8744a:.25 #8a6a55:.25 #8a5a44:.20 #6a5a4c:.15 #c09060:.15 | all 6 measured mud walls darker and greyer |
| gha-northern-compound, gha-northern-farm-compound, gha-mud-thatch-house (wall) | #c09060:.50 #a8744a:.35 #d8c8a8:.15 (thatch look .50/.50) | as above; white plaster #fcf4dd | #a8744a:.30 #8a6a55:.25 #6a5a4c:.15 #c09060:.15 #d8c8a8:.15 | same evidence; white plaster is a **single photo**, kept at current .15 |
| gha-mud-thatch-house, gha-northern-compound (roof, thatch) | #9a8a68:.50 #7a6a50:.50 | old #68564a #504241, new #c88d4b | #5e5048:.35 #7a6a50:.30 #9a8a68:.20 #c88d4b:.15 | 2 old thatch photos grey-brown; new straw on 1 |
| gha-mud-house-zinc, gha-compound-house, gha-row-of-rooms (roof) | #8e8e8a:.40 #8a4a30:.35 #b9bdc1:.25 | bright new sheet #c7d7e3 #c4cbcb; little rust | #8e8e8a:.35 #b9bdc1:.30 #c8d2d8:.15 #8a4a30:.20 | rust seen on 2 of about 10 sheet roofs (**eye judgement**); bright on 3 measured |
| gha-block-bungalow, gha-estate-house, gha-storey-house (wall) | #e8dcc0 #f2efe6 #e8b890 #e6c25a ... | cream #c7a775 #ae966f #e7cca0; grey-white #b6b9b0 #999f99 | add #b8b4aa:.10 (from #f2efe6) | 4 photos show grey-white weathered render |
| gha-estate-house, gha-townhouse (roof) | #8a3a30 #6b4a32 #6f6f6f #3f6a4a | brown pre-painted #998580 | no change | **single photo** |
| gha-old-town-row (wall) | #e8dcc0 #9a9690 #e6c25a #a9c7dc #c09060 | mauve-grey #84746c | not proposed | **single photo** |
| green roofs | #3f6a4a:.10-.20 in several looks | 2 or 3 Kumasi photos | no change | **eye judgement only** |
| gha-commercial-block, offices, towers, industry | as current | 1 photo (#8a7760) | no change | **single photo** |

## What the photos cannot settle
- Southern rural houses (Volta, Western, Central regions): absent; the mud evidence is northern.
- Painted mud (orange, white): one photo each.
- Shops, kiosks and containers: Accra street fronts were shaded or distant.
- Offices, towers, industry and farm sheds: no usable photo.
- Absolute lightness: overcast Accra and Kumasi photos read darker.
