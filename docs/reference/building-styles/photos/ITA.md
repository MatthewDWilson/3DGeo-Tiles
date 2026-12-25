# Photo colour check: Italy (ita-country 0.2.0), second attempt (25 Dec 18:45 UTC)

## What was fetched
- 6 generator calls (category + imageinfo in one request): Houses in Italy (50 files), Apartment
  buildings in Italy (4), Farmhouses in Italy (21, mostly maps and 1970s black-and-white), Shopfronts
  in Italy (2), Detached houses in Italy (0), Residential buildings in Italy (17). 40 thumbnails
  downloaded (`provenance.csv`). No refusal.
- Dropped before sampling: 1 mock-up shop sign, 1 black-and-white photo, 1 night/interior photo, 2
  distant farm views, 1 colour-cast scan, 1 backlit block, 1 snow scene. 29 photos sampled, 47 boxes.
- Mix: 9 old-town (borgo) houses and palazzi (Campania, Basilicata, Liguria, Lazio, Tuscany, Emilia),
  8 Alpine houses (South Tyrol, Friuli, Aosta, Piedmont, Lombardy), 3 villas (Veneto, Lombardy, Emilia),
  4 rows (Veneto, Emilia, Comacchio, Burano), 3 apartment blocks, 3 farms, 2 shops.
- Sheets: `sheets/g*.jpg` (contact), `q*.jpg` (gridded), `b*.jpg`, `c*.jpg`, `z1.jpg` (boxes and zooms);
  final spec `sheets/spec3.txt`, values `sheets/samples3.txt`. Lightness +-10% (exposure, sky).

## By class (measured)
- **Villas and houses, render (7)**: yellow or ochre 5 of 7: #d0c9a4, #cca578, #c4a480, #c3a36f,
  #b7924f; cream #dcc7a9, #a89d93 (Bozen). Strong saturated yellow #e3c078 never measured in sunlight.
  Roofs: weathered clay brown-red #9b7475, #86413c, pale weathered #b29c9e; dark brown tile #786969.
- **Old towns, borgo and palazzi (9)**: weathered grey or grey-beige render 4 of 9: #73777a, #9f9378,
  #afa4a8, #9b9a95; ochre #a08762 (overcast), beige #b09a74; strong orange-red #fe6a40 (Liguria) and
  #c98364 (Ferrara); tuff #baafa5. Old clay roofs mostly brown, mossy or grey; not measurable cleanly.
