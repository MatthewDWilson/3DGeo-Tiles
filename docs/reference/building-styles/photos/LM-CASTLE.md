# Photo colour check: generic landmark look `castle` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. Names checked with shared `categoryinfo` calls (`../any/api/cats_18..20.json`).
  6 generator calls: Castles in England, Castles in Poland, Castles in Ireland, Castles in the Czech
  Republic, Castles in Austria, Castles in France. These country categories hold almost only
  sub-categories; their direct files are mostly maps, signs, drawings, mottes and ruins.
- 19 thumbnails (800 px wide, from upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Usable: 9 (Arundel, Cowes, Przemysl, a Polish manor-castle under repair, Ross Castle (backlit),
  Hohensalzburg, an Austrian hill castle, a hill castle (500px, Alps), Highclere (a stately home, which
  the look excludes; read for comparison only)). Unused: a map board, an old drawing, a street print,
  ruins (Mirow x2, Wygielzow, Leitra, Moylagh, Ballykine), Anstey (earthwork), Zloty Stok (print).
- Germany, Spain, Wales, Japan and the Middle East have no usable photo: low confidence overall.
- Readings: **cell-grid** (`cells.py` with a window, 8x8 cells, linear-light mean), lit uniform cells
  only. **eye** = counted on the contact sheets (`sheets/`).

## Samples (cell-grid)
- **Buff and grey stone**: Cowes tower and wall #b1a394 #b6a794 #b8aa99 #b6a48e; 500px hill castle
  #b6a693 #baada2 #c1b3a9 #a1988d; Arundel grey #9c998e #999890 #b3b1a0; Przemysl granite in part
  shade #6e7279 #5a5b5e (lit value would be near #8a8e94); Ross Castle backlit #3d4857 (not used).
- **White and cream render** (Central Europe): Hohensalzburg #e4e2e3 #e7e5e6 (shaded side #9d9798);
  Austrian hill castle #e2d7b4 #ebe3bd #dad0ae; Polish manor-castle white under overcast #a8a39d-#afaba6.
- **Roofs**: Cowes slate #79736f #737374; Austrian castle grey #b2b0a0 (lit, sheen); Polish red clay
  tile #8a5c50 #875a4f.
- **eye** (9): grey stone 3, buff stone 3, white or cream render 3. Roofs seen: slate or grey 3, red tile 2.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | #9c958a:.30 #b5a88f:.25 #857e74:.20 #c2b59b:.15 #6c665e:.10 | buff #b4a593, grey #9c998e, render #e5e1d6/#e2d7b4 | #9c958a:.25 #b5a88f:.25 #c2b59b:.10 #857e74:.10 #6c665e:.05 #e6e1d4:.15 #ddd2b0:.10 | rendered and whitewashed castles (Austria, Poland, Czech lands, Japan) are a real share and the palette has no light render; stone values themselves fit; **cell-grid, 7 photos** |
| roof | #6a6a68:.60 #5f6368:.40 | slate #79736f, grey; red clay tile #8a5c50 | #6a6a68:.50 #5f6368:.25 #8a5c50:.25 | Central European castles carry red clay tile roofs; **cell-grid, 3 photos** - low confidence |

## Split by region
- Moderate. Stone greys and buffs (Britain, Ireland, France, Spain) against white render with red tile
  (Central Europe) and white plaster with dark tile (Japan). One look with a mixed palette is acceptable;
  a split stone / rendered would help if per-region looks are ever wanted.

## What the photos cannot settle
- Spain and the Levant (golden limestone), Germany, Wales, Japan: no usable photo in the direct files.
  A second pass should use named-castle categories (files direct), not "Castles in <country>".
