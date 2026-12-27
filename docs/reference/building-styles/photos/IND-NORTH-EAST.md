# Photo colour check: ind-north-east 0.1.1 (Assam, Meghalaya, Sikkim, Mizoram, Arunachal and others), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Assam-type houses", "Houses in Manipur", "Houses in Nagaland" missing; "Villages in Meghalaya" and
  "Villages in Nagaland" hold sub-categories only; "Houses in Tripura" 1 file). 6 generator calls: Houses in
  Assam, Villages in Assam, Houses in Meghalaya, Houses in Sikkim, Houses in Mizoram, Houses in Arunachal
  Pradesh. 39 thumbnails (800 px; the list held 39 usable titles), all 200; no refusal, no STOP.
  `provenance.csv`. No Manipur, Nagaland or Tripura photo.
- Mix: 16 Assam (Majuli 3, Kamrup, Tezpur, Goalpara, Karbi Anglong, Silchar, Jatinga 2, villages), 5
  Meghalaya (Mawlynnong 3, Nongriat area, Garo), 7 Sikkim (Lachung 2, Gangtok, Namchi, Rinchenpong, West
  Sikkim 2), 7 Mizoram (Aizawl, Lunglei, Reiek 2, Kelsih, Zawngling, Andermanik), 3 Arunachal. Unused: Tezpur
  house (night lights), Garo house interior, Jairampur and Kardilli (field or deep shade), Lachung (film cast),
  Gyalshing (orange cast), West Sikkim landscape, Mawlynnong road, Majuli (mist).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Assam-type and timber house walls** (added `ind-assam-type-house`, `ind-assam-type-farmhouse`): bare
  bamboo or ekra panels Mising stilt house #896f5f, Chitadar (Majuli) weathered bamboo #605957, Karbi
  bamboo fence #6c5a47 and mud wall #70613d, Village House 24 bamboo-mud #765b34 (sunset cast); painted:
  Telam pale blue-white #a5b1bc, Old Assam Type house deep blue #5f698c, Assam's Traditional Abode peach
  #c49b95 and green #848a6d, Reiek (Mizoram) mint #849f99, Gangtok mint #9db8ac and grey #8c908a, Silchar
  pink-mauve #87727d (far), Nongrimmaw grey-white #a19b9a. **eye** wall count (16 houses): bare bamboo or
  timber 6, white or grey 3, mint or green 3, blue 2, peach or pink 2.
- **Corrugated roofs**: new pale blue #90b2cb (Chitadar), weathered grey #636264-#909291 (Mising), dark #5d5a5e
  (Telam), rusted grey #696c75, Gangtok rust-red #977a69-#b08171, Mawlynnong maroon #917889-#987a8d, Reiek
  maroon #594a51, Village Life rust #b7927e, Lunglei green #79715d. **eye** sheet roof count (20): grey or
  galvanised 8, rust-red or maroon 6, blue 2, green 2, rust-brown 2.
- **Thatch**: Kamrup fresh thatch #dbbb97 (bright sun, cells #b39d7f-#fbe9c9), Karbi #96816e.
- **Concrete hill-town houses**: Kelsih #9b9b92, Andermanik #988d7a.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-assam-type-house (wall, added) | #f3f0e8:.30 #efe6cf:.15 #cdbb94:.15 #a9c8dc:.15 #cfe0c8:.15 #e6c3c3:.10 | bare bamboo 6, white/grey 3, mint 3, blue 2, peach 2 of 16 | #f3f0e8:.15 #e6e2da:.10 #cdbb94:.10 #8a7260:.15 #6a605a:.10 #a9c8dc:.10 #5f6f95:.05 #9db8ac:.10 #cfe0c8:.05 #e6c3c3:.10 | unpainted bamboo and timber missing; mint is the commonest paint after white; **eye count 16 + cell-grid 10** |
| ind-assam-type-house (roof, added) | #9fa4a6:.30 #9b3b2f:.25 #3f6b4a:.20 #3c5f8a:.15 #6f7376:.10 | grey 8, rust/maroon 6, blue 2, green 2, rust-brown 2 | #9fa4a6:.25 #6f7376:.20 #8a5a5a:.20 #a87a68:.10 #3c5f8a:.10 #3f6b4a:.10 #90b2cb:.05 | reds are maroon or rust, not #9b3b2f; green over-weighted; **eye count 20 + cell-grid 9** |
| ind-assam-type-farmhouse (wall, added) | #cdbb94:.30 #e8e2d2:.25 #b08a62:.20 #f3f0e8:.15 #8a6a48:.10 | bamboo #605957-#896f5f, mud #70613d | #8a7260:.30 #cdbb94:.20 #b08a62:.15 #6a605a:.15 #e8e2d2:.10 #f3f0e8:.10 | farm bamboo reads darker and greyer; **cell-grid, 4 photos** |
| ind-assam-type-farmhouse (roof, added) | #9fa4a6:.40 #9b3b2f:.20 #6f7376:.20 #9a8660:.20 | sheet as above; thatch #96816e, fresh thatch #dbbb97 | #9fa4a6:.30 #6f7376:.20 #8a5a5a:.15 #9a8660:.20 #c8a880:.15 | fresh thatch is light gold; **fresh thatch single photo** |
| ind-kutcha-house, ind-mud-thatch-hut (taken over) | mud #b08a62 #c9a57a | Karbi mud #70613d (shade-mixed) | no change | **single photo** |
| ind-rcc-house-*, hill-town blocks (taken over) | country | Kelsih grey #9b9b92, Aizawl pastels (far) | no change | region does not clearly differ |

## What the photos cannot settle
- Manipur, Nagaland, Tripura: no photo. Shillong and Aizawl concrete towns only from afar.
- Stilt houses (Mising chang ghar): not expressible in the format.
