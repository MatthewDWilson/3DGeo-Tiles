# Photo colour check: Albania (alb-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Albania, Streets in Tirana, Apartment
  buildings in Albania. 40 thumbnails (800 px) downloaded. No refusal, no STOP. Provenance:
  `provenance.csv` (40 rows).
- Mix (40): **village and small-town houses 17** (Koplik, Pojan, Maliq, Bučimas, Mamurras,
  Elbasan, Tepelenë, Tropojë, Kamëz, Shkozet), **town blocks of flats 16** (Lushnjë, Patos, Ballsh,
  Maliq, Bajram Curri, Librazhd, Gramsh, Krumë, Kukës, Lezhë, Tirana), **Tirana streets with no
  usable facade 4**, **other 3**. The Lezhë block photo is a colour-cast print; not sampled.
- **15 accepted samples from 13 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; boxes placed from `bin/cells.py`
  8x8 grids, then checked on box sheets. Dropped after inspection: a shaded gable end (Maliq 07)
  and a doorway (Tepelenë). Failed the rule: Pojan brick (vines), Tropojë stone (spread), the
  cyan Bajram Curri block (tree), a tile roof edge (Koplik).
- **Selection bias:** photographers on Commons favour colourful or old houses; the plain grey and
  white frame houses common in Albania are under-represented here.

## By class (measured)
- **Rendered houses (6 photos, 7 samples)**: salmon #db9683, orange #cf856f, lime green #86f152
  (the same house as the orange; ground floor orange, upper floor green), yellow #d1b862
  (Mamurras), ochre #a1865c (Koplik traditional house), off-white outbuilding #bab9b5, whitewash
  over brick #acb1b2 (Elbasan, partly shaded).
- **Exposed brick (2 photos)**: tan-orange brick #c29261 (Maliq house), #bb9570 (Lushnjë
  five-storey block).
- **Grey unrendered brick (1 photo)**: #9d9389, a pale grey brick or block house.
- **Blocks of flats, render (3 photos)**: red-brown #8c6a63 (Patos, part shade), salmon-brown
  #b29980 (Bajram Curri), beige-pink #a98a76 (Koplik main street).
- **Tile roofs (2 photos)**: #ae735e (Pojan), #8f4236 (Maliq).
- **Stone (1 photo, cell grid only)**: Tropojë stone house reads warm brown-ochre #9e8562 to
  #a38c61 in the cells; no sample passed the rule.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| alb-single-storey-brick-house, alb-frame-house-tiled, alb-two-family-house, alb-shop-below-house (wall) | #f2efe6:.20 #ead9a0:.18 #e8c9a0:.16 #d9b36c:.12 #e3c1b4:.12 #c47a52:.10 #c5d2b8:.07 #b8c7d6:.05 | salmon, orange, yellow, ochre (4 of 6 house renders strongly coloured) | #f2efe6:.18 #ead9a0:.15 #e8c9a0:.14 #d9b36c:.13 #e3c1b4:.10 #db9683:.10 #c47a52:.12 #c5d2b8:.05 #b8c7d6:.03 | adds the measured salmon; strong colours are under-weighted; whites stay large because of the selection bias above |
| same looks (wall), accent | none | lime green #86f152 | #86f152:.03 (taken from #c5d2b8) | **single photo**; vivid greens are a known Albanian sight but only one was measured |
| alb-communist-row-house, alb-communist-brick-block, alb-cooperative-stable, alb-communist-factory-hall (wall) | #a5553c:.30-.40 #8e4a36:.20-.25 + greys | tan-orange #c29261, #bb9570 (2 photos) | brick block: #bf9468:.25 #a5553c:.25 #8e4a36:.10 #c9c4b8:.20 #d8d2c4:.10 #e8c9a0:.10; same tan share (.20-.25) in the other three | both measured brick walls are paler and more orange than #a5553c; #8e4a36 not seen |
| alb-unfinished-frame-house (wall) | #b5593c:.45 #a5553c:.30 #c46a48:.15 #b8b2a6:.10 | grey brick #9d9389 | #b5593c:.40 #a5553c:.25 #c46a48:.10 #9d9389:.15 #b8b2a6:.10 | **single photo** |
| alb-painted-block, alb-developer-block (wall) | strong set / pastel set | red-brown, salmon-brown, beige-pink (3 photos) | no change | consistent with #c47a52, #e3c1b4 and #a5553c allowing for shade |
| alb-small-old-house, alb-berat-hillside-house (wall) | whites .50-.70 | ochre #a1865c (Koplik), whitewash #acb1b2 (Elbasan) | small-old-house: add #c9a66a:.10 (from #f2efe6) | **single photo** for the ochre (#a1865c read in part shade, lifted to sunlit tone) |
| alb-stone-house, alb-stone-byre (wall) | #b8b2a6:.40 #c9c4b8:.30 #9a938a:.20 #d6d6d2:.10 | warm brown-ochre stone #9e8562 | #b8b2a6:.30 #c9c4b8:.25 #9e8562:.20 #9a938a:.15 #d6d6d2:.10 | rests on **cell-grid readings only**, from a **single photo** (northern Albania) |
| tile roofs (all looks) | #b5593c / #a5492f / #7a3b2a | #ae735e, #8f4236 | no change | 2 photos, inside the current spread |

## What the photos cannot settle
- Whether plain white and grey frame houses outnumber coloured ones: the Commons set is biased.
- Developer towers in Tirana and Durrës, coastal holiday blocks, Italian-era civic blocks, bazaar
  shops and farm buildings: no usable photo.
- Flat concrete roofs and roof-top water tanks (seen in several photos) were not measured.
- Stone houses of the south (Gjirokastër, Berat): none in the set; the stone proposal rests on
  one northern house.
