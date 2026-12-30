# Photo colour check: the national US looks in the West, batch B (30 Dec 2026, UTC)

Sources: `usa-mountain-west`, `usa-southwest`, `usa-california`, `usa-pacific-northwest`, `usa-alaska`, `usa-hawaii`
(each with colours.md, provenance.csv, sheets/). **231 Wikimedia Commons thumbnails** (40 a region, Hawaii 31),
36 category calls and 2 shared category-name checks (`usa-any/api/cats_03.json`, `cats_04.json`), 14:30-15:01Z,
**no refusal**. About 190 houses usable. Readings: `bx.sh` boxes and eye counts; lightness +-20%.
Compared against the national looks as batch A left them (PR #387 branch, `wt/usa`). **Bias:** as in batch A, mostly
historic streets; the exceptions are Eugene (12 suburban photos), Tempe ranches and two Sacramento tract photos.

## Where the West uses the national looks unchanged
Most western packs override the national sided palettes (Mountain West, Pacific Northwest, Alaska, Hawaii) or have
their own looks (California, Southwest). National palettes reach the West only in: MW sided-duplex (.12),
sided-twin-home (.10), brick-front-townhouse (.16) and the national roof on MW sided-townhouse-row; SW
sided-townhouse-row (.08); mobile-home (MW .09, SW .11, AK .12); dark-sided-modern (all six, .02-.06).

## National looks batch A changed: does the West agree?
| national look | batch A proposal | western evidence | verdict |
|---|---|---|---|
| sided family (wall) | f2f0ea:.36 c9b99a:.16 9a9c98:.10 6f8597:.10 e6d9a8:.08 8a9a7a:.08 d3d4d2:.05 7d2f2a:.03 b08968:.02 4a4f55:.02 | MW sided fronts (20): white .35, tan .25, blue .15, green .15, red .10. CA siding (18): white .28, grey .17, yellow .17. PNW (29): blue .28, green .21, white .10. AK (31): blue .29, brown .26. HI: green .28, brown .24 | **agrees for MW and CA**; PNW, AK and HI differ strongly and keep regional copies |
| national sided roof | 6b6b6b:.30 3a3a3c:.26 8a8a88:.12 5a4a3c:.12 2b2b2d:.06 a9adb0:.06 8a7a66:.04 9a9188:.04 | MW dark .39, grey .29, brown .23; CA grey .60, brown .16; PNW dark .45, grey .42, brown .10; SW grey .52, metal .15 | **agrees** (grey-led everywhere); MW has more brown (keep its copy, see below) |
| old-brick-row | 9c4a38-led | not used in the West | no evidence |
| mobile-home | f2f0ea:.36 c9b99a:.20 9a9c98:.20 6f8597:.10 e6d9a8:.08 7d2f2a:.06 | SW [36] white with silver trim; none elsewhere | no change; **single photo** |
| brick family (brick-front-townhouse, brick-ranch, brick-duplex, brick-garden-walk-up) | red-led, buff a fifth to a third | MW red brick 10 of 11 (Denver, Ogden); SW Phoenix ranches red and orange 4; PNW red 3, buff 2 | **agrees**; the MW override that leads with buff (b08968 .30) is contradicted |
| dark-sided-modern | 33373b-led | [37] MW mid-century, PNW [7] slate blue, [15] charcoal-green | no change; **3 photos** |

## Proposals for regional copies (details in each colours.md)
| region | look or override | proposal in one line | evidence |
|---|---|---|---|
| Mountain West | sided override | drop the override and use the batch A national palette, or the MW proposal (white .26, tan .18, blue .12, green .12) | eye count, 20 fronts |
| Mountain West | brick override | red-led: 9c4a38:.34 7d3a2c:.20 8a5a44:.16 b08968:.16 c9b99a:.08 5e3b30:.06 | eye count, 11 brick fronts |
| Mountain West | roof override | keep (dark .32, grey .26, brown .18) | eye count, 31 roofs |
| Southwest | sw-block-ranch wall and roof | white leads; red-orange brick .19; roofs light and blue-grey, brown cut to .12 | eye count, 14 ranches and 27 roofs |
| Southwest | pueblo looks | colours fit; weight up to .17 only if no NM split (flat roofs NM .55, AZ .15) | eye count, 36 photos |
| California | stucco, craftsman, Spanish revival | add pink-salmon; asphalt roofs grey-led; Spanish revival pastel not white-led | eye count, 35 houses |
| Pacific Northwest | sided override and roof | cool colours confirmed; blue up, cream added, brown cut; roof more mid grey | eye count, 29 fronts, 31 roofs |
| Alaska | sided override and roof | blue .34 in all, yellow .08 added; red and green metal roofs up | eye count, 31 houses, Southeast-heavy |
| Hawaii | hip-roof looks, plantation roofs | greens and stained wood up; blue metal roofs added | eye count, 25 houses, rural only |

## Southwest roof form (the styles agent's question)
Pitched 27, flat with parapet 9 (36 houses). Tucson 8 to 4, Phoenix and Tempe 13 to 0, Albuquerque and Santa Fe 4
to 5. Pitched roofs are mostly light or blue-grey asphalt, so grey-blue pitched roofs in a Tucson build are
realistic for its older streets. The stucco tile-roof tract house (sw-stucco-tile-house, .32) is absent from the
sample and stays unchecked.

## What the photos cannot settle
- Post-1980 suburbs in every western region (Phoenix, Las Vegas, the Front Range, the Wasatch Front, Inland California,
  Honolulu): a few photos at most. Commons has no Honolulu house category.
- Apartment, commercial and farm looks: almost no evidence; treat as provisional, as batch A did.
