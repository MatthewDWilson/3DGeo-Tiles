# bra-southeast style pack 0.1.0: report

Check: `OK bra-southeast: 42 looks` (second pass). Pack confidence is set to `low`: nothing is measured from a product.

## Looks and weights
- **detached_house:** casa-terrea-telha 0.34, casa-platibanda-fibrocimento 0.20, casa-laje 0.18 (L), sobrado-telha 0.18 (L), casa-bloco-aparente 0.07, casa-contemporanea-escura 0.03.
- **attached_house:** autoconstrucao-laje 0.30, casa-geminada-telha 0.23, autoconstrucao-bloco-aparente 0.22, sobrado-geminado-fibrocimento 0.20, vila-operaria 0.05.
- **apartment_block:** predio-popular 0.30, predio-antigo-rebocado 0.22, predio-autoconstruido 0.20, predio-concreto-varanda 0.16, predio-pastilha 0.12.
- **shop_office_lowrise:** sobrado-comercial 0.42, loja-terrea 0.32, loja-pastilha 0.08, intl-metal-clad-retail-box 0.08, comercio-bloco-aparente 0.07, intl-glazed-showroom 0.03.
- **commercial_midrise:** edificio-comercial-rebocado 0.35, intl-curtain-wall-office 0.28, intl-precast-ribbon-office 0.20, edificio-pastilha-comercial 0.10, edificio-granito 0.07.
- **tower:** torre-residencial-varanda 0.50, torre-pastilha 0.15, intl-curtain-wall-tower 0.15, intl-precast-office-tower 0.12, torre-residencial-vidro 0.08.
- **industrial_shed:** galpao-bloco 0.30, galpao-rebocado 0.30, intl-steel-portal-shed 0.20, galpao-tijolo 0.10, intl-tilt-slab-warehouse 0.10.
- **farm_building:** casa-de-fazenda 0.30 (L), casa-de-colono 0.28, galpao-rural-telha 0.17, intl-sheet-farm-shed 0.13, casa-rural-tijolo 0.12.

## What rests on what
- **Statistics (PNAD 2025, all dwellings in SP, RJ, MG, ES):** rendered 0.93 against bare block 0.07 for detached houses; the slab-only roof share (about 0.20 of houses). Pack roof totals for detached houses come to clay 0.43, fibre cement 0.22, slab 0.21, concrete tile 0.07, metal 0.07, against the survey's 0.45, 0.25, 0.20, 0.05, 0.05.
- **Literature:** storeys (GEM model; 2010 favela survey: 45% two-storey, 76% wall to wall, 26% of São Paulo favela masonry unrendered), the 5 m front, clay tile at 17-24 degrees, shops at 43% one-storey and 45% two-storey, industrial buildings small and mostly masonry.
- **Judgement:** the clay, fibre-cement and metal split; roof forms; every colour (the survey's colour columns are themselves read from photographs); windows, doors, porches, balconies, eaves; every weight in the shop, office, tower, industrial and farm classes; all of `no_lidar` beyond the storey figures above. The survey gives no wall colours for shops, offices and industry. Shops reuse the house colours, offices the apartment colours; industrial colours are mine.

## Dark variants
- Dark houses are rare in the region and the survey's palette has no dark wall colour. I kept one low-weight dark look, `casa-contemporanea-escura` (0.03, charcoal render, recent architect-designed houses); the 0.03 is a guess. No dark look in `attached_house`. `torre-residencial-vidro` has a 0.25 dark-grey share in its palette, and the curtain-wall looks a 0.15 dark-glass share.

## Changed in the second pass
- `casa-laje-platibanda` is replaced by `casa-laje` (bare slab, flat, L plan) and `casa-platibanda-fibrocimento` (sheet roof, single pitch). `intl-glazed-showroom` added to shops (the survey's glass row, 0.03). Bare-block looks now use `hollow_clay_block` (3 looks); pastilha looks use `ceramic_tile` (4 looks); `galpao-tijolo` has a `sawtooth` roof. Every `attached_house` look is one house of a row, 5 to 5.5 m wide.
- Five classes stay at 5 looks: the survey names no further types there, and more would be padding.

## What the library or schema still cannot express
- Parapets (platibanda) in front of pitched roofs; two wall materials on one building (rendered front, bare block sides); a share on `porch`; garages.
- Barrel-vault shed roofs (0.15 of industrial roofs, drawn as gables); complex house roofs (0.06, folded into hip in `no_lidar`).
- Window grilles, front walls and gates, rooftop water tanks, outside stairs, sun-breakers (brises), perforated block (cobogó), buildings on columns (pilotis), stepped hillside buildings, H-plan social-housing blocks. Storey counts differ by look within a class (favela houses 2-4), and `no_lidar` is per class only.

## Candidates for sharing
- The seven `intl-` looks: metal-clad retail box, curtain-wall office and tower, precast ribbon office and office tower, steel portal shed, tilt-slab warehouse, sheet farm shed.
- All of the other five Brazilian regions could reuse `casa-laje`, `casa-platibanda-fibrocimento`, `autoconstrucao-laje`, `autoconstrucao-bloco-aparente`, `sobrado-comercial`, `loja-terrea`, `predio-popular` and `torre-residencial-varanda` with new weights.
- Beyond Brazil: the self-built block-and-slab looks suit Mexico, Colombia, Peru and much of Latin America; `casa-terrea-telha` and `casa-de-fazenda` suit Portugal with different colours.

## Look at first
1. `casa-laje` (0.18), `autoconstrucao-laje` (0.30) and `autoconstrucao-bloco-aparente` (0.22): they carry the region's character.
2. Storeys in `no_lidar`: detached 1 storey 0.50 and 2 storeys 0.44; row houses 2 storeys 0.50. Brazil is the main no-LiDAR case, and these come from a model, not a count.
3. The tower weights (0.73 residential) and every shop and office colour: judgement only.
