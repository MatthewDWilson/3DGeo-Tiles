# can-ontario: style pack report (second pass)

Check: `OK can-ontario: 46 looks`. Files: `~/3dgeo-data-styles/intl/can-ontario.pack.json`, `.catalogue.json`, `.report.md`.
## Looks and weights
- **detached_house (7):** on-brick-two-storey 0.30 (L); on-brick-bungalow 0.23 (L); on-bay-and-gable 0.11; on-siding-house 0.24; on-dark-infill-house 0.04; on-ontario-cottage 0.04 (T); on-stone-house 0.04.
- **attached_house (7):** on-brick-townhouse-row 0.36; on-three-storey-townhouse 0.16; on-bay-and-gable-row 0.15; on-second-empire-row 0.10 (mansard); on-flat-roof-townhouse 0.08; on-dark-modern-townhouse 0.05; on-siding-townhouse 0.10.
- **apartment_block (6):** on-brick-walk-up 0.22; on-courtyard-walk-up 0.08 (U); on-brick-slab-block 0.22; on-concrete-slab-block 0.25; on-glazed-midrise-condo 0.15; on-pitched-roof-lowrise 0.08.
- **shop_office_lowrise (5):** on-main-street-brick-block 0.40; on-brick-strip-plaza 0.15; intl-block-strip-retail 0.15; intl-big-box-retail 0.20; intl-glazed-lowrise-office 0.10.
- **commercial_midrise (5):** intl-curtain-wall-office 0.35; intl-precast-ribbon-office 0.25; on-brick-loft-block 0.20; on-concrete-government-block 0.15; on-limestone-office-block 0.05.
- **tower (5):** on-tower-in-park-brick 0.38; on-tower-in-park-concrete 0.15; intl-glass-condo-tower 0.27; intl-curtain-wall-tower 0.12; intl-precast-office-tower 0.08.
- **industrial_shed (6):** intl-steel-portal-shed 0.40; intl-tilt-slab-warehouse 0.20; intl-block-workshop 0.20; on-brick-factory 0.10; on-brick-front-industrial-unit 0.08; on-sawtooth-factory 0.02.
- **farm_building (5):** on-timber-bank-barn 0.22; on-gambrel-barn 0.18 (gambrel); intl-metal-farm-shed 0.40; on-brick-farmhouse 0.13 (L); on-stone-farmhouse 0.07.
## Changed in the second pass
- **Six looks added:** on-ontario-cottage, on-stone-house, on-dark-modern-townhouse, on-siding-townhouse, on-courtyard-walk-up, on-sawtooth-factory. Weights of their neighbours were lowered to make room; no id changed.
- **Stand-ins replaced:** the Second Empire row is `mansard` at 70 degrees; the gambrel barn is `gambrel` at 60; both barns are `timber_board_vertical` with a `timber_shingle` roof share (0.15 and 0.10); the dark townhouse is `metal_panel`.
- **Rows drawn as one house:** all seven attached looks are 5.0 to 5.5 m wide, and the catalogue says "one house of a row".
- Shops, mid-rise, towers and farms stay at 5: the survey gives no further real types, and I did not pad.
## Statistics or judgement
- **No weight rests on a statistic.** The survey has statistics for dwelling types only (census 2021) and a report count of post-war towers (1,925 towers, 1,155 blocks of 5 to 7 storeys). Its material shares, colours, eaves, storeys and footprints are judgement.
- **Weights follow the survey's wall-material shares** per class (detached: brick 0.68 in four looks, siding 0.24, stone 0.04, dark 0.04). The split inside one material is my judgement.
- **Literature supports:** brick as the usual house wall, the bay-and-gable house, the Ontario cottage, wartime houses, Second Empire rows, tower-in-the-park slabs, glazed condominium towers, main-street brick blocks, Victorian brick factories, barns on stone foundations, brick farmhouses.
- **Colours:** wall and roof palettes use the survey's hex columns (themselves judgement). Doors, trim, dark colours and window numbers are my judgement. `no_lidar` is unchanged, from the survey's columns.
## Dark variants
- Dark-walled houses are **rare** in Ontario: brick is red, brown or buff; only the roofs are dark.
- Dark looks: `on-dark-infill-house` (0.04, charcoal brick) and `on-dark-modern-townhouse` (0.05, dark metal panel). Both weights are guesses for a small recent type. The pale flat-roof townhouse no longer carries a dark share. Dark glass stays as a palette share on the glazed mid-rise and towers.
## Still not expressible
- Two wall materials on one building (brick front with siding sides; brick office front on a block shed), dormers, bay windows, the centre gable of the cottage and farmhouse, garages, half-storeys, tower podiums.
- Vinyl and aluminium siding are drawn as `weatherboard_painted`. Multi-gable roofs (survey "complex" 0.12) are plain gables.
## Candidates for sharing
- All ten `intl-` looks. `intl-glass-condo-tower` suits Vancouver; `intl-metal-farm-shed` suits USA, AUS, NZL.
- `on-brick-bungalow`, `on-brick-two-storey`, `on-siding-house`, `on-siding-townhouse`, `on-brick-strip-plaza`: USA Midwest and North-east, other Canadian regions.
- `on-timber-bank-barn`, `on-gambrel-barn`: USA, `can-quebec`, `can-atlantic`, `can-prairies`. `on-second-empire-row`, `on-main-street-brick-block`, `on-brick-loft-block`, `on-sawtooth-factory`: `can-quebec`, USA North-east.
## For the owner to look at first
1. The two dark looks: are 0.04 and 0.05 right, or too high for the whole province?
2. Tower weights: brick slab 0.38 against glazed condominium 0.27 is a guess; central Toronto is far more glazed.
3. `on-bay-and-gable` and its row count the attic as a third storey under a 45 degree gable; they may look too tall.
4. Ottawa Rockcliffe is built: its measured roof forms should replace the detached `no_lidar` shares.
