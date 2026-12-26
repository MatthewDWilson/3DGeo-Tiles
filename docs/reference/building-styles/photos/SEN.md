# Photo colour check: Senegal (sen-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 2 generator calls: Houses in Senegal (50 files), Streets in Dakar (50). 40 thumbnails (800 px)
  downloaded. Every request returned 200; no refusal, no STOP.
- Mix: 8 photos of one small northern town with flat terrace roofs ("Habitation 1-9" series),
  8 village or Casamance photos (thatch, banco, block), 4 Saint-Louis and Gorée colonial houses,
  about 14 Dakar streets (many with traffic, people or market stalls and little wall in view),
  6 others. Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1.jpg`, `bx2.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **21 measured samples from 16 of the 40 photos** kept after checking every box by eye (33 passed
  the automatic rule; boxes in shade, on shutters, on windows or touching sky dropped). Linear-light
  box means to sRGB; lightness +-10%. Dakar street photos gave almost nothing measurable.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Small-town houses, terrace roofs (Habitation series)**: pink render #d3977d, ochre #d59f43,
  sand render #7c6b55 (hazy). Visual: 6 of the 8 show earth- or sand-coloured render, not cream.
- **Bare block (unplastered sand-cement)**: #c2a56f (sunlit), #7e613a, #64594c, #7e877d (Ouakam).
  Visual: bare block on 8 of 40 photos. Measured block is warmer and yellower than #a8a498.
- **Terrace slab roofs**: #ad9d80, #b3a376 (sand on the slab). Visual: flat roofs on 7 of 8 town photos.
- **Dakar and suburban render**: yellow #fcca88 (route de Thiès), #a78f61 (Mermoz); cream
  #b3a499 (Saint-Louis, overcast); grey cement #6b5d4a. White render visible on 4 Dakar photos
  (visual; all boxes in shade or touching sky).
- **Thatch (3)**: #7b635e, #85765b (weathered), #b4a398 (new, Kolda area). Greyer than #9a8660.
- **Sheet roofs**: rusty-grey sheet #b8a49e (**single photo**); fibre-cement #877963 (**single photo**).
- **Banco wall**: #4b3829 (**single photo**, side light).
- **Colonial (Gorée)**: ochre #d6a565, red #9f505b (2 photos, both Gorée).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sen-compound-house, sen-quarter-row-house(-sheet-roof), sen-block-house-sheet-roof, sen-boutique-row (wall) | #ebe4d0:.23 #e8d8b0:.18 #ecd9a0:.12 #d9b890:.06 #f2efe6:.12 #e6b8a8:.06 #a8a498:.23 | sand/earth render on 6 of 8 town photos (visual); measured #d59f43 #d3977d #7c6b55 | #ebe4d0:.18 #e8d8b0:.15 #ecd9a0:.10 #d9b890:.08 #f2efe6:.08 #e6b8a8:.06 #b8a07c:.10 #d4a050:.05 #a8a498:.20 | earth-coloured and ochre render missing; shares rest partly on **eye judgement** |
| sen-unfinished-immeuble, sen-block-farm-store, sen-poultry-house (wall, concrete_block) | #a8a498:.50 #98948a:.30 #b8b2a4:.20 | #c2a56f #7e613a #64594c #7e877d | #a8a498:.35 #98948a:.25 #b8b2a4:.15 #b09a74:.25 | 3 of 4 block samples warm sand-yellow |
| all concrete_slab roofs (#b0aa9c family) | #b0aa9c:.50 #9a968c:.30 #c4bcaa:.20 | #ad9d80 #b3a376 | #b0aa9c:.40 #9a968c:.25 #c4bcaa:.15 #b0a080:.20 | both measured slabs sand-tinted; 2 photos, same town |
| sen-thatched-case, sen-thatched-store-hut, sen-stock-shelter (roof) | #9a8660:.60 #7d6c4c:.40 | #7b635e #85765b #b4a398 | #9a8660:.40 #7d6c4c:.25 #7e6a5c:.20 #b4a398:.15 | 2 weathered samples greyer; new thatch paler (**single photo**) |
| sen-colonial-town-house (wall) | #ecd9a0:.40 #e8c890:.20 #e6b8a8:.20 #f2efe6:.20 | Gorée ochre #d6a565, red #9f505b | #ecd9a0:.30 #e8c890:.15 #d6a565:.15 #e6b8a8:.15 #f2efe6:.15 #9f505b:.10 | stronger ochre and red on 2 photos, **Gorée only** (Saint-Louis box in shade) |
| sen-block-house-terrace-roof, sen-house-r-plus-one (wall) | cream family, no strong yellow | yellow #fcca88, #a78f61 | add #e8c070:.05 (from #ebe4d0) | 2 photos with yellow render |
| sheet-roof looks (roof) | #9a9892:.40 #b9bdc1:.30 #7d7b76:.20 #8a5a42:.10 | #b8a49e; fibre-cement #877963 | no change | **single photo** each |
| adobe looks (wall) | #b8936a:.40 #a87e58:.30 #c9a57a:.30 | #4b3829 | no change | **single photo**, side light |
| apartments, residence, tiled, offices, towers, industry | as current | white render visual only | no change | no sunlit sample |

## What the photos cannot settle
- White and cream Dakar render: visible on several street photos but every box was shaded or hit sky.
- Tiled facades (sen-tiled-immeuble), glazed offices, towers, warehouses: no usable photo.
- The "Habitation" series is one town; its sand render may not stand for the whole north.
- Banco and adobe colours: one dark, side-lit sample only.
- Absolute lightness: hazy (harmattan) light flattens the northern photos.
