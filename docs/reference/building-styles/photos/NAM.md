# Photo colour check: Namibia (nam-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 5 generator calls: Houses in Namibia (28 files), Streets in Windhoek (36), Buildings in Windhoek
  (50), Katutura (21), Oshakati (27). 40 thumbnails (800 px) downloaded. Every request returned
  200; no refusal, no STOP. Skipped: Kolmanskop ruins, Bundesarchiv prints, `.tif` files, the
  tailoring and market interiors.
- Mix: 13 house photos (5 coastal villas in Swakopmund and Walvis Bay, 3 German-period buildings in
  Luderitz and Swakopmund, 1 stone house, 2 reed-mat settlements at Aussenkehr, 2 rural homesteads
  on 2002 slides), 16 Windhoek street views (2 at night, unused; 3 close-ups of signs or plants),
  8 Windhoek buildings (offices, industrial, a B&B, an informal settlement with a colour cast),
  Katutura (2), Oshakati shacks (2), 1 northern road. Sheets `sheets/g0..g36.jpg`; boxes
  `sheets/bx1.jpg`, `bx2.jpg`, `sheets/b/`; spec `sheets/spec.txt`; kept `sheets/accepted.txt`.
  Provenance: `provenance.csv` (40 rows).
- **25 readings from 14 of the 40 photos**: 9 box samples from 7 photos survived the rule and the
  eye check (8 dropped: boxes on sky, glass or shade); 16 are **cell-grid readings only**
  (`cells.py`). Linear-light means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **German-period shops and houses (coast)**: strong yellow render #d9c281 in sun, #ad8528 in
  shade (Luderitz, **cell-grid only**); #9e8e7a box and #a49278 (Swakopmund, overcast); deep blue
  #123f5b, overcast yellow #7c5b25, orange-red #832f15 (box) (Luderitz); slate blue-grey #68696a
  (Swakopmund, **cell-grid only**). Visual: 4 of 5 German-period photos show saturated yellow;
  white trim everywhere. Roofs: teal sheet #2e697c (**cell-grid only**, **single photo**), green
  sheet (visual), grey slate (visual, Swakopmund).
- **Coastal villas and holiday rows**: white render #d7d7d4, #cdd1d0 (**cell-grid only**); brown
  render #686152 (box); red tile #81554b (Walvis Bay, 2002 slide). Visual: red-brown or dark
  green-grey walls on 3 of 6 beach houses.
- **Suburban Windhoek**: peach render boundary wall #dab8ae (B&B); beige house #bbaf8e (**cell-grid
  only**). Visual: red or grey sheet roofs on 3 photos.
- **Township houses (Katutura)**: grey render #b5bbb6 and cream #cdc4a6 (**cell-grid only**,
  **single photo**). Visual: no pastel colours on the Katutura street; blue zinc on 1 shack.
- **Shacks (Oshakati)**: weathered zinc #727984 and #4c5664 (boxes, **single photo**).
- **Reed-mat dwellings (Aussenkehr)**: golden reed #b98f5b (**cell-grid only**, **single photo**);
  no pack look covers them.
- **Offices and industry**: face brick #936c43 (**cell-grid only**, **single photo**); cream
  industrial render #d2c8b1 to #dcd0b6 (**cell-grid only**, **single photo**).
- **Stone house**: rubble stone #b7a69f (box, **single photo**).
- No measurable northern block homestead, thatched hut, farm or fish factory.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| nam-german-shop-building (wall) | #f2efe6:.40 #ecd9a0:.30 #e8dcc0:.20 #d9b0a0:.10 | yellow #d9c281 #a49278 #9e8e7a; blue #123f5b; slate #68696a; orange #832f15 | #f2efe6:.30 #ecd9a0:.20 #e0c060:.25 #e8dcc0:.10 #d9b0a0:.05 #5f7f8f:.05 #c0603a:.05 | saturated yellow on 4 of 5 photos; most readings **cell-grid only** |
| nam-german-shop-building (roof) | #8a3a30:.50 #7a5a4a:.30 #8f969c:.20 | teal sheet #2e697c; green and slate (visual) | #8a3a30:.40 #7a5a4a:.20 #8f969c:.20 #2f6a7c:.20 | teal rests on **a single photo** (**cell-grid only**); slate and green are **eye judgement** |
| nam-coast-holiday-row (wall) | #f2efe6:.39 #ebe7dc:.23 #d9d0b8:.15 #e6c8a0:.15 #a9c8dc:.08 | white #d7d7d4 #cdd1d0; brown #686152; red-brown (visual) | #f2efe6:.35 #ebe7dc:.20 #d9d0b8:.15 #e6c8a0:.12 #a9c8dc:.08 #7a6e5c:.10 | dark walls on 3 of 6 beach houses: 1 box, the rest **eye judgement** |
| nam-zinc-shack, nam-shack-row (wall) | #b9bdc1:.50 #8f969c:.30 #8a5a42:.20 | weathered zinc #727984 #4c5664 | #b9bdc1:.35 #8f969c:.30 #727984:.20 #8a5a42:.15 | both samples darker than #b9bdc1; **single photo** |
| nam-township-house, nam-township-semi (wall) | #e8dcc0:.20 #ecd9a0:.20 #e6b8a8:.10 #a9c8dc:.20 #b9d6c0:.20 #e0a070:.10 | grey #b5bbb6, cream #cdc4a6; no pastels | #e8dcc0:.25 #ecd9a0:.15 #e6b8a8:.10 #a9c8dc:.12 #b9d6c0:.12 #e0a070:.08 #b5b8b2:.18 | **single photo**, **cell-grid only**; small shift only |
| nam-face-brick-* (wall) | #b86a48:.40 #c9906a:.30 #a8583a:.20 #d9b08a:.10 | #936c43 | no change | **single photo**, **cell-grid only** |
| nam-stone-kraal-building (wall) | #a89880:.40 ... | #b7a69f | no change | within the palette (**single photo**) |
| nam-mini-unit-row, nam-concrete-office (wall) | cream and concrete | #d2c8b1 #dcd0b6 | no change | within the palette |
| all other looks | as current | nothing usable | no change | not settled |

## What the photos cannot settle
- Northern (Owambo) block homesteads and thatched huts, the largest rural looks: only 1 road photo
  and 2 Oshakati shack photos; no homestead close enough to measure.
- Reed-mat farm-worker dwellings (Aussenkehr): seen on 2 photos, no look in the pack.
- Windhoek suburbs, townhouse complexes and walk-up flats: houses hidden behind walls and trees.
- Industrial sheds and fish factories: 1 industrial photo, far away.
- Absolute lightness: coastal fog and overcast skies at Luderitz; very bright sun inland.
