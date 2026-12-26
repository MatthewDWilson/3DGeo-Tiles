# Photo colour check: Tajikistan (tjk-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../tjk/`): 40 photos from Houses in Tajikistan, Streets in Dushanbe and others;
  8 box samples from 8 photos plus cell readings. Clay plaster #faeec5 #dbcbae #664b3a; grey
  cement-rendered Dushanbe lanes #727678; blue-grey public building #8b9eac; towers by cells.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Buildings in Tajikistan,
  Khujand, Khorugh, Panjakent, Kulob. No first-pass category or file reused. 40 thumbnails
  (800 px). No refusal, no STOP.
- Mix (40): 13 Khorugh (mostly valley panoramas; houses small), 9 Khujand, 8 Kulob, 5 Panjakent, 5
  national (a clay house being built, Dushanbe cinema, a school, a bank, Buston). Unused: valley
  and river panoramas with houses under 10 px, a pavement plaque, a playground, a market interior,
  a dust storm, a dusk colonnade, the Panjakent town sign, a glass office, the Kulob mausoleum
  (landmark).
- **14 readings from 13 photos, all cell-grid readings only** (`bin/cellsel.py`, linear-light
  cell means as in `bin/cells.py`, cell blocks checked on `sheets/g0..g36.jpg`). Kept:
  `sheets/accepted.txt`. Lightness +-15%; two Khujand photos in evening sun.
- **Combined: 80 photos, about 27 readings from 21 photos.**

## By class (measured; [2] = added by the second pass, all **cell-grid only**)
- **Clay houses** [2]: fresh clay-straw plaster #6b604f (overcast, new house). First pass:
  #faeec5 (sun), #dbcbae, #664b3a (shade).
- **Rendered street houses** [2]: white-grey #a39a92 (Kulob), #b2a9a1 (film photo), #b0a69f
  (Khujand lane). First pass: white #e9e4e4; grey cement #727678.
- **Public and Soviet buildings** [2]: Dushanbe cinema salmon-pink #b08a76; school pale
  pink-cream #d0c0b8 with white trim #edede6; Buston administration yellow-ochre #b08b5a; Kulob
  office block grey-beige #978f8b; Khujand flats grey-white #ada8a2.
- **Teahouse and shop halls** [2]: cream-yellow #c8c2a1 and #b3a67d (both low sun).
- **Roofs from above** [2]: Panjakent grey #969791 (haze); Istaravshan-area town #7f766c (trees
  mixed). Both read as grey sheet and fibre cement; no coloured roof share visible.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| tjk-white-columned-office (wall) | #f4f1e8:.50 #f0ece0:.30 #e8e4dc:.20 | first pass blue-grey #8b9eac; **[2]** salmon #b08a76, yellow-ochre #b08b5a, pink-cream #d0c0b8 + white trim | #f4f1e8:.40 #f0ece0:.20 #e8e4dc:.10 #e0c088:.15 #e0b8a8:.15 | 3 of 4 public buildings (both passes) are painted, not white; each colour rests on a **single photo**, **cell-grid only** |
| tjk-teahouse-hall (wall) | #f4f1e8:.50 #e8dcc0:.30 #f0e8d4:.20 | **[2]** #c8c2a1, #b3a67d | #f4f1e8:.40 #e8dcc0:.25 #f0e8d4:.15 #e8d8a0:.20 | 2 photos, both in low sun (warm cast possible); **cell-grid only** |
| tjk-stalin-era-block, tjk-two-storey-flats (wall) | #f0e0a8 #e0b8a8 #f1ead8 #c8d8d8 #e8c8a0 | **[2]** ochre and salmon on public buildings | no change | the palette already carries these hues |
| tjk-soviet-rendered-house, tjk-two-family-house (wall) | #f2efe6:.50 #e8e4d8:.30 #dfe6ea:.10 #e6dcc0:.10 | **[2]** #a39a92 #b2a9a1 #b0a69f (neutral, sun-shade mix) | no change | 3 photos agree in hue; lightness spread from light |
| tjk-clay-courtyard-house, -clay-house-open-loft, -farm-courtyard-house (wall) | #d8c8a4:.40 #c8b48c:.30 #e8e0cc:.20 #b8a078:.10 | **[2]** fresh plaster #6b604f (overcast) | no change | fits the darker end once overcast is allowed for |
| roofs on clay and Soviet houses (fibre_cement, corrugated_metal) | #9a9a94:.38-.50 #84847e ... | **[2]** grey from above in 2 towns | no change | grey dominance confirmed; **aerial means only** |
| tjk-new-two-storey-house, tjk-new-street-house (roof) | #7a3a30 #3a5a4a #3f5a7a ... | no close photo | no change | not settled |

## What the photos cannot settle
- New brick street houses and their coloured metal roofs: none close in either pass.
- Khorugh (Pamiri) houses: present in 13 photos but only as specks in valley panoramas.
- Provenance: `provenance.csv` (40 rows).
