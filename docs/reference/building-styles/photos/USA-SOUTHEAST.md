# Photo colour check: usa-southeast 0.1.1 (VA, WV, KY, TN, NC, SC, GA, AL, MS), regional pass, batch A (31 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (29 Dec, cached in `api/`): Houses in Tennessee, North Carolina,
  Virginia, Atlanta, Alabama; Mobile homes in the United States. 40 titles (`../bin/usa-southeast_dl.txt`).
- All 40 thumbnails fetched on 31 Dec, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg`
  ([n] = list order); zooms `z_a.jpg` [8 10 31 29], `z_b.jpg` [20 21 12 7].
- Unusable for walls: [0] (1970s swamp print), [1] (far lake shore), [16] (driveway), [39] (people in front of a
  trailer); [30] is a close-up of asphalt shingle (roof only); [37] is in Indiana (from the mobile-home category).
  34 usable.
- **Bias: mostly historic.** Atlanta historic districts (Lakewood Heights, Oakland City, Ansley Park, Druid Hills),
  NRHP houses in Alabama and Tennessee, Durham's Trinity Park. Ordinary post-war stock: one brick ranch street [20],
  one new suburb [28], a converted motel [18], three mobile homes [35] [36] [38].
- Readings: `../bin/bx.sh` boxes and eye counts; mostly sunny spring days; lightness +-15%.

## Samples (box readings)
- Light blue siding [12] Oakland City #8eb1cd-#9cbcd1 (sunlit); grey-blue [29] Strawberry Plains #71839b;
  slate blue [7] Atlanta #68767f (median, part shade).
- Pinkish beige [2] Burnt Corn #bab3b2; khaki-tan [8] Atlanta #6b5f40 (overcast, under trees).
- Orange-red brick ranch [20] Durham #9f7158 (sunlit). Painted crimson brick [23] McMinnville #6f2945 (overcast).
- Grey-green trailer [35] #92a0a3. Barn-red mobile home [36] #4a322d (shade).
- Roofs: **galvanised or silver metal** [3] #d2d2cf, [24] #dde5ec; **sage-green metal** [23] #aab19d; light grey
  asphalt [20] #e0e2de (sunlit), close-up [30] #a19e9c; grey-brown [12] #928d89; blue-grey shingle [29] #4f6c8d;
  purplish grey [21] #d2c8ce (sunlit, high).

## Eye counts (33 houses; 4 mobile homes counted apart)
- Walls: white siding 12 (.36), blue or blue-grey 4, beige, tan, khaki or pink-beige 4, grey 3, sage or grey-green 3,
  pale yellow 1, red brick 3, painted red brick 1, white stucco 1, natural log 1. Sided only (27): white .44,
  blue .15, beige/tan .15, grey .11, green .11, yellow .04.
- Roofs (28 readable): dark grey or black 9, mid or light grey asphalt 8, **metal 6** (silver 5 [3] [5] [24] [27]
  [35], green 1 [23]), grey-brown 4, blue-grey 1. All pitched; no flat roof among the houses.
- Mobile homes (4): white 2, grey-green 1, barn red 1; light metal roofs.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sided-ranch, sided-two-storey (own; also on the sided-townhouse-row and sided-twin-home overrides) | f2f0ea:.34 c9b99a:.22 9a9c98:.18 e6d9a8:.10 6f8597:.09 8a9a7a:.07 | white .44, blue .15, beige .15, grey .11, green .11 | f2f0ea:.40 c9b99a:.14 6f8597:.12 9a9c98:.12 8a9a7a:.10 e6d9a8:.08 d3d4d2:.04 | more white, blue and green; beige and grey cut; **eye count, 27 sided fronts; historic bias** |
| roof override on the SE looks | 3a3a3c:.30 5a4a3c:.25 6b6b6b:.25 8a7a66:.08 a9adb0:.07 7a2e28:.05 | dark .32, grey .29, metal .21, grey-brown .14 | 6b6b6b:.28 3a3a3c:.26 a9adb0:.14 5a4a3c:.12 8a8a88:.08 8a7a66:.06 4a5a4c:.03 7a2e28:.03 | **metal roofs are common** (6 of 28, rural and town); brown cut; **eye count, 28 roofs** |
| southern-porch-cottage (wall) | f2f0ea:.50 e6d9a8:.12 c9b99a:.12 8a9a7a:.10 6f8597:.08 9a9c98:.08 | porch cottages [3] [5] [6] [13]: all white | no change | fits; **4 photos** |
| mobile-home (national; .10 here) | f2f0ea:.35 c9b99a:.25 9a9c98:.20 e6d9a8:.10 6f8597:.10 | white 2, grey-green 1, barn red 1 | f2f0ea:.36 c9b99a:.20 9a9c98:.20 6f8597:.10 e6d9a8:.08 7d2f2a:.06 | a barn red; **eye count, 4 homes (FEMA photos)** |
| brick-ranch, brick-two-storey, brick-duplex (override) | 9c4a38:.45 7d3a2c:.20 b08968:.14 c9a77c:.08 f2f0ea:.08 5e3b30:.05 | red brick 3, painted red 1; [20] reads orange-red #9f7158 | no change | too few; **brick ranches are under-sampled** (1 street of 34 photos) |
| dark-sided-modern (own) | 33373b:.40 2b3a4a:.25 4a4f55:.20 3a4238:.15 | [19] Durham modern: grey and beige panels, dark roof | no change | **single photo**, not dark-walled |

## What the photos cannot settle
- The region's commonest house, the post-war brick or vinyl ranch, appears in only one street [20]; the brick share
  (pack .26 + .13) can't be checked. A later pass should use suburb or Neighborhoods categories.
- Metal roof share: 6 of 28 in mostly rural and small-town photos; Atlanta suburbs may have fewer.
