# Photo colour check: the national US looks (`national/usa.json`), batch A (east), combined (31 Dec 2026, UTC)

Sources: `usa-new-england`, `usa-mid-atlantic`, `usa-southeast`, `usa-florida`, `usa-midwest`, `usa-south-central`
(each with colours.md, provenance.csv, sheets/). **240 Wikimedia Commons thumbnails** (40 a region), 36 generator
calls and 3 shared category-name checks. One 503 on 29 Dec (`STOP-batchA-20261229.txt`); the rest fetched on 31 Dec
without refusal. About 212 photos usable. Readings: `bx.sh` boxes (linear light) and eye counts; lightness +-15-20%.
Shared `intl-*` looks: none in the photos. **Bias:** every region leans on historic districts and listed houses;
post-war ranches and 1990s-2020s suburbs are thin everywhere (about 15 photos in all).

## What the six regions show
- **Sided fronts outside New England (87: MA 21, SE 27, FL 9, MW 18, SC 12):** white 36 (.41), beige, tan or khaki 15
  (.17), grey 9 (.10), blue or blue-grey 9 (.10), sage or green 7 (.08), pale yellow or cream 6 (.07), red or maroon 3,
  coral 1, other 1. New England (43) adds a light grey (.16) and barn red (.09); its own looks carry those.
- Blue reads lighter in sun than 6f8597 (#71839b-#8eb1cd); sunlit white #c1c8cb-#e8e5db.
- **Pitched asphalt roofs (about 140):** mid or light grey .36, dark grey or black .32, brown or brown-grey .14,
  **metal .08** (silver in the Southeast and rural towns), weathered wood .04 (New England), slate .02. Brown is
  strongest in Pennsylvania and New Jersey (.25) and the Midwest (.20), weakest in New England (0) and Florida.
- **Brick:** red or red-brown leads everywhere; buff or tan is a third of Midwest brick and a fifth in South Central.
  Sunlit brick reads warmer and more orange (#986b56-#d79e7c) than 9c4a38; overcast brick #5e4243-#873b2c.
- **Roof form:** detached houses are pitched everywhere (gable in the North-East, hip in Florida, bungalows and the
  South). Flat roofs are what the pack expects: Philadelphia and Baltimore rows, Chicago two-flats and greystones,
  Worcester triple-deckers, and a few modern houses. No region contradicts a pack's roof form.

## Proposal (national looks; the parent decides national versus a regional copy)
| national look | regions using it (weight) | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|---|
| sided-two-storey, sided-ranch, sided-townhouse-row, sided-duplex, sided-twin-home (wall) | MA .34/.13/.18, MW .26/.25/.34, FL .08; SE, SC and NE use own copies | f2f0ea:.28 c9b99a:.22 9a9c98:.18 6f8597:.09 e6d9a8:.08 8a9a7a:.08 b08968:.04 4a4f55:.03 | 87 sided fronts as above | f2f0ea:.36 c9b99a:.16 9a9c98:.10 6f8597:.10 e6d9a8:.08 8a9a7a:.08 d3d4d2:.05 7d2f2a:.03 b08968:.02 4a4f55:.02 | more white, a light grey and a barn red; beige and mid grey cut; **eye count, 87 fronts in 5 regions; historic bias** |
| national sided roof (on the sided, brick-front, brick-colonial and split-level looks) | MA, MW, FL; SE and SC use own copies | 6b6b6b:.30 3a3a3c:.30 5a4a3c:.22 2b2b2d:.10 8a7a66:.08 | grey .36, dark .32, brown .14, metal .08 | 6b6b6b:.30 3a3a3c:.26 8a8a88:.12 5a4a3c:.12 2b2b2d:.06 a9adb0:.06 8a7a66:.04 9a9188:.04 | lighter greys and a metal grey; brown cut; **eye count, about 140 roofs**; keep brown higher in an MA copy if wanted |
| SE and SC roof copies | SE, SC | brown-led (SC 5a4a3c:.35) | SE metal .21; SC brown .16 | see the regional notes | the South-Central brown lead is not supported |
| old-brick-row (wall) | MA .17, MW .12, SE .06 (override) | 7d3a2c:.40 9c4a38:.35 5e3b30:.25 | Philadelphia: red, red-brown, painted red, some buff | 9c4a38:.38 7d3a2c:.32 5e3b30:.15 a4404a:.08 b08968:.07 | lighter red leads; **eye count, 6 photos** |
| mobile-home (wall) | SE .10, FL .09, SC .08, MW .04 | f2f0ea:.35 c9b99a:.25 9a9c98:.20 e6d9a8:.10 6f8597:.10 | white 2, grey-green 1, barn red 1 | f2f0ea:.36 c9b99a:.20 9a9c98:.20 6f8597:.10 e6d9a8:.08 7d2f2a:.06 | **eye count, 4 homes** |
| brick-front-townhouse, brick-ranch, brick-two-storey, brick-duplex, brick-quadplex, brick-garden-walk-up | all six | red-led brick with buff | red .65-.70, buff .20-.33 | no change | fits; the warmer sunlit tone is a lighting effect, not a palette error |
| brick-midrise-apartment, podium-midrise, sided-walk-up, stucco-garden-walk-up, panel-townhouse-dark | various | as national | almost none | no change | no apartment blocks reached |
| dark-sided-modern | all six (.02-.04) | 33373b:.40 2b3a4a:.25 4a4f55:.20 3a4238:.15 | [19] SE and [36] MA new builds: grey-beige, red and navy | no change | **2 photos**; dark walls rare in the sample |
| main-street-brick-block, brick-strip-mall, metal-building-store, barns, sheds | various | as national | none | no change | no commercial or farm photos |

## Regional changes worth a copy (details in each colours.md)
- New England: light grey and barn red; lighter roofs; a mint and brown-shingle triple-decker.
- Mid-Atlantic: formstone grey and painted sage or cream on brick-porch-rowhouse.
- Southeast: metal roofs (.14) and more blue and green siding.
- Florida: a coral render, more red tile and light roofs on the stucco hip looks.
- Midwest: an orange-brown variegated brick on brick-bungalow.
- South Central: grey-led roofs; a brown rock-faced stone share (historic Oklahoma City, Little Rock).

## What the photos cannot settle
- Post-war brick and vinyl ranches, the commonest US house, appear in about 10 photos across six regions.
- Apartment, commercial and farm looks: no evidence. Batch B should treat these rows as provisional for the West.
