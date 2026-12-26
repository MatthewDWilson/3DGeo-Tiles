# Photo colour check: Georgia (geo-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 4 generator calls: Houses in Georgia (country) (50 files), Streets in
  Tbilisi (50), Residential buildings in Tbilisi (20), Streets in Kutaisi (17). Each category was
  checked as the country, not the US state. 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows).
- **Photos sampled: 40 looked at, 20 measured (21 accepted samples).** Two passes: 51 boxes in pass 1
  (`sheets/spec.txt`, `s1.txt`, `s2.txt`), 34 in pass 2 (`sheets/spec2.txt`, `s1b.txt`, `s2b.txt`);
  accepted samples in `sheets/samples.txt` (rule `bin/pickhex.py`), boxes drawn in `sheets/b/`,
  `sheets/bx0.jpg`, `bx1.jpg`. By eye I dropped 2 more: Sighnaghi roof (shaded, sky-blue cast
  #3b5063) and the Godogani roof box (it sat on trees, #798373). Contact sheets `sheets/g*.jpg`.
- Not usable: an interior photo (House in Kazbegi town), two distant field views (Kazbegi farmhouse,
  Adjarian houses in Bakhmaro), a house hidden by trees (Shoubani), the Kutaisi hillside and Imedo
  Pkhakadze Street (too far away), the S. Meore Street square, and the Tsabadze stadium side.
- Mix (40): **village and small-town houses 19** (Racha, Imereti, Kakheti, Adjara, Tusheti),
  **Tbilisi streets and houses 17** (old town, Sololaki, Vake, Gldani), **Kutaisi 4**. Old houses
  outnumber new ones, and there are few apartment blocks.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Village houses**: roofs grey galvanised or painted metal #62615b, #7a8286 (grey sheet),
  #3e4448 (shade), pale blue-grey #b1c3d4 (Chiatura); weathered red-brown metal #8e6b70 (Bakhmaro),
  #897e88 (Tserovani); green metal #4e5f4f (Lachta). Visual count of roofs in 16 photos with a
  roof: grey metal 10, red-brown metal 5, green or teal 2 (Lachta, Ghari), old clay tile 1 (Zemo
  Vake). Walls: stone #615849 (Dartlo slate rubble), dark timber #3e322e (Bakhmaro summer houses),
  weathered grey planks #505d6a (Sighnaghi, shaded side).
- **Tbilisi old town**: weathered grey timber #5f6872, worn render #6e7377 (one photo, Dzveli
  Tbilisi), stone base #645b4b (balcony house), brick #846a58 (Tsabadze, overcast). Visual: bare
  brick on 7 of 17 Tbilisi photos (Maksim Gorki, Tsimakuridze, Orkhevi, Gumbra, Zemo Vake, Dzveli,
  Tsabadze); it reads dull red-brown, not orange.
- **Rendered houses**: pale render #eae2d9 (Gumbra lane), white #b9bbc5 (Natishvili, sky cast),
  cream #7e736d (Kutaisi, overcast). Visual: cream and ochre stucco on Kutaisi and Krtsanisi
  streets; one strong orange new block (Sairme Street, not measured).
- **Apartments, shops, offices, industrial, farm**: no measured sample.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| metal-roof houses (`#8a8f93:.25 #9a9a94:.25 #84847e:.17 #7a4a3a:.17 #a8aaac:.08 #b0aea6:.08`: two-storey balcony, bare block, single-storey, stone village) | as left | grey #62615b #7a8286 #b1c3d4; red-brown #8e6b70 #897e88; green #4e5f4f | #8a8f93:.25 #9a9a94:.2 #84847e:.15 #7a4a3a:.1 #8a7070:.12 #a8aaac:.08 #b0aea6:.05 #4e5f4f:.05 | grey dominates, as the pack has; red-brown metal reads paler and pinker than #7a4a3a (2 photos measured); green roofs on 2 photos (**1 measured**) |
| roofs `#8a8f93:.40 #a8aaac:.20 #7a4a3a:.30 #6a3a30:.10` (oda, old Tbilisi, street house, courtyard, farm looks) | as left | same as above | #8a8f93:.40 #a8aaac:.20 #7a4a3a:.15 #8a7070:.15 #6a3a30:.10 | weathered red-brown metal paler (2 photos) |
| geo-old-tbilisi-balcony-house, geo-courtyard-gallery-house, geo-old-shop-house (wall brick) | #b87858:.40 #c48a64:.30 #a86a4c:.20 #d0a078:.10 | brick #846a58; visual: dull red-brown on 7 photos | #b87858:.30 #c48a64:.20 #a86a4c:.20 #8a6a58:.20 #d0a078:.10 | **single measured photo** (overcast); the rest is visual, so keep the shift small |
| geo-old-tbilisi-balcony-house (wall, extra) | brick only | weathered grey timber #5f6872, worn render #6e7377 | add #7a7c7c:.10 (from #c48a64) | **single photo** (Dzveli Tbilisi) |
| geo-oda-house (wall) | #8a7460:.30 #6b5a48:.30 #b8b0a0:.20 #5f7a8a:.10 #6a8a6a:.10 | dark timber #3e322e; weathered grey planks #505d6a | #8a7460:.25 #6b5a48:.25 #4a3e36:.10 #b8b0a0:.15 #6a7078:.10 #5f7a8a:.08 #6a8a6a:.07 | darker and greyer timber on 2 photos (Bakhmaro, Sighnaghi, one shaded) |
| geo-mountain-stone-farmstead, geo-stone-village-house (wall) | #7a7670:.40 #6a6866:.30 #8a8478:.20 #5a5a5c:.10 | slate rubble #615849 | add #615849:.15 (from #7a7670) | **single photo** (Dartlo) |
| rendered houses (geo-two-storey-balcony-house, geo-single-storey-house, geo-two-family-house) | creams #f1ead8 #f4f1e8 #e8dcc0 #f0e0a8 #e0b8a8 | #eae2d9 #b9bbc5 #7e736d (overcast) | no change | consistent (3 photos) |
| geo-new-frame-block, geo-new-residential-tower (wall) | #f4f1e8 #e8dcc0 #d8d4cc #c98a5a/#b0aca2 | strong orange render (Sairme) | no change | one photo, not measured |
| apartments, shops, offices, industrial, farm buildings | as current | none measured | no change | not settled |

## What the photos cannot settle
- Soviet blocks (khrushchovka, late-Soviet, slab blocks): no usable photo in the sample.
- Bare concrete-block houses (weight .19): seen in passing (Tserovani fence, Heretiskari walls) but
  not measured.
- Shops, offices, industrial halls and farm buildings: no measured photo.
- Shares: the sample leans to old houses and Tbilisi's old town; Adjara's coast and new suburbs are
  thin. Many facades were shaded or backlit, so lightness is uncertain (treat as +-15%).
