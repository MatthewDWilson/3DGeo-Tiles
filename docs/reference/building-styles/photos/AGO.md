# Photo colour check: Angola (ago-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 6 generator calls: Houses in Angola (1 file), Streets in Luanda (40), Buildings in Luanda (50),
  Villages in Angola (1), Buildings in Huambo (15), Lubango (27). 40 thumbnails (800 px)
  downloaded. Every request returned 200; no refusal, no STOP. Old `.tif` scans (Correio da Manha,
  1960s) and DPLA 1990s prints skipped.
- Mix: 33 Luanda photos (about 15 street views of the Baixa, Alvalade, Maculusso and Ingombota,
  8 colonial-modernist or new blocks, 6 aerial or high views, 2 through a car windscreen), 3 Huambo
  (two colonial houses, one 1960s block), 3 Lubango (one far city view, two streets), 1 aerial of a
  social-housing village (Camela Amoes). Sheets `sheets/g0..g36.jpg`; boxes `sheets/bx1..bx3.jpg`,
  `sheets/b/`; spec `sheets/spec.txt`; kept samples `sheets/accepted.txt`. Provenance:
  `provenance.csv` (40 rows).
- **21 readings from 15 of the 40 photos**: 16 box samples from 11 photos survived the automatic
  rule and the eye check (1 more dropped: box on a tree); 5 are **cell-grid readings only**
  (`cells.py`). Linear-light means to sRGB; lightness +-10%. Many Luanda photos are overcast or hazy.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Apartment blocks (colonial-modernist, Luanda and Huambo)**: cream or beige render #d4cbb7,
  #b6b2a6, #b3aa90, #aab3b2 (haze); dirty beige #8d7758 and #967c59 (**cell-grid only**, **single
  photo**); grey-green #6a6a68 (box includes windows). Pastels: mint tower #9ea788 (**single
  photo**), pink #8e605c and salmon #7e5648 (both overcast). Visual: cream or white on about 12
  blocks, pastel (pink, salmon, mint, blue-grey) on about 6.
- **New coloured blocks**: strong yellow tower #edb753 with a pink neighbour (**single photo**).
- **Houses**: white render on a musseque block house #c6cbb9; ochre colonial render #9b7c4c (Huambo,
  **single photo**). Visual: bare grey block parapets on 2 musseque photos; no adobe house seen.
- **Shops**: salmon render #d0aa8c (Huambo); #8d5c51 and #956b5c (Lubango, **cell-grid only**).
  Visual: pink and salmon arcades in Lubango and Huambo; cream in the Baixa.
- **Roofs**: weathered clay tile, brown rather than orange: #8c6d61, #856e6b, #9a857b (boxes),
  #9d7267 (**cell-grid only**); old grey-brown tile #908880 (Huambo, **cell-grid only**, **single
  photo**). Grey sheet #adbab4 (**single photo**). Visual: flat concrete roofs dominate the centre;
  grey sheet and red-brown tile in Alvalade and Maculusso; blue roofs or tarps on the Camela Amoes
  aerial (**eye judgement only**, **single photo**).
- No measurable adobe, wattle-and-daub, thatch, industrial or farm building.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ago-colonial-villa, ago-colonial-row-house, ago-sobrado, ago-colonial-arcade-shop, ago-fazenda-store (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | weathered tile #8c6d61 #856e6b #9a857b #9d7267 #908880 | #8c6a5e:.35 #a8563a:.25 #8a4a36:.20 #908880:.20 | all 5 tile readings (5 photos, 2 **cell-grid only**) are browner and greyer than #a8563a |
| ago-colonial-modernist-block, ago-modernist-office, ago-modernist-tower (wall) | #e4dccb:.40 #d9d0b8:.20 #c9c2b0:.20 #ecd9a0:.10 #a9c8dc:.10 | cream #d4cbb7 #b6b2a6 #b3aa90; dirty #8d7758; mint, pink, salmon | #e4dccb:.30 #d9d0b8:.20 #c9c2b0:.15 #b5ab95:.15 #ecd9a0:.05 #a9c8dc:.05 #b9d6a0:.05 #e6b8a8:.05 | 3 of 4 cream samples darker than #e4dccb; pastel share is **eye judgement** on about 6 blocks |
| ago-colonial-villa, ago-colonial-row-house, ago-sobrado, ago-colonial-arcade-shop (wall) | #f2efe6:.30 #ecd9a0:.30 #e6b8a8:.20 #a9c8dc:.10 #e8dcc0:.10 | ochre #9b7c4c; salmon #d0aa8c #8d5c51 | #f2efe6:.30 #ecd9a0:.20 #e6b8a8:.20 #c8a464:.10 #a9c8dc:.10 #e8dcc0:.10 | ochre colonial render rests on **a single photo** (Huambo); salmon confirms #e6b8a8 |
| ago-centralidade-block, ago-centralidade-low (wall) | #e8dcc0:.30 #e0b070:.20 #d98a5a:.20 ... | yellow #edb753 with pink | no change | confirms the strong colours (**single photo**) |
| ago-musseque-block-house, ago-plastered-block-house (wall) | block greys; pastel renders | white #c6cbb9; grey block (visual) | no change | within the palettes |
| ago-*-sheet roofs (corrugated_metal) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | grey #adbab4; blue on 1 aerial | no change | grey on **a single photo**; blue is **eye judgement only** |
| adobe, pau-a-pique, granary, industrial, farm looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- Plateau adobe and wattle-and-daub houses (the largest detached and farm looks): no photograph;
  Houses in Angola and Villages in Angola held 1 file each.
- Musseque room rows and roof-sheet shares: musseques appear only at the edges of 3 photos.
- Industrial sheds, condominiums and new glass offices: absent or too far to measure.
- Regional spread: 33 of 40 photos are from Luanda; Benguela, Malanje and the east are absent.
- Absolute lightness: hazy coastal light and overcast skies darken most Luanda samples.
