# Report: `deu-rhine-ruhr` pack 0.1.0 (Rhineland, Ruhr and Westphalia), second pass
Check: `OK deu-rhine-ruhr: 46 looks`. Files: `~/3dgeo-data-styles/intl/deu-rhine-ruhr.pack.json`, `.catalogue.json`, `.report.md`.

## Looks and weights
- **detached_house (7):** `rhine-ruhr-klinker-house` 0.30, `rhine-ruhr-dark-klinker-house` 0.12 (L), `rhine-ruhr-putz-house` 0.26, `rhine-ruhr-winkelbungalow` 0.14 (L), `bergisch-slate-hung-house` 0.07, `rhine-ruhr-half-hip-putz-house` 0.06, `rhine-ruhr-flat-roof-cube-house` 0.05
- **attached_house (6):** `ruhr-colliery-brick-house` 0.19 (T), `rhine-ruhr-klinker-row` 0.23, `rhine-ruhr-putz-row` 0.31, `rhenish-three-window-house` 0.14, `rhine-ruhr-flat-roof-row` 0.06, `rhine-ruhr-dark-klinker-row` 0.07
- **apartment_block (6):** `rhine-ruhr-fifties-putz-block` 0.33, `rhine-ruhr-fifties-klinker-block` 0.19, `ruhr-twenties-clinker-estate` 0.12 (U), `rhine-ruhr-gruenderzeit-block` 0.16, `intl-precast-slab-block` 0.12, `rhine-ruhr-recent-putz-block` 0.08
- **shop_office_lowrise (6):** `rhine-ruhr-putz-shop-house` 0.33, `rhine-ruhr-klinker-shop-house` 0.26, `rhine-ruhr-stone-faced-store` 0.13, `intl-metal-retail-shed` 0.12, `intl-glazed-retail` 0.08, `rhine-ruhr-discounter-market` 0.08
- **commercial_midrise (7):** `rhine-ruhr-raster-office` 0.32, `rhine-ruhr-klinker-kontorhaus` 0.16, `ruhr-dark-clinker-kontorhaus` 0.12, `rhine-ruhr-stone-office` 0.11, `intl-precast-ribbon-office` 0.13, `intl-curtain-wall-office` 0.09, `intl-metal-panel-office` 0.07
- **tower (3):** `intl-curtain-wall-tower` 0.45, `intl-precast-tower` 0.30, `rhine-ruhr-housing-highrise` 0.25
- **industrial_shed (5):** `intl-steel-portal-shed` 0.22, `intl-logistics-box` 0.08, `rhine-ruhr-rendered-hall` 0.24, `ruhr-brick-works` 0.22, `intl-precast-warehouse` 0.24
- **farm_building (6):** `muensterland-brick-hall-farm` 0.30, `rhenish-brick-courtyard-farm` 0.15 (U), `westphalian-fachwerk-hall-house` 0.17, `sauerland-stone-and-slate-farmhouse` 0.15 (L), `sauerland-slate-hung-farmhouse` 0.06, `intl-steel-farm-shed` 0.17

## Changed in the second pass
- **Eight new looks:** half-hipped inter-war house, flat-roofed white house, dark clinker row, recent rendered block, discount market, 1920s dark clinker office, metal-panel office, slate-hung farmhouse. No look was removed; all first-pass ids are kept.
- **Stand-ins replaced:** slate-hung walls now use `tile_hung` (Bergisch house, slate-hung farmhouse); `mansard` on the three-window house and the pre-1919 tenement; `sawtooth` on the brick works; `half_hip` on the inter-war house and the upland stone farmhouse; `green_roof` shares on recent flat roofs; `metal_panel` on the logistics hall and the new office.
- **Dark shares moved out of palettes into looks** (bungalow, both post-war rows, flat-roof row, brick office, upland farmhouse).

## Statistics against judgement
- **No share is a regional statistic.** Every class row for this region is `literature`, confidence `low`; pack confidence is `low`.
- **Follow the survey's wall shares (grouped):** house brick 0.42, render 0.51, slate-hung 0.07 (survey 0.45, 0.42 plus small classes, 0.06); rows brick 0.49, render 0.51; apartments render 0.57, brick 0.31, concrete 0.12. Shop, office and industrial shares follow the national dataNWG facade figures.
- **Judgement:** the split of a material between looks, all colours beyond the survey's (judgement) colour columns, windows, doors, porches, balconies, most sizes, and all tower looks (the survey has no tower row).
- **`no_lidar`** (unchanged): survey roof forms with half-hip split between gable and hip, mansard to hip, sawtooth to shed, barrel to flat or gable.

## Dark variants (all are looks now)
- Detached: dark clinker 0.12 and slate-hung 0.07, so about 0.19 of houses; a real minority, not rare.
- Others: dark clinker row 0.07, 1920s clinker estate 0.12, dark clinker office 0.12, slate-hung farmhouse 0.06.

## Still not expressible
- Two wall materials on one building (brick ground floor under render, clinker band on a bungalow, slate on the weather side only, house and barn of one farm), dormers, bay windows, garages, parapets, a share on `porch`.
- Shutter colour (Bergisch green), a fixed colour for the timber frame, barrel roofs.

## Candidates for sharing
- The twelve `intl-` looks (the first pass's eleven plus `intl-metal-panel-office`).
- Regional looks reusable elsewhere: klinker house, row and block looks in `deu-north` and the Netherlands; `westphalian-fachwerk-hall-house` in `deu-north` and `deu-central-west`; the 1950s block, the grid-front office and the discount market in every German region; `rhine-ruhr-gruenderzeit-block` in `deu-berlin` and `deu-east`; the slate-hung looks in `deu-central-west`.

## For the owner to look at first
1. The dark detached share (0.19 over two looks): judgement, and the highest-impact number in the pack.
2. `rhine-ruhr-discounter-market` and the two recent flat-roofed looks: real types, but their weights have no source at all.
