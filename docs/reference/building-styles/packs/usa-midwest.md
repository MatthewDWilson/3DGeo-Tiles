# usa-midwest (Midwest and Great Plains, USA): style pack 0.1.0, report (second pass)
Check: `OK usa-midwest: 46 looks`. Files: `usa-midwest.pack.json`, `usa-midwest.catalogue.json`.

## Looks and weights
- **detached_house (7):** sided-ranch 0.26 (L plan), sided-two-storey 0.25 (L plan), brick-bungalow 0.17, foursquare 0.15, split-level 0.09, mobile-home 0.04, dark-sided-modern 0.04.
- **attached_house (6):** sided-townhouse-row 0.34, sided-twin-home 0.18, brick-front-townhouse 0.16, old-brick-row 0.12, sided-duplex 0.10, panel-townhouse-dark 0.10.
- **apartment_block (6):** brick-garden-walk-up 0.27, sided-walk-up 0.23, brick-flats 0.17, podium-midrise 0.15, brick-courtyard-block 0.12 (U plan), greystone-flats 0.06.
- **shop_office_lowrise (6):** main-street-brick-block 0.25, brick-strip-mall 0.22, sided-gable-shop 0.20, intl-big-box-store 0.15, metal-building-store 0.13, mansard-shop 0.05 (mansard).
- **commercial_midrise (5):** downtown-brick-block 0.38, intl-precast-ribbon-office 0.23, intl-curtain-wall-office 0.20, limestone-faced-office 0.12, intl-metal-panel-office 0.07.
- **tower (4):** intl-curtain-wall-tower 0.42, intl-precast-tower 0.25, masonry-setback-tower 0.20, black-steel-glass-tower 0.13.
- **industrial_shed (6):** intl-steel-portal-shed 0.42, post-frame-workshop 0.23, intl-block-workshop 0.12, old-brick-factory 0.10, intl-tilt-slab-warehouse 0.08, sawtooth-brick-plant 0.05 (sawtooth).
- **farm_building (6):** post-frame-machine-shed 0.36, gambrel-dairy-barn 0.17 (gambrel), white-farmhouse 0.16 (T plan), gable-timber-barn 0.15, confinement-barn 0.09, block-milk-house 0.07.

## Statistics or judgement
- **Set aside (P2-36):** every share in the `usa-midwest` rows `detached_house`, `terrace_row` and `apartment` whose only source is the RECS 2020 microdata (usa-2): wall materials (siding 63%, brick 19%, wood 13%; row and apartment walls, brick 58%), roof materials (asphalt shingle 89-91%), storeys and eras. Also the page's three RECS regional tables. The published RECS table for the Midwest (usa-4) is cited by the survey but its figures are not on disk, so it could not stand in.
- **Residential weights are therefore judgement,** guided by published Survey of Construction tables (Midwest new houses: brick 23% and wood 43% in 1973; vinyl 64%, wood 16%, fibre cement 12%, brick 4% in 2025; just over half one-storey; 46% of new apartment buildings three floors) and the literature. The regional mobile-home share (4%) is also microdata; `mobile-home` 0.04 is judgement.
- **Statistics (published CBECS 2018 tables):** shop and shed wall groups (brick about 0.47 of shops, metal 0.13, block 0.15, sided 0.20; sheds metal 0.65, brick 0.15, block 0.12, concrete 0.08), flat-roof and one-floor shares in `no_lidar`. The splits inside CBECS classes are the survey's judgement.
- **Judgement:** all colours (the survey's colour columns are themselves judgement), windows, doors, porches, eaves, sizes, roof forms; every office, tower and farm look. Pack confidence is set to `low`.

## Dark variants
- Dark houses are rare in the Midwest. One low-weight look, `dark-sided-modern` (0.04), plus 3% dark grey in the siding palette.
- Dark brick is real in the cities but is a shade of an ordinary type, not a type of its own, so it stays a palette share: 18% of `brick-bungalow`, 25% of `old-brick-row`.
- `panel-townhouse-dark` (0.10 of a 6% class), a fifth of the `podium-midrise` palette, and `black-steel-glass-tower` (0.13, mostly Chicago).

## What the library or schema could not express
- **Second pass used:** `gambrel`, `sawtooth` and `mansard` roof forms; `timber_board_vertical` on both barns; `timber_shingle` roofs; `metal_panel` on the metal office. Row-house looks now draw one house of the row (5.5 to 6.5 m wide); the twin home and duplex are drawn as the pair.
- **Still not expressible:** two wall materials on one building (greystone front with brick sides, brick-front townhouses), dormers, bay windows, garages, half storeys (bungalow 1.5, Foursquare 2.5, split-level offsets), arched barn roofs (drawn gambrel), bowstring roofs, tower setbacks, silos and grain bins.
- **Materials still missing:** vinyl and aluminium lap siding (drawn as `weatherboard_painted`), terracotta, split-face block, EIFS.
- **Left out on purpose:** grain elevators (round concrete or tall timber cribs; no plan or form fits).

## Candidates for sharing
- The nine `intl-` looks: big-box store, curtain-wall office, precast ribbon office, metal-panel office, curtain-wall tower, precast tower, steel portal shed, block workshop, tilt-slab warehouse.
- Regional looks other packs could reuse: `sided-ranch`, `sided-two-storey`, `sided-walk-up`, `podium-midrise`, `brick-strip-mall`, `post-frame-machine-shed` and `post-frame-workshop` for the other USA regions and Canada; `gambrel-dairy-barn` and `foursquare` for `usa-mid-atlantic`, `usa-new-england` and Ontario; `black-steel-glass-tower` for Toronto and New York.

## Look at first
1. Whether judgement weights are acceptable for the three residential classes until P2-36 is decided; if the RECS rows are kept, only weights need a small adjustment.
2. `brick-bungalow`: one look covers the narrow Chicago bungalow and the wide brick ranch; the typical building is the bungalow (6.5 by 15 m).
3. `split-level`, `sided-duplex`, `confinement-barn` and `sawtooth-brick-plant` have no source in the survey; they are the compiler's own knowledge.
