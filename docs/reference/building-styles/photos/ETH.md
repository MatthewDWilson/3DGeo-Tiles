# Photo colour check: Ethiopia (eth-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Ethiopia (20 files), Streets in Addis Ababa (50), Streets in
  Ethiopia (about 24). 40 thumbnails (800 px) downloaded. Every request returned 200; no refusal,
  no STOP.
- Mix: only about 9 house photos (chika house in Bahir Dar, Oromo home, Tigray stone and rock
  houses, Afar stick-and-mud, a distant village); the rest are Addis Ababa streets (crowds,
  traffic, towers) and town streets (Mekele, Weldiya, Dessie, Debre Birhan, Wukro, Adama, Jinka,
  Harar, Jimma at night). Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx*.jpg`, `sheets/b/`; spec
  `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **10 measured samples from 7 photos** kept after checking every box by eye (16 passed the
  automatic rule; boxes in shade, on a salmon tower in sky light, and dark Mekele and Jinka boxes
  dropped). 5 more readings are **cell-grid only**. Linear-light box means to sRGB; +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Chika and mud plaster**: Oromo home orange plaster #a46e50, #a77053 (**single photo**, two
  boxes); Bahir Dar chika house, **cell-grid only**, cream-grey ~#c1b3ac / #b09e94; Addis back
  alley rough plaster, **cell-grid only**, ~#a99f8a / #8c8574. Afar stick and mud: overcast, dropped.
- **Tigray stone**: Walking in Tigray #967d77 (**single measured photo**); rock houses, **cell-grid
  only**, ~#a08268 / #a38874. Warmer and pinker than the pack's grey-brown #9a8e7c.
- **Harar**: saturated blue #5e90bd and grey plaster #747b85 (**single photo**).
- **Addis Ababa**: blue reflective glass #5984a7; rusted tin shop roofs #54443b (**single photo**);
  grey block #878c93; AA10 salmon mid-rise, **cell-grid only**, ~#ad8a7c.
- **Towns**: Weldiya grey frame #666563; Dessie beige render #787060 (overcast).
- Visual: bright painted shop rows (blue in Addis, mint and purple in Jinka), tin roofs on most
  low buildings, grey unfinished concrete frames in Addis and Weldiya.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| eth-highland-stone-house, eth-hidmo, eth-stone-byre (wall) | #9a8e7c:.40 #b0a48e:.30 #857866:.20 #a89a80:.10 | #967d77; ~#a08268 #a38874 | #9a8e7c:.30 #b0a48e:.20 #857866:.15 #a08068:.25 #a89a80:.10 | 1 measured photo plus 1 **cell-grid only** |
| eth-chika-house, eth-kebele-row-house, eth-chika-outbuilding (wall) | #b08a62:.31-.40 #c9a57a #9a7652 #a89070 ... | orange #a46e50 #a77053; cream-grey ~#c1b3ac | add #a47050:.15 (from #c9a57a) | **single photo** for the orange; cream-grey is **cell-grid only** |
| eth-harar-town-house (wall) | #f2efe6:.50 #e8e0cc:.20 #a9c8dc:.10 #b9d6c0:.10 #e6b8a8:.10 | saturated blue #5e90bd, grey #747b85 | #f2efe6:.40 #e8e0cc:.20 #5e90bd:.10 #a9c8dc:.10 #b9d6c0:.10 #e6b8a8:.10 | **single photo** |
| eth-glazed-midrise (wall) | #4a7a9a:.40 #3f6a7a:.30 #5a8a7a:.20 #6b7a86:.10 | #5984a7 | no change | close to #4a7a9a |
| eth-unfinished-midrise, eth-bare-frame-flats (wall) | #9a9a96:.50 #8a8a86:.30 #a8a6a0:.20 | #878c93 #666563 | no change | within range, slightly darker |
| tin roofs (#b9bdc1 #8f969c #8a5a42 #6b4a3a) | grey .60, rust .30-.40 | rusted #54443b | no change | **single photo**; rust already present |
| eth-condominium-block (wall) | #e8dcc0 #d9a56a #c9764a #b9c8b0 #d9d0b8 | salmon ~#ad8a7c | no change | **cell-grid only** |
| eth-shop-row (wall) | pastel mix | bright blue, mint, purple shop rows | no change | **eye judgement only** |
| tukul, villas, industry, farm looks | as current | no photo | no change | not settled |

## What the photos cannot settle
- Tukul thatch and wall colours: no tukul was photographed close enough.
- Chika houses in Addis: one alley, cell-grid only; the Addis category is crowds and traffic.
- Villas, condominiums, industry and farm buildings: no usable photo.
- Only 7 photos carry measurements; treat every change here as provisional.
- Absolute lightness: several photos are overcast; Jimma is a night shot (not used).
