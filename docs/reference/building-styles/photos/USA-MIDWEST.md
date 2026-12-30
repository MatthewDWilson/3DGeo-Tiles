# Photo colour check: usa-midwest 0.1.1 (OH, MI, IN, IL, WI, MN, IA, MO, ND, SD, NE, KS), regional pass, batch A (31 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (29 Dec, cached in `api/`): Houses in Chicago, Columbus (Ohio), Detroit,
  Indiana, Minneapolis, Missouri. 40 titles (`../bin/usa-midwest_dl.txt`).
- All 40 thumbnails fetched on 31 Dec, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg`
  ([n] = list order); zooms `z_a.jpg` [5 0 14 33], `z_b.jpg` [32 20 4 26].
- Unusable: [2] (trees), [25] (dark), [31] (far); [15] [16] (Detroit, overcast boulevards) give eye counts only.
  35 usable.
- Mix: ordinary Chicago streets (bungalow belt [4] [5], two-flats [0], greystones [6] [7]), Minneapolis
  (6 ordinary houses), Columbus, Detroit (incl. a new EcoHomes row [21] and tiny houses [18]), Indiana suburbs
  (Munster [22] [23]) and small towns; some historic districts (Brush Park, Victorian Village, Lafayette MO).
- Readings: `../bin/bx.sh` boxes and eye counts; many photos overcast or autumn; lightness +-20%.

## Samples (box readings)
- Red-brown brick bungalow [5] Chicago #6b3c2d (overcast); two-flats [0]: red #624341 and #5e4243, **buff** #907562.
- Bungalow belt [4] (sunlit): tan brick #8e7f67, red-brown #986b56. Tudor cottage [33] Minneapolis: orange-brown
  variegated brick #9e704e (sunlit). Tudor [20] Detroit: brown brick #78573d.
- Beige siding Cape [14] Columbus #6f664d (overcast). Light grey siding [32] Minneapolis #6a6e75 (shade side).
  Olive-grey stucco foursquare [26] Indiana #878783.
- Roofs: dark grey [5] #4a4e55, [14] #363530, dark brown [32] #423f45; sunlit brown [20] #c08762, [33] #9d9090.

## Eye counts (38 fronts in 35 photos)
- **Brick 18 (.47):** red or red-brown 12, buff, tan or yellow 6 (two-flats, bungalows, Munster suburb, Olivette
  ranch). Greystone or limestone 3 [6] [7] [38]. Rock-faced stone 1 [37].
- **Sided or stucco 18:** white or very light 10, grey 3, beige or tan 4, maroon 1. Modern and tiny houses 2.
- Roofs (25 readable): dark grey or black 10, mid or light grey 8, brown 5, metal 2 (red [9], green [28]).
- **Roof form:** Chicago two-flats and greystones are flat behind parapets; bungalows low hip; frame houses steep
  gable. The pack's forms (brick-flats and greystone-flats flat, brick-bungalow hip) fit.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| brick-bungalow (wall) | 9c4a38:.30 7d3a2c:.22 b08968:.18 c9a77c:.12 5e3b30:.10 4a3a34:.08 | red-brown 8, tan or buff 4, orange-brown variegated 2 of 14 brick houses | 9c4a38:.26 7d3a2c:.20 b08968:.18 c9a77c:.12 a0664a:.10 5e3b30:.08 4a3a34:.06 | adds the orange-brown variegated brick of [33] and [4]; **eye count 14, boxes 5** |
| brick-flats (wall) | 9c4a38:.35 b08968:.28 7d3a2c:.25 5e3b30:.12 | [0]: red 2, buff 1 | no change | fits; **single photo** |
| greystone-flats (wall) | b8b4a8:.50 a8a498:.30 c9c4b8:.20 | [6] [7]: beige-grey, warm limestone | no change | fits by eye; **2 photos** |
| foursquare (wall) | f2f0ea:.35 e6d9a8:.15 c9b99a:.15 8a9a7a:.12 9a9c98:.10 6f8597:.08 5a5148:.05 | [24] cream, [26] olive-grey stucco #878783 | no change | fits; **2 photos** |
| sided-ranch, sided-two-storey, split-level, sided-townhouse-row (national) | f2f0ea:.28 c9b99a:.22 9a9c98:.18 6f8597:.09 ... | white 10, beige 4, grey 3, maroon 1 of 18 | see `../usa-national.md` | white leads more; no blue or green front seen here |
| national sided roof | 6b6b6b:.30 3a3a3c:.30 5a4a3c:.22 2b2b2d:.10 8a7a66:.08 | dark .40, grey .32, brown .20, metal .08 | see `../usa-national.md` | brown fits here (.20) |
| brick-front-townhouse, old-brick-row, brick-garden-walk-up, brick-courtyard-block | as national | Detroit and Columbus brick: red-brown | no change | no courtyard block or garden walk-up reached |
| mobile-home, dark-sided-modern | national | [21] EcoHomes: dark red and wood cladding, metal roofs | no change | **single photo** |

## What the photos cannot settle
- Post-war ranches and split-levels: two suburbs ([22] Munster, [39] Olivette) only; Iowa, Kansas, the Dakotas and
  Wisconsin: none (no category used).
- Brick hexes are mostly overcast; sunlit brick reads warmer and more orange (#986b56-#9e704e) than 9c4a38.
