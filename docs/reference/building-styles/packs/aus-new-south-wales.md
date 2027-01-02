# aus-new-south-wales: style pack report (draft 0.1.0, second pass)

Check: `OK aus-new-south-wales: 42 looks`. Files: `aus-new-south-wales.pack.json`, `aus-new-south-wales.catalogue.json`.

## Looks and weights
- **detached_house (7):** brick-veneer-tile-house 0.44, federation-brick-bungalow 0.12 (L), fibro-cottage 0.12, weatherboard-cottage 0.12, two-storey-brick-project-home 0.10 (L, new), contemporary-render-house 0.07 (L), dark-clad-contemporary-house 0.03 (new)
- **attached_house (6):** brick-townhouse-row 0.40, brick-villa-units 0.28, stucco-terrace-iron-lace 0.13, contemporary-townhouse-render 0.09, brick-semi-detached-pair 0.08 (new), sandstone-terrace 0.02
- **apartment_block (5):** brick-walk-up-tiled 0.36, rendered-balcony-block 0.20, intl-precast-panel-apartment-block 0.20, brick-walk-up-flat-roof 0.18, interwar-dark-brick-flats 0.06 (U)
- **shop_office_lowrise (6):** high-street-brick-shop 0.29, high-street-rendered-shop 0.28, intl-tilt-slab-retail 0.17, intl-metal-clad-retail-shed 0.12, block-shop-or-office 0.10, corner-pub-veranda-hotel 0.04 (L, new)
- **commercial_midrise (5):** intl-curtain-wall-office 0.35, intl-precast-ribbon-office 0.30, rendered-concrete-office 0.15, brick-office-block 0.15, sydney-sandstone-building 0.05
- **tower (3):** intl-curtain-wall-tower 0.45, apartment-tower-balconies 0.30, intl-precast-office-tower 0.25
- **industrial_shed (5):** intl-steel-portal-shed 0.45, intl-tilt-slab-warehouse 0.30, brick-sawtooth-factory 0.13 (sawtooth), block-workshop 0.08, fibro-factory-shed 0.04
- **farm_building (5):** corrugated-machinery-shed 0.34, weatherboard-homestead 0.20 (L), corrugated-shearing-shed 0.16, fibro-farm-cottage 0.16, brick-farmhouse 0.14

## What changed in the second pass
- Four new looks (marked above). Every existing id is kept, and the survey's class totals are unchanged: detached brick 0.66, fibro 0.12, weatherboard 0.12, render and metal 0.10; attached brick 0.76; shop brick 0.33.
- **No separate Canberra government house.** Detached houses had five looks, so only two of the three I promised fit under the cap of 7. I left this one out because it is single-storey unpainted brick veneer under tile, which `brick-veneer-tile-house` already draws; its catalogue entry says so.
- `brick-sawtooth-factory` now has `roof_form: sawtooth` (25°). Terraces and townhouses are drawn as one house of a row (5 or 6 m wide); the semi-detached pair as the pair; villa units stay a whole row (7 m units under one roof).
- No new material was needed: `clay_pantile` now covers interlocking Marseille tile, so that stand-in note is gone.

## Statistics and judgement
- **Statistics (with adjustment):** the detached wall totals (national 1999 survey; fibro 11% in NSW and brick veneer 74% in the ACT in 2008); brick and tile as the norm for attached houses and flats; tile as the majority house roof and metal as the commonest new roof. The detached roof mix is within 0.01 of the survey row (concrete tile 0.38, metal 0.32, clay 0.26, slate 0.02, fibre cement 0.02).
- **Judgement:** the split of each material between looks, era-based weights, every non-residential weight, all colours, windows, sizes, porches, balconies, and the `no_lidar` storey shares (`complex` counted as hip, `sawtooth` as shed, `barrel` as gable).

## Dark variants
- Dark houses are uncommon here (the stock is red, brown and cream brick and pale paint). `dark-clad-contemporary-house` 0.03: post-2010 charcoal or black render and cladding. The weight is my estimate; no survey source counts dark houses. The dark share is gone from `contemporary-render-house`.
- `interwar-dark-brick-flats` 0.06 (dark liver brick); a 35% dark palette share in `contemporary-townhouse-render` (about 3% of attached houses), too rare for a look of its own.

## Not expressible
- Two wall materials on one building (brick with a rendered front, roughcast gables over brick), dormers, garages, parapets in front of the shops' and terraces' roofs, hip-and-gable roofs, cast-iron lace, buildings on stumps.
- Corrugated asbestos-cement walling is drawn as flat `fibre_cement_sheet`. Stone houses (0.01) are folded into the weatherboard weight.

## Candidates for sharing
- The eight `intl-` looks (curtain-wall office and tower, precast office, tower and apartment block, tilt-slab retail and warehouse, steel portal shed, metal-clad retail shed).
- Other Australian regions, with new weights: `brick-veneer-tile-house`, `two-storey-brick-project-home`, `fibro-cottage`, `brick-walk-up-tiled`, the high-street shops, `corner-pub-veranda-hotel`, the farm sheds and homestead. `stucco-terrace-iron-lace`: Victoria, South Australia. The brick-and-tile house and farm sheds are close to New Zealand's.

## Look at first
1. `dark-clad-contemporary-house` at 0.03 and `two-storey-brick-project-home` at 0.10: both weights are estimates.
2. Whether Canberra needs its own house look after all (it would replace or squeeze another).
3. High-street shops drawn as one 6 m shop with a 3 m footpath canopy; the pub's veranda on both street fronts.
