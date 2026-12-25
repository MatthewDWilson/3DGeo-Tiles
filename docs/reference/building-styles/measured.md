# Measured building statistics from our own sites

Per site and archetype (ADR 0075): counts, heights, footprints, roof forms and roof colours, read from built products by `scripts/catalogue/building_style_stats.py`. This is the strongest evidence the survey has, and it has limits:

- **Roof forms are roofer plane counts.** "Complex" (three or more plane groups) takes in ordinary hip-and-gable houses, so the shares cannot be read as roof types.
- **Roof colours are orthophoto colours** with the style's roof tone approximately undone: sunlit, seen from above. They read paler than a roof looks from the street.
- **Products differ in age.** The Christchurch product (0.21.0) predates a colour fix and its palette has a green cast. Auckland's product records no archetypes.
- Sites built from official 3D buildings (Zurich, most of Luxembourg) have no roofer roof forms.

### Kaiapoi

Product `6533ca03fe0c6691`, style `default@1.16.0`, 4,642 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 4,642 | 100.0% | 2.8 / 4.4 / 6.1 | 2.7 | 24 / 127 / 266 | flat 14%; stepped flat 2%; shed 3%; gable 22%; hip 17%; pyramid 3%; complex 39% | white or light grey 55%; mid grey 30%; red, terracotta or orange 7%; blue or blue-grey 5%; dark grey or black 2%; green 1%; tan or cream 1% |
| apartment_block | 32 | 0.7% | 5.0 / 6.7 / 12.3 | 3.2 | 452 / 529 / 1266 | stepped flat 3%; gable 7%; hip 3%; complex 87% | white or light grey 75%; mid grey 16%; blue or blue-grey 6%; dark grey or black 3% |
| attached_house | 87 | 1.9% | 2.8 / 3.6 / 5.8 | 2.5 | 44 / 76 / 192 | flat 13%; stepped flat 6%; gable 35%; hip 24%; pyramid 6%; complex 16% | white or light grey 71%; mid grey 17%; red, terracotta or orange 5%; dark grey or black 3%; blue or blue-grey 2%; tan or cream 1% |
| civic | 66 | 1.4% | 3.5 / 5.4 / 8.2 | 3.2 | 57 / 221 / 851 | flat 8%; stepped flat 2%; shed 5%; gable 27%; hip 21%; pyramid 8%; complex 29% | white or light grey 52%; mid grey 26%; blue or blue-grey 14%; tan or cream 6%; red, terracotta or orange 2% |
| commercial_midrise | 1 | 0.0% | – | – | – | – | – |
| detached_house | 3,415 | 73.6% | 3.2 / 4.7 / 6.1 | 2.7 | 54 / 146 / 264 | flat 5%; stepped flat 2%; shed 1%; gable 22%; hip 20%; pyramid 3%; complex 48% | white or light grey 50%; mid grey 34%; red, terracotta or orange 8%; blue or blue-grey 5%; dark grey or black 2%; green 1%; tan or cream 1% |
| farm_building | 16 | 0.3% | – | – | – | – | – |
| industrial_shed | 108 | 2.3% | 3.1 / 5.1 / 7.6 | 3.2 | 67 / 204 / 762 | flat 22%; stepped flat 9%; shed 3%; gable 23%; hip 14%; pyramid 7%; complex 21% | white or light grey 81%; red, terracotta or orange 8%; mid grey 6%; blue or blue-grey 6% |
| outbuilding | 860 | 18.5% | 2.2 / 2.8 / 3.5 | 2.3 | 12 / 24 / 37 | flat 56%; stepped flat 2%; shed 14%; gable 24%; hip 2%; pyramid 2% | white or light grey 67%; mid grey 18%; red, terracotta or orange 5%; dark grey or black 4%; blue or blue-grey 3%; green 2%; tan or cream 2% |
| shop_office_lowrise | 45 | 1.0% | 3.8 / 5.7 / 9.3 | 3.4 | 106 / 300 / 1136 | flat 7%; stepped flat 14%; shed 2%; gable 7%; hip 14%; pyramid 11%; complex 46% | white or light grey 82%; red, terracotta or orange 7%; blue or blue-grey 7%; mid grey 2%; dark grey or black 2% |
| unknown | 12 | 0.3% | – | – | – | – | – |

