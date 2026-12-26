# Photo colour check: Vanuatu (vut-country 0.2.0), second attempt (26 Dec 2026, from 06:41 UTC by the workstation clock)

## What was fetched
- Wikimedia Commons only. Category names checked with the two shared `categoryinfo` calls for the
  six Pacific countries (`any/api/cats_01.json`, `cats_02.json`). 6 generator calls: Houses in
  Vanuatu (18 files listed), Streets in Port Vila (50), Buildings in Port Vila (50), Buildings in
  Vanuatu (50), Luganville (50, almost all close-ups of objects), Villages in Vanuatu (1).
  40 thumbnails (800 px). No refusal, no STOP.
- **7 accepted samples from 7 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`). Boxes set from cell-grid readings (`bin/cells.py`);
  19 boxes, 10 rejected by the rule (thatch, corrugation, louvres), 2 more dropped (a blue roof box
  that may hold sky; a clipped white wall). **Cell-grid readings only** used for thatch, bamboo,
  weathered iron and two roofs.
- Not sampled: 2 interiors (Luganville Home, Visitors' Apartment), a black-and-white photo (Pele
  Island), a dark house under palms, street views where buildings are small or hidden by trees.
- Mix (40): 15 houses (Port Vila suburbs, Santo, Tanna), 3 village or thatch scenes, 13 Port Vila
  streets, 9 shops and stores (Port Vila, Tanna, Efate). Lightness +-10%.

## By class (measured)
- **Houses, by count on 15 house photos (eye)**: walls white or cream 5, blue 3, unpainted or
  weathered timber 3, pink 1, iron 1, thatch and bamboo 3 (incl. a painted bamboo wall in red,
  green and yellow). Roofs: bare silver 4, blue or turquoise 4, red 2, green 1, rust 1, thatch 3.
- **Measured walls**: white render #e3e4de (Port Vila); blue-grey weatherboard #3a4e5a (in eave
  shade, so darker than the paint); bright blue paint #7e9fcc; pink prefab wall #91727f (shade);
  weathered white weatherboard #959796; dark brown boards #5c5457.
- **Village (cells only)**: natangura thatch, sunlit, grey-beige about #b5a796; woven bamboo wall
  golden about #c6b68f (Lowanatom, Tanna); weathered iron wall, sunlit, rust-tinged #c8a596 (Santo).
- **Roofs (cells only)**: pale blue iron about #86a8b5 (Port Vila); pale turquoise #c4dcd8 and
  pale green-grey #a9b5aa (both sky-lit).
- **Shops (1 measured)**: salmon pink render #febbab (Luganville, near clipping); by eye white
  fronts with red base bands (Ming Kai, Champagne Estate), turquoise posts, orange (Parey), blue
  and white (Lenakel, Tanna).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| shared 5-colour iron roof (block, sheet-clad, duplex, flats, shops) | #b5b7b6:.34 #8a5a44:.20 #9c3b32:.20 #3f6b4c:.16 #35629b:.10 | silver 4, blue or turquoise 4, red 2, green 1, rust 1 | #b5b7b6:.32 #8a5a44:.12 #9c3b32:.18 #3f6b4c:.14 #35629b:.10 #7fa8b4:.14 | pale blue roofs common and missing; counts by **eye**, hex from **cell readings only** |
| vut-block-house, vut-block-duplex-pair, flats (wall) | #f4f1e8:.25 #f2ead6:.22 #e6cf9a:.15 #cfe0c4:.13 #c9dbe6:.12 #e0b9a0:.07 #d8d2bf:.06 | white #e3e4de; bright blue #7e9fcc; pink; no yellow seen | #f4f1e8:.25 #f2ead6:.20 #e6cf9a:.10 #cfe0c4:.12 #c9dbe6:.12 #e0b9a0:.09 #d8d2bf:.06 #6a92c8:.06 | strong blue missing; yellow cut by **eye judgement** |
| vut-sheet-clad-house (wall) | #f4f1e8:.30 #f2ead6:.25 #cfe0c4:.15 #c9dbe6:.15 #e6cf9a:.15 | blue-grey #3a4e5a (shade); weathered white #959796; dark brown #5c5457 | #f4f1e8:.25 #f2ead6:.20 #cfe0c4:.12 #c9dbe6:.10 #e6cf9a:.08 #6f8594:.10 #9a9b98:.10 #5c5457:.05 | 3 photos, one each; blue-grey hex lifted from the shaded reading by **eye** |
| vut-bamboo-thatch-house, vut-garden-thatch-house (roof) | #8f7a55:.50 #6f5e44:.30 #a8956a:.20 | sunlit natangura #b5a796 | #8f7a55:.40 #6f5e44:.20 #a8956a:.15 #b0a290:.25 | **cell-grid reading only**, single photo |
| vut-bamboo-thatch-house (wall) | #b59a68:.45 #9c8256:.35 #c9b384:.20 | golden bamboo #c6b68f | #b59a68:.40 #9c8256:.30 #c9b384:.30 | **cell-grid reading only**, single photo |
| vut-iron-house (wall) | #a9abaa:.40 #8a5a44:.30 #6f7f8a:.15 #5d7a5f:.15 | rust-tinged weathered iron #c8a596 | no change | **single photo, cell reading only** |
| vut-town-shop-with-awning (wall) | #f1ede2:.30 #e3dccb:.20 #cfd8dc:.14 #e6cf9a:.12 #b9c7b0:.12 #e0b9a0:.12 | white fronts, red bases, turquoise, orange, salmon #febbab | #f1ede2:.30 #e3dccb:.18 #cfd8dc:.10 #e6cf9a:.08 #b9c7b0:.08 #e0b9a0:.12 #c84a3c:.07 #3fa8b0:.07 | salmon confirmed (1 sample); red and turquoise by **eye judgement only** |
| offices, villa, industrial, farm and plantation looks | as current | none measured | no change | not covered |

## What the photos cannot settle
- Village houses outside Efate, Santo and Tanna: three village photos only.
- Roof colours: by eye and cell readings; most roofs are seen edge-on or sky-lit.
- Many Port Vila photos date from 2006 to 2016 (panoramio and Flickr), before and after Cyclone Pam.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows, including 2 interiors and 1 black-and-white photo not used).
