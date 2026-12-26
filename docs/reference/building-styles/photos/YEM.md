# Photo colour check: Yemen (yem-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 6 generator calls (the cap): Houses in Yemen (19 files), Streets in Sanaa (36), Buildings in
  Sanaa (50), Villages in Yemen (50), Streets in Yemen (15), Streets in Aden (9). The shared `cats`
  call showed the "Sana'a" spellings are empty and "Sanaa" holds the files. 40 thumbnails (800 px)
  downloaded. Every request returned 200; no refusal, no STOP. The 1987 slide series, 1988 scans,
  doors, windows and interiors were skipped at selection.
- Mix: 20 Sana'a (old-city tower houses, Taiz Street and Ring Road views, a market, a museum
  courtyard, a window), 6 highland and Taiz views, 4 villages, 4 Hadramawt and Shabwa (Ataq,
  Mukalla, Seiyun), 1 Tihama hut, 3 Aden (Maala Straight, a night view), 2 unlocated back streets.
  Unused: heavily processed or colour-cast photos (Haraz, the Old City HDR, the Traditional House,
  Tihama 1994 green cast, Alkhadra cyan cast, Eyan purple cast), the night view, the interior and
  window, distant valleys, roads without walls, faces in crowds.
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv` (40).
- **12 readings from 9 of the 40 photos, all cell-grid only** (`cells.py`, linear-light cell means
  to sRGB, uniform cells checked on the sheet). No boxes. Lightness +-10%.

## By class (measured; all **cell-grid only**)
- **Sana'a tower houses (3 photos)**: whole-facade means, brick with white gypsum tracery,
  #b6998c #b3988c #b6a08d #b8a793 #b9a58e #ad9e8b; darkest (bare brick) cells #9f7751 #8a7659
  #8e7d65. The tracery lifts the facade mean well above the pack's #a87050.
- **Stone ground storeys (1 photo, part shade)**: #8c7368 #83736b.
- **Rendered and whitewashed (3 photos)**: Sana'a modern white #eae4e2 #d0d1ce; Ataq whitewash
  #d5cfc7 #c7bfb4; film-scan house #a6a098 #9c9a90 (overcast).
- **Hadrami mud-coloured building (1 photo, overcast)**: #846f58 #8c765f #947f69.
- **Back street brick and rubble (1 photo, town not named)**: #9c8a80 #a49288.
- **Aden Maala balcony blocks (2 photos, shade)**: white reads #959291 #888685 in shade. Visual:
  alternating white, pale green and dark brown fronts.
- Visual only: grey-beige cut-stone commercial fronts on Taiz Street (in shade); basalt and
  limestone houses in Haraz and Taiz (processed photos); a Tihama reed hut.
- No farm store, workshop or block-house photograph usable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| yem-sanaani-tower-house, yem-brick-apartment-building (wall) | #a87050:.40 #96624a:.30 #b88460:.20 #8a5a44:.10 | facade means #b6998c #b6a08d #b8a793; bare brick #9f7751 #8e7d65 | #a87050:.25 #96624a:.20 #b09a86:.20 #94785e:.15 #b88460:.10 #8a5a44:.10 | 3 photos; **cell-grid only**; the #b09a86 share stands in for white tracery and should go if facade detail draws it (ask workstream H) |
| yem-cut-stone-house, yem-stone-row-house, stone shops and blocks (wall) | #c8b090:.28-.30 #d8c8a8:.28-.30 #b89c80 #a89484 #c4a898 (+#5a5650) | ground-storey stone #8c7368 #83736b (part shade) | no change | **single photo**, part shade; the grey-beige Taiz Street stone is **eye judgement only** |
| yem-hadrami-mud-house, yem-hadrami-mud-tower-house, yem-mud-farm-store (wall) | #b89c70:.50 #a48a60:.30 #c8ac80:.20 | #846f58 #8c765f #947f69 | #b89c70:.40 #a48a60:.25 #8e7860:.20 #c8ac80:.15 | darker and greyer; **single photo**, overcast; **cell-grid only** |
| yem-rendered-coastal-house, yem-tihama-brick-house, yem-rendered-apartment-building (wall) | #e8e0cc:.30 #f0ece0:.30 #d8ceb8:.20 #d0dce0:.10 #e8d4c0:.10 | #eae4e2 #d5cfc7 #c7bfb4 | no change | 2 photos in the pack's range |
| yem-aden-balcony-block (wall) | #e8e0cc:.40 #d8ceb8:.30 #d0dce0:.20 #e8d4c0:.10 | white, pale green and dark brown fronts | add #d8e0c8:.10 and #6a5548:.10 (from #e8e0cc) | **eye judgement only**, 2 photos of one street |
| all other looks | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Sana'a tower houses: how much of the facade the renderer shows as white tracery decides
  whether the wall colour should be the bare brick (#94785e range) or the facade mean.
- Highland stone villages (large share): the usable photos are processed or colour-cast.
- Aden and Mukalla rendered streets: in shade or crowded; Tihama brick houses not seen.
- Every number is a cell-grid reading; the 2005 scan is grainy (cell spread 0.27-0.36).
