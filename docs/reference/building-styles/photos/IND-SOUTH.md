# Photo colour check: ind-south 0.1.1 (Karnataka, Kerala, Tamil Nadu, AP, Telangana, Goa and others), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Laterite buildings", "Houses in Mangalore", "Houses in Udupi district" missing; "Streets in Bangalore"
  empty). 6 generator calls: Houses in Karnataka, Houses in Tamil Nadu, Houses in Goa, Houses in Andhra
  Pradesh, Houses in Telangana, Streets in Chennai. 40 thumbnails (800 px), all 200; no refusal, no STOP.
  `provenance.csv`. Kerala was covered by the country pass (6 photos) and not fetched again.
- Mix: 18 Karnataka (Belagavi, Gokarna, Coorg, Hassan, Mandya, Mysore, Mangalore, Bangalore 2, Western Ghats),
  7 Tamil Nadu (Chidambaram, Kanyakumari, Palayamkottai, Kanchipuram, Chettinad, villages), 5 Goa, 4 Andhra
  (Pithapuram, Pedavadlapudi, Malikipuram, Visakhapatnam), 4 Telangana (Khammam 2, Nizampet, a house
  interior), 2 Chennai streets. Unused: 3 landscapes, Goa interior, Chettinad courtyard, a garland, 2 hazy
  townscapes, Chennai lane (overcast canyon).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Mangalore and country tile roofs** (added `ind-laterite-tile-house`; taken-over tiled looks): Konkan-
  Karnataka village #ad8a79 and #a57a62 (cells to #c39076), Gokarna #9f7a62, Goa village #bba0a1 (sheen),
  Goa house #a6847b, Kesve (Western Ghats) grey old tile #a19b94, Pithapuram #6d5642 (part shade),
  Pogallapalli (Telangana) #7d6755, Brahmin street (Karnataka) mauve-grey #7b6a7c. **eye** tile roofs (14):
  muted terracotta 8, grey-brown weathered 4, bright orange new 2.
- **Laterite and stone walls**: Belagavi rubble stone #866f5e-#977c69, Goa lane laterite #8c7157 with ochre
  render #b79059; the country pass read Kerala laterite #695d56.
- **Painted RCC houses** (added `ind-painted-rcc-house`): Mysore-district orange #d8965b, Kanyakumari ochre-
  yellow #af7b30, Kanchipuram violet #aa7ab5, Karnataka pink #9a727f with a blue glazed-tile roof, Coorg mint
  #898c6c, Bangalore whites #b6b6b4, Mangalore white #a4a49e, Visakhapatnam salmon #cab0a1, Chidambaram
  weathered grey #877e6e with blue-grey #404b4f. **eye** wall count (22 houses): white or grey 8, yellow or
  ochre 3, pink or salmon 3, orange 2, blue 2, green or mint 2, violet or lilac 2.
- **Flat roofs**: Khammam slab #5b5c57 (shade-mixed), Bangalore roofscape mostly white parapets.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-laterite-tile-house (roof, added) | #a8563a:.40 #b86a48:.25 #8a4a36:.20 #6a4a42:.15 | muted terracotta #9f7a62-#ad8a79, grey old tile #a19b94 | #a8806a:.35 #9a7060:.20 #a8563a:.15 #7d6755:.15 #a19b94:.15 | lit Mangalore tile reads much less saturated; **cell-grid, 8 photos + eye 14** |
| ind-tiled-roof-house, ind-tiled-street-house, ind-tiled-farmhouse (roof, taken over) | #a8563a:.30 #8a4a36:.25 #6a4a42:.25 #c47a5c:.20 | as above | as for the laterite tile house | south clearly differs; **cell-grid, 8 photos** |
| ind-laterite-tile-house (wall, added) | #b5653f:.40 #a0522d:.25 #c47a5c:.15 #f3f0e8:.20 | laterite and stone #866f5e-#977c69, #8c7157; Kerala #695d56 | #9a7058:.30 #866f5e:.25 #b5653f:.15 #a0522d:.10 #f3f0e8:.20 | weathered laterite is browner and greyer than fresh-cut #b5653f; **cell-grid, 2 photos + 1 country** - low confidence |
| ind-painted-rcc-house (wall, added) | #ecd27a:.18 #cfe0c8:.17 #a9c8dc:.15 #e6c3c3:.15 #f3f0e8:.15 #efe6cf:.10 #c9a0d0:.10 | white/grey 8, yellow 3, pink 3, orange 2, blue 2, green 2, violet 2 of 22 | #f3f0e8:.20 #d8d6d0:.10 #e0b860:.12 #e6c3c3:.13 #e0a070:.10 #a9c8dc:.10 #cfe0c8:.10 #b890c8:.08 #efe6cf:.07 | white leads; orange missing; yellow and violet are deeper than the pastels; **eye count 22 + cell-grid 8** |
| ind-rcc-house-two-storey, ind-plot-row-house (taken over) | country palette | as above | no change | country palette already greyer; the painted look carries the colour |
| ind-stone-house-flat-roof (taken over) | #b8a47a #c9b48a #8f8a7d #d9d0b8 | Belagavi stone #866f5e-#977c69 | no change | **single photo** |

## What the photos cannot settle
- Kerala (country pass only), Lakshadweep, Puducherry: no new photo.
- Agraharam rows: one Karnataka street; Chettinad mansions only inside.
- Chennai and Hyderabad flats: none in the house categories.
