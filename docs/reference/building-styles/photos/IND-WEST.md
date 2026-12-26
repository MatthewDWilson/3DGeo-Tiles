# Photo colour check: ind-west 0.1.1 (Gujarat, Maharashtra, DNH and DD), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Pols of Ahmedabad", "Chawls", "Chawls in Mumbai", "Residential buildings in Mumbai", "Residential
  skyscrapers in Mumbai", "Houses in Konkan" missing). 6 generator calls: Houses in Gujarat, Villages in
  Gujarat, Houses in Maharashtra, Villages in Maharashtra, Houses in Pune, Buildings in Mumbai. 40 thumbnails
  (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 13 Gujarat (Ahmedabad 4, Dudhala 2, Dharusan 2, Ditala 2, Kutch, Saurashtra), 17 Maharashtra
  villages and towns (Sindhudurg 3, Murud, Raigad, Vidarbha, Western Ghats), 5 Pune old peths, 5 Mumbai
  (Parel, Chandivali, Grant Road, Cotton Green, Borivali towers, Dadar). Unused: 4 landscapes or field views,
  Mandai (black and white), a temple front, a school blackboard, Daily life (interior doorway).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Mangalore and country tile roofs**: Khashewadi (Sindhudurg) lit tiles #b28d75 (cells #8a6c5b-#cd9e83),
  Murud new tile #b49d84, Tiroda #9a8d86, Kulwandi weathered grey #8b8c8e, Dudhala (Saurashtra) roofscape
  #6c5f4c, Ahmedabad old tile #b6a285, Maharashtra village aerial #888587 (haze). **eye** tile roofs (11
  photos): weathered brown or grey 7, fresh orange-red 4.
- **Plastered houses**: Ahmedabad cream #e1dcca, grey #a19b96, pale green #9e9c79, cream wall #c2b291;
  Dharusan white-grey #aaad9c; Murud white #a5a79a; Dahyat cream #9e9b8c (overcast); Nanos pale yellow #9a946a;
  Pune wadas weathered brown #95857a and pink #c39fab. **eye** (20 houses): white/grey 7, cream/yellow 7,
  green or aqua 2, pink 2, bare laterite or brick 2.
- **Laterite and earth**: Nanos laterite plinth #806750-#784d35, Manegaon sun-dried brick #746355.
- **Mumbai towers** (added `ind-mumbai-residential-tower`): Borivali white towers #b2afad-#d1c7bd, glazed towers
  #8c97a5 (cells #828d9a-#92a0b1), Parel white block #b3b1ad, Chandivali (blue cast, unused). Older blocks:
  Cotton Green stained grey #635846, Dadar railway colony buff (far).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-tiled-roof-house, ind-tiled-street-house, ind-tiled-farmhouse (roof, taken over) | #a8563a:.30 #8a4a36:.25 #6a4a42:.25 #c47a5c:.20 | weathered brown/grey 7, fresh 4; #6c5f4c-#b49d84 | #b08a72:.30 #8f7a6c:.25 #6c5f4c:.20 #a8563a:.15 #8b8c8e:.10 | Konkan and Saurashtra tile reads much less saturated than #a8563a; **cell-grid, 6 photos + eye 11** |
| ind-mumbai-residential-tower (wall, added) | #f3f0e8:.35 #e6e0d2:.25 #c9b89a:.15 #8a8f93:.15 #efe6cf:.10 | white towers #b2afad-#d1c7bd, glazed #8c97a5 | #f3f0e8:.30 #e6e0d2:.20 #c9b89a:.10 #8a8f93:.15 #8c97a5:.15 #efe6cf:.10 | blue-grey glazing on new towers; **cell-grid, 2 photos** - low confidence |
| ind-tiled-roof-house (wall, taken over) | #f3f0e8:.35 #efe6cf:.25 #ecd27a:.15 #a9b8d0:.10 #8a6a58:.05 #c98a5a:.10 | white, pale yellow, laterite plinths #784d35-#806750 | no change | #8a6a58/#c98a5a cover laterite |
| ind-rcc-house-*, ind-plot-row-house (taken over) | country palette | white/grey 7, cream 7, green 2, pink 2 of 20 (eye) | no change | matches the country check |
| ind-old-town-house (taken over) | #e8e2d2:.40 #e6d9a8:.30 #a9c8dc:.20 #b9d6b0:.10 | Pune peths weathered brown #95857a, pink #c39fab | no change | old timber fronts not a wall colour |
| ind-chawl, ind-informal-brick-row (taken over) | country | Cotton Green stained grey #635846 (one) | no change | **single photo** |

## What the photos cannot settle
- Ahmedabad pols and Mumbai chawls: no category under those names; Dharavi not fetched.
- Gujarat flat roofs and terraces from above: none.
- Tower shares by colour: two photos only.