Roof palette, all buildings (tone undone): `#9f9d9c` 24%, `#828586` 20%, `#ebecec` 18%, `#b7b5b3` 18%, `#d3d4d3` 14%, `#575e64` 6%.

## Christchurch

Product `0cc9c07b02eba384`, style `canterbury@0.14.0`, 22,209 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 22,209 | 100.0% | 2.8 / 5.5 / 8.6 | 2.9 | 26 / 130 / 405 | flat 10%; stepped flat 1%; shed 2%; gable 15%; hip 14%; pyramid 4%; complex 53% | white or light grey 30%; dark grey or black 23%; mid grey 20%; green 11%; tan or cream 8%; red, terracotta or orange 4%; blue or blue-grey 4%; brown 0% |
| apartment_block | 748 | 3.4% | 4.8 / 7.7 / 14.6 | 3.4 | 261 / 526 / 1057 | flat 1%; stepped flat 1%; shed 0%; gable 1%; hip 1%; pyramid 2%; complex 93% | white or light grey 34%; dark grey or black 23%; mid grey 22%; green 9%; tan or cream 7%; red, terracotta or orange 2%; blue or blue-grey 2%; brown 0% |
| attached_house | 1,530 | 6.9% | 3.7 / 5.9 / 8.1 | 3.0 | 42 / 82 / 233 | flat 4%; stepped flat 2%; shed 2%; gable 20%; hip 22%; pyramid 6%; complex 44% | white or light grey 29%; dark grey or black 29%; mid grey 21%; green 8%; tan or cream 7%; red, terracotta or orange 3%; blue or blue-grey 3% |
| civic | 475 | 2.1% | 3.5 / 6.9 / 15.7 | 3.4 | 63 / 328 / 1500 | flat 4%; stepped flat 2%; shed 2%; gable 14%; hip 11%; pyramid 5%; complex 62% | white or light grey 27%; mid grey 24%; dark grey or black 22%; green 12%; tan or cream 6%; red, terracotta or orange 4%; blue or blue-grey 4%; brown 0% |
| commercial_midrise | 98 | 0.4% | 13.3 / 19.5 / 29.3 | 11.8 | 254 / 722 / 2173 | stepped flat 1%; pyramid 1%; complex 98% | white or light grey 62%; mid grey 19%; dark grey or black 15%; tan or cream 3%; green 1% |
| detached_house | 13,072 | 58.9% | 3.4 / 5.7 / 8.2 | 2.9 | 54 / 141 / 293 | flat 5%; stepped flat 1%; shed 1%; gable 12%; hip 17%; pyramid 4%; complex 60% | dark grey or black 28%; white or light grey 22%; mid grey 21%; green 12%; tan or cream 8%; blue or blue-grey 4%; red, terracotta or orange 4%; brown 0% |
| farm_building | 14 | 0.1% | – | – | – | – | – |
| industrial_shed | 1,106 | 5.0% | 4.5 / 6.5 / 9.1 | 4.1 | 95 / 360 / 1043 | flat 3%; stepped flat 1%; shed 1%; gable 7%; hip 9%; pyramid 7%; complex 73% | white or light grey 75%; mid grey 12%; dark grey or black 4%; tan or cream 4%; red, terracotta or orange 2%; green 2%; blue or blue-grey 0%; brown 0% |
| outbuilding | 3,753 | 16.9% | 2.4 / 2.9 / 4.1 | 2.4 | 13 / 26 / 39 | flat 44%; stepped flat 1%; shed 8%; gable 33%; hip 8%; pyramid 4%; complex 2% | white or light grey 34%; mid grey 22%; green 14%; dark grey or black 13%; tan or cream 8%; red, terracotta or orange 6%; blue or blue-grey 3%; brown 0% |
| shop_office_lowrise | 1,383 | 6.2% | 4.2 / 6.8 / 10.5 | 4.0 | 80 / 311 / 1043 | flat 4%; stepped flat 2%; shed 0%; gable 7%; hip 5%; pyramid 8%; complex 73% | white or light grey 69%; mid grey 13%; dark grey or black 10%; tan or cream 4%; green 2%; red, terracotta or orange 1%; blue or blue-grey 1% |
| tower | 6 | 0.0% | – | – | – | – | – |
| unknown | 24 | 0.1% | – | – | – | – | – |

Roof palette, all buildings (tone undone): `#5e685b` 26%, `#a8b0a7` 20%, `#7d887c` 16%, `#c7cdc7` 16%, `#40493f` 16%, `#956f54` 6%.

