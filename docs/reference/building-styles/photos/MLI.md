# Photo colour check: Mali (mli-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 5 generator calls: Streets in Bamako (50 files), Buildings in Bamako (39), Streets in Mali (15),
  Buildings in Mali (45), Villages in Mali (10). The shared `cats` call showed "Houses in Mali" and
  "Houses in Bamako" do not exist. 40 thumbnails (800 px) downloaded. Every request returned 200;
  no refusal, no STOP.
- Mix: 25 Bamako (Korofina street series, Hippodrome, Cité du Niger, 2004 rooftops, ministries,
  bridges, distant city views, one interior), 4 other towns (Timbuktu, Koutiala, Kayes, a street
  from above), 11 villages (Bandiagara, Siby, Segou, Kani-Kombole, Ende, Yougo-Na, Kora, Bogoja,
  a painted house, a new stone house). Unused: the interior, distant panoramas, the two
  orange-cast Yougo-Na scans and the yellow-cast Segou view, the painted Bogoja wall, shaded
  Timbuktu walls, street crowds.
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv` (40).
- **12 readings from 11 of the 40 photos, all cell-grid only** (`cells.py`, linear-light cell means
  to sRGB, uniform cells checked on the sheet). No boxes. Lightness +-10%.

## By class (measured; all **cell-grid only**)
- **Banco houses (3 photos)**: Bandiagara town house #9c7557 #9f7a5e #ad8462 #b48d70 (recesses
  #85654e); Siby, midday #d2b49e #debca6 #dbb79e; Dogon walls #c5b19d #cab6a0 #d5c1a6. The pack's
  #b89468 sits in the middle; the photos spread wider, from red-brown to pale grey-tan.
- **Bamako rendered blocks and shops (5 photos)**: salmon-pink #d0a896 #d1ac99 #cca591 and
  #b89487 #a07462 (2 photos); pale pink house #cdaea4 #ceafa9; ochre-yellow shop #a98058
  #a17b55; beige #a99480 and, overcast, #9c8d73 #948267. Pink or salmon in 3 of 5.
- **Flat roofs from above (1 photo)**: #9e8f84 #938979 #8a7a72.
- **New sandstone-block house (1 photo)**: #c6ad89 #b39b78 #b8a07e (no stone look in the pack).
- Visual only: neo-Sudanese ministries (Bamakomali 2, 3) pale cream and white, not ochre
  (overcast); a red-brown two-storey block in Korofina (shade); thatch on Siby and Segou huts; rust
  and grey sheet roofs over Hippodrome stalls.
- No warehouse, workshop, granary or social-housing photograph usable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mli banco looks (flat-roof, tole, street row, Sudanese town house, round hut, store, granary) (wall) | #b89468:.40 #a88458:.30 #c8a678:.20 #987650:.10 | #9c7557 #ad8462; #dbb79e #debca6; #c5b19d #cab6a0 | #b89468:.30 #a88458:.25 #9c7658:.15 #c8a678:.15 #d4b8a0:.10 #987650:.05 | wider spread both ways; 3 photos, **cell-grid only** |
| mli-owner-immeuble, mli-flats-over-shops, mli-shop-with-floor, mli-frame-midrise (wall) | #e8d8b0:.30 #dcc8a0:.30 #ebe4d0:.20 #c9b08a:.20 | salmon #d0a896 #cca591 #b89487; pale pink #cdaea4; ochre #a98058 | #e8d8b0:.22 #dcc8a0:.25 #ebe4d0:.13 #c9b08a:.15 #d0a896:.15 #cdaea4:.05 #a98058:.05 | pink and salmon in 3 of 5 town photos; 4 photos, **cell-grid only** |
| mli-shop-row, mli-shop-house-row (wall) | #e8d8b0:.25-.30 #dcc8a0:.25-.30 #ebe4d0 #c9b08a (+#a8a498) | beige #a99480; ochre #a98058; salmon #b89487 | take .10 from #ebe4d0 to #d0a896:.05 #a98058:.05 | 3 photos, part shade; **cell-grid only** |
| mli-neo-sudanese-office, mli-neo-sudanese-midrise (wall) | #c9a070:.40 #b88a5c:.30 #d4b084:.20 #a87a50:.10 | ministries pale cream and white | add #e4dccb:.20 (from #c9a070) | **eye judgement only**, 2 overcast photos of one street |
| flat-roof slab looks #b8b0a0 (roof) | #b8b0a0:.50 #a39f97:.30 #c8bca8:.20 | #9e8f84 #938979 | no change | **single photo**, mixed light; within lightness error |
| all other looks | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Bamako rented-room rows and compounds (large shares): walls seen only behind traffic.
- Sheet-roof colours, granaries, warehouses, workshops.
- A Dogon stone-house look: one new house only; the pack has none, so nothing to correct.
- Every number is a cell-grid reading; the Siby reading is in hard midday light and may read light.
