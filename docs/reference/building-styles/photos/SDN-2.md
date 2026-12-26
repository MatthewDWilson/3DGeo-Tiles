# Photo colour check: Sudan (sdn-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../sdn/`): 40 photos from Houses in Sudan, Streets in Khartoum, Buildings in
  Khartoum, Streets in Sudan, Villages in Sudan; 13 readings from 12 photos, all cell-grid only.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls: Omdurman,
  Kassala, Buildings in Sudan, Karima, Wad Madani. No first-pass category reused; titles and sha1
  checked against `../sdn/provenance.csv`. 40 thumbnails (800 px). Every request returned 200; no
  refusal, no STOP.
- Mix (40): 12 Kassala and Toteil (shops, thatch houses, an aerial of Mukram, the centre from a
  roof, mountains), 9 Karima (town views, outskirts, a market, 2 homestay interiors), 5
  Gedaref (a six-storey block, a green villa wall, streets), 4 Khartoum or Omdurman (Tuti
  Island, Almohandseen, Alardah Road), 3 Wad Madani (roads, a hospital gate at night), 3 Darfur
  and Kordofan village huts, 4 other (Ed Damer shrine, Nubia brick shelter, a desert building,
  a roadside stop). Gedaref files sit in "Buildings in Sudan"; they show Gedaref, Sudan.
- **9 box readings from 8 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 16 boxes dropped (shade sides, dusk, sky in thatch, windows). Sheets
  `sheets/g0..g36.jpg`. Lightness +-10%.
- **Combined: 80 photos, 22 readings from 20 photos** (first pass cell-grid; second pass boxes).

## By class (measured; [2] = added by the second pass)
- **Mud (jalous) walls** [2]: Toteil (Kassala) shop, sunlit #8c674d #7d5d43; Karima town view
  #a1886a; Karima mud-brick walls dark brown by eye (shade only). First pass: Al-Karafab #c6a87f
  #c8a880 #bfa27b. The two passes differ by place: Kassala and Karima walls are browner.
- **Brick** [2]: Tuti Island brick pier, yellow-brown #a2784c; Northern State brick shelter, pale
  #e3be92 (hard sun, may be sun-dried brick). First pass: Atbara buff-brown #a68b74 #9e856f.
  No second-pass photo shows the orange-red #a8603e brick that holds most of the current weight.
- **Rendered town buildings** [2]: Gedaref six-storey block, sunlit peach-cream #ebd4b5 (the
  shade side reads ochre by eye); cream arcade shop #cdb698; Gedaref villa wall bright green
  #73933c; Kassala neighbour teal by eye. First pass: cream #d5caa9 #d1c5a9; yellow-ochre shop.
- **Roofs** [2]: Kassala flat concrete roof #947d69 (dusty); the Kassala centre view shows flat
  dust-brown roofs by eye; no sheet roof measured.
- **Thatch** [2]: Toteil and Darfur tukul thatch grey-brown by eye (boxes caught sky).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| sdn brick looks (hosh house, hosh row, room row, zinc house, bare-brick flats, warehouse, workshop, farm brick house) (wall) | #a8603e:.32 #b87450:.25 #94502f:.15 #c48a62:.10 #a08670:.10 #8f705a:.08 | first pass buff-brown #a68b74 #9e856f (cells); **[2]** yellow-brown #a2784c | #a8603e:.22 #b87450:.18 #94502f:.10 #c48a62:.10 #a08670:.18 #8f705a:.10 #a2784c:.12 | **[2]** a third photo (Khartoum, Tuti) is browner than the red; **single photo** in pass 2; Khartoum brick districts still not seen |
| sdn-jalous-house, sdn-mud-row-house, sdn-tukul, sdn-farm-jalous-house, sdn-farm-tukul, sdn-farm-store (wall) | #b89a70:.35 #a88860:.25 #c9ac82:.25 #9a7a56:.10 #dcb888:.05 | first pass #c6a87f #bfa27b (cells); **[2]** Kassala #8c674d #7d5d43, Karima #a1886a | #b89a70:.30 #a88860:.22 #c9ac82:.20 #9a7a56:.10 #dcb888:.03 #8a6a50:.15 | **[2]** adds the darker brown mud of Kassala and Karima; 2 photos; Karima reading is a distant view |
| sdn-family-flats, sdn-shop-flats-above, sdn-storeyed-row-house (wall) | #ece4d0:.35 #e6d8b0:.30 #d9c8a0:.10 #c9d8c0:.10 #b9cfe0:.10 #d4c8a8:.05 | first pass cream; **[2]** Gedaref peach-cream #ebd4b5, ochre by eye | #ece4d0:.30 #e6d8b0:.25 #d9c8a0:.10 #c9d8c0:.10 #b9cfe0:.10 #ebd0b0:.10 #d4c8a8:.05 | **[2]** one peach block; **single photo** |
| sdn-souq-shop-row (wall) | #ece4d0:.37 #e6d8b0:.30 #b9cfe0:.10 #c9d8c0:.10 #d9c8a0:.10 #e0ac50:.03 | first pass yellow-ochre shop; **[2]** cream arcade #cdb698, teal neighbour by eye | no change | supports the cream base; the teal and green accents are already present as pale tints |
| sdn-villa (wall) | #ece4d0:.40 #e6d8b0:.30 #f2efe6:.20 #c9b89a:.10 | **[2]** Gedaref villa green #73933c | no change | **single photo**; a bright green villa is an outlier, note only |
| flat concrete roofs (most looks) | #a39f97:.50 #8e8e8a:.30 #b8b2a6:.20 | **[2]** Kassala dusty roof #947d69; dust-brown roofs by eye in the town view | #a39f97:.35 #8e8e8a:.25 #b8b2a6:.15 #9a8470:.25 | **[2]** one measured roof plus eye judgement of the same view; **single photo** |

## What the photos cannot settle
- Khartoum and Omdurman residential brick: still not seen close up (Omdurman listing was mostly
  mosques and markets).
- Nubian lime-washed houses: no new photo.
- Thatch and sheet roofs: by eye only.
- Provenance: `provenance.csv` (40 rows).