## Auckland

Product `75ca34d073dd1a27`, style `default@1.16.0`, 52,485 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 52,485 | 100.0% | 3.2 / 7.0 / 11.0 | 3.8 | 26 / 146 / 316 | flat 7%; stepped flat 2%; shed 2%; gable 9%; hip 10%; pyramid 4%; complex 67% | mid grey 41%; white or light grey 33%; red, terracotta or orange 9%; dark grey or black 9%; blue or blue-grey 5%; tan or cream 2%; green 2%; other 0% |
| not recorded | 52,485 | 100.0% | 3.2 / 7.0 / 11.0 | 3.8 | 26 / 146 / 316 | flat 7%; stepped flat 2%; shed 2%; gable 9%; hip 10%; pyramid 4%; complex 67% | mid grey 41%; white or light grey 33%; red, terracotta or orange 9%; dark grey or black 9%; blue or blue-grey 5%; tan or cream 2%; green 2%; other 0% |

Roof palette, all buildings (tone undone): `#8a8a88` 24%, `#6e7271` 23%, `#cbcbc8` 14%, `#ecebe9` 14%, `#afa59d` 14%, `#4c5558` 11%.

## Porirua

Product `c44ed4736bdc0bf6`, style `default@1.16.0`, 2,091 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 2,091 | 100.0% | 2.8 / 5.5 / 8.0 | 3.5 | 22 / 130 / 509 | flat 15%; stepped flat 2%; shed 2%; gable 14%; hip 13%; pyramid 5%; complex 50% | mid grey 43%; white or light grey 42%; red, terracotta or orange 6%; dark grey or black 6%; tan or cream 2%; green 1%; blue or blue-grey 1% |
| apartment_block | 23 | 1.1% | – | – | – | – | – |
| attached_house | 77 | 3.7% | 3.7 / 6.2 / 7.7 | 3.6 | 61 / 109 / 210 | flat 8%; gable 25%; hip 20%; pyramid 12%; complex 36% | white or light grey 45%; mid grey 42%; red, terracotta or orange 7%; dark grey or black 4%; tan or cream 3% |
| civic | 136 | 6.5% | 3.6 / 5.4 / 9.2 | 3.4 | 65 / 359 / 1201 | flat 6%; stepped flat 3%; shed 3%; gable 8%; hip 10%; pyramid 5%; complex 65% | white or light grey 55%; mid grey 23%; red, terracotta or orange 13%; dark grey or black 5%; tan or cream 2%; blue or blue-grey 2%; green 1% |
| commercial_midrise | 6 | 0.3% | – | – | – | – | – |
| detached_house | 1,066 | 51.0% | 4.2 / 6.0 / 7.7 | 3.8 | 87 / 139 / 269 | flat 3%; stepped flat 2%; gable 12%; hip 19%; pyramid 4%; complex 61% | mid grey 59%; white or light grey 24%; dark grey or black 8%; red, terracotta or orange 6%; tan or cream 1%; green 1%; blue or blue-grey 1% |
| industrial_shed | 147 | 7.0% | 3.7 / 6.7 / 9.8 | 4.6 | 67 / 381 / 2642 | flat 9%; stepped flat 4%; shed 1%; gable 17%; hip 12%; pyramid 7%; complex 51% | white or light grey 73%; mid grey 17%; red, terracotta or orange 6%; tan or cream 3%; dark grey or black 1% |
| outbuilding | 399 | 19.1% | 2.3 / 3.0 / 3.9 | 2.8 | 7 / 22 / 40 | flat 62%; stepped flat 2%; shed 6%; gable 20%; hip 4%; pyramid 5%; complex 1% | white or light grey 64%; mid grey 18%; red, terracotta or orange 7%; dark grey or black 4%; tan or cream 2%; blue or blue-grey 2%; green 2% |
| shop_office_lowrise | 233 | 11.1% | 3.1 / 6.2 / 8.8 | 4.1 | 55 / 192 / 1676 | flat 12%; stepped flat 4%; shed 1%; gable 7%; hip 3%; pyramid 6%; complex 68% | white or light grey 59%; mid grey 37%; red, terracotta or orange 2%; dark grey or black 1%; tan or cream 0%; blue or blue-grey 0% |
| unknown | 4 | 0.2% | – | – | – | – | – |

