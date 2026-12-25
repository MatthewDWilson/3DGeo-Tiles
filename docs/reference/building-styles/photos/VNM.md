# Photo colour check: Viet Nam (vnm-country 0.2.0), second attempt (25 Dec 19:30 UTC)

## What was fetched
- 6 generator calls: Houses in Vietnam (50 files), Streets in Hanoi (17), Streets in Ho Chi Minh
  City (50), Tube houses (0 files, sub-categories only), Apartment buildings in Hanoi (0 files),
  Residential buildings in Vietnam (1 render). 40 thumbnails downloaded (Commons served 960 px for
  the 800 px request). No refusal. Provenance: `provenance.csv`.
- **Photos sampled: 17** (22 kept samples from 35 boxes; boxes on shade, trees or doors dropped).
  The other 23 are crowds, traffic, night, black and white, archive or distant views.
- Mix of the 17: 9 houses (Red River delta and Hanoi area 7, Hai Duong 1, Mekong 1), 1 new villa
  estate, 4 HCMC street fronts (tube houses), 1 old apartment block, 1 HCMC skyline, 1 flat roof.
- Sheets: `sheets/g0.jpg` to `g36.jpg`; boxes `sheets/c1.jpg`, `c2.jpg`, `sheets/bx/`; specs
  `sheets/spec.txt`, `spec2.txt`. Northern photos are often hazy; lightness is +-10% at best.

## By class (measured)
- **Detached houses, north (9 photos)**: yellow ochre render 4 of 9: sunlit #c09549 (Thanh Ha),
  pale #e2ce93, hazy #948b79; pale green 2 (#d0e2d0, #bfd3bc); white or weathered white 2
  (#f6f6f1); beige-pink 1 (#c1b2ab). Old renders show black mould streaks.
- **Tile roofs (3 photos)**: old clay tile weathered dark, brown-grey: #5e5455, #6a5e5a; sunlit
  delta farm tile #9e7a68. No fresh orange tile seen.
- **Metal roofs (2)**: corrugated sheet grey with rust streaks, sheen #d2cbc4; a grey fibre-cement
  canopy. No blue, red or green painted sheet seen in this sample.
- **Flat roofs (1)**: concrete slab #a9aaa2, mossy.
- **Tube houses and shops, HCMC (4)**: bright yellow and cream #e6e2c9, #d9c397, orange in
  shade #907550, pale green #89ab98 and cream #bbc4a3 (through a window, tinted), white #b9c0c5.
- **New villa estate (1)**: white render #a9bac8 (sky-lit), dark slate-grey hipped roofs.
- **Apartments (1)**: 1970s-80s block, grey-green weathered render #899381.
- **Mid-rise (1)**: one bright blue painted block #88bdd5, pale blue-green school block #b3c8bc.
- Offices, industrial and farm sheds: no usable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| vnm-three-bay-tile-roof-house, vnm-farm-tile-roof-house, vnm-old-tile-roof-shophouse (roof) | #a5523a:.45 #b8603f:.30 #7d5a48:.25 | old tile dark brown-grey #5e5455 #6a5e5a; sunlit #9e7a68 | #7d5a48:.30 #6a5a56:.25 #9e7a68:.20 #a5523a:.25 | all 3 tile roofs darker and greyer than #a5523a |
| same three looks (wall) | #e8d08a:.40 #dcc078:.20 #efe6cf:.25 #f4f1e8:.15 | ochre deeper in sun #c09549; pale #e2ce93 | #e8d08a:.30 #dcc078:.20 #c9a055:.15 #efe6cf:.25 #f4f1e8:.10 | sunlit old ochre is darker than #dcc078 |
| vnm-level-four-metal-roof-house, vnm-two-storey-flat-roof-house, vnm-tube-house-rendered, vnm-single-storey-row-house, vnm-farm-flat-roof-house, vnm-shophouse-open-front, vnm-roadside-single-storey-shop (wall) | #efe6cf:.24 #e8d08a:.20 #f4f1e8:.20 #cfe0c4:.10 #c9dbe6:.10 #e9c9c0:.08 #c4c2bb:.08 | yellow 4, green 3, white 3, beige 1, blue 1 of 12 houses and fronts; mould-grey old render | #efe6cf:.20 #e8d08a:.20 #f4f1e8:.20 #cfe0c4:.15 #c9dbe6:.10 #e9c9c0:.05 #c4c2bb:.10 | pale green commoner than pink; weathered grey visible |
| vnm-collective-housing-walkup (wall) | #e2d3a0:.40 #d8d2bf:.30 #c4c2bb:.30 | grey-green weathered render #899381 (1 photo) | #e2d3a0:.30 #d8d2bf:.25 #c4c2bb:.25 #9a9e90:.20 | old blocks weather dark; tentative, 1 photo |
| vnm-two-storey-flat-roof-house, tube houses (roof slab) | #b0aea6:.40 ... | slab #a9aaa2 | no change | agrees |
| vnm-new-estate-row-house (roof) | #4a4d50:.50 #3d4a5a:.20 #8c3b30:.30 | dark slate-grey on the villa estate | no change | agrees |
| metal-roof looks (roof) | #3f6ea3:.30 #a23b33:.25 #b9bcbd:.25 #3f7a55:.10 #8d7a6a:.10 | 2 photos: grey and rust-streaked sheet only | no change | 2 photos cannot set colour shares |
| apartments, towers, offices, industrial, farm sheds, timber and stilt houses | as current | 0 to 1 photos | no change | not settled |

## What the photos cannot settle
- Painted metal roof shares (blue, red, green): the sample has almost no roof views from above.
- HCMC and Hanoi tube-house fronts: the street categories hold mostly traffic and crowds; only 4
  fronts usable. Mekong delta timber houses, highland stilt houses: none usable.
- Apartments, towers, offices, factories, farm sheds: 0 to 1 photos.
- Absolute lightness: northern haze and tropical glare; use values as relative hue evidence.
