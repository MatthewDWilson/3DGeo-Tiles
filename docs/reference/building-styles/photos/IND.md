# Photo colour check: India (ind-country 0.2.0), second attempt (25 Dec 19:00 UTC)

## What was fetched
- 5 generator calls (one request each): Houses in India, Houses in Delhi, Houses in Kerala,
  Apartment buildings in India, Streets in India (`api/gen_*.json`). 40 thumbnails (800 px)
  downloaded (`provenance.csv`). No refusal.
- Usable for colour: 30 photos. Dropped: 1 night (Chhaterpura), 1 tent, 3 distant or tree-hidden
  views, 1 1990s print with a blue cast (Kasargod), 1 panorama under storm cloud, shaded alleys.
- Mix: 16 houses (Kerala 6, Delhi 3, Maharashtra or central villages 4, Punjab 1, Karnataka 2),
  7 apartment blocks (Delhi NCR, Surat, Bhopal, Patna, Nagercoil), 6 streets with shops (Delhi
  urban village, Varanasi, Karnataka, Madhya Pradesh, Darjeeling), 1 Chandigarh concrete row.
- Sheets: `sheets/g0.jpg`, `g12.jpg`, `g24.jpg`, `g36.jpg`; sampled boxes `sheets/c1.jpg`, final
  spec `sheets/spec2.txt` (32 boxes, 24 kept). Samples are linear-light box means in sRGB; haze,
  overcast and harsh sun vary a lot, so treat lightness as +-15%.

## By class (measured)
- **Houses, rendered (16 photos)**: cream or pale yellow 7 (#d9cbb3, #c6bcac, #bcb28d), ochre
  limewash on brick 1 (#d59951 sunlit, #b89871), white 2, unpainted grey cement render 3 (#dfdbd9
  in hard sun, #afaab1 pale grey, #948f7e weathered), blue paint 2 (#4d5168 overcast, Kerala),
  mud plaster 2 (#817c76 overcast), laterite block 1 (#695d56, Kerala). Pink and green: not seen.
- **Tile roofs (8 photos, all south or central India)**: new machine tile hazy orange-red
  #c98b7d, #7d5656; old country tile weathered brown or dark: #5d2d1e, #63362d (overcast),
  #4e3730 (backlit), #a68b86, #bf968c (sky-lit sheen). Flat slab roofs are not visible from the
  street in any photo.
- **Apartments (7)**: beige or grey-beige 4 (#a5a19a incl windows, #8d8d80 shaded), yellow 1
  (#988667 incl balcony shade), white 1 (Dwarka, backlit), orange balcony fronts on grey frame 1
  (#826043, #82888c); maroon accent panels on 1 Surat tower (visible, box too mixed to measure).
- **Shops and streets (6)**: weathered grey render (#948f7e, #a79c95), bare brick upper floors in
  Delhi urban village and Varanasi (#837c79, hazy), painted shop fronts in teal, blue, red.
- **Planned row (1)**: Chandigarh exposed concrete #a8a8b0.
- Offices, industrial and farm buildings: no usable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-rcc-house-single-storey, -two-storey, ind-plot-row-house, ind-village-pucca-farmhouse (wall) | #efe6cf:.23 #f3f0e8:.18 #ecd27a:.14 #e6b8a8:.09 #b9d6b0:.09 #a9c8dc:.09 #e9c39a:.09 #b5b0a4:.09 | cream/pale yellow 7 of 16, grey unpainted 3, ochre 1, blue 2, no pink or green | #e6dcc4:.25 #f3f0e8:.15 #d9c98f:.15 #c9c6c0:.14 #d59951:.07 #a9b8d0:.1 #e9c39a:.06 #e6b8a8:.04 #b9d6b0:.04 | weathered cream is greyer; bare cement render is common; ochre limewash in villages |
| ind-tiled-roof-house, ind-tiled-street-house, ind-tiled-farmhouse, ind-chawl (roof) | #a8563a:.5 #8a4a36:.3 #b86a48:.2 | new tile orange-red; old tile dark brown-grey in 5 of 8 | #a8563a:.3 #8a4a36:.25 #6a4a42:.25 #c47a5c:.2 | old country tile weathers dark; new tile is paler |
| ind-exposed-brick-house, ind-informal-brick-row, ind-bare-frame-block (wall) | #a4553a:.5 #8f4a34:.3 #b5674a:.2 | urban bare brick dull, brownish #837c79 (2 photos, hazy) | #a4553a:.35 #8f4a34:.25 #9a6e5a:.25 #b5674a:.15 | dusty brick and mortar read browner |
| ind-kutcha-house, ind-mud-thatch-hut (wall) | #b08a62:.5 #c9a57a:.3 #e8e2d2:.2 | mud plaster grey-brown #817c76 (2 photos, overcast) | #b08a62:.4 #c9a57a:.25 #9a8f80:.2 #e8e2d2:.15 | grey alluvial mud plaster not covered |
| ind-tiled-roof-house (wall) | #f3f0e8:.4 #efe6cf:.3 #ecd27a:.2 #c98a5a:.1 | Kerala: cream, white, blue, laterite | #f3f0e8:.35 #efe6cf:.25 #ecd27a:.15 #a9b8d0:.1 #8a6a58:.05 #c98a5a:.1 | blue paint and bare laterite seen |
| ind-shutter-shophouse, ind-single-storey-shop-row (wall) | rcc palette / #d9d0b8:.33 #c9c2b0:.25 #b5b0a4:.25 #e6d9a8:.17 | weathered grey render, bare brick upper floors | shophouse: use the house proposal with #c9c6c0 raised to .2 and add #a4553a:.08 | grey and bare brick fronts dominate street views |
| ind-walkup-flats, ind-society-midrise, ind-residential-tower | cream, white, beige with #b5674a:.08 | beige/grey-beige 4 of 7, yellow, orange-on-grey, maroon accents | keep; society/tower: #efe6cf:.3 #f3f0e8:.2 #d9cdb0:.2 #b5674a:.1 #8a8f93:.1 #e9c39a:.1 | close to photos; beige deserves more weight |
| ind-colony-quarters-row, ind-housing-board-flats | #d9d0b8 #c9c2b0 #b5b0a4 #e6d9a8 | Chandigarh concrete #a8a8b0 | no change | fits #b5b0a4 |
| offices, industrial, farm sheds, stone houses, old-town houses | as current | 0 photos | no change | not settled |

## What the photos cannot settle
- Flat-roof colours (slab, waterproofing, water tanks): no roof-level view in the sample.
- Rajasthan, Gujarat old towns, the north-east and the Himalaya are absent or one photo each;
  the sample leans to Kerala and Delhi.
- Offices, industrial sheds, farm buildings: no usable photo.
- Absolute lightness: haze and harsh sun move values a lot; use as relative evidence.