Roof palette, all buildings (tone undone): `#797976` 22%, `#96928d` 20%, `#d1d1cf` 17%, `#f1f1f0` 15%, `#b2ada5` 13%, `#5a5f61` 13%.

## Northland rural

Product `31e24bd99c770c8d`, style `default@1.16.0`, 309 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 309 | 100.0% | 2.9 / 4.4 / 6.4 | 3.4 | 24 / 80 / 184 | flat 17%; stepped flat 4%; shed 11%; gable 34%; hip 18%; pyramid 6%; complex 9% | white or light grey 38%; green 18%; blue or blue-grey 16%; mid grey 13%; red, terracotta or orange 6%; tan or cream 5%; dark grey or black 3% |
| farm_building | 86 | 27.8% | 3.3 / 4.8 / 6.4 | 3.9 | 43 / 81 / 205 | flat 14%; stepped flat 5%; shed 12%; gable 35%; hip 11%; pyramid 10%; complex 14% | white or light grey 33%; blue or blue-grey 22%; mid grey 17%; green 14%; red, terracotta or orange 7%; dark grey or black 4%; tan or cream 4% |
| outbuilding | 52 | 16.8% | 2.3 / 3.2 / 4.1 | 2.9 | 14 / 24 / 37 | – | green 31%; white or light grey 27%; blue or blue-grey 15%; mid grey 14%; tan or cream 8%; red, terracotta or orange 4%; dark grey or black 2% |
| unknown | 171 | 55.3% | 3.3 / 4.5 / 6.6 | 3.3 | 46 / 94 / 184 | flat 16%; stepped flat 4%; shed 10%; gable 34%; hip 24%; pyramid 5%; complex 7% | white or light grey 44%; green 17%; blue or blue-grey 14%; mid grey 11%; red, terracotta or orange 6%; tan or cream 5%; dark grey or black 4% |

Roof palette, all buildings (tone undone): `#c0c7bf` 23%, `#8d8e7b` 22%, `#a4ada4` 18%, `#5f7267` 17%, `#2d4045` 13%, `#e0e7e1` 6%.

## Franz Josef

Product `00fbadab9a2341eb`, style `default@1.16.0`, 671 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 671 | 100.0% | 3.0 / 4.4 / 7.2 | 3.0 | 24 / 93 / 291 | flat 14%; stepped flat 3%; shed 7%; gable 32%; hip 19%; pyramid 5%; complex 21% | white or light grey 36%; mid grey 33%; red, terracotta or orange 14%; tan or cream 10%; dark grey or black 3%; blue or blue-grey 2%; green 2% |
| civic | 11 | 1.6% | – | – | – | – | – |
| detached_house | 57 | 8.5% | 4.1 / 5.2 / 7.3 | 2.9 | 74 / 133 / 265 | stepped flat 2%; gable 30%; hip 33%; pyramid 4%; complex 32% | mid grey 51%; white or light grey 28%; tan or cream 10%; red, terracotta or orange 9%; dark grey or black 2% |
| farm_building | 140 | 20.9% | 3.4 / 4.5 / 6.3 | 3.1 | 52 / 128 / 279 | flat 13%; stepped flat 4%; shed 8%; gable 28%; hip 21%; pyramid 8%; complex 19% | white or light grey 34%; mid grey 29%; red, terracotta or orange 25%; tan or cream 8%; green 3%; dark grey or black 1% |
| industrial_shed | 6 | 0.9% | – | – | – | – | – |
| outbuilding | 149 | 22.2% | 2.4 / 3.4 / 4.8 | 2.6 | 15 / 25 / 50 | flat 36%; stepped flat 2%; shed 15%; gable 30%; hip 11%; pyramid 5%; complex 2% | white or light grey 40%; mid grey 18%; red, terracotta or orange 18%; tan or cream 15%; blue or blue-grey 5%; dark grey or black 3%; green 1% |
| shop_office_lowrise | 58 | 8.6% | 4.2 / 6.6 / 8.7 | 3.2 | 99 / 247 / 854 | shed 7%; gable 10%; hip 22%; pyramid 3%; complex 57% | mid grey 52%; red, terracotta or orange 19%; white or light grey 16%; blue or blue-grey 10%; tan or cream 3% |
| unknown | 250 | 37.3% | 3.5 / 4.5 / 7.0 | 3.0 | 42 / 83 / 252 | flat 10%; stepped flat 4%; shed 3%; gable 39%; hip 20%; pyramid 4%; complex 20% | white or light grey 40%; mid grey 36%; tan or cream 10%; red, terracotta or orange 6%; dark grey or black 4%; green 2%; blue or blue-grey 0% |

