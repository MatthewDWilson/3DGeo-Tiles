# Photo colour check: Pakistan (pak-country 0.2.0), second attempt (25 Dec 20:05 UTC)

## What was fetched
- 6 generator calls: Houses in Pakistan (50 files), Streets in Lahore (50), Streets in Karachi
  (46), Houses in Lahore (10), Streets in Rawalpindi (0 files), Houses in Karachi (14).
  40 thumbnails downloaded (960 px served for the 800 px request). No refusal.
  Provenance: `provenance.csv`.
- **Photos sampled: 16** (17 kept samples from 27 boxes). Others: traffic and rickshaws, a
  sunset, a night street, a 3D rendering of a house, a garden, mountain views, a bus close-up.
  "Houses in Pakistan" is dominated by northern mountain scenery.
- Mix of the 16: 7 houses in Punjab and the north (mud, whitewash, brick, ochre), 2 hill
  houses, 7 Karachi and Lahore urban houses and lanes. Also viewed: colourful hillside houses in
  Bahrain (Swat), old stone flats in Karachi, a beige bungalow with brick-pattern tiles.
- Sheets: `sheets/g0.jpg` to `g36.jpg`; boxes `sheets/c1.jpg`, `c2.jpg`, `sheets/bx/`; specs
  `sheets/spec.txt`, `spec2.txt`. Many photos hazy, overcast or in rain: values are darker than
  the walls look in sun. Use as relative hue evidence.

## By class (measured)
- **Mud-plastered village and hill houses (5)**: sunlit plaster very pale #f4e4bd, #e5d1af; in
  shade or weathered #a7845d, #998c7f; one grey plastered farmhouse #81847f.
- **Whitewashed rural house (1)**: #959ea9 (overcast, sky-lit).
- **Old brick (1)**: Lahore-style brick with mortar #987863; ornate timber balconies.
- **Rendered urban houses (6)**: ochre or yellow 3 (#897861, #7c6c5c, evening #87774c), beige 2
  (#8e7356 in rain; beige-yellow block #cdc0a5), deep blue painted 1 (#3b4d5d in shade).
- **Karachi lanes and blocks (3)**: grey weathered render and block #847e78, #bab9b4, hazy
  apartment blocks #615f62; bare yellow-brown hollow block #7b6b54.
- Roofs: almost all flat and not visible from the street; no roof sample.
- Apartments (1 hazy), offices, industrial and farm sheds: no usable close photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| pak-rendered-plot-house, pak-rendered-row-house, pak-portion-block (wall) | #e6dcc6:.30 #f0ebe0:.20 #d9c8a8:.20 #d8d8d2:.10 #e8cfc0:.10 #cfe0d0:.10 | beige 2, ochre/yellow 3, grey 2, blue 1, white 1 of 9 | #e6dcc6:.30 #f0ebe0:.14 #d9c8a8:.20 #d8d8d2:.10 #e8cfc0:.10 #cfe0d0:.04 #d9b860:.08 #4a7aa8:.04 | saturated yellow and blue paint seen, missing from the pack |
| pak-karachi-block-row, pak-walkup-flats, pak-bazaar-shop-row, pak-commercial-plaza, pak-rendered-residential-tower (wall) | #d8d2c4:.30 #c8c0b0:.30 #e6dcc6:.20 #b8b2a6:.10 #cfd8dc:.10 | Karachi render and block weather to mid grey #847e78; beige-yellow block #cdc0a5 | #d8d2c4:.25 #c8c0b0:.25 #e6dcc6:.15 #b8b2a6:.10 #cfd8dc:.05 #9a958c:.15 #cdc0a5:.05 | weathered grey darker than the pack |
| pak-mud-village-house, pak-mud-row, pak-mud-cattle-shed (wall) | #a88c64:.50 #94784f:.30 #b89c74:.20 | sunlit plaster very pale #f4e4bd #e5d1af; shade #a7845d; hill mud greyer #998c7f | #c8b08a:.30 #a88c64:.30 #e0cfa8:.20 #94784f:.10 #9a8c7c:.10 | sunlit mud plaster is much paler than #a88c64 |
| pak-block-house (wall) | #9c9a94:.50 #8a8882:.30 #aaa69c:.20 | Karachi hollow block yellow-brown #7b6b54 (1 photo) | #9c9a94:.40 #8a8882:.25 #aaa69c:.15 #a89a80:.20 | tentative, 1 photo |
| brick looks (courtyard, mohalla, government flats, shops, farm) | #a8573c:.40 #9a4f38:.30 #b5644a:.20 #8c4a36:.10 | one old Lahore brick #987863 incl. mortar | no change | 1 photo; bare Punjab brick not sampled |
| all roofs; apartments, towers, offices, industrial, farm, hill stone | as current | no roof views; 0 to 1 photos | no change | not settled |

## What the photos cannot settle
- Bare-brick Punjab houses and farm stores: only one old brick facade usable.
- Flat-roof colours: no roof is visible in any usable photo.
- Hill houses with painted sheet roofs (Swat, Murree): seen only at a distance.
- Lightness: haze, rain and evening light throughout; walls are lighter in sun.
