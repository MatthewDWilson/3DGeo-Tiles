# Photo colour check: che-graubunden 0.1.1 (Engadine, Walser valleys, Chur Rhine valley, resorts), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. 6 generator calls: Houses in the canton of Graubünden, Buildings in Scuol,
  Buildings in Chur, Buildings in Davos, Farmhouses in the canton of Graubünden, Sgraffito in Switzerland
  (the last held mostly non-Graubünden files; none used). 40 thumbnails (800 px), all 200; no refusal,
  no STOP. `provenance.csv`.
- Mix: 11 Lower Engadine (Scuol), 9 Chur (old town, 1900s blocks, 2 towers), 2 Maienfeld, 1 Domat/Ems,
  7 Davos (street, resort blocks, Monstein, Sertig, Glaris, Dischma), 8 Rhine valleys (Splügen x2,
  Hinterrhein x2, Andeer, Versam, Vrin), 1 S-charl, 1 Chur shopfront. Unusable: a shopfront close-up, a
  carport, 2 far valley views, a dark street. No Upper Engadine, Surselva barns or Bregaglia stone houses.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`); nearly all sunny. Lightness +-15%.

## Samples
- **Engadine houses** (Scuol, 11 fronts): white 4, grey, taupe or khaki render 5, pink-grey 1, coral 1;
  sgraffito borders white on the coloured ones. Measured: taupe #a99b8c-#b0a195 (Pfarrhaus, sunlit);
  light grey #d3d0cb (cells); pink-grey #b9a8a0-#beb6b6; khaki #a5987f-#aa9e86; coral #9f6f63-#a98180
  (Koenz house). White #dbd4d4 (Engiadina house, one clean cell).
- **Walser and Davos log houses** (6): weathered grey-brown #595041-#6e6150 (Splügen Walser house), warm
  sunlit #7a5c50-#94776d (Splügen core), brown #59452c-#6b4928 (Dischma), newer orange-brown #73563d-#835f3e
  (Vrin); one very dark (Monstein, shade #39322e). All on white or grey masonry ground floors.
- **Rhine valley stone-and-render houses** (Hinterrhein, Andeer, Versam): grey render #92918d-#a09f9a
  and warm grey #a2978f-#b5a89c (Hinterrhein); white #dad2d0-#e4dcd8 (Versam), #c8bfba (Andeer).
- **Chur and Maienfeld**: white, cream and buff blocks (Chur 033 beige #b7aa9e); 2 coral-red houses
  (Maienfeld #c78579-#dca195); 2 grey concrete towers #99a0a2 (Aspermontstrasse).
- **Roofs**: Hinterrhein stone slabs #a5968b-#a5978c (sunlit, 2 photos); Maienfeld old tile #8a7c71-#928679;
  Chur old-town tile #775f62; Engadine roofs dark grey sheet or fibre cement (eye, 6 of 8).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| che-gr-engadine-house, -engadine-farmhouse, -engadine-shop-house (wall) | #f3efe4:.55 #e5dcc8:.25 #d8c9a8:.12 #e3bf9a:.08 | white 4 of 11; taupe, grey, khaki 5; pink-grey 1; coral 1 | #f3efe4:.32 #e5dcc8:.13 #b0a495:.15 #d0cdc6:.12 #a89c84:.10 #bcaca4:.08 #b07a6c:.05 #d8c9a8:.05 | coloured Engadine render is as common as white; **cells, 9 photos, one town** |
| che-gr-new-engadine-style-house, -engadine-style-block | same as above | not photographed | #f3efe4:.45 #e5dcc8:.20 #d0cdc6:.12 #b0a495:.10 #bcaca4:.08 #d8c9a8:.05 | new builds lean white; half the shift |
| che-gr-walser-log-house, -walser-farmhouse, -log-barn (wall) | #4a362a:.45 #7a5a40:.35 #2e2520:.20 | grey-brown #595041-#6e6150, warm #7a5c50-#94776d, newer #73563d-#835f3e | #6b5444:.25 #7a5a40:.30 #4a362a:.30 #2e2520:.10 #8a6c58:.05 | lighter and greyer than the palette; the near-black share is too high; **cells, 5 photos** |
| che-gr-southern-valley-core-house (wall) | #8f8a80:.45 #a39a8c:.30 #6f685e:.25 | Hinterrhein grey #92918d-#a09f9a, warm grey #a2978f-#b5a89c | #9a9790:.35 #a89e92:.35 #8f8a80:.20 #6f685e:.10 | lighter; **cells, 2 photos** |
| stone-slab roofs (che-gr-southern-valley-core-house and others) | #6f6a62:.45 #5a5653:.30 #8b8880:.15 #6e4a3c:.10 | Hinterrhein slabs #a5968b sunlit | #8b8880:.30 #a0948a:.20 #6f6a62:.30 #5a5653:.20 | lighter, warmer slab; **2 photos** |
| che-ml-rendered-gable-house, -rendered-row-house (Graubünden copies) | #f3efe4:.52 #e5dcc8:.30 #d8c9a8:.18 | Chur/Maienfeld white, cream, buff, 2 coral | #f3efe4:.45 #e5dcc8:.25 #d8c9a8:.18 #c9907f:.06 #b7aa9e:.06 | a coral entry (Maienfeld, Engadine); **eye count, 12 fronts** |
| Graubünden pitched roofs (pack palette) | #5a5653:.30 #6f6a62:.25 #8f8f8c:.15 #6e4a3c:.15 #8a4b38:.15 | Engadine dark grey; Chur/Maienfeld brown tile #775f62-#928679 | Chur Rhine valley copies: move .10 from #8a4b38 to #8a7c71 | weathered tile; **2 photos** |
| che-gr-resort-apartment-house, -flat-roof-resort-block | white palette | Davos: white, cream, a salmon, a pink | no change | fits loosely |

## What the photos cannot settle
- Upper Engadine (St. Moritz, Zuoz), Val Bregaglia and Val Poschiavo: none.
- Masonry-pillar and Surselva barns: none close.
- Engadine colours come from one town (Scuol); other Engadine villages may differ.
