# Photo colour check: chn-yangtze 0.1.1 (Shanghai, Jiangsu, Zhejiang, Anhui, Jiangxi, Hubei, Hunan), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Villages in Anhui/Jiangxi/Zhejiang" hold only sub-categories or are
  missing; "Wuzhen", "Zhouzhuang" missing). 6 generator calls: Hongcun, Xidi, Fenghuang, Streets in
  Suzhou, Streets in Wuhan, Streets in Hangzhou. **"Fenghuang" is the phoenix motif category, not the
  Hunan town: one call wasted, nothing taken from it.** 40 thumbnails (800 px), all 200; no refusal,
  no STOP. `provenance.csv`.
- Mix: 14 Hongcun and 10 Xidi (southern Anhui Huizhou villages: lanes, walls, a roof view; 9 of them
  interiors, silkworms or ducks, unused), 8 Suzhou (old-town streets, Wuzhong suburb, Changshu road),
  6 Wuhan (Hankou streets, a 2025 estate), 2 Hangzhou (an alley, a mid-rise estate).
- **Caution:** the "CN Hongcun/Xidi 0806" set (19 of the 24 village photos) has a warm, sepia white
  balance: whites read cream and greys read brown. The UNESCO set (114149-114155) is neutral.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`), lit cells only; lightness +-15%.

## Samples (cell-grid)
- **Huizhou lime walls** (added white-wall looks): neutral photo, renovated wall #e0dfdf (cells
  #cecac9-#f1f1f2, Hongcun courtyard); 0806 set, lit walls #c0b5a1-#d3c4af, weathered and stained
  #a69278-#e0c7a9 (Hongcun), wall seen across Xidi #ad977c, lane walls in shade #8b7967. By eye: about
  half of the walls are streaked grey or brown with mildew below the eaves.
- **Huizhou roofs**: grey clay tile, roof view over Xidi #7b6856 and #7b6858-#846d5b (Hongcun), both
  under the warm cast; shaded roof rows #4e4333. Neutral equivalent about #6e6a66 (judgement).
- **Towns**: Suzhou old-town shophouses white render with dark grey timber and tile; Feng Qiao white
  render #a7a5aa (overcast); Wuzhong suburb white-tiled villas and walk-ups #888883 (overcast).
  Wuhan: colonial yellow render #c8bc7c, red brick in shade #7b6255; 2025 estate towers pale cream
  #d9d1c2 and yellow #e7ddb6. Hangzhou estate grey-beige.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-white-wall-house, chn-white-wall-terrace (wall, added) | #f0eeea:.50 #e8e6e0:.30 #d8d6d0:.20 | clean white only where renovated; about half the walls stained grey-brown | #f0eeea:.30 #e2e0da:.25 #d0c8b8:.25 #b0a490:.20 | weathered lime is the common look in both villages; **cell-grid, 2 villages, 1 photo set with a warm cast** (hues of the stains uncertain) |
| chn-white-wall-house, chn-white-wall-terrace (roof, added) | #4a4a4c:.50 #5a5a58:.30 #3a3a3c:.20 | grey tile reads #7b6856-#846d5b (warm cast), shade #4e4333 | #5a5a58:.40 #6a6866:.35 #4a4a4c:.25 | lit tile is lighter than the draft's near-black; **cast photos**, so lightness only |
| chn-walkup-slab-painted, chn-residential-tower-painted | country 0.3.0 | Wuhan estate pale cream and yellow; Wuhan colonial yellow | no change | the country correction (whites, yellow added) fits |
| chn-brick-walkup-old | as country | Wuhan red brick in shade only | no change | not measurable |
| village brick and earth houses, sheds | as country | no village outside Huizhou; no shed | no change | not covered |

## What the photos cannot settle
- Zhejiang, Jiangxi, Hunan and Hubei villages (white tile and render self-built houses): no listing.
- Water towns of Jiangsu and Zhejiang (Wuzhen, Zhouzhuang): categories missing under those names.
- True wall and roof hues in Huizhou: most village photos carry a warm cast.