Roof palette, all buildings (tone undone): `#a19283` 25%, `#b3afa3` 20%, `#d5d2c8` 20%, `#817b6e` 19%, `#f1efea` 9%, `#5d605c` 7%.

## Tucson

Product `209ed93033bff071`, style `default@1.16.0`, 3,976 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 3,976 | 100.0% | 3.1 / 5.3 / 9.8 | 3.1 | 36 / 157 / 466 | flat 8%; stepped flat 3%; shed 2%; gable 8%; hip 8%; pyramid 8%; complex 63% | white or light grey 56%; tan or cream 15%; mid grey 12%; dark grey or black 6%; blue or blue-grey 4%; red, terracotta or orange 4%; green 3%; brown 0% |
| not recorded | 3,976 | 100.0% | 3.1 / 5.3 / 9.8 | 3.1 | 36 / 157 / 466 | flat 8%; stepped flat 3%; shed 2%; gable 8%; hip 8%; pyramid 8%; complex 63% | white or light grey 56%; tan or cream 15%; mid grey 12%; dark grey or black 6%; blue or blue-grey 4%; red, terracotta or orange 4%; green 3%; brown 0% |

Roof palette, all buildings (tone undone): `#e8e8e4` 29%, `#adb4b6` 18%, `#7e7561` 17%, `#98968d` 14%, `#cececc` 12%, `#4d5443` 11%.

## Catalina Foothills

Product `f3cc47b1e699914f`, style `default@1.16.0`, 1,966 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 1,966 | 100.0% | 3.6 / 6.2 / 9.2 | 3.6 | 122 / 291 / 578 | flat 3%; stepped flat 1%; shed 0%; gable 3%; hip 3%; pyramid 4%; complex 85% | white or light grey 46%; red, terracotta or orange 34%; tan or cream 16%; mid grey 2%; blue or blue-grey 1%; dark grey or black 0%; green 0%; brown 0% |
| not recorded | 1,966 | 100.0% | 3.6 / 6.2 / 9.2 | 3.6 | 122 / 291 / 578 | flat 3%; stepped flat 1%; shed 0%; gable 3%; hip 3%; pyramid 4%; complex 85% | white or light grey 46%; red, terracotta or orange 34%; tan or cream 16%; mid grey 2%; blue or blue-grey 1%; dark grey or black 0%; green 0%; brown 0% |

Roof palette, all buildings (tone undone): `#e9e8e8` 26%, `#ae8e77` 24%, `#ddd7d0` 18%, `#ac7858` 16%, `#bfb3ad` 8%, `#7e7159` 8%.

## Burlington

Product `9d5ec7e2ee4964d4`, style `eastern-ontario@0.1.0`, 1,424 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 1,424 | 100.0% | 4.0 / 6.4 / 10.6 | 3.3 | 50 / 117 / 220 | flat 2%; stepped flat 0%; shed 2%; gable 15%; hip 26%; pyramid 2%; complex 53% | mid grey 55%; white or light grey 15%; green 12%; dark grey or black 10%; tan or cream 8%; red, terracotta or orange 0%; blue or blue-grey 0% |
| apartment_block | 42 | 2.9% | 8.1 / 14.5 / 21.5 | 3.7 | 27 / 84 / 1145 | hip 3%; pyramid 3%; complex 94% | green 40%; mid grey 25%; dark grey or black 25%; white or light grey 8%; tan or cream 2% |
| attached_house | 10 | 0.7% | – | – | – | – | – |
| civic | 8 | 0.6% | – | – | – | – | – |
| detached_house | 1,260 | 88.5% | 4.2 / 6.5 / 9.8 | 3.3 | 68 / 122 / 215 | flat 2%; stepped flat 0%; shed 1%; gable 12%; hip 28%; pyramid 2%; complex 54% | mid grey 58%; white or light grey 14%; green 11%; dark grey or black 9%; tan or cream 8%; red, terracotta or orange 0%; blue or blue-grey 0% |
| farm_building | 1 | 0.1% | – | – | – | – | – |
| outbuilding | 84 | 5.9% | 3.3 / 3.9 / 4.5 | 2.8 | 16 / 29 / 38 | flat 4%; shed 18%; gable 64%; hip 13%; pyramid 1% | mid grey 45%; dark grey or black 19%; green 17%; white or light grey 16%; tan or cream 2%; blue or blue-grey 1% |
| shop_office_lowrise | 15 | 1.1% | – | – | – | – | – |
| unknown | 4 | 0.3% | – | – | – | – | – |

