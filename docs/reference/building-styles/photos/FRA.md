# Photo colour check: France (fra-country 0.2.0), second attempt (25 Dec 18:00 UTC)

## What was fetched
- Category listings reused from the first attempt (`api/cat_*.json`: Houses, Row houses, Townhouses,
  Detached houses, Farmhouses, Neo-Provençal houses in France). New API calls: 1 imageinfo call for
  50 titles, 3 generator calls (Apartment buildings in France, Shopfronts in France, Industrial
  buildings in France; the last returned no files). 40 thumbnails (800 px) downloaded. No refusal.
- Mix: 9 northern row houses (Nord, Amiens), 8 Paris-area townhouses, 9 old-town houses (Ariège,
  Poitiers, Cher, Ivry, Chalon, Ardèche), 3 suburban or workers' houses, 3 Riviera villas, 2 farms,
  3 apartment blocks, 3 shops. Sheets: `sheets/s1.jpg`, `s2.jpg`; sampled boxes drawn in
  `sheets/c1.jpg`, `b*.jpg`; final box spec `sheets/spec3.txt`. Provenance: `provenance.csv`.
- Samples are linear-light box means converted to sRGB. 44 usable samples; boxes that hit sky, shade
  or windows were dropped. Exposure and sky light vary, so treat lightness as +-10%.

## By class (measured)
- **Row houses, north (9 photos)**: brick 8 of 9 (1 painted). Brick incl. mortar, sunlit #ac8354,
  #a78267; mixed or overcast #958777, #8b7e72, #a3907d, #938e8c, #a7968a. Roofs: weathered clay
  #896b67, #877f76, dark grey-brown #686069; dark concrete or slate tile #50535a, #5c6263; bright new
  orange tile on 2 streets (Faches, Lambersart). Painted fronts: cream #e6e1d5, orange-red.
- **Townhouses, Paris area (8)**: white or cream render #f7f6f6, #ccceb8; pink render 2 of 8; brick
  #a3907d; slate mansards #979da8 (sky-lit) to #929294.
- **Houses, old towns (9)**: grey or weathered render (5 of 9) #9f9d9b, #a19d9e, #c9c7c6, #7b7977
  (overcast); beige #958a7c, #7f6c60; stone #907f6c; old flat tile roofs brown-grey #6a5b59,
  #5c545b, weathered #95898d; slate in Poitiers.
- **Suburban and workers' houses (3)**: cream render #ccc4b3, #ded1b0; pale orange tile #d5a78c.
- **Riviera villas (3)**: white and cream render, pale clay roofs; boxes in shade, not measured.
- **Apartments (3)**: 1960s HLM off-white; Alpine block salmon render #d3afaa with grey metal roof
  #8f8f94; Brest tower white.
- **Shops (3)**: ground floors painted strong red (#6b3a38) or green; upper floors cream #fbf0db;
  Lille block red render panels #ad8078.
- **Farm (2)**: pisé farm in Ain, earth brown #655037; limestone farmstead (Hérault) #a69165.
- No industrial photograph was obtained.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| fra-maison-brique-nord, fra-commerce-brique (wall) | #9c4a36:.5 #b5583a:.25 #6e3b30:.2 #c9a86a:.05 | brick + mortar lighter, browner: #ac8354 #a78267 #958777 #8b7e72 | #a8764f:.35 #9a6a55:.3 #8b6f60:.2 #b5583a:.1 #c9a86a:.05 | all 7 brick samples lighter and less red than #9c4a36 |
| fra-maison-brique-nord (roof) | #a5492f:.4 #b5683c:.3 #7a3b2a:.2 #6b4a3a:.1 | weathered clay brown-grey, dark tile, some new orange | #8a6a62:.35 #686069:.2 #50535a:.2 #b8673c:.25 | red #a5492f not seen on old Nord roofs |
| fra-maisons-en-bande (wall) | #f2efe6:.35 #e8dcc0:.35 #d9c9a8:.2 #c9c6bd:.1 | cream #e6e1d5 #ded1b0; brick in the north | #f2efe6:.35 #e8dcc0:.2 #d9c9a8:.2 #c9c6bd:.1 #a8764f:.15 | 8 of 9 northern rows are brick |
| fra-maison-ancienne-enduite, fra-maison-de-ville-crepi (wall) | ... #ead9a0:.1 #d9b67a:.08 #c9c6bd:.07 | grey weathered render in 5 of 9 old-town photos | #e8dcc0:.3 #f2efe6:.22 #d9c9a8:.2 #c9c6bd:.12 #a8a39c:.1 #ead9a0:.03 #d9b67a:.03 | old render is greyer than the pack |
| same (roof) | #a5492f:.4 #7a3b2a:.2 ... | old flat tile brown-grey #6a5b59 #5c545b #95898d | replace #a5492f:.4 by #7a5a50:.25 + #a5492f:.15 | bright red is new tile only |
| fra-pavillon-crepi-ardoise, fra-maison-de-ville-ardoise (roof) | #4a4f57:.6 #3d3f43:.4 | slate #5c6263 #50535a; sky-lit #929294 #979da8 | #5a6066:.5 #4a4f57:.3 #7d838c:.2 | measured slate lighter than #3d3f43 |
| fra-pavillon-crepi-tuile (roof) | #a5492f:.4 #b5683c:.3 #7a3b2a:.2 #6b4a3a:.1 | suburban pale orange tile #d5a78c | #a5492f:.4 #b5683c:.3 #7a3b2a:.15 #c88a68:.15 | modern mechanical tile is paler |
| fra-maison-de-bourg-pierre, fra-commerce-pierre (wall) | #d9cdb0:.45 #c9bb9a:.3 #b8ad98:.15 #e6dcc4:.1 | stone #907f6c #a69165 (weathered) | #d9cdb0:.25 #c9bb9a:.3 #a8957a:.2 #b8ad98:.15 #e6dcc4:.1 | weathered stone darker |
| fra-ferme-pierre (wall) | #c9bb9a:.4 #b8ad98:.3 #9a948a:.2 #d9cdb0:.1 | limestone #a69165; pisé #655037 | #c9bb9a:.35 #b8ad98:.25 #9a948a:.2 #d9cdb0:.1 #8a6e4c:.1 | pisé farms not covered |
| fra-maison-de-ville-crepi (wall, extra) | no pink | pink render 2 of 8 townhouses; salmon in Alps | add #d9b4a4:.05 (from #f2efe6) | small visible share |
| apartments, offices, industrial, other farm looks | as current | 0 to 3 photos each | no change | not settled |

## What the photos cannot settle
- Southern looks (villa-sud, mas, maison-de-ville-sud): only 3 Riviera photos, mostly shaded.
- Apartments, offices, industrial and farm sheds: 0 to 3 photos each; no industrial photo.
- Regional shares: the sample leans to Nord and Paris; Brittany, Alsace, the Massif Central and the
  south-west are absent.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
