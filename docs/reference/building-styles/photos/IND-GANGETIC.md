# Photo colour check: ind-gangetic 0.1.1 (Uttar Pradesh, Bihar), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Streets in Patna" missing). 6 generator calls: Houses in Uttar Pradesh, Houses in Bihar, Villages in Bihar,
  Streets in Varanasi, Streets in Lucknow, Villages in Uttar Pradesh. 40 thumbnails (800 px), all 200; no
  refusal, no STOP. `provenance.csv`.
- Mix: 26 UP (Agra 2, Bijnor village 2, Mathura, Jaunpur, Amroha district village 2, Bareilly, Varanasi 6,
  Lucknow 2, Etawah, others), 14 Bihar (Siwan, Saran, Madhubani, Purnia, Raxaul, Madhepura, Nalanda,
  Lakhisarai). Unused for values: 1 night (Diwali lights), 1 flower market, 1 empty road, 2 hazy field views,
  Bahupura brick lane (deep shade), Lucknow road (heavy filter).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Country-tile roofs on brick houses** (added `ind-brick-country-tile-house`): Maniyar (Ballia) roofscape
  #8f6e61 (cells #715d53-#a48273), Maniyar lane #645246 (backlit, cells #4c4038-#7b604e). Both in one town:
  hand-made tiles weather to a grey-brown, not orange.
- **Bare brick walls**: Maniyar #926c5f, Siwan-area village #6c5c4b, Sarasara (Jaunpur) #675753, Bahupura
  #6e5a41 (part shade), Varanasi garden wall #845c4b and street plinth #946450, Varanasi red brick facade
  #8a5347-#7f493a. **eye**: bare brick is the leading wall finish in 9 of 22 house photos (more than in any
  other region sampled).
- **Plastered houses**: Dayalbagh (Agra) cream-yellow #aea795, Chelapur beige stone-render #a38d73 and salmon
  #81614b (part shade), Agra old town pale teal-grey #aca899, Lucknow yellow lane #887a59, Dwivedi house pale
  blue limewash #81848d (shade). **eye** (13 plastered): yellow/cream 5, white/grey 4, pink/salmon 2, blue or
  green 2.
- **Mud**: Mathura dung-plastered wall #4c361c (2002 film, **single photo**); Bahupura mud-rendered wall #ae977b.
- **Flat slab roofs** from above: Kutni Bigha #67615b-#8a8784, Singheshwar #969490-#b3a39b, a Bihar
  village roof #8f8a8c - inside the current slab palette.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-brick-country-tile-house (roof, added) | #9b5a40:.35 #a8563a:.25 #8a4a36:.25 #6a4a42:.15 | grey-brown old tile #8f6e61, #645246 backlit | #8f6e61:.35 #6a564c:.25 #9b5a40:.20 #8a4a36:.20 | weathered country tile is browner and greyer; **cell-grid, 2 photos, one town** |
| ind-brick-country-tile-house (wall, added) | #a4553a:.30 #8f4a34:.20 #9a6e5a:.20 #b5674a:.15 #e8e2d2:.15 | brick #675753-#926c5f | #92685a:.30 #8f4a34:.20 #9a6e5a:.20 #6e5a4c:.15 #e8e2d2:.15 | dusty village brick reads brown; **cell-grid, 5 photos** |
| ind-exposed-brick-house (wall, taken over; 0.23 here) | #a4553a:.35 #8f4a34:.25 #9a6e5a:.25 #b5674a:.15 | as above, plus redder Varanasi facade #8a5347 | #a4553a:.25 #8f4a34:.20 #9a6e5a:.25 #8a6a5c:.20 #b5674a:.10 | region clearly browner than the orange #a4553a lead; **cell-grid, 7 photos** |
| ind-informal-brick-row (wall, taken over) | brick .60, #b5b0a4:.20 #a9c8dc:.20 | brick and grey render in lanes | no change | fits |
| ind-rcc-house-*, ind-plot-row-house (taken over) | country palette | cream 5, white/grey 4, pink 2, blue/green 2 of 13 (eye) | no change | matches the country check |
| ind-kutcha-house (taken over) | #b08a62 #c9a57a #9a8f80 #e8e2d2 | dark dung plaster #4c361c (film), lighter mud render #ae977b | no change | **single photo** for the dark finish |
| slab roofs (all flat looks) | #a39f97 #8e8e8a #b8b2a6 | #67615b-#b3a39b | no change | inside the palette |

## What the photos cannot settle
- Thatch colour (one hazy view) and the share of thatched against tiled mud houses.
- Patna and Kanpur apartment blocks: no photo.
- Tile roof shares: one town (Ballia district) only.
