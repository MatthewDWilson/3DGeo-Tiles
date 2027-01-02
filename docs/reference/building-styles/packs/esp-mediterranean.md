# esp-mediterranean: style pack 0.1.0, report

Check: `OK esp-mediterranean: 43 looks`. Files: `esp-mediterranean.pack.json`, `esp-mediterranean.catalogue.json`.
## Looks and weights
- **detached_house:** med-rendered-villa 0.35 (L), med-ochre-gable-house 0.25, med-stone-house 0.15 (L), med-flat-white-house 0.12 (L), med-brick-house 0.10, med-dark-modern-villa 0.03.
- **attached_house:** med-town-house-ochre 0.29, med-town-house-white 0.20, med-terrace-roof-row-house 0.18, med-stone-town-house 0.15, med-brick-adosado 0.10, med-rendered-adosado 0.08. Each is one house of a row.
- **apartment_block:** med-rendered-balcony-block 0.36, med-brick-block 0.30, med-tiled-low-block 0.14, med-eixample-block 0.10, med-coastal-slab-block 0.10.
- **shop_office_lowrise:** intl-precast-retail-box 0.30, intl-metal-clad-retail-shed 0.25, med-rendered-shop 0.20, med-brick-shop 0.15, intl-glazed-showroom 0.10.
- **commercial_midrise:** intl-curtain-wall-office 0.35, intl-precast-ribbon-office 0.25, med-brick-office 0.20, med-stone-clad-office 0.10, med-rendered-office 0.10.
- **tower:** intl-curtain-wall-tower 0.35, med-terrace-residential-tower 0.35, intl-precast-tower 0.20, med-brick-residential-tower 0.10.
- **industrial_shed:** esp-panel-and-sheet-nave 0.25, intl-steel-portal-shed 0.25, med-block-workshop 0.15, intl-tilt-slab-warehouse 0.15, med-brick-factory 0.15, med-sawtooth-factory 0.05 (sawtooth).
- **farm_building:** masia-stone 0.33, masia-rendered 0.26 (L), med-block-farm-shed 0.15, intl-steel-farm-shed 0.12, ibiza-farmhouse 0.12 (L), barraca 0.02 (adobe, thatch).

## Statistics and judgement
- **Statistics (2011 building census):** the storeys in `no_lidar` for the three housing classes, the eras, the 9% pre-1941 share behind the Eixample block, and the 7–8% of units in buildings of ten or more storeys behind the coastal slab.
- **Survey judgement:** every wall-material, roof-material and roof-form share. Look weights follow those shares (render 0.75, stone 0.15, brick 0.10 for houses; render 0.50, brick 0.35 for flats; flat roofs 0.15, 0.20 and 0.70). No Spanish statistic records any of them.
- **Colours:** from the survey's colour columns, which are photographs or judgement; the region's apartment colours have no photograph behind them. Door, frame and dark colours are mine.
- **My judgement:** all windows, doors, porches, plan shapes and sizes within the survey's ranges, and every non-residential look (the survey copies one national pattern; tower shares have no source at all).

## Dark variants
Dark houses are rare here: the survey's wall colours for houses hold no dark colour. I kept one low-weight dark look, `med-dark-modern-villa` (0.03, charcoal render, flat roof), in `detached_house` only. No dark share was added to any other palette.

## What the library or schema could not express
- **Paved terrace roof** (red ceramic, walked on): no material; `concrete_slab` with a red-brown colour stands in.
- **Chamfered corners and closed courtyard blocks** (Barcelona's Eixample): plans are `rect`, `L`, `T`, `U` only.
- **Listed in PASS2 as not expressible:** two wall materials on one building (the industrial unit's panels below, metal sheet above) and the parapet in front of its gable.
- **Awnings, roller-blind boxes and glazed-in balconies:** only `shutters` and a free-text balcony `kind`.
- **Arched doors and windows** (masia door, brick factory), and tile-on-edge eaves.
- **Thatch** is now used for the barraca, but is drawn with a stand-in texture. Mallorca sandstone uses `stone_rubble` in a honey colour.

## Candidates for sharing
- **The `intl-` looks:** precast retail box, metal-clad retail shed, glazed showroom, curtain-wall office, precast ribbon office, curtain-wall tower, precast tower, steel portal shed, tilt-slab warehouse, steel farm shed.
- **`esp-panel-and-sheet-nave`:** every other Spanish region (the survey's national pattern), and probably Portugal and Italy.
- **Rendered villa, ochre and white town houses, rendered balcony block, brick block:** `esp-andalusia` and `esp-interior-south` with a whiter palette; southern France, Italy, Portugal and Greece with their own colours. The residential tower and coastal slab: any Mediterranean resort coast.

## Look at first
1. Second pass: added `med-rendered-adosado`, `med-sawtooth-factory` and `barraca`. Other classes stay at 4 to 6 looks because the survey names no further types; I did not add a ceramic-faced block or bare hollow-block sheds, which I believe exist but the survey does not mention.
2. `evidence.confidence` is `low`: nothing is measured, and no roof or wall share rests on a statistic.
3. Storeys of houses: the survey rows give a median of 2, but the census has 30% of residential buildings at one storey; I set detached 0.40 and attached 0.25 at one storey.
4. Apartment flat-roof share (0.70) and brick share (0.30), the survey's weakest numbers; and the tower weights, which have no source.
