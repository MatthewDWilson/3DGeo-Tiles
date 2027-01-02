# Photo colour check: Nigeria (nga-country 0.2.0), second attempt (25 Dec 19:00 UTC)

## What was fetched
- 6 generator calls: Houses in Nigeria, Residential buildings in Nigeria (3 files), Houses in
  Lagos (it holds Lagos, Portugal; nothing used), Streets in Lagos State (empty), Houses in
  Abuja (2 files). 32 thumbnails (800 px) downloaded (`provenance.csv`); 33 were listed, but two
  Katampe titles share one file name, so the second was skipped. No refusal.
- Usable for colour: about 22. Dropped: interiors and kitchens, a hilltop duplex far off, a
  shaded backyard, a portrait-format flat interior.
- Mix: strongly rural. 20 village houses (Cross River 12, Enugu/Anambra area 4, Adamawa 1, Kogi
  or Kaduna 1, others), 4 town or estate houses (Abuja Katampe, Karu, Ikeja, a gated house),
  2 blocks (UNILAG high-rise, Gidan Waya). No Lagos or Kano street scene.
- Sheets: `sheets/g0.jpg`, `g12.jpg`, `g24.jpg`, `g27.jpg`; boxes `sheets/c1.jpg`; specs
  `sheets/spec.txt`, `spec2.txt` (35 boxes, 27 kept). Treat lightness as +-15%.

## By class (measured)
- **Village mud houses (12 measured)**: brown laterite mud #9f7a61, #8a6f5b, #7e5e4f, #6d503f
  (shaded), grey-brown #908276, #8b7e72; median about #8a6f5b. Several are plastered with cement
  and painted: green #666647 (shaded), white #dcd4c8.
- **Roofs, village (11)**: corrugated zinc, rusted; in sun it reads pale pinkish grey with rust
  (#c6b3a5, #c1b0aa, #cda997, #a98e88, #efd9cb glare), one darker rusty sheet #835641; new
  galvanised zinc #e0e4e2, #dbe0e2; aluminium #ced4d3 (Adamawa); palm thatch 3 (#b2a49a, Cross
  River). Red-brown rust is a minority of the sheet area.
- **Town and estate houses (5)**: cream or beige render (#868173, #888480 incl shade), off-white
  #afa8a3, yellow paint with orange base #aa8447 (gated house), pink-beige fence #aa7f5b; roofs
  red pressed-metal tile #b56d5b, dark grey-blue tile #363e4c (Abuja), pale grey metal #a9acb1,
  brown shingle #433a3f.
- **Blocks (2)**: Gidan Waya bare grey block #8b998e with blue metal roofs #84a4bc; UNILAG
  high-rise red and white (box too mixed).
- Shops, offices, warehouses: no usable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| nga-mud-house-zinc, nga-village-mud-house, nga-old-town-mud-row (wall) | #a8744a:.5 #c09060:.3 #8a5a44:.2 | darker, greyer laterite mud, median #8a6f5b | #8a6f5b:.35 #a8744a:.25 #7e5e4f:.2 #908276:.1 #c09060:.1 | 12 measured mud walls are darker and less orange |
| nga-mud-house-zinc, nga-rooming-house, nga-row-of-rooms, village looks (roof) | #8e8e8a:.4 #8a4a30:.35 #b9bdc1:.25 | rusted zinc reads pale grey with rust; red-brown is a minority | #a8a09a:.35 #b9bdc1:.25 #8e8e8a:.15 #9a6a54:.15 #8a4a30:.1 | #8a4a30 at .35 is too dark and red for sunlit old zinc |
| nga-village-block-house, nga-block-bungalow (roof) | #b9bdc1:.5 #8e8e8a:.3 #8a3a30:.1 #3f6a4a:.1 (village) | new zinc and aluminium bright, blue sheets on estates | #c9cdcf:.35 #b9bdc1:.25 #8e8e8a:.15 #a8a09a:.1 #8a3a30:.08 #4a7aa0:.07 | new sheet is brighter; blue roofs seen (Gidan Waya, Adamawa trim) |
| nga-block-bungalow, nga-village-block-house (wall) | cream, white, peach, yellow, green, pink | white, cream, green paint, yellow with orange base | no change | photos agree with the palette |
| nga-duplex, nga-terrace-duplex (roof) | #8a3a30:.25 #2f5a8a:.2 #3f6a4a:.15 #6b4a32:.15 ... | Abuja: dark grey tile, red pressed metal, pale grey metal | add #363e4c:.15 (from #3f6a4a and #6b4a32) | dark grey tile common on Abuja houses |
| nga-mud-thatch-house (roof) | #9a8a68:.5 #7a6a50:.5 | palm thatch weathered grey #b2a49a | #9a8a68:.35 #7a6a50:.35 #a89a8c:.3 | weathered palm thatch is greyer |
| nga-unrendered-block-house, nga-unrendered-flats | #a8a59c:.7 ... | bare block #8b998e (one photo) | no change | consistent |
| northern compounds, Lagos flats and towers, shops, offices, warehouses | as current | 0-1 photos | no change | not settled |

## What the photos cannot settle
- Lagos, Ibadan, Kano: no street-level photo; the Lagos categories resolve to Lagos, Portugal.
- The north (Kano, Sokoto mud architecture, flat mud roofs): absent apart from Adamawa.
- Apartment blocks, towers, shops, plazas, offices and warehouses: no usable photo.
- The sample is dominated by one contributor's Cross River village series.
