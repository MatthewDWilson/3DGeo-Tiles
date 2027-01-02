# Photo colour check: Israel (isr-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 6 generator calls (the cap): Houses in Israel (50 files), Residential buildings in Israel (16),
  Streets in Tel Aviv (0), Streets in Israel (50), Apartment buildings in Israel (31), Streets in
  Haifa (50). 40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: kibbutz and moshav houses, Arab and Bedouin towns (Segev Shalom, Jisr, Wadi Nisnas), old
  stone towns (Rosh Pina, Safed), Tel Aviv area walk-ups and shikun blocks, 2 towers, Karmiel,
  Tiberias, Givatayim. Sheets `sheets/g0..g36.jpg`; boxes drawn in `sheets/bx*.jpg`, `sheets/b/`;
  spec `sheets/spec.txt`; raw samples `sheets/samples.txt`; kept samples `sheets/accepted.txt`.
  Provenance: `provenance.csv` (40 rows).
- **27 measured samples from 22 photos** kept after checking every box by eye (32 passed the
  automatic rule; boxes on shade, sky, white roofs or trees dropped). 4 more readings are
  **cell-grid only** (10x10 grid, no box). Linear-light box means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Stone and stone-clad (6 photos)**: Segev Shalom #bab09d, Rosh Pina old stone #9c8f86, Rosh
  HaAyin wall #a88c71 (hazy), Karmiel stone-clad #b2a59b, #a8a39f (hazy); Jerusalem limestone
  #f5f2ed (overexposed). Bnei Brak, **cell-grid only**, ~#bcb2a4. Weathered stone is greyer and
  darker than the pack's #e0d2b4 / #d6c6a4.
- **House render (6)**: kibbutz #eeebde, Gan Yavne #ebe4ce, Migdal HaEmek #fefdf1 (bright, as pack);
  Haifa #aba298, Wadi Nisnas #9f9f9c, Jisr #a89f8c (overcast): older town render is grey-beige.
  Kerem Shalom new houses, **cell-grid only**, ~#c9bcb2.
- **Apartments and shikun (9)**: Tel Aviv #d6d3c7, Rokah #b0b1a5 #c4c1bc, Or Yehuda yellow-beige
  #d7c196, Migdal block #969080, Givatayim #93908a, Tiberias #88817d #7e766f (overcast); Kfar Shalem
  shikun #604e32 #5e543e (dark exposure, weathered); Karmiel red-brown cladding #664f4a
  (**single photo**). Walk-ups read clearly greyer than #d8d2c2 / #e6e0d0.
- **Towers (2)**: Atidim white #f9f6f1, Hod Hasharon cream #c0bfbc. Giv'at Shmuel beige cladding,
  **cell-grid only**, ~#c7b59c.
- **Roofs**: El-Rom red tile #d28292 (**single measured photo**, sky-lit); Gan Yavne, **cell-grid
  only**, ~#b88f80. Visual: red/orange tile on 5 kibbutz and moshav houses; flat roofs white or
  grey with solar heaters on most blocks.
- **Painted**: Safed blue #57809f (**single photo**).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| isr-arab-town-family-house, isr-jerusalem-stone-villa, isr-stone-clad-terrace-house, isr-jerusalem-stone-block, isr-stone-clad-office (wall) | #e0d2b4:.40 #d6c6a4:.30 #e8dcc4:.20 #c9b690:.10 | weathered stone #bab09d #9c8f86 #b2a59b #a8a39f #a88c71 | #e0d2b4:.30 #d6c6a4:.25 #e8dcc4:.10 #c9b690:.10 #b5aa9c:.25 | 5 of 6 stone samples greyer and darker than the pack |
| isr-shikun-block, isr-small-walkup-block, isr-old-flat-roof-row-house (wall) | #d8d2c2:.35 #cfc8b8:.25 #e6e0d0:.20 #c9bfa4:.20 | grey-beige #b0b1a5 #969080 #93908a #88817d; yellow-beige #d7c196 | #d8d2c2:.25 #cfc8b8:.20 #e6e0d0:.10 #c9bfa4:.15 #a8a49c:.20 #d7c196:.10 | 7 walk-up photos; #d7c196 is a **single photo** |
| isr-rendered-block-1980s (wall) | #e6e0d0:.35 #d8d2c2:.30 #f2efe6:.20 #c9bfa4:.15 | as walk-ups, Tel Aviv #d6d3c7 | #e6e0d0:.30 #d8d2c2:.25 #f2efe6:.15 #c9bfa4:.15 #a8a49c:.15 | weathered share seen in Tel Aviv and Tiberias |
| isr-residential-balcony-tower (wall) | #e8e2d2:.35 #f2efe6:.30 #ddd4bf:.20 #8a8f93:.15 | white #f9f6f1, cream #c0bfbc, beige ~#c7b59c | #e8e2d2:.30 #f2efe6:.25 #ddd4bf:.15 #c8b69c:.15 #8a8f93:.15 | beige rests on **cell-grid only** |
| isr-rendered-tile-roof-house, isr-cottage-row, isr-two-family-house (wall) | #f2efe6:.40 #e8e2d2:.25 ... #c8b89a:.05 | bright in kibbutz and new towns; grey-beige in Haifa, Jisr | #f2efe6:.35 #e8e2d2:.25 #e0d6c0:.20 #d2cdc0:.10 #a8a090:.10 (from #c8b89a) | 3 town photos grey-beige |
| tile roofs (all looks with #b0563c) | #b0563c:.45 #a04a34:.25 #c06a4a:.20 #8f4a38:.10 | red/orange tile on 5 houses | no change | **eye judgement only**; 1 measured photo |
| flat roofs | #d8d6d0:.40 #b0aca3:.25 ... | white and grey, heaters | no change | **eye judgement only** |
| isr-shikun-block (wall, extra) | none | Karmiel red-brown cladding #664f4a | not proposed | **single photo** |
| towers, offices, industrial, farm looks, basalt | as current | 0 to 2 photos each | no change | not settled |

## What the photos cannot settle
- Roof colours: only one measured tile roof; the rest is eye judgement.
- Jerusalem stone in Jerusalem itself: one overexposed photo; Jerusalem streets were not in the
  categories reached. Basalt houses (Golan, Safed) and Bedouin unrecognised villages are absent.
- Offices, industry, farm buildings: no usable photo.
- Absolute lightness: overcast and hazy photos shift values; use as relative evidence.
