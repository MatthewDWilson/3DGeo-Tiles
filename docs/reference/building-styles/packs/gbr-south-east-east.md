# gbr-south-east-east: style pack report (0.1.0, draft, second pass)
Check: `OK gbr-south-east-east: 45 looks`. Files: `gbr-south-east-east.pack.json`, `.catalogue.json`, this report.
## Looks and weights
- **detached_house (7):** estate-red-brick-house 0.30; interwar-bay-semi 0.22 (L, drawn as the pair); colourwash-render-house 0.22 (L); brick-bungalow 0.11; tile-hung-house 0.08; weatherboard-cottage 0.04; flint-cottage 0.03.
- **attached_house (7, each one house of a row):** victorian-red-brick-terrace 0.30; post-war-brick-terrace 0.26; stock-and-gault-brick-terrace 0.20; stucco-seaside-terrace 0.17; tile-hung-cottage-row 0.03; weatherboard-cottage-row 0.02; flint-cottage-row 0.02.
- **apartment_block (5):** brick-walk-up-flats 0.38; new-brick-apartment-block 0.30 (L); stucco-mansion-flats 0.12; intl-precast-slab-block 0.12; intl-rainscreen-apartment-block 0.08.
- **shop_office_lowrise (6):** victorian-brick-shop-parade 0.30; flat-roofed-brick-parade 0.25; rendered-market-town-shop 0.22; intl-retail-shed 0.17; timber-framed-high-street 0.03; tile-hung-high-street-shop 0.03.
- **commercial_midrise (5):** brick-business-park-office 0.42; intl-curtain-wall-office 0.22; intl-precast-office 0.15; stone-faced-town-office 0.11 (mansard); intl-metal-panel-office 0.10.
- **tower (4):** intl-concrete-tower-block 0.40; brick-clad-residential-tower 0.30; intl-curtain-wall-tower 0.20; intl-rainscreen-tower 0.10.
- **industrial_shed (6):** intl-steel-portal-shed 0.40; brick-factory 0.25; intl-dark-clad-distribution-shed 0.15; north-light-brick-works 0.08 (sawtooth); intl-block-workshop 0.08; intl-tilt-slab-warehouse 0.04.
- **farm_building (5):** intl-steel-farm-shed 0.32; black-weatherboard-barn 0.28 (T, half-hip); brick-pantile-farm-range 0.25 (L); flint-and-brick-barn 0.08; rendered-timber-farmhouse 0.07 (L).
## Changed in the second pass
- **New looks (6):** brick-bungalow, flint-cottage, tile-hung-cottage-row, flint-cottage-row, tile-hung-high-street-shop, north-light-brick-works. No look id was dropped or renamed.
- **Materials:** `tile_hung`, `flint`, `plain_clay_tile`, `thatch` and `metal_panel` replace every stand-in. `clay_pantile` stays only as the Norfolk and east-coast share.
- **Roof forms:** `half_hip` on the black barn, `sawtooth` on the north-light works, `mansard` on the stone-faced office.
- **Rows:** the four terrace descriptions now begin "One house of a row".
## Statistics or judgement
- **Statistics:** only the dwelling-type mix, "brick is the main wall" and bungalows as 9% of UK dwellings. None sets a weight directly.
- **Survey shares, themselves the compiler's judgement from literature and photographs:** every wall-material share; look weights add up to them exactly per class (houses: brick 0.63, render 0.22, tile-hung + timber frame 0.08, weatherboard 0.04, stone 0.03). Roof materials, colours, eaves, roof forms and pitch ranges likewise.
- **My judgement:** the split of brick between eras and the bungalow's 0.11; windows, doors, porches, balconies, sizes; pink and ochre washes; flint greys; dark brick on recent flats; every tower look; storey shares in `no_lidar`. Confidence is `low`: no UK site, nothing measured.
## Dark variants
- Dark houses are rare here (about 2%). Black tarred weatherboard is the only real type. It is half the palette of `weatherboard-cottage` (0.04) and not a look of its own, because the class is full at seven with the flint cottage and the bungalow that were asked for.
- `weatherboard-cottage-row`: black and grey are half its palette, about 1% of terraces.
- Dark looks in their own right: `black-weatherboard-barn` (0.28 of farm buildings, the region's common dark building) and `intl-dark-clad-distribution-shed` (0.15).
- Dark brick is 0.20 of the palette on recent flats and the brick tower; charcoal panels 0.25 to 0.30 on rainscreen looks.
## Still not expressible
- Two wall materials on one building: brick below with tile-hanging or render above (the commonest local pattern; `tile-hung-house` is drawn tile-hung all over), flint with brick dressings, brick base under metal sheds.
- Bay windows (the inter-war semi's is a shallow L wing), dormers, garages, parapets in front of pitched roofs, jetties, a share on `porch`.
- Mathematical tiles and pebbledash have no material; `thatch` has no generator yet (gravel texture).
## Candidates for sharing
- All 13 `intl-` looks. `intl-concrete-tower-block` and `intl-precast-slab-block` fit IRL, FRA and eastern Europe.
- Regional: the Victorian terraces, `interwar-bay-semi`, `estate-red-brick-house`, `brick-bungalow`, `post-war-brick-terrace` and `north-light-brick-works` for the other English packs (recoloured) and IRL; `stock-and-gault-brick-terrace` for gbr-london; `stucco-seaside-terrace` for gbr-south-west; `flint-cottage` for northern FRA; `brick-pantile-farm-range` for NLD and DNK.
## Look at first
1. Whether black weatherboard houses should displace one of the seven house looks to stand alone (I would give up nothing; 2% is too little).
2. `stone-faced-town-office` now has a mansard to carry the survey's 5%; most of the type really has a hip behind a parapet.
3. `brick-bungalow` at 0.11 is my figure; the coast has more, inland less.
4. West Oxfordshire limestone villages are in this region but not in this pack.