Roof palette, all buildings (tone undone): `#8e9284` 26%, `#787d6e` 25%, `#5e6b5a` 20%, `#a7aaa0` 14%, `#415243` 10%, `#c8cbc3` 5%.

## Ottawa Rockcliffe

Product `6767c155cc580006`, style `eastern-ontario@0.1.0`, 2,628 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 2,628 | 100.0% | 5.4 / 8.6 / 11.8 | 4.4 | 59 / 118 / 291 | flat 5%; stepped flat 3%; shed 0%; gable 10%; hip 13%; pyramid 8%; complex 61% | dark grey or black 42%; mid grey 22%; red, terracotta or orange 16%; tan or cream 9%; white or light grey 7%; green 2%; brown 1%; blue or blue-grey 0% |
| apartment_block | 263 | 10.0% | 10.4 / 12.1 / 14.8 | 6.6 | 63 / 160 / 634 | flat 1%; stepped flat 5%; shed 0%; gable 1%; hip 13%; pyramid 4%; complex 75% | dark grey or black 39%; mid grey 25%; tan or cream 13%; red, terracotta or orange 12%; white or light grey 7%; green 2%; brown 1% |
| attached_house | 552 | 21.0% | 7.1 / 9.0 / 11.4 | 6.3 | 59 / 86 / 134 | flat 8%; stepped flat 5%; shed 0%; gable 12%; hip 13%; pyramid 16%; complex 44% | dark grey or black 36%; mid grey 19%; red, terracotta or orange 19%; white or light grey 14%; tan or cream 9%; green 2%; brown 1% |
| civic | 39 | 1.5% | 4.1 / 9.6 / 17.8 | 4.8 | 74 / 536 / 3035 | flat 14%; stepped flat 3%; gable 3%; hip 8%; pyramid 3%; complex 70% | red, terracotta or orange 51%; mid grey 26%; dark grey or black 10%; tan or cream 8%; white or light grey 3%; blue or blue-grey 3% |
| commercial_midrise | 2 | 0.1% | – | – | – | – | – |
| detached_house | 1,525 | 58.0% | 6.4 / 8.5 / 10.8 | 4.2 | 81 / 136 / 275 | flat 3%; stepped flat 3%; shed 0%; gable 6%; hip 12%; pyramid 6%; complex 71% | dark grey or black 46%; mid grey 22%; red, terracotta or orange 15%; tan or cream 9%; white or light grey 5%; green 2%; brown 1%; blue or blue-grey 0% |
| farm_building | 1 | 0.0% | – | – | – | – | – |
| industrial_shed | 2 | 0.1% | – | – | – | – | – |
| outbuilding | 198 | 7.5% | 3.0 / 4.0 / 6.2 | 2.9 | 17 / 32 / 99 | flat 12%; stepped flat 0%; shed 3%; gable 51%; hip 20%; pyramid 3%; complex 11% | dark grey or black 48%; mid grey 18%; red, terracotta or orange 10%; tan or cream 10%; green 9%; white or light grey 3%; brown 2% |
| shop_office_lowrise | 27 | 1.0% | – | – | – | – | – |
| tower | 2 | 0.1% | – | – | – | – | – |
| unknown | 17 | 0.7% | – | – | – | – | – |

Roof palette, all buildings (tone undone): `#545149` 27%, `#6b6257` 24%, `#81776a` 19%, `#3f3e3a` 15%, `#9e9689` 9%, `#ceccc0` 6%.

## Luxembourg (roofer only)

Product `4b38cd4840bb6f25`, style `default@1.14.0`, 5,412 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 5,412 | 100.0% | 7.1 / 14.8 / 23.1 | 8.4 | 54 / 116 / 422 | flat 3%; stepped flat 0%; shed 1%; gable 4%; hip 9%; pyramid 3%; complex 80% | mid grey 51%; white or light grey 39%; blue or blue-grey 5%; dark grey or black 4%; red, terracotta or orange 1%; green 1%; tan or cream 0% |
| not recorded | 5,412 | 100.0% | 7.1 / 14.8 / 23.1 | 8.4 | 54 / 116 / 422 | flat 3%; stepped flat 0%; shed 1%; gable 4%; hip 9%; pyramid 3%; complex 80% | mid grey 51%; white or light grey 39%; blue or blue-grey 5%; dark grey or black 4%; red, terracotta or orange 1%; green 1%; tan or cream 0% |

