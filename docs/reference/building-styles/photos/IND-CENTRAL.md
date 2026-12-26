# Photo colour check: ind-central 0.1.1 (Madhya Pradesh, Chhattisgarh), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Houses in Chhattisgarh" 6 files, "Villages in Chhattisgarh" 2, "Streets in Indore" 4). 6 generator calls:
  Houses in Madhya Pradesh, Villages in Madhya Pradesh, Houses in Chhattisgarh, Villages in Chhattisgarh,
  Buildings in Bhopal, Streets in Indore. 36 thumbnails (800 px; only 36 usable titles in the listings),
  all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 26 MP (Gwalior 3 incl. 2 old plates, Panna 3, Omkareshwar, Khajuraho, Chanderi, Murena, Bhopal 7,
  Indore, villages), 6 Chhattisgarh (Bastar 2, Bilaspur, Kapsi, a Raipur-area house, a village). Unused:
  2 printed plates (monochrome), 4 Bhopal city or lake views, 3 hazy landscapes, 2 traffic scenes, a gate.
  Chhattisgarh is thin.
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Village house walls** (added `ind-mud-country-tile-house`): blue and aqua limewash on mud or brick is the
  commonest finish: Omkareshwar mint #94c5a4 and sky blue #9aced8, a Gwalior-area house deep aqua #3d706f
  (cells #265f67-#427171), "Rural India" blue limewash on mud #62889a, People of MP 07 aqua #4b7970
  (overcast) with lilac #4c434f, People of MP 08 blue #5e737f, Chanderi teal #374947 (shade). Unpainted: Panna
  grey mud render #877e70, a north MP mud hut #5f432e, Bastar dry-stone wall #7e6750. Painted light: Chanderi
  pink-white #c8b1b6, Khajuraho white #999997 and yellow #af9471, Raipur-area cream #9f988e.
  **eye** wall count (18 village houses): blue/aqua/teal 8, bare mud or stone 5, white or cream 3, pink or
  lilac 2 (yellow 1 also seen).
- **Country-tile roofs**: Salaiya #82767c, Panna #959593 (lit) to #494847 (shade), Panna 21 #554935, Singod
  roofscape #796d69, Bastar #8f8a88 and #82796c, People of MP 08 #6e6557, Bilaspur #716058. Grey to
  grey-brown with a mauve tint; none reads as orange.
- **Thatch**: north MP fresh thatch #c1a788.
- **Rubble stone**: Omkareshwar laterite-like rubble #a6795a.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-mud-country-tile-house (wall, added) | #b08a62:.35 #e9d9b8:.25 #c9a57a:.15 #f3f0e8:.10 #a9c8dc:.08 #8a6a4a:.07 | blue/aqua 8, mud/stone 5, white/cream 3, pink/lilac 2 of 18 | #8a7e70:.20 #b08a62:.15 #e9d9b8:.10 #8ab8c0:.15 #5e8a8c:.10 #94c5a4:.08 #5f4a36:.08 #f3f0e8:.07 #c8b1b6:.07 | blue-green limewash is the region's signature and is nearly missing; bare mud reads greyer; **eye count 18 + cell-grid 10** |
| ind-mud-country-tile-house (roof, added) | #8a4a35:.35 #6a4a42:.30 #7a5040:.20 #a8563a:.15 | grey to grey-brown tile #554935-#959593 | #807470:.30 #6e6557:.25 #8f8a88:.15 #6a4a42:.15 #8a4a35:.15 | hand-made tile weathers grey; current is too red; **cell-grid, 8 photos** |
| ind-tiled-farmhouse (roof, taken over; 0.35 here) | #a8563a:.30 #8a4a36:.25 #6a4a42:.25 #c47a5c:.20 | as above | same as the mud tile house roof | region clearly differs; **cell-grid, 8 photos** |
| ind-tiled-farmhouse, ind-tiled-roof-house (wall, taken over) | #e8e2d2:.40 #d9c9a0:.30 #c9a57a:.20 #a9c8dc:.10 | blue/aqua common | #e8e2d2:.30 #d9c9a0:.20 #c9a57a:.15 #8ab8c0:.20 #5e8a8c:.15 | as for the added look; **eye** |
| ind-mud-thatch-hut (taken over) | thatch #9a8660:.60 #7d6c4c:.40 | fresh thatch #c1a788 | no change | **single photo** |
| ind-rcc-house-*, Bhopal blocks (taken over) | country | Bhopal pink and cream blocks (far) | no change | not settled |

## What the photos cannot settle
- Chhattisgarh plains villages (only Bastar and two towns).
- Tile against thatch shares; flat-roof towns from above.
- Whether the blue limewash is as common in Chhattisgarh as in MP.
