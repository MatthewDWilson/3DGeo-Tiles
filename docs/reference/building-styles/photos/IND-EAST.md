# Photo colour check: ind-east 0.1.1 (West Bengal, Odisha, Jharkhand), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Streets in Bhubaneswar" missing). 6 generator calls: Houses in West Bengal, Villages in West Bengal, Houses
  in Odisha, Houses in Jharkhand, Villages in Jharkhand, Houses in Kolkata. 40 thumbnails (800 px), all 200;
  no refusal, no STOP. `provenance.csv`. No Andaman and Nicobar photo.
- Mix: 10 West Bengal villages (Sundarbans 3, Santiniketan, Howrah, others), 15 Odisha (Raghurajpur, Rayagada,
  Dhenkanal 4, Mayurbhanj 2, Cuttack, Jajpur, Puri), 9 Jharkhand (Ranchi, Palamu, Gumla bauxite villages,
  Santhal), 8 Kolkata (old townhouses, a slum roofscape, a lane). Unused: 4 landscapes or grass (Musna,
  Rangamission, West Bengal pond, Sunderban fields), Raghunathpur (too far), 1 crowded lane, Nimeishapur
  (overexposed).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Mud walls** (added `ind-bengal-mud-house`): Sundarbans lit mud #b29976 (cells #ab906c-#d1b58c), Budhibili
  (Dhenkanal) patchy mud #856b54, Kankadahad #675747 (part shade), Khambesi (Rayagada) grey mud #756d67,
  Chana chapara (Odisha) #76644c, Ranchi village pale render #978980 with teal dado, Santiniketan mud house
  painted near-black #343233 (**single photo**), Raghurajpur red-oxide painted fronts #61423b-#775437,
  Santhal village maroon and red-brown painted walls #635147 (eye: 3 photos show painted mud).
- **Thatch**: Sundarbans #79665b (old, grey-brown), Budhibili #8a7660.
- **Country tiles**: Radhaballavpur (WB) #8c8b88 grey, Kankadahad #8c8071, Ranchi village #909195-#a9aab2
  (sky sheen), Kolkata slum roofscape #8a8a91, Jharkhand new tile red-brown #927f7f (cells #806d70-#aca2a1).
  **eye** roof count on village houses (17): tile 9, thatch 5, corrugated sheet 3.
- **Kolkata townhouses** (added `ind-kolkata-townhouse`): weathered ochre #957f62 (cells to #c7ab88), grey-brown
  stained #746b63, pale grey-white #b0b7bf, pink in shade #887f76, Kumartuli bare brick with pink-grey render
  #958788. Black streaks and stains dominate; flat roofs dark #695d53.
- **Plastered rural houses**: Palamu white-lilac #a09d9f, Lauhati peach-grey #8f8378.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-bengal-mud-house (wall, added) | #b08a62:.35 #c9a57a:.25 #9a8f80:.15 #e8e2d2:.15 #8a6a4a:.10 | mud #675747-#b29976, grey mud #756d67, red-oxide #6a4a3c, black-painted (1) | #b29976:.25 #8a7058:.25 #9a8f80:.15 #c9a57a:.10 #6a4a3c:.10 #e8e2d2:.10 #3a3634:.05 | mud reads greyer-browner; painted red-oxide and dark fronts in Odisha and Santhal villages; **cell-grid, 7 photos; dark paint single photo** |
| ind-bengal-mud-house (roof, added) | #9a8660:.50 #7d6c4c:.30 #9b5a40:.20 | tile 9, thatch 5, sheet 3 (eye); tiles grey #8c8071-#8c8b88 | #8a7660:.25 #6f645e:.15 #8c8278:.30 #9b5a40:.15 #8a8c8e:.15 | tile outnumbers thatch and weathers grey; **eye count 17 + cell-grid 5** |
| ind-tiled-farmhouse, ind-tiled-roof-house (roof, taken over) | #a8563a:.30 #8a4a36:.25 #6a4a42:.25 #c47a5c:.20 | grey-weathered country tile | #8c8278:.30 #a8563a:.20 #8a4a36:.20 #6a4a42:.20 #c47a5c:.10 | east differs from the coastal Mangalore tile; **cell-grid, 5 photos** |
| ind-kolkata-townhouse (wall, added) | #e6d29a:.30 #e8e2d2:.25 #c97a5a:.15 #d9a8a0:.15 #b9c9b0:.15 | ochre #957f62, grey #746b63-#b0b7bf, pink, brick #958788 | #e6d29a:.20 #c8b088:.15 #e8e2d2:.15 #b8bcc0:.10 #d9a8a0:.15 #a08a88:.10 #b9c9b0:.10 #c97a5a:.05 | weathered and stained mid-tones missing; **cell-grid, 5 photos** |
| ind-kolkata-townhouse (roof, added) | #a39f97:.50 #8e8e8a:.30 #b8b2a6:.20 | dark stained slab #695d53, sheet | #8e8e8a:.40 #a39f97:.30 #6e665e:.30 | old roofs are dark; **single photo** |
| ind-mud-thatch-hut (taken over) | thatch #9a8660:.60 #7d6c4c:.40 | thatch #79665b-#8a7660 | no change | within +-15% |
| looks taken over (rcc houses, flats) | country | few photos | no change | not settled here |

## What the photos cannot settle
- Andaman and Nicobar (stilt houses): no photo.
- Kolkata flats and new towers: none in the house categories.
- The Bengal chala roof shape; thatch against tile shares by district.
