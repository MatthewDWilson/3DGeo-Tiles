# Photo colour check: Vanuatu (vut-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../vut/`): 40 photos from Houses in Vanuatu, Streets in Port Vila, Buildings in
  Port Vila, Buildings in Vanuatu, Luganville, Villages in Vanuatu; 7 readings from 7 photos.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls: Port Vila
  (the parent category, not its Streets or Buildings children), Malakula, Tanna, Pentecost Island,
  Lakatoro. Titles and sha1 checked against `../vut/provenance.csv`. 40 thumbnails (800 px)
  downloaded. Every request returned 200; no refusal, no STOP.
- **Wrong place, removed:** "Tanna, Ortseingangstafel.jpg" and "Blick auf Tanna (2).jpg" show
  Tanna in Thuringia, Germany (a town sign reading "Saale-Orla-Kreis", a German field view). Both
  were deleted and left out of `provenance.csv` (38 rows).
- Mix (38): 22 Port Vila (Flickr close-ups of shopfronts, signs, a café, a container; panoramio
  views of Colardeau Hill and Chinatown; 3 aerials), 9 Malakula and Lakatoro (DFAT photos: a
  school, a lodge, a clinic, a road project, an aerial), 6 Pentecost (nakamals at Baravet and
  Ranwas, a house under banyans, villagers, an aerial of Melsisi), 1 nakamal (Tanna or Malakula).
  The Tanna category gave no usable Vanuatu building.
- **8 box readings from 7 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 9 boxes dropped (corrugation stripes, shade under eaves, a wall in deep shade).
  Sheets `sheets/g0..g36.jpg`. Lightness +-10%.
- **Caution:** one Port Vila wall that looked mid-blue on the sheet measured near black (#0e2024);
  eye judgements of shaded walls in this pass are unreliable and are not used for proposals.
- **Combined: 78 photos, 15 readings from 14 photos.**

## By class (measured; [2] = added by the second pass)
- **Thatch** [2]: Ranwas (Pentecost) nakamal, grey #7b7b78 (overcast); Baravet nakamal reddish
  brown thatch by eye (box rejected). First pass: sunlit natangura #b5a796.
- **Bamboo and woven walls** [2]: nakamal split-bamboo wall #8a7b61; Lakatoro lodge woven panel
  #8a8173. First pass: golden bamboo #c6b68f (cells).
- **Painted and block walls** [2]: Lakatoro lodge red-brown #6a554c; Port Vila salmon-pink shop
  #cfb1b9; café yellow #bda972 (in shade); Nambatu shop vivid blue #074c78. First pass: white
  #e3e4de; bright blue #7e9fcc; salmon #febbab.
- **Sheet-clad house** [2]: Pentecost house under banyans, weathered grey #6c6e6e.
- **Roofs** [2]: Port Vila hip roof and Lakatoro school roof: both boxes rejected (stripes). By
  eye: one grey, one rust-streaked.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| vut-bamboo-thatch-house, vut-garden-thatch-house (roof) | #8f7a55:.45 #6f5e44:.25 #a8956a:.18 #b0a290:.12 | first pass #b5a796 (cells); **[2]** grey #7b7b78 | #8f7a55:.40 #6f5e44:.20 #a8956a:.15 #b0a290:.15 #7e7c76:.10 | **[2]** a second grey weathered-thatch reading (Pentecost); 2 photos in all |
| vut-bamboo-thatch-house, vut-garden-thatch-house (wall) | #b59a68:.43 #9c8256:.32 #c9b384:.25 | first pass golden #c6b68f; **[2]** weathered #8a7b61 #8a8173 | #b59a68:.35 #9c8256:.25 #c9b384:.20 #8a7d68:.20 | **[2]** two weathered readings (nakamal, lodge), greyer than the golden base; 3 photos |
| vut-town-shop-with-awning, vut-shop-with-dwelling-row (wall) | #f1ede2:.30 #e3dccb:.20 #cfd8dc:.14 #e6cf9a:.12 #b9c7b0:.12 #e0b9a0:.12 | first pass white fronts, salmon #febbab; **[2]** salmon-pink #cfb1b9, yellow #bda972, blue #074c78 | #f1ede2:.28 #e3dccb:.18 #cfd8dc:.10 #e6cf9a:.12 #b9c7b0:.08 #e0b9a0:.14 #2f6fa0:.06 #d8b8bc:.04 | **[2]** a strong blue shop and a pink one; **single photo** each |
| vut-block-house and other wall looks | as current | **[2]** red-brown lodge wall #6a554c | no change | **single photo**; a stained lodge, not a type |

## What the photos cannot settle
- Roof colours: no measured roof in either pass apart from eye counts.
- Luganville and Santo: no new photo.
- Provenance: `provenance.csv` (38 rows).
