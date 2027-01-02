# Photo colour check: Thailand (tha-country 0.2.0), second attempt (25 Dec 19:40 UTC)

## What was fetched
- 6 generator calls: Houses in Thailand (50 files), Streets in Bangkok (50), Shophouses in
  Thailand (14), Houses in Bangkok (31), Streets in Chiang Mai (50), Houses in Chiang Mai (8).
  40 thumbnails downloaded (960 px served for the 800 px request). No refusal.
  Provenance: `provenance.csv`.
- **Photos sampled: 17** (21 kept samples from 46 boxes; boxes that hit sky, shade, windows or
  plants dropped). Others: traffic, flyovers, canals without facades, interiors, sunset glare.
- Mix of the 17: 9 houses (Bangkok khlong 4, Rayong 2, Pattaya estate, Phuket, Isan), 1
  modern estate house, 1 low apartment block, 6 shophouse fronts (Bangkok 4, Chiang Mai 1,
  Phuket 1). Also viewed, not sampled: Bangkok aerial over a khlong, Sakon Nakhon shophouses.
- Sheets: `sheets/g0.jpg` to `g36.jpg`; boxes `sheets/c1.jpg`, `c2.jpg`, `sheets/bx/`; specs
  `sheets/spec.txt`, `spec2.txt`. Strong sun: tile roofs read pale in sun and dark on the shaded
  slope; use roof values as hue evidence.

## By class (measured)
- **Detached houses, rendered (6 photos)**: white or cream most (#c6c5c4, cream #aba28c); lilac to
  pinkish-white render on both Rayong houses (not measured, porch shade); yellow #bfad99 and pale
  yellow-green #c3c89e on Bangkok canal houses.
- **Tile roofs (7)**: orange-red concrete tile, sunlit #d39c8e, #c39993 (Rayong), #b0a598 (canal
  house); maroon-red on a whole Pattaya estate #733e4b (shaded slope) and on a Chiang Mai row
  #a68681; dark brown-grey modern tile #75736d; old weathered tile #b7b1aa. Blue glazed tile on
  the Phuket house. No green tile roof seen.
- **Metal roofs (5)**: grey #87898c, brown-grey #918c8d, rust #cdba9f (sunlit), red-brown on a
  canal house, dark blue on the Isan house #363646 (shade). The Bangkok aerial shows green, red,
  blue and rust sheet roofs mixed.
- **Timber (3)**: weathered grey-brown #504848 (khlong), dark stained #3d241b (Isan), red-brown
  stain (Khon Kaen style house, not measured).
- **Shophouses (7 fronts)**: white or cream 4 (Chiang Mai, Phuket Sino-Portuguese, Charoen
  Krung), strong blue #7fa5b7 1, strong yellow 1 (Sakon Nakhon), salmon #a97a6b 1. Painted metal
  walls in Koh Chang pale blue #67859c (shade).
- **Apartments (1)**: white #c6c5c4 with blue roof. Offices, industrial, farm: no usable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| tha-baan-chan-diao, tha-baan-song-chan, tha-townhouse-song-chan, tha-baan-faet (roof) | #8c3a2e:.25 #a5502f:.15 #6b4a3a:.15 #2f5d8a:.15 #4a4b4d:.15 #3d6b4a:.10 #b5603a:.05 | orange-red concrete tile 3 of 7, maroon 2, dark grey-brown 1, blue 1; no green | #8c3a2e:.25 #b5603a:.15 #c0705a:.10 #a5502f:.10 #6b4a3a:.15 #2f5d8a:.12 #4a4b4d:.10 #3d6b4a:.03 | orange-red tile commoner than the pack has; green tile not seen |
| same looks (wall) | #f2efe6:.38 #efe4c4:.22 #ead9a0:.10 #e8c4a0:.08 #d5cfc2:.08 #cfe0c0:.05 #c9dbe6:.05 #e6c3bd:.04 | white and cream most; lilac-pink 2 of 9; yellow 2 | #f2efe6:.33 #efe4c4:.22 #ead9a0:.10 #e8c4a0:.08 #d5cfc2:.08 #cfe0c0:.05 #c9dbe6:.05 #e6c3bd:.04 #d8c8d8:.05 | lilac render seen, not in the pack; tentative (one street) |
| tha-tuek-thaeo (wall) | #f2efe6:.30 #d5cfc2:.20 #efe4c4:.18 #ead9a0:.10 #c9dbe6:.08 #cfe0c0:.07 #e6c3bd:.07 | white or cream 4 of 7; strong blue, strong yellow, salmon 1 each | #f2efe6:.28 #d5cfc2:.15 #efe4c4:.18 #ead9a0:.10 #c9dbe6:.08 #8fb5c8:.05 #cfe0c0:.05 #e6c3bd:.04 #c98a70:.04 #e0b840:.03 | painted shophouses are more saturated than the pastel palette |
| tha-baan-khrueng-tuek-khrueng-mai, tha-baan-suan-khrueng-tuek (wall) | #6b4a32:.35 #8a6a4a:.30 #4a3526:.15 #a8a59c:.10 #5f7f8f:.10 | weathered grey-brown #504848; dark stain #3d241b | #6b4a32:.30 #8a6a4a:.20 #4a3526:.15 #504848:.15 #a8a59c:.10 #5f7f8f:.10 | old timber weathers grey-brown |
| tha-baan-modern, tha-townhome-sam-chan (roof) | #4a4b4d:.50 ... | dark brown-grey tile #75736d | no change | agrees |
| metal-roof looks (roof) | #b5b8b8:.30 #8c2f2a:.20 #7a5a44:.17 #2f5d8a:.13 #3d6b4a:.10 #c9cbc8:.10 | grey 2, rust 1, red-brown 1, blue 1; aerial mixed | no change | agrees in kind; 5 photos cannot set shares |
| apartments, towers, offices, industrial, farm sheds, stilt houses | as current | 0 to 1 photos | no change | not settled |

## What the photos cannot settle
- Painted metal roof shares (green vs blue vs red): one aerial and 5 roof views only.
- Lilac and pink render share: seen on one Rayong street only.
- Condominium towers, offices, factories, farm sheds and rural Isan villages: no usable photos.
- Absolute lightness: strong sun and haze; roof box means mix sun, shade and tile gaps.
