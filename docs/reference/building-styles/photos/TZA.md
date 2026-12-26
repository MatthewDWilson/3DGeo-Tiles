# Photo colour check: Tanzania (tza-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Tanzania (50 files), Streets in Dar es Salaam (50), Streets in
  Tanzania (50). 40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: rural mud, pole and brick houses (Datoga, Karatu, Katavi, villages), Tanga houses, Dar es
  Salaam (aerial roofs, Asian Quarter, Mbweni dukas, street scenes), Lindi, Mikindani, Moshi,
  Dodoma, Mikumi. Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx*.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **22 measured samples from 17 photos** kept after checking every box by eye (31 passed the
  automatic rule; boxes on a street, a dark balcony, a sunset cast and shade dropped).
  Linear-light box means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Sheet roofs (9 photos)**: rusted #846547, #a06652, #9c897c, #6f574b; red or maroon painted
  #9a7979, #82696d, #63513f; galvanised #d1d0ca (1). Rust and painted red outnumber plain grey
  sheet 7 to 1 among measured roofs; visual: about the same on the Dar aerial view.
- **Clay tile (2)**: Tanga #af8a77; #bf7345 (warm-graded photo).
- **Burnt brick (3)**: Katavi #8d6750; Tanga #6c5d44 (hazy); Karatu brown #574d47. All browner and
  darker than the pack's #a8603f / #b87450.
- **Mud (3)**: Datoga #504239 (hazy), dark clay #4d4949; pink earth plaster base #bb9078
  (decorated house).
- **Render, towns (5)**: Karatu cream #8d847c, Mbweni duka #908f7f and parapet #babebc, Lindi cream
  #a49a8c, Asian Quarter weathered grey #757173. Town render reads grey-beige, much duller than
  #ebe7dc / #e8dcc0.
- **Bare block**: #6b6660 (**single photo**).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sheet-roof looks (#b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10) | grey .60, rust .30 | rust 4, painted red/maroon 3, grey 1 | #b9bdc1:.20 #8f969c:.15 #8a5a42:.25 #9c7c68:.15 #8a6a6c:.15 #6b4a3a:.10 | 8 measured roofs, 7 rusted or red |
| tza-burnt-brick-house, tza-brick-room-row, tza-brick-store, tza-tobacco-barn (wall) | #a8603f:.50 #934e36:.30 #b87450:.20 | #8d6750 #6c5d44 #574d47 | #a8603f:.30 #934e36:.25 #8d6750:.30 #b87450:.15 | 3 brick photos browner and darker |
| tza-mud-brick-house, tza-mud-pole-house, tza-mud-pole-outbuilding (wall) | #b08a62 / #a8724a / #c9a57a / #8f5e3e | dark #504239 #4d4949; pink earth #bb9078 | add #5a4a42:.25 (from #c9a57a and #b88a62) | 2 dark mud photos (one hazy) |
| tza-duka-row, tza-shop-house-two-storey, tza-kariakoo-block (wall) | #ebe7dc:.33 #e8dcc0:.25 #ecd9a0 ... | #908f7f #babebc #a49a8c #757173 | add #a49a8c:.20 (from #ebe7dc and #e8dcc0) | 4 town photos grey-beige weathered |
| tza-block-house, tza-rental-room-row (wall) | #ebe7dc #e8dcc0 #ecd9a0 pastels | cream #8d847c (Karatu) | add #a49a8c:.10 | same weathering; 1 rural photo |
| tza-bare-block-house (wall) | #9a9a96:.50 #8a8a86:.30 #a8a6a0:.20 | #6b6660 | not proposed | **single photo** |
| tza-modern-house-l, tza-estate-terrace (roof) | painted #2f5f9a #8a3a30 #3a6a4a ... | clay tile #af8a77 #bf7345 | no change | 2 photos, one colour-graded |
| tza-swahili-house, tza-stone-town-house | white render, sheet roofs | Mikindani white in shade, dropped | no change | not measured |
| flats, offices, towers, industry, farm looks | as current | 0 or 1 photo each | no change | not settled |

## What the photos cannot settle
- Zanzibar Stone Town and the coast: Mikindani only, in shade.
- Painted pastel walls (#b9d6c0, #a9c8dc, #e6b8a8): one turquoise box fell on the street; pastels
  are visible on 2 or 3 Dar photos (**eye judgement only**) but not measured.
- Thatch roofs: none measured.
- Apartments, offices, towers, industry and farm buildings: no usable photo.
- Absolute lightness: several photos are hazy or warm-graded.
