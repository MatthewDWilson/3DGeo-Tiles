# che-mittelland style pack 0.1.0: report (second pass)

Check: `OK che-mittelland: 47 looks`. Files: `~/3dgeo-data-styles/intl/che-mittelland.pack.json`, `.catalogue.json`, `.report.md`.

## Looks and weights
- **detached_house (7):** che-ml-rendered-gable-house 0.42, che-ml-new-gable-house-l-plan 0.16 (L), che-ml-interwar-hipped-villa 0.15 (L, half-hip), che-ml-flat-roof-house 0.12, che-ml-dark-timber-house 0.08, che-ml-riegel-village-house 0.04, che-ml-brick-house 0.03.
- **attached_house (6):** che-ml-rendered-row-house 0.38, che-ml-flat-roof-row-house 0.18, che-ml-interwar-terrace 0.17, che-ml-semi-detached-pair 0.13, che-ml-timber-clad-row-house 0.09, che-ml-flarz-row 0.05.
- **apartment_block (7):** che-ml-postwar-gable-block 0.24, che-ml-insulated-flat-roof-block 0.22, che-ml-block-edge-tenement 0.18 (mansard), che-ml-pitched-block-1980s 0.14, intl-precast-panel-slab-block 0.10, che-ml-cooperative-courtyard-block 0.08 (U), che-ml-dark-clad-block 0.04.
- **shop_office_lowrise (6):** che-ml-old-town-shop-house 0.27, intl-retail-shed-metal 0.23, intl-concrete-glass-retail 0.22, che-ml-postwar-shop-and-flats 0.12, che-ml-sandstone-arcade-house 0.08 (arcade), che-ml-village-inn 0.08 (half-hip).
- **commercial_midrise (5):** intl-curtain-wall-office 0.30, intl-precast-ribbon-office 0.25, che-ml-rendered-office 0.18, che-ml-stone-commercial-house 0.15 (mansard), intl-metal-panel-office 0.12.
- **tower (4):** intl-curtain-wall-tower 0.40, intl-precast-residential-tower 0.35, che-ml-new-residential-tower 0.15, intl-precast-office-tower 0.10.
- **industrial_shed (5):** intl-precast-concrete-warehouse 0.30, intl-steel-portal-shed 0.25, intl-flat-metal-clad-hall 0.20, che-ml-rendered-trade-building 0.15, che-ml-sawtooth-brick-factory 0.10 (sawtooth).
- **farm_building (7):** che-ml-rendered-farmhouse 0.27 (L), che-ml-bernese-farmhouse 0.20 (half-hip), che-ml-timber-barn 0.19, che-ml-riegel-farmhouse 0.14, intl-steel-farm-shed 0.10, che-ml-stoeckli 0.06, che-ml-granary 0.04.

## Changed in the second pass
- **Eight looks added:** half-timbered village house, brick house, semi-detached pair, cooperative courtyard block (U), dark-clad block, village inn, Stöckli, granary. Offices, towers and industry stay at 5, 4 and 5: no more real types.
- **Stand-ins replaced:** `plain_clay_tile` on old and farm roofs, `green_roof` in flat roofs (25 to 30%), `timber_board_vertical` on timber houses, rows, farmhouse, barn and granary, `metal_panel` on the retail shed, flat hall and metal office; roof forms `half_hip`, `mansard` (70°) and `sawtooth` (25°).
- **Rows:** each row look is now one house 5.5 to 6 m wide ("one house of a row" in the catalogue); the pair is drawn as the pair.

## Statistics against judgement
- **Statistics (GWS 2025):** storeys and building periods of houses and apartment blocks only; they set the `no_lidar` storeys for `detached_house` and `apartment_block` and steer the era split of those looks.
- **Measured:** the Zurich roof palette (one inner-city site, all building types) is the fallback palette of flat and grey roofs.
- **Judgement:** everything else. The survey has no Swiss statistics on roof form, materials or colours; look weights follow its judged shares (house: flat 0.12, hip and half-hip 0.15, timber 0.08, half-timber 0.04, brick 0.03). Colours follow the survey's columns where it has them (also judgement). All doors, porches, windows, sizes, the pair, and every shop, office, tower and industrial look are judgement. Pack confidence `low`.

## Dark variants
- Dark buildings are **uncommon** in the Mittelland. Two dark looks, both judgement: `che-ml-dark-timber-house` (0.08, an all-dark palette; probably the upper end of the truth) and `che-ml-dark-clad-block` (0.04). The dark shares were taken out of the light looks' palettes; the timber row (15%), flat row (10%) and new tower (20%) keep a dark share.

## Still not expressible
- Dormers (on nearly every old-town and tenement roof), the Bernese gable arch (Ründi), bay windows, garages; two wall materials on one building (half-timber over a rendered ground floor, timber over masonry).
- Roller and slatted blinds (`shutters` holds hinged shutters only); post-and-plank and squared-log walls (drawn as vertical boards); a share on `porch`.

## Candidates for sharing
- **All `intl-` looks (13):** precast panel slab block, retail shed, concrete and glass retail, curtain-wall office, precast ribbon office, metal-panel office, three towers, steel portal shed, flat metal-clad hall, precast warehouse, steel farm shed.
- **Regional looks others could reuse:** `che-ml-rendered-gable-house`, `che-ml-semi-detached-pair`, `che-ml-postwar-gable-block`, `che-ml-insulated-flat-roof-block`, `che-ml-flat-roof-house`, `che-ml-dark-clad-block` (Germany, Austria, Liechtenstein, other Swiss regions' valley floors); `che-ml-riegel-farmhouse` and `che-ml-riegel-village-house` (south-west Germany, Alsace); `che-ml-block-edge-tenement`, `che-ml-cooperative-courtyard-block`, `che-ml-stone-commercial-house` (Germany, Austria); `che-ml-sawtooth-brick-factory` (industrial Europe).

## Look at first
1. Roof colour: the survey's house palette is tile red-brown (judgement), but the only measurement (Zurich) is grey-brown. Pitched-roof looks keep the survey's reds; this may be too red.
2. The region mixes lowland with the Bernese Oberland, Entlebuch, Toggenburg and Gruyère, which look like `che-prealps`; this pack is the lowland only.
3. Local looks that may need gating by place: `che-ml-sandstone-arcade-house` (Bern), `che-ml-flarz-row` (Zurich Oberland), `che-ml-bernese-farmhouse`, `che-ml-stoeckli`, `che-ml-granary` (BE, FR), the two Riegel looks (ZH, TG, SH).
