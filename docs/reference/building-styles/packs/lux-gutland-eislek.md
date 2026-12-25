# lux-gutland-eislek: style pack report (second pass)
Check: `OK lux-gutland-eislek: 44 looks`.

## Looks and weights
- **detached_house (7):** gutland-village-house 0.16, gutland-half-hip-village-house 0.08, gutland-postwar-house 0.32, gutland-estate-house-l 0.26 (L), gutland-hipped-bungalow 0.08 (L), gutland-flat-roof-dark-house 0.06 (L), gutland-timber-clad-house 0.04
- **attached_house (6):** gutland-village-row-house 0.28, moselle-town-house 0.18, gutland-row-farmhouse 0.14, gutland-postwar-row-house 0.26, gutland-mansard-town-house 0.08, eislek-stone-row-house 0.06
- **apartment_block (6):** gutland-residence-gable 0.40, gutland-residence-flat-roof 0.23, gutland-older-town-flats 0.15, gutland-residence-hip-u 0.10 (U), gutland-mansard-flats 0.05, gutland-residence-dark 0.07
- **shop_office_lowrise (6):** moselle-main-street-shop-house 0.40, moselle-sandstone-shop-house 0.15, gutland-village-cafe-shop 0.13, gutland-rendered-shop-flat 0.08, intl-retail-shed 0.14, intl-glazed-showroom 0.10
- **commercial_midrise (5):** gutland-rendered-office-pitched 0.30, gutland-rendered-office-flat 0.20, intl-precast-office 0.25, intl-curtain-wall-office 0.15, intl-metal-panel-office 0.10
- **tower (3):** intl-curtain-wall-tower 0.35, intl-precast-tower 0.30, gutland-rendered-slab-block 0.35
- **industrial_shed (5):** intl-steel-portal-shed 0.45, intl-steel-shed-office-annex 0.20 (L), intl-precast-warehouse 0.15, intl-block-workshop 0.10, gutland-rendered-workshop 0.10
- **farm_building (6):** gutland-long-farmhouse 0.36, gutland-half-hip-farmhouse 0.20, gutland-courtyard-farm 0.12 (U), eislek-stone-barn 0.10, gutland-timber-board-barn 0.05, intl-steel-farm-shed 0.17

## Changed in the second pass
- **New looks (6):** half-hipped village house, timber-clad house, bare-stone row house, dark residence, flat-roofed town shop, timber-boarded barn. Weights were taken from the nearest existing looks.
- **Roof forms:** `half_hip` on the Gutland farmhouse and the new village house; `mansard` (70°) on the two mansard looks, replacing the 60° hip.
- **Materials:** `metal_panel` on the metal-panel office, the retail shed and the dark residence; `timber_board_vertical` on the timber house and barn; the dark house is now dark `render_smooth`, not `fibre_cement_sheet`; `green_roof` at 0.20 on recent flat roofs (judgement).
- **Rows:** every `attached_house` look is one house of a row, and its catalogue description says so.

## Statistics or judgement
- **Statistics:** only the era split behind the house weights (national 2011 census, not regional) and sizes (new houses 163-193 m², 5-8 flats per block; STATEC).
- **Literature (communal rules):** render, slate, pitch of 30-45°, tight eaves, surrounds, 10-25° roofs in activity zones, farmhouse forms.
- **Judgement:** every material, roof-form and colour share (the survey says so itself); windows, doors, porches, balconies; all of `commercial_midrise` and `tower` (the survey's office row is empty); all six new looks' weights. Pack confidence is `low`.

## Dark variants
- Dark buildings are rare: the rules prescribe pale mineral render and the survey's house palettes have no dark colour.
- Own looks: `gutland-flat-roof-dark-house` (0.06), `gutland-residence-dark` (0.07, from the survey's `#6b6d70` at 0.07). About half the palette of `gutland-timber-clad-house` (0.04) is dark, and 0.10 of `gutland-rendered-office-flat`. None in `attached_house`.

## Still not expressible
- Two wall materials on one building (sandstone ground floor under render; slate-hung weather gables), dormers, garages, roller blinds, raised window surrounds (one `trim` colour only), the barn half of a long farmhouse and a courtyard farm's gatehouse.
- `no_lidar` counts half-hip and complex roofs as gable and mansards as hip.

## Candidates for sharing
- The ten `intl-` looks. `gutland-long-farmhouse`, `gutland-village-house`, `gutland-village-row-house`: Saarland and Eifel (DEU), Lorraine (FRA), Belgian Luxembourg (BEL) and the other LUX regions. The mansard looks: `lux-minett`, `lux-capital`, FRA, BEL.

## Look at first
- `tower`: the region has almost no towers; `gutland-rendered-slab-block` is my assumption, not from the survey.
- `apartment_block` and the post-1980 houses (0.36 of the detached weight): the survey read no photograph of them.
- The exposed-stone detached house (survey 0.05) is still folded into `gutland-village-house` for lack of a seventh-plus slot.
