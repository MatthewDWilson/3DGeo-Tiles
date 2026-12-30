# Photo colour check: usa-new-england 0.1.1 (CT, ME, MA, RI, VT), regional pass, batch A (31 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (29 Dec, cached in `api/`): Houses in Massachusetts, Worcester (MA),
  Maine, Vermont, Connecticut, Providence (RI). 40 titles (`../bin/usa-new-england_dl.txt`).
- 29 Dec: 20 thumbnails, then the batch's one 503 (`../STOP-batchA-20261229.txt`). 31 Dec: the other 20, no
  refusal. **40 photos**, `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg` (index [n] = list order, 12 per
  sheet); zooms with a 0.05 grid: `sheets/z_a.jpg` [20 24 25 34], `z_b.jpg` [35 21 23 37].
- Unusable for walls: [19] (aerial of the Portland coast). 39 usable.
- **Bias: mostly historic.** CT and Maine are 18th-19th century heritage sets; Providence and Vermont are listed
  houses; only Worcester [34]-[39] and the Holden mill row [33] show ordinary multi-family streets. No post-war
  suburb or vinyl ranch.
- Readings: `../bin/bx.sh` boxes (linear light, darkest 25% and brightest 10% dropped) and eye counts. Sunlit white
  siding reads #c1c8cb-#d5d6d7, in shade #9c9c9c-#b5b4b4; lightness +-15%.

## Samples (box readings; those for [0]-[19] are kept from the 29 Dec pass)
- Pale blue-grey siding [20] Bradford #ced5d9, #c9d2d5 (sunlit). White [23] Providence #c1c8cb (sunlit).
- Sage-green [24] Providence #52665b (part shade). Tan or khaki [25] Gammell duplex #807364 (overcast).
- **Mint-green triple-decker** [34] Worcester #98b2a7 (sunlit). Pale yellow triple-decker [35] #818780 (overcast).
- Weathered cedar shingle [21] Woods Hole #5b5b5e (shade side); brown shingle [37] Worcester #5e5751.
- Earlier: barn red [1] #ab6f65-#b68278 sunlit; slate blue [9] #66767b; sage [13] #929694; salmon [11] #b98a7a.
- Roofs: [24] #e9e2d8 (bleached light asphalt, sunlit), [23] #bcb8b3, [21] #7d766f weathered; earlier #6b7277-#9d999b.

## Eye counts (45 fronts in 39 photos; 43 sided, 2 brick)
- Walls: white 16 (.37), light grey 7 (.16), barn red 4 (.09), pale blue-grey 3, sage or mint 3, brown or brown
  shingle 3, weathered grey shingle 3, pale yellow 2, tan or khaki 2, salmon 1; red brick 2 (Providence, Brandon).
- Roofs (30 readable): mid or light grey 12 (.40), dark grey or black 8 (.27), weathered wood 5 (.17), slate 3,
  metal 2 (Pownal, North Hero). No brown or red roof.
- Roof form: houses all pitched (gable, gambrel, mansard). Triple-deckers: [36] and [37] flat or near-flat, [34]
  and [35] low hip; the pack's flat triple-decker fits.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| colonial-two-storey, two-family-house, gambrel-colonial (wall); same palette on the `use` overrides of sided-ranch, sided-townhouse-row, sided-duplex, sided-twin-home | f2f0ea:.30 9a9c98:.15 e6d9a8:.10 8c8578:.10 6f8597:.10 c9b99a:.10 8a9a7a:.08 7d2f2a:.07 | white .37, light grey .16, red .09, blue .07, green .07, brown .07, yellow .05, tan .05 | f2f0ea:.36 d3d4d2:.14 7d2f2a:.08 6f8597:.08 8a9a7a:.08 8c8578:.08 9a9c98:.06 e6d9a8:.06 c9b99a:.06 | more white, a light grey; beige cut; **eye count, 43 sided fronts; historic bias** |
| cape-cod-house (wall) | f2f0ea:.32 9a9c98:.18 8c8578:.14 e6d9a8:.10 6f8597:.10 7d2f2a:.08 8a9a7a:.08 | as above | same as the row above | no separate evidence for capes |
| same looks (roof) | 3a3a3c:.35 6b6b6b:.30 2b2b2d:.15 5a4a3c:.12 4a5a4c:.05 7a2e28:.03 | light/mid grey .40, dark .27, weathered wood .17, slate .10, metal .07 | 6b6b6b:.30 3a3a3c:.22 8a8a88:.14 9a9188:.10 2b2b2d:.08 5a4a3c:.06 4a5a4c:.06 4a4f55:.02 7a2e28:.02 | lighter roofs and a weathered-cedar grey-beige; **eye count and boxes, 30 roofs** |
| triple-decker (wall) | as colonial (f2f0ea-led) | 5 fronts in [34]-[38]: mint, pale yellow, light grey, brown shingle 2 | f2f0ea:.24 9a9c98:.14 e6d9a8:.12 c9b99a:.10 8c8578:.10 98b2a7:.08 6f8597:.08 5e5751:.06 8a9a7a:.04 7d2f2a:.04 | adds the Worcester mint and brown shingle; **eye count, 5 fronts in 4 photos** |
| cedar-shingle-house (wall) | 8c8578:.45 9a9c98:.20 7a6a58:.20 6b5a4a:.15 | [8] #807e77, [21] #5b5b5e shade, [22] grey | no change | fits; **3 photos** |
| brick-bowfront-row, mansard-row, brick-garden-walk-up, brick-midrise-apartment | as pack | 2 brick fronts ([27], [29]): red | no change | no Boston row photographed |
| connected-farmhouse, shingled-outbuilding, clapboard-commercial-block, sided-workshop, shops | as pack | none | no change | no photo |

## What the photos cannot settle
- Ordinary post-war suburbs and vinyl colours: none reached; the white share (.36) leans on heritage houses.
- Boston bow-front rows, mill-town brick: none. The barn red's lightness: sunlit #ab6f65-#b68278, shaded #5c2c2a.
