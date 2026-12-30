# Photo colour check: usa-mid-atlantic 0.1.1 (NY, NJ, PA, DE, MD, DC), regional pass, batch A (31 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (29 Dec, cached in `api/`): Houses in Pennsylvania, Houses in Pittsburgh,
  Row houses in Philadelphia, Row houses in Baltimore, Houses in Buffalo (New York), Houses in New Jersey.
  40 titles (`../bin/usa-mid-atlantic_dl.txt`).
- 29 Dec: 11 thumbnails before the batch's 503; 31 Dec: the other 29, no refusal. **40 photos**, `provenance.csv`
  (40 rows). Sheets `sheets/g0..g36.jpg` ([n] = list order); zooms `z_a.jpg` [17 20 23 24], `z_b.jpg` [26 22 37 39].
- Unusable: [12] (sunset), [2] and [5] (silhouettes), [33] and [35] (houses too far). 35 usable.
- Mix: small-town Pennsylvania [0]-[8] and Pittsburgh [9]-[16] (older frame and brick), **12 street-level row-house
  photos** of Philadelphia [17]-[22] and Baltimore [23]-[31] (good, ordinary streets), Buffalo [32]-[37] (some
  historic), New Jersey [38]-[39]. Mostly pre-1940; one post-war ranch [39] and one new build [36].
- Readings: `../bin/bx.sh` boxes and eye counts; many photos overcast, lightness +-20%.

## Samples (box readings)
- Painted brick rows, Philadelphia [17]: red #a4404a, sage #a6b8ab (sunlit).
- Orange-red brick row, Tacony [20] #d79e7c (low sun). Red brick porch row, Baltimore [24] #873b2c.
- Baltimore [23]: buff or orange brick #b39b80, **formstone or light stone** #c1baac, rusticated grey base #9b9686.
- Baltimore porch fronts [26]: painted bays red #a17d76, cream #dbd2c1. Philadelphia [22] red-brown brick #755b55.
- Buffalo [37]: blue-grey siding #969e9e (overcast); red brick neighbour #b49582 (sunlit).
- New Jersey ranch [39]: tan siding #ccbaa2 (sunlit), brown asphalt roof #5a514b.
- First pass: beige siding #7e7a69 (overcast), pale yellow #928e6f-#a28a72, split-level brick base #7f6e5a,
  brown roofs #776a5b and #928a84, light grey roof #939595.

## Eye counts
- **Row fronts (12 photos, about 60 fronts):** red or red-brown brick in 11 photos (about .70 of fronts), painted
  brick or painted bays (red, sage, cream, grey, yellow, blue) in 4 (about .12), orange or buff brick 2 (.08),
  formstone or grey stone 2 (.06), sided upper floors 2. **Every Philadelphia and Baltimore row has a flat roof**
  (porch roofs and parapets), as the pack's flat row looks have.
- **Sided houses (21 fronts):** white 5, beige or tan 4, pale yellow or cream 4, grey 3, blue 2 (one navy new build),
  sage 1, red 1, other 1.
- Detached roofs (16): dark grey or black 7, brown 4, mid or light grey 3, green metal 1, other 1.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| brick-porch-rowhouse (wall) | 9c4a38:.38 7d3a2c:.18 b08968:.14 b9a48a:.10 9a9c98:.08 6b4a3a:.07 c9b99a:.05 | red brick .70, painted .12, buff/orange .08, formstone .06 | 9c4a38:.36 7d3a2c:.20 b08968:.10 6b4a3a:.08 b9a48a:.06 c1baac:.06 9a9c98:.05 dbd2c1:.05 a6b8ab:.04 | adds formstone grey and painted cream and sage; **eye count, 12 photos; boxes 6** |
| old-brick-row (national; .17 here) | 7d3a2c:.40 9c4a38:.35 5e3b30:.25 | Philadelphia rows: red, red-brown, bright painted red | 9c4a38:.38 7d3a2c:.32 5e3b30:.15 a4404a:.08 b08968:.07 | lighter red leads, a painted red and a buff; **eye count, 6 Philadelphia photos** |
| sided-two-storey, sided-ranch, sided-townhouse-row (national) | f2f0ea:.28 c9b99a:.22 9a9c98:.18 6f8597:.09 e6d9a8:.08 8a9a7a:.08 b08968:.04 4a4f55:.03 | 21 sided fronts as above | see `../usa-national.md` | yellow and cream larger here (.19) than elsewhere |
| mid-atlantic-split-level (wall) | f2f0ea:.26 c9b99a:.20 9a9c98:.18 e6d9a8:.10 6f8597:.10 8a9a7a:.08 b9a48a:.08 | [7] pale yellow over brown brick | no change | fits; **single photo** |
| postwar-cape (wall) | f2f0ea:.30 c9b99a:.18 ... 9c4a38:.08 | NJ ranch [39] tan with red shutters | no change | **single photo** |
| brick-colonial-house, brick-twin-house | red-led brick | Bolivar [0], Pittsburgh [9]-[11], [16] | no change | fits; few detached brick houses |
| sided looks (roof, national palette) | 6b6b6b:.30 3a3a3c:.30 5a4a3c:.22 2b2b2d:.10 8a7a66:.08 | dark .44, brown .25, grey .19 of 16 | no change here | brown is real in PA and NJ; see national note |
| brownstone-row, brick-tenement-walk-up, postwar-brick-slab-block, stone-colonial-house | as pack | Germantown [21]: grey stucco and schist with a slate mansard (not brownstone) | no change | no New York brownstone or apartment block reached |

## What the photos cannot settle
- New York City (brownstones, tenements), garden apartments and New Jersey suburbs: none or one photo.
- Formstone share: two Baltimore photos only; the pack has no formstone colour, so the proposal adds one at .06.