- **Rows (4)**: salmon #b1886b; painted fishing-village colours (Burano green #22ae8a, Comacchio pink and
  grey); Canove (Veneto plateau) pink, red and green-grey render (overcast #714e4d, #533932, #5d6152).
- **Alpine (8)**: white and cream render #f3ede3, #d2cfcf, ochre #cdbb9b; grey rubble #8c9093,
  whitewashed rubble #c4c4bb, #a48c80; timber upper storeys dark brown (Bozen, Malborghetto). Roofs:
  stone slab #615d58 to #9f8f8a, dark brown tile #625346, #786969, faded red metal #cc9294, grey metal.
- **Apartments (3)**: grey render #9b9999 (Lombardy), grey-white balcony bands #95958d (Rome), face
  brick #bb9075 (Camerino, overcast and wet: lighter and more orange than #a8573c).
- **Farms (3)**: rubble stone #86857b with stone-slab roof #615d58; weathered render #afa4a8; white
  render farm-villa with red tile #86413c.
- **Shops (2)**: weathered dark ochre #4a382c (shaded); grey-render ground-floor shop (Cesano).
- No industrial, office or tower photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ita-villetta-intonaco, ita-casa-capanna-intonaco, ita-villetta-a-schiera, ita-bifamiliare, ita-palazzina-intonaco, ita-negozio-intonaco, ita-casa-bottega (wall) | #e8d8b0:.29 #e3c078:.21 #f1ead8:.21 #d9a06a:.14 #d98f78:.07 #c97a5a:.07 | ochre muted #c3a36f-#cca578; cream; grey render in 6 of 29 | #e8d8b0:.25 #f1ead8:.18 #e3c078:.12 #c9a87a:.12 #d9a06a:.11 #d98f78:.06 #c97a5a:.06 #c8c4ba:.1 | no grey in pack; sunlit yellows less saturated than #e3c078 |
| same looks (roof) | #b5683c:.4 #c98a5a:.3 #9c5a3c:.2 #a8785a:.1 | weathered brown-red #9b7475 #86413c; pale #b29c9e; few bright | #b5683c:.25 #9c5a3c:.25 #8a5a50:.2 #a8785a:.15 #c98a5a:.15 | bright new orange tile not dominant |
| ita-casa-di-borgo-intonaco, ita-palazzo-ottocento (wall) | #e3c078:.3 #e8d8b0:.3 #d9a06a:.2 #d98f78:.1 #c97a5a/#c8b89c:.1 | weathered grey-beige 4 of 9; ochre; some strong orange-red | #e8d8b0:.25 #e3c078:.2 #d9a06a:.15 #a8a294:.15 #c98364:.1 #d98f78:.08 #c97a5a:.07 | old-town render greys with age |
| ita-casa-pietra, ita-casa-di-borgo-pietra, ita-casale-pietra (wall) | #b8a88c:.4 #a89878:.3 #c8b89c:.2 #8f8676:.1 | rubble grey #86857b #8c9093; tuff #baafa5; whitewash #c4c4bb | #b8a88c:.3 #a89878:.2 #8c8a82:.25 #c8b89c:.1 #8f8676:.15 | measured stone greyer, less yellow |
| ita-casa-alpina (wall, roof) | wall #f1ead8:.6 #e8d8b0:.3 #d8d4cc:.1; roof #6f6a64:.4 #8a4a3a:.3 #8f8676:.3 | white/cream render; dark timber tops; slab and dark brown tile | wall: no change; roof: #6f6a64:.35 #8a4a3a:.2 #8f8676:.25 #625346:.2 | dark brown tile common in South Tyrol |
| ita-schiera-mattoni, ita-condominio-cortina, ita-cascina-mattoni (wall) | #a8573c:.4 #b5683c:.3 #8f4a36:.2 #c98a5a:.1 | one modern face-brick block #bb9075 | #a8573c:.35 #b5683c:.25 #8f4a36:.15 #c98a5a:.1 #b88a6a:.15 | one photo only: weak evidence |
| ita-condominio-anni60 (wall) | #e8d8b0:.3 #d8d4cc:.3 #e3c078:.2 #d9a06a:.1 #c8c4ba:.1 | grey render and grey-white bands | no change | greys already present |
| ita-casa-colonica-intonaco (wall) | #e8d8b0:.36 #e3c078:.27 #d9a06a:.18 #d98f78:.09 #b5553c:.09 | weathered render #afa4a8; white farm-villa | #e8d8b0:.3 #e3c078:.2 #d9a06a:.15 #d98f78:.08 #b5553c:.07 #c9c2b8:.2 | weathered pale grey not covered |
| ita-casa-sud-tetto-piano, ita-casa-bassa-sud, ita-masseria, ita-villa-*, offices, industrial, towers | as current | 0 to 1 photos each | no change | not settled |

## What the photos cannot settle
- The south (Apulia, Sicily, Sardinia: flat roofs, white masserie): almost no photos in these categories.
- Apartments, shops, offices, industrial sheds and towers: 0 to 3 photos each.
- Roofs: street photos show roofs at grazing angles; several boxes caught sky reflection and were
  discarded. Roof shares are judgement backed by 9 usable roof samples.
- Regional shares: the sample leans to the Alps and old towns; suburban 1970-2000 housing, the commonest
  stock, has 4 photos.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
