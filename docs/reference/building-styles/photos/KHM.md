# Photo colour check: Cambodia (khm-country 0.2.0), second attempt (26 Dec 2026, from 05:20 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Cambodia (16 files), Streets in Phnom Penh
  (50), Shophouses in Cambodia (4), Streets in Cambodia (10), Villages in Cambodia (34).
  40 thumbnails (800 px). No refusal, no STOP.
- **17 accepted samples from 11 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Boxes re-placed once with
  the cell grid; 14 rejected by the rule (thatch, palm-leaf walls, signs, mixed aerial roofs), 9 dropped on inspection
  (Phnom Penh flats in shade x3, a hazy aerial of Phnom Penh x3, a hazy Sihanoukville block, a
  shaded colonial upper floor in Kampot, a box that hit a yellow shop sign).
- Not sampled: two ground close-ups (Rural Khmer house 1 and 2), a dusk photo (I000073), a film scan
  with a red cast (Rattanakiri village), five scans with a yellow-green cast (ICPhnomPenh S01 to
  S10), traffic and crowds (Monivong, Kraing Tbong, radkuch), a hazy panorama (Diamond Hotel), a
  half-built villa (Haunted house).
- Mix (40): 20 rural, riverside and floating-village houses, 13 Phnom Penh streets and views, 5
  shophouse streets (Kampot, Battambang, Pailin), 2 other.

## By class (measured)
- **Timber stilt houses (6 photos, 8 samples)**: weathered grey timber #7e8082, #81706a, #675f53,
  #686862; dark oiled boards #2c2a27; red-painted boards #6e425b; green-painted sheet (floating
  house) #1a543f; rusty sheet wall #685750; rendered ground floor white #d2d9d7. By eye on 20 rural
  photos (approximate): weathered grey timber 9, palm-leaf or thatch walls 5, brown timber 2,
  painted (red, blue, green) 3, sheet-clad 1.
- **Shophouses, Kampot (3 photos of one street)**: weathered cream #b7b5ab; sky-lit white #b8c5c6;
  orange #d6632e (one building, seen in two photos). Cell grid only: yellow-ochre #a5957a.
- **Roofs (5 samples, 4 photos)**: orange tile #d77f63 (rural Khmer house); red-orange sheet roofs
  in Battambang #ec8353 (sunlit, from above); old clay tile, Kampot #69645d; green glazed tile,
  Kampot #75745d; new zinc #d8d8cf. By eye: thatch on most poor rural houses; red and blue sheet on
  the village aerial.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| khm-timber-stilt-house, khm-stilt-house-rear-wing, khm-farm-stilt-house (wall) | #7a5a40:.31 #5e4634:.23 #8f7658:.15 #4a3a2e:.15 #3f7a8a:.08 #4f7a55:.08 | weathered grey #7e8082 #81706a #675f53 #686862; dark #2c2a27; red-painted #6e425b | #7e7a72:.25 #686458:.15 #7a5a40:.15 #4a3a2e:.12 #5e4634:.10 #2e2b28:.05 #3f7a8a:.05 #4f7a55:.05 #7a3e4e:.08 | 4 of 6 measured stilt houses are silver-grey weathered timber, which the pack lacks; red-painted and dark boards **each rest on a single photo** |
| stilt-house and villa roofs (timber-stilt-house, rendered-villa, l-plan-villa, borey-link-house) | #a8563a:.30 to .40 ... | orange tile #d77f63; red-orange sheet #ec8353 | add #d77f63:.15 (from #a8563a) | measured tile and painted sheet are lighter and more orange than #a8563a; **2 photos** |
| khm-old-shophouse, khm-colonial-arcaded-shop (wall) | #efe6cf:.40 #ecd9a0:.30 #f3f0e8:.20 #d9d0b8:.10 | weathered cream #b7b5ab; white #b8c5c6; orange #d6632e; yellow-ochre (cell grid) | #efe6cf:.30 #ecd9a0:.25 #f3f0e8:.15 #b7b5ab:.15 #d9d0b8:.07 #d6632e:.08 | old shophouse render is greyer than the pack; orange **rests on a single building** |
| khm-old-shophouse, khm-colonial-arcaded-shop (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | old tile #69645d; green glazed tile #75745d | #a8563a:.35 #8a4a36:.25 #6e6258:.25 #b86a48:.15 | weathered tile reads grey-brown; **single photo**; green glazed tile **single photo**, not proposed |
| khm-sheet-clad-stilt-house (wall) | #b9bdc1:.40 #8f969c:.30 #7a5a4a:.20 #3f6a8a:.10 | rusty sheet #685750; green-painted sheet #1a543f | no change; consider #2f5a44 green | **single photo each** |
| khm-flat-house, flats-over-shops, condominium and office looks | as current | only shaded or hazy Phnom Penh photos | no change | not settled |

## What the photos cannot settle
- Phnom Penh flat-houses (the commonest urban type): every usable box was in shade or haze.
- Borey estates, condominiums, garment factories: none in the categories.
- Roof shares: one aerial village view (rejected by the rule) and one Battambang street from above.
- Thatch and palm-leaf walls: rejected by the uniformity rule; seen by eye on 5 houses.
- Provenance: `provenance.csv` (40 rows).
