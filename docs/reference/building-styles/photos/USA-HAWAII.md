# Photo colour check: usa-hawaii 0.1.1, regional pass, batch B (30 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 category calls (30 Dec, cached in `api/`): generators Houses in Hawaii; Houses in Maui;
  20th-century houses in Hawaii (no files); Cottages in Hawaii; Buildings in Hawaii; and one sub-category listing of
  Houses in Hawaii. Names checked in one shared call (`../usa-any/api/cats_04.json`): **no Honolulu, Oahu, Hilo or
  Kauai house category exists on Commons**, so the thin state-wide categories were all there was.
- 31 thumbnails (not 40: the categories ran out of usable photos), no refusal. `provenance.csv` (31 rows). Sheets
  `sheets/g0..g24.jpg` ([n] = list order in `../bin/usa-hawaii_dl.txt`).
- Unusable: [1] [28] faded 1970s prints, [4] an outdoor shower, [6] [7] houses hidden by palms, [9] [16] [17] [22]
  too far, [18] night flash; [29] Rainbow Tower and [27] a metal coffee shed counted apart. About 19 photos, 25 houses.
- **Bias: rural and upcountry.** Lanai City, Upcountry Maui (Olinda, Makawao), Puna on the Big Island, plantation
  houses. **No Honolulu suburb, no block house, no walk-up**: the pack's hi-block-*, hi-stucco-* and the Oahu
  ranch are unchecked. Many photos are plant studies (Starr) with a house behind.

## Samples (box readings)
- Lanai City plantation houses [5]: pale yellow #cfdeb6, mint #c5e2bd, **red metal roof #c76153**, **blue metal roof
  #55829c** (sun). Dark sage board [21] Olinda #434c4d (shade). Brown-stained board [19] Makawao #79655e; red-brown
  stained wood [12] Kahena #a98483. White board in shade [23] #8e9a9c.

## Eye counts (25 houses)
- Walls: **green, sage, mint or teal 7 (.28)**, **brown or red-brown stained wood 6 (.24)**, white 5 (.20), yellow,
  cream or ochre 3, beige or peach render 3 ([13] [15]), blue 1.
- Roofs (18 readable): grey (corrugated metal or asphalt) 8 (.44), brown 4, red metal 2, green metal 1, blue metal
  1, light metal 1, rusted 1. About half are corrugated or standing-seam metal. All pitched (hip and gable).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| hi-hip-roof-ranch, hi-two-storey-hip-house, hi-hip-roof-townhouse; sided-* override (wall) | f2f0ea:.24 e6dcc0:.20 c9b99a:.14 8fa58a:.10 4f6a54:.08 a8c0c8:.08 d9cfa8:.07 8a6a4a:.05 6b3a30:.04 | green .28, brown wood .24, white .20, yellow .12, beige .12, blue .04 | f2f0ea:.20 8fa58a:.14 e6dcc0:.12 4f6a54:.10 8a6a4a:.10 c9b99a:.10 6b3a30:.08 d9cfa8:.06 a8c0c8:.06 d9b860:.04 | greens and stained wood up, cream down; **eye count, 25 houses, rural bias** |
| same looks (roof) | 6b6b6b:.24 8a7a66:.18 5a4a3c:.16 4a5a4c:.12 7a3b2e:.12 c9c9c4:.10 3a3a3c:.08 | grey .44, brown .22, red .11, green, blue, light metal | 6b6b6b:.30 8a7a66:.14 5a4a3c:.12 7a3b2e:.12 c9c9c4:.10 4a5a4c:.10 3f5a7a:.06 3a3a3c:.06 | grey up; a blue metal added; **eye count, 18 roofs** |
| hi-plantation-house, hi-farm-cottage, hi-plantation-store, hi-plantation-shed | white and green walls; red, green and grey metal roofs | [5] Lanai City yellow and mint under red and blue metal; [2] [20] [21] green boards | roof: add 3f5a7a:.10 (from 8a8f93 .15 to .10, 8a5a3a .10 to .05) | blue metal roofs are part of the plantation-town look; **2 photos** |
| hi-stucco-tract-house, hi-stucco-townhouse, hi-block-house, hi-block-townhouse, hi-block-walk-up | cream and pastel render | [13] [15] beige and peach render (Oahu hillside condos) | no change | **not checked**: no Honolulu category |

## What the photos cannot settle
- Honolulu and Oahu suburbs (Mililani, Ewa, Kaneohe), where most people live, and walk-up apartments (the pack's
  hi-block-walk-up has .40 of apartment weight). Commons has no category for them; another source would be needed.
