# Photo colour check: usa-california 0.1.1, regional pass, batch B (30 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (30 Dec, cached in `api/`): Houses in Los Angeles; Houses in San
  Francisco; Houses in San Jose, California; Houses in Sacramento, California; Houses in Riverside, California;
  Houses in Long Beach, California. Names checked in one shared call (`../usa-any/api/cats_04.json`); "Houses in San
  Diego" and "Bungalows in Los Angeles" do not exist on Commons.
- 40 thumbnails, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg` ([n] = list order in
  `../bin/usa-california_dl.txt`).
- Unusable: [0] aerial, [1] aerial (filed under Long Beach but shows a coastal town with an island, probably not
  California), [2] 1950 black and white, [9] night, [20] houses too far. 35 usable.
- **Bias:** LA's pre-war Craftsman, Victorian and Spanish streets (Harvard Heights, Angelino Heights, West Adams),
  San Francisco's Sunset and St Francis Wood, San Jose bungalows. Post-war tract stock: [8] Norton Avenue stucco
  ranches, [34] Emory Street; new tract: [21] Sacramento model homes, [23] River Lake townhouses. Coastal fog and
  shade in many; lightness +-20%.

## Samples (box readings; most fronts were in shade)
- Olive stucco [16] LA duplex #787c5b. Pink-beige stucco [13] #877b81 (part shade). Salmon siding [24] #a39598
  (shade). Grey siding [14] #848786. Cream stucco [33] #a39b83 (shade).
- Roofs: dark grey asphalt [22] #696d6f; others by eye.

## Eye counts (35 houses)
- Stucco 16: white, cream or off-white 5, beige or tan 4, **pink or salmon 3** ([13] [19] [31]), grey 3, olive 1.
- Siding or shingle 18: white 5, grey 3, **yellow or cream 3**, blue-grey 2, salmon 2, tan or brown 2, grey-green 1.
- Brick 1 ([36] San Jose).
- Pitched roofs (25): grey asphalt 15 (.60), brown asphalt 4 (.16), red clay tile 5 (.20; Spanish revival only),
  brown concrete tile 1 ([21] new tract). Flat or near-flat 5 ([3] [4] [6] [27] [28]; modern and SF row).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| stucco-ranch, stucco-townhouse-row, stucco-duplex, stucco-garden-walk-up (wall) | e6d8c0:.22 d9c3a3:.18 f0ebe0:.15 c2b8a8:.12 9a9c98:.10 c8a882:.08 6f8597:.08 8a9a7a:.07 | white .31, tan .25, pink .19, grey .19, olive .06 | f0ebe0:.22 e6d8c0:.18 d9c3a3:.14 e0b8a0:.10 c2b8a8:.10 9a9c98:.10 c8a882:.06 8a9a7a:.05 6f8597:.05 | a pink-salmon share; more white; **eye count, 16 stucco fronts** |
| stucco-ranch, craftsman-bungalow, sided-ranch (roof) | 6b6b6b:.32 5a4a3c:.28 3a3a3c:.20 8a7a66:.20 | grey .60, brown .16 (tile roofs counted apart) | 6b6b6b:.34 8a8a88:.16 3a3a3c:.16 5a4a3c:.14 8a7a66:.10 a9adb0:.05 9a9188:.05 | grey leads; brown cut from .48 to .24; **eye count, 20 asphalt roofs** |
| craftsman-bungalow (wall) | 8a9a7a:.20 8a6a4a:.18 c2b8a8:.16 d9c3a3:.14 6f8597:.12 f0ebe0:.10 5a5148:.10 | white .28, grey .17, yellow .17, blue-grey .11, salmon .11, brown .11, green .06 | f0ebe0:.20 c2b8a8:.14 9a9c98:.12 e6d9a8:.12 6f8597:.10 8a9a7a:.10 8a6a4a:.08 d4a090:.08 5a5148:.06 | brown and green cut; white, grey and yellow up; **eye count, 18 sided fronts** |
| sided-ranch (CA own; also the sided-townhouse-row override) | c2b8a8:.20 f0ebe0:.18 8a9a7a:.14 6f8597:.12 8a6a4a:.12 9a9c98:.12 d9c3a3:.08 4a4f55:.04 | as above; ranches [34] white, [8] cream | f0ebe0:.26 c2b8a8:.18 9a9c98:.14 6f8597:.12 8a9a7a:.10 e6d9a8:.08 8a6a4a:.08 4a4f55:.04 | more white; **eye count, historic bias** |
| spanish-revival-bungalow, stucco-courtyard-block, spanish-tile-shop (wall) | f0ebe0:.45 e6d8c0:.30 d9c3a3:.15 e0b89a:.10 | [13] [16] [17] [19] [31]: pink-beige, olive, grey, salmon; none white | f0ebe0:.30 e6d8c0:.20 e0b89a:.18 d9c3a3:.12 c2b8a8:.10 8a8c6a:.05 c9a0a0:.05 | LA Spanish revival is pastel; **5 photos** |
| victorian-timber-row | pastel mix | [10] [11] [24] [25]: salmon, yellow, lavender-grey | no change | fits; **4 photos** |
| stucco-tile-two-storey | tan stucco; a8553a-led tile | [21] Sacramento: tan, olive and cream stucco under brown-grey concrete tile | no change; consider 8a7a66 up | **single photo** |
| dingbat, podium-midrise, flat-roof-modern | as pack | [6] Case Study 25 grey render, flat; [27] dark modern | no change | **2 photos** |

## What the photos cannot settle
- San Diego, the Inland Empire and Central Valley tract houses (Fresno and Bakersfield had few or no files).
- The share of concrete-tile roofs on post-1980 houses: one photo.
