# nzl-canterbury pack 0.2.0: report

Upgrade of the worked example in place, in two passes. All 25 original looks and ids are kept; 20 looks are new; 45 in all. Check: `OK nzl-canterbury: 45 looks`.

**Look at first:** there was no room for a stucco state or Art Deco house. The five earlier house looks plus the villa and the two-storey dark house fill the seven, so stucco stays inside `plaster`. To split the villa out with one new look, the existing `weatherboard` look became the bungalow (grouped casements, a porch, a 25° gable).

## Looks and weights
- **detached_house (7):** brick-and-tile 0.30; brick-and-longrun 0.21 (L); weatherboard 0.18 (bungalow and later); plaster 0.17; villa 0.07 (new, L, veranda); black-vertical-cladding 0.04 (L, single-storey); black-weatherboard-two-storey 0.03 (new).
- **attached_house (7):** brick-units 0.25; townhouse-dark 0.21; rendered-townhouse 0.15; weatherboard-townhouse 0.15; block-flats 0.10; brick-townhouse 0.08 (new); black-metal-townhouse 0.06 (new).
- **apartment_block (5):** concrete-panel-block 0.50; rendered-block 0.20; brick-walk-up 0.12; dark-clad-apartments 0.12; intl-glazed-apartment-block 0.06.
- **shop_office_lowrise (7):** tilt-slab-retail 0.25; rendered-shop 0.22; brick-shop 0.15; glazed-retail 0.13; intl-metal-clad-retail-shed 0.10; block-shop 0.10 (new); timber-shop 0.05 (new).
- **commercial_midrise (5):** curtain-wall-office 0.40; precast-ribbon-office 0.30; intl-concrete-frame-office 0.13; metal-panel-office 0.10; intl-midrise-hotel 0.07.
- **tower (3):** curtain-wall-tower 0.50; precast-tower 0.35; intl-ribbon-window-tower 0.15.
- **industrial_shed (5):** steel-shed 0.50; tilt-slab-warehouse 0.30; block-workshop 0.10; brick-factory 0.05 (now sawtooth); fibre-cement-factory 0.05.
- **farm_building (6):** farm-shed 0.35; farmhouse 0.30 (T, veranda); hay-barn 0.10 (new); fibre-cement-shed 0.10; block-dairy-shed 0.08; brick-farmhouse 0.07 (L).

## Statistics and judgement
- **Statistics (BRANZ, 314 greater Christchurch houses):** detached wall shares are unchanged: brick 0.51, weatherboard 0.28 (weatherboard 0.18, villa 0.07, black two-storey 0.03), render and sheet 0.21 (plaster 0.17, black vertical 0.04). Roofs over the class: sheet steel 0.60, concrete tile 0.24, metal tile 0.16 (survey 59%, 23%, 16%). Two-storey looks are 0.20 (survey 28%). `no_lidar` is unchanged.
- **Statistics, national only:** industrial steel 0.50 and precast 0.30.
- **Judgement:** every other weight (they follow the survey's class rows, themselves judgement outside houses and industry), all colours except the measured Christchurch roof palette, and all doors, porches, plans, wing sizes and balconies.

## Dark variants
No source counts dark houses, so every dark weight is judgement. About 15% of detached houses get dark walls: 7% from the two dark looks, the rest from palette shares.
- **Looks:** black-vertical-cladding 0.04 (single-storey), black-weatherboard-two-storey 0.03, townhouse-dark 0.21, black-metal-townhouse 0.06, dark-clad-apartments 0.12.
- **Palette shares:** charcoal and black 0.15 of weatherboard (cut from 0.20) and 0.07 of villa; charcoal brick 0.15 of brick-and-longrun and brick-farmhouse and 0.30 of brick-townhouse; dark render 0.08; weatherboard-townhouse 0.28; charcoal sheds 0.08 to 0.10.

## Second-pass changes (PASS2 points 3 to 7)
- **Materials:** black-vertical-cladding now uses `timber_board_vertical`; black vertical steel is taken as the same look. No other stand-in had a better material.
- **Roof forms:** brick-factory is `sawtooth`, 25°.
- **Rows:** the five townhouse looks are drawn as one house of a row (5.5 to 6.5 m wide, 10 m deep). brick-units and block-flats are drawn as the whole row, because the flats are wide and share one roof.
- **Plans:** L on brick-and-longrun, villa, black-vertical-cladding and brick-farmhouse; T on farmhouse; every wing is narrower than its block.

## Not expressible
- Two wall materials on one building; the gabled bay of a villa; garages and garage doors; parapets and false fronts before a pitched shop roof.
- **Porch has no share.** Verandas moved from `balcony` (share 0.4 to 0.6) to `porch`, so every such building has one. Footpath verandas are a full-width `canopy` or `veranda`, 2.7 to 3 m deep. **Open walls:** hay-barn's open side is given as wide roller doors. Aerated concrete panel is drawn as render.

## Candidates for sharing
- **`intl-` looks:** intl-glazed-apartment-block, intl-metal-clad-retail-shed, intl-concrete-frame-office, intl-midrise-hotel, intl-ribbon-window-tower.
- **Existing looks that are international (ids kept):** curtain-wall-tower, precast-tower, curtain-wall-office, precast-ribbon-office, metal-panel-office, steel-shed, tilt-slab-warehouse, block-workshop, tilt-slab-retail, glazed-retail, concrete-panel-block.
- **Regional looks others could reuse:** the house, farm and shop looks for the other NZ regions, with new weights; for Australia: brick-and-tile, brick-units, weatherboard, villa, farm-shed, hay-barn, rendered-shop, timber-shop, block-shop, townhouse-dark and the black looks.
