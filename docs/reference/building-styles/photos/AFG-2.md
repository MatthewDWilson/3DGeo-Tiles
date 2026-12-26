# Photo colour check: Afghanistan (afg-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../afg/`): 40 photos from Houses in Afghanistan, Streets in Kabul and others;
  7 box samples from 7 photos plus cell readings. Adobe greyer than the pack (#a79c89 #ab9d87
  #b1a786); Herat domes pinkish grey #c0b1a3; Kabul hillside turquoise #467f7d.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Buildings in Afghanistan,
  Buildings in Herat, Bamyan, Kandahar, Jalalabad. No first-pass category or file reused. 40
  thumbnails (800 px). No refusal, no STOP.
- **Excluded as mislabelled:** `Afghanistan_001` to `Afghanistan_007` (7 files in Buildings in
  Afghanistan) show lakeside palaces, palms and a tiled mosque that match Baghdad, not
  Afghanistan (eye judgement); not used.
- Mix of the other 33: 14 Herat and its settlements (traditional domed compounds, a refugee
  settlement, a new brick-and-concrete house, lanes, a hotel, shops, a mosque gate), 8 Kandahar
  (2021 press photos: interiors, crowds, guards; none usable), 3 Bamyan, 3 Jalalabad (aerial, a
  building site), 1 Farah, 1 Kabul hillside, 1 Malestan, 1 rural farm compound, 1 1930s-era building.
- **18 readings from 17 photos, all cell-grid readings only** (`bin/cellsel.py`, linear-light
  cell means as in `bin/cells.py`, cell blocks checked on `sheets/g0..g36.jpg`). Kept:
  `sheets/accepted.txt`. Many Herat-area photos are soft-lit (winter, Dec 2009); lightness +-15%.
- **Combined: 80 photos (73 usable), about 32 readings from 27 photos.**

## By class (measured; [2] = added by the second pass, all **cell-grid only**)
- **Herat-area mud compounds** [2]: pinkish-grey mud #88746e, #a5908d, #9b8b8a (3 photos,
  traditional domed compounds), settlement wall #787173 (grey-mauve), pale sunlit plaster #dbd3ca.
  First pass: Herat domes #c0b1a3.
- **Other mud and adobe** [2]: Farah domed house #b2845f (sunlit, orange-brown); Bamyan #a89371
  (sun) and #857465 (part shade); sun-dried bricks #aa9885; rural farm compound #8a7d74 (haze);
  Kabul hillside #c7bbaf (pale, haze) and #908a79. First pass: #a79c89 #ab9d87 #b1a786 #807463.
- **Brick and render** [2]: Herat baked-brick lane wall #b1a288 (sun); new house grey cement
  render #9a8b84; Herat old commercial building #9d968c; hotel #aaa69e; village school #8c807d.
- **Towns from above** [2]: Jalalabad compounds and flat roofs #89857b.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| afg-mud-brick-compound-house, -two-storey-mud-house, -village-lane-house, -walled-farm-compound and other adobe looks (wall) | #c8b08a:.31 #b89c74:.24 #d4c09c:.18 #a88c68:.12 #aa9d88:.15 | first pass greyer adobe; **[2]** Herat pinkish grey x4, Bamyan #a89371, Farah #b2845f, bricks #aa9885, farm #8a7d74 | #c8b08a:.22 #b89c74:.22 #d4c09c:.12 #a88c68:.12 #aa9d88:.18 #a8948e:.14 | 9 of 11 mud readings (both passes) are greyer or pinker than #c8b08a; the pinkish share is mainly Herat (4 photos, **cell-grid only**, soft light) |
| afg-domed-mud-house (wall and roof) | wall #c8b08a:.18 #b89c74:.35 #d4c09c:.23 #a88c68:.12 #c0b1a3:.12 | first pass #c0b1a3; **[2]** domed compounds #a5908d #88746e; Farah dome #b2845f | wall #b89c74:.30 #d4c09c:.15 #a88c68:.12 #c0b1a3:.20 #a8948e:.15 #b2845f:.08; roof likewise | 3 photos of domed houses (2 passes): two pinkish grey, one orange-brown; **cell-grid only** |
| afg-brick-workshop, afg-bazaar-shop-row brick share | #c89a6a:.40 #b8805a:.30 #d0a878:.20 #a87050:.10 | **[2]** Herat baked brick #b1a288 | no change | **single photo**; worth checking in Kabul and Kandahar |
| afg-brick-concrete-house, -city-row-house, -bazaar-shop-house (wall) | #c8c4b8 #d8d4c8 #b8b4a8 #e8dcc0 #f0e8d4 | first pass #aca89f; **[2]** #9a8b84 #9d968c #aaa69e | no change | 4 photos agree in hue (grey); lightness from soft light |
| afg-hillside-mud-stone-house, ornate villa, glass and tile looks | as current | Kabul hillside #c7bbaf (haze) only | no change | not settled |

## What the photos cannot settle
- Kabul and Kandahar ordinary houses: the Kandahar category gave press photos only.
- Whether Herat's pinkish clay holds elsewhere; the proposal keeps it as a minority share.
- Provenance: `provenance.csv` (40 rows, including the 7 excluded files).
