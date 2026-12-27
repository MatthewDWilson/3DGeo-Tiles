# Photo colour check: ind-himalaya 0.1.1 (HP, UK, J&K, Ladakh), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in two shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Vernacular architecture of Himachal Pradesh", "Houses in Kinnaur", "Houses in Kullu district", "Houses in
  Spiti" missing; "Houses in Jammu and Kashmir" empty). 6 generator calls: Houses in Himachal Pradesh, Houses
  in Uttarakhand, Villages in Himachal Pradesh, Houses in Ladakh, Villages in Ladakh, Villages in Uttarakhand.
  40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 20 Himachal (Kullu, Manali, Mandi, Kangra, Shimla, Kinnaur, Spiti, Solan, Malana aerial), 15 Uttarakhand
  (Garhwal and Kumaon villages), 4 Ladakh (Drass, Kargil, Hanle), 1 Kasauli lane. About 10 are landscapes with
  houses too small to read (Dalhousie, Fagu, Bashisht, Chhatru, Jalali, Batseri, Pooh); Demul (Spiti) has a
  strong blue cast and Thantoli is in shade: both unused for values. No Kashmir valley photo.
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells on the 800 px image, linear-light mean), lit cells only;
  +-15% lightness. **eye** = counted on the contact sheets, no value.

## Samples (cell-grid)
- **Slate and stone-slab roofs** (`ind-himalayan-slate-house`, `ind-hill-stone-farmhouse`): Doohaki (Mandi)
  #9fa2a0 (cells #8a8d88-#b8bab7), abandoned HP house slate stack #8d8e8a, Dhanoli (UK) #817d7b, Manali
  #a8a2a0, Andkil (UK) #66676b (overcast). Malana aerial, whole roofscape #aeaaa5 (cells #a0a09b-#c4c0bf;
  weathered slate and sheet mixed, **single photo**).
- **Rubble stone and mud-stone walls**: Thundal (Shimla) stone plinth #736d57, Drass mud and stone #867e7b,
  Hundurman (Kargil) #938371, Almora 1960 house #9e9893 (with lichen). Timber upper storeys (Thundal kath-kuni)
  #b0835a (cells #9d764f-#c69365): **single photo**, but orange-brown deodar is common on the sheets (eye, 4).
- **Plastered hill houses** (`ind-hill-sheet-roof-house`): Kasauli white #c4c0b7, Khola (Garhwal) cream
  #dedccd with red balcony band #e3878c, Hanle whitewash #b5ad99 (low sun), Hamirpur grey stone-render
  #a89f85, Dudhla mauve-pink #716879 (backlit; pink by eye), Ransi pale green lime #859087 (shade), Manali
  bare brick #867467.
- **Sheet roofs**: galvanised or pale grey #a6acab-#b0b6b7 (Manali), pale blue #a2abb3 (Hundurman), blue-grey
  #6b7386 (Dudhla), dull red #987f70 (Hamirpur), red and pink roofs in Kalpa (cells #b77680-#d0a59c).
  **eye** count of sheet roofs on the sheets (12 photos): grey or galvanised 6, red 5, blue-grey 4, green 2.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-himalayan-slate-house, ind-hill-stone-farmhouse (roof slate/stone slab, added) | #6f7376:.40 #5f6366:.30 #8a8a84:.30 | weathered slate #817d7b-#a8a2a0, Malana roofscape #aeaaa5 | #9a9c98:.35 #8a8a84:.30 #aaa7a2:.15 #6f7376:.20 | lit slate reads mid-grey, lighter than #5f6366; **cell-grid, 5 photos** (+1 aerial, single photo) |
| ind-himalayan-slate-house (wall, added) | #9a8c78:.35 #7a6a58:.25 #8f8a7d:.20 #b5a58a:.10 #f3f0e8:.10 | stone #736d57-#9e9893, timber upper #b0835a, some whitewash | #9a8c78:.30 #7a6a58:.20 #8f8a7d:.20 #a8805a:.15 #f3f0e8:.15 | kath-kuni timber courses not covered; **timber: single photo + eye 4** |
| ind-hill-stone-farmhouse (wall, added) | #9a8c78:.40 #7a6a58:.30 #8f8a7d:.20 #e8e2d2:.10 | Ladakh mud-stone #867e7b-#938371 | no change | fits #8f8a7d-#9a8c78 |
| ind-hill-sheet-roof-house (roof, added) | #9b3b2f:.30 #3f6b4a:.25 #9fa4a6:.25 #5b6e8c:.20 | grey/galvanised 6, red 5, blue-grey 4, green 2 (eye) | #9fa4a6:.30 #9b3b2f:.25 #6b7386:.20 #b0b6b7:.10 #3f6b4a:.15 | green over-weighted, plain sheet under-weighted; **eye count, 12 photos** |
| ind-hill-sheet-roof-house (wall, added) | #f3f0e8:.30 #efe6cf:.25 #cfd8c8:.15 #e8c9a0:.15 #d9c98f:.15 | white/cream 4, grey render 1, pink 1, pale green 1 | #f3f0e8:.30 #efe6cf:.25 #cfd8c8:.15 #e8c9a0:.10 #d9c98f:.10 #d8b8c8:.10 | a pink-mauve wash seen (Dudhla, Kalpa); **eye + 1 backlit cell-grid** |
| ind-hill-stone-farmhouse (roof, added) | #6f7376:.40 #9fa4a6:.30 #9b3b2f:.15 #3f6b4a:.15 | slate as above, pale blue sheet (Kargil) | #8a8a84:.35 #9fa4a6:.30 #9b3b2f:.15 #a2abb3:.10 #3f6b4a:.10 | lighter slate; pale blue sheet in Ladakh; **cell-grid, 4 photos** |
| looks taken over from ind-country | as country | Manali bare brick #867467 (one) | no change | region does not clearly differ |

## What the photos cannot settle
- Kashmir valley (brick-and-timber houses, tin roofs) and Jammu: no photo.
- Ladakh's flat mud roofs (not expressible) seen from the side only.
- The share of flat-roofed concrete houses in valley towns: Dharamshala and Dehradun views too far.