Roof palette, all buildings (tone undone): `#83838d` 26%, `#9a9aa2` 24%, `#6c6b77` 17%, `#b0b3b8` 17%, `#c9cdd3` 12%, `#403d4a` 4%.

## Zurich

Product `d6aace85cc22ce01`, style `switzerland@0.3.1`, 5,121 buildings.

| Archetype | Buildings | Share | Height P10/P50/P90 (m) | Eaves P50 (m) | Footprint P10/P50/P90 (m²) | Roof forms (roofer LoD2.2) | Roof colour families |
|---|---:|---:|---|---:|---|---|---|
| all | 5,121 | 100.0% | 6.9 / 20.3 / 27.8 | 3.8 | 50 / 201 / 581 | flat 34%; stepped flat 13%; shed 8%; gable 11%; hip 6%; pyramid 11%; complex 16% | mid grey 47%; dark grey or black 36%; red, terracotta or orange 7%; tan or cream 6%; white or light grey 3%; brown 1%; blue or blue-grey 0%; green 0% |
| apartment_block | 2,105 | 41.1% | 16.7 / 21.0 / 25.8 | 13.4 | 114 / 208 / 394 | – | mid grey 49%; dark grey or black 35%; red, terracotta or orange 8%; tan or cream 5%; white or light grey 2%; brown 0%; blue or blue-grey 0%; green 0% |
| attached_house | 555 | 10.8% | 5.2 / 11.9 / 18.7 | 5.0 | 22 / 101 / 230 | – | dark grey or black 46%; mid grey 36%; red, terracotta or orange 7%; tan or cream 7%; white or light grey 2%; green 1%; blue or blue-grey 1%; brown 1% |
| civic | 412 | 8.1% | 5.7 / 19.1 / 33.9 | 4.5 | 46 / 367 / 1969 | – | mid grey 50%; dark grey or black 28%; tan or cream 8%; red, terracotta or orange 6%; white or light grey 5%; brown 2%; green 0%; blue or blue-grey 0% |
| commercial_midrise | 1,388 | 27.1% | 17.6 / 24.4 / 30.5 | -203.6 | 134 / 278 / 897 | – | mid grey 56%; dark grey or black 29%; red, terracotta or orange 6%; tan or cream 5%; white or light grey 3%; brown 0%; blue or blue-grey 0% |
| detached_house | 42 | 0.8% | 0.2 / 6.1 / 15.7 | -212.7 | 11 / 53 / 169 | – | dark grey or black 35%; mid grey 26%; blue or blue-grey 12%; red, terracotta or orange 9%; tan or cream 9%; white or light grey 6%; green 3% |
| farm_building | 14 | 0.3% | – | – | – | – | – |
| industrial_shed | 146 | 2.9% | 6.2 / 9.5 / 17.9 | 3.4 | 33 / 88 / 333 | – | dark grey or black 50%; mid grey 31%; tan or cream 10%; red, terracotta or orange 6%; white or light grey 2%; brown 2% |
| outbuilding | 266 | 5.2% | 0.5 / 5.5 / 11.3 | 3.7 | 8 / 33 / 89 | flat 36%; stepped flat 15%; shed 11%; gable 11%; hip 6%; pyramid 11%; complex 11% | dark grey or black 52%; mid grey 25%; tan or cream 11%; white or light grey 6%; red, terracotta or orange 3%; brown 2%; green 1% |
| shop_office_lowrise | 157 | 3.1% | 5.6 / 8.7 / 15.6 | 3.5 | 20 / 101 / 391 | – | dark grey or black 43%; mid grey 33%; white or light grey 9%; tan or cream 7%; red, terracotta or orange 6%; brown 1%; green 1%; blue or blue-grey 1% |
| tower | 15 | 0.3% | – | – | – | – | – |
| unknown | 21 | 0.4% | – | – | – | – | – |

Roof palette, all buildings (tone undone): `#67615b` 30%, `#78726b` 27%, `#524d49` 18%, `#8e8880` 14%, `#323030` 8%, `#adaead` 4%.
