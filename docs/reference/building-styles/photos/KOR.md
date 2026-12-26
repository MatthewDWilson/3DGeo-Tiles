# Photo colour check: South Korea (kor-country 0.2.0), second attempt (25 Dec 21:00 UTC)

## What was fetched
- 6 generator calls: Houses in South Korea, Apartment buildings in South Korea, Streets in Seoul,
  Residential buildings in South Korea (1 file), Streets in Busan (32), Houses in Seoul (0 files).
  40 thumbnails downloaded (960 px served for the 800 px request). No refusal. Provenance:
  `provenance.csv`.
- **Photos sampled: 17** (27 kept samples from 36 boxes). The others are sign-covered streets,
  glass offices (Gangnam), an interior, a museum diorama, a thatched folk village, a mural
  stairway, a 1970s street and an HDR night photo.
- Mix of the 17: 8 apartment towers and slabs (Seoul area, Daegu, Busan, Ilsan, Anseong),
  4 detached houses (Yongin, Gyodong island, a brick house), 3 brick villas and walk-ups
  (Seoul, Pohang), 2 commercial streets, 1 Bukchon hanok lane.
- Sheets: `sheets/g0.jpg` to `g36.jpg`; boxes `sheets/c1.jpg`, `c2.jpg`, `sheets/bx/`; specs
  `sheets/spec.txt`, `spec2.txt` (4 boxes redrawn). Mostly sunlit or hazy; towers read grey in haze.

## By class (measured)
- **Apartment towers (8)**: white and cool off-white with windows (#8f9c9c, #9c9d9e, #8e9aa3,
  #74797a, #8f9393, #85888e in haze), beige tile (#cbc7bc). Accent panels: gold-brown tile base
  #956d40 (shade), orange-red panels #764131, pink and teal tops (Busan 1990s). No dark towers.
- **Walk-up slabs (2)**: white #d6d5cf with a green band; grey-beige #92989a.
- **Brick villas and multi-household (5)**: brown and dark red-brown brick (#6b524b, #856661,
  #7c6859, #71614d), light brown #968b79. Brighter orange-red brick not seen.
- **Detached houses (4)**: white siding #c9c1b6, white render #afafad (overcast), buff brick in
  shade #83766b, a small brown-painted cottage.
- **Rural roofs (1)**: Gyodong island houses under faded teal-blue metal (#859aa4) next to a red
  roof.
- **Hanok (1)**: dark grey tile roof #5a605a; red-brown brick lower walls #7c6859.
- **Commercial lowrise (3)**: grey render #8b9194, grey tile #7e7e77, painted red #613734, yellow
  #797139 (shade), timber cladding #9d7e51.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| kor-apartment-tower-painted | #e6dfcc:.25 #d8d0c0:.20 #d0d0cc:.20 #b4b4b0:.15 #8a8478:.10 #4a4e54:.10 | cool white 6 of 8, accents gold-brown, orange-red, pink, teal; no dark tower | #ecebe6:.25 #d8d6d0:.20 #e6dfcc:.15 #b4b4b0:.10 #c9b8a0:.08 #a8846a:.07 #b0503a:.05 #e0a8a0:.05 #8fc8c0:.05 | whiter, with the accent panels; drop the dark grey |
| kor-apartment-slab-painted, kor-corridor-walkup | #e8e0c8:.30 #e4d8bc:.20 #d8d4cc:.20 #c9c5bd:.15 #b9a58c:.10 #8a9ab0:.05 (slab) | white and grey; green band | #ecebe6:.25 #e8e0c8:.20 #d8d4cc:.20 #c9c5bd:.15 #b9a58c:.10 #8a9ab0:.05 #9fc8a0:.05 | cooler white (slab; walk-up no change) |
| kor-multi-household-brick, kor-brick-house-flat, kor-brick-house-tile-roof, kor-neighbourhood-commercial-brick, kor-brick-factory-old | #a8523a:.35 #8f4a38:.30 #b86a48:.20 #7a4a3a:.15 | brown and dark red-brown 4, light brown 1; orange-red 0 | #8f4a38:.25 #7a4a3a:.25 #6a4a40:.15 #a8523a:.15 #b09078:.10 #c9b8a0:.10 | browner and darker; buff brick exists |
| kor-villa-brick | #a8523a:.30 #8f4a38:.25 #b86a48:.15 #c9b8a0:.15 #6a6460:.15 | as above | #8f4a38:.25 #7a4a3a:.20 #6a4a40:.15 #a8523a:.10 #c9b8a0:.15 #b09078:.05 #6a6460:.10 | as above |
| kor-rural-block-house (roof) | #8c8c88:.30 #3f5f9a:.25 #c8643a:.20 #3f6a4a:.15 #8a2f2a:.10 | faded teal-blue and red metal (1 photo) | #8c8c88:.25 #3f5f9a:.20 #4a8a9a:.15 #c8643a:.15 #3f6a4a:.10 #8a2f2a:.15 | teal seen; one photo, low confidence |
| kor-urban-hanok-row (wall) | #f0ece0:.60 #e4dccb:.40 | brick lower walls, Bukchon (1 photo) | #f0ece0:.45 #e4dccb:.25 #7c5a48:.30 | outer walls of urban hanok are brick |
| commercial looks, kor-country-house-l, kor-hanok-l (roof) | as current | grey render and tile; white siding; dark grey tile | no change | agree |

## What the photos cannot settle
- Green waterproofed flat roofs (pack #3f7a4a): seen only far off in a Daegu panorama; not measured.
- Sandwich-panel factories, farm sheds, livestock sheds, panel shops: no photos.
- Dark modern houses, granite offices, officetels, stone-clad villas on pilotis: no usable photos.
- Lightness: tower photos in haze read grey; use them as evidence of hue and accents, not value.
