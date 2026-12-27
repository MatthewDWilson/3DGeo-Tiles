# Photo colour check: ind-north 0.1.1 (Punjab, Chandigarh, Haryana, Delhi, Rajasthan), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the shared `categoryinfo` calls (`../any/api/cats_16..17.json`;
  "Houses in Shekhawati", "Streets in Bikaner" missing; "Houses in Jaipur" only 4 files). 6 generator calls:
  Houses in Rajasthan, Houses in Punjab, India, Houses in Haryana, Streets in Jodhpur, Havelis in Rajasthan,
  Streets in Jaisalmer. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`. Delhi was
  covered by the country pass and not fetched again.
- Mix: 19 Rajasthan (Thar villages 4, Alwar, Bijaipur, Rajsamand, Udaipur 2, Ajmer, Bikaner village, Pali
  lane, Jodhpur 3, Bundi, Shekhawati haveli, Jaisalmer 2), 12 Punjab, 9 Haryana (Rohtak, Panchkula, Narnaul,
  villages). Unused for values: 2 landscapes, 1 motion-blurred street, 1 night-lit and 1 painted haveli gate,
  Udaipur skyline (too far), Panchkula (backlit), Basti (haze).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only; +-15% lightness.
  **eye** = counted on the contact sheets.

## Samples (cell-grid)
- **Rajasthan stone houses** (added `ind-rajasthan-sandstone-house`): Bijaipur rubble sandstone #b88d6c and
  #b49278, Thar slab-walled house #a18773 (cells #877263-#bb9d87), Narnaul (Haryana) stone #af9985, Bundi
  haveli golden sandstone #9c6e42 (raking sun), Jaisalmer lane #c68747 (golden stone, warm sun), Jaisalmer
  street fronts #857669 (shade mixed), new Rajasthan house in peach stone cladding #b39476, Thar stone hut
  grey #787875. Jodhpur blue old town #485a85 (lane shade; cells #456095-#57699c).
- **Punjab and Haryana plastered houses**: cream/pale yellow Faridkot #a49a87, Jandiala #92956c (green cast),
  Jandali weathered ochre-buff #8e7c64 with maroon plinth #5d4a3d, Kothe peach-beige #b89d86; grey cement
  render Modern gray house #99a09b and #acb5b2, Jat colony (Rajasthan) #5a5247 (shade); limewash white with
  blue dado Katopuri #c9c9c8; Himtasar cream-grey #9c9b8c. **eye** count of house walls (16 Punjab/Haryana and
  new Rajasthan houses): cream or yellow 6, grey cement 3, white 3, bare brick 2, peach 1, teal/pink 1.
- **Bare brick** (Punjab): Hazara #776f6a, My Sweet Home #646256 (overcast); dull and brownish as at country level.
- **Flat roofs**: one roof-top view (Hazara): concrete slab #8e8784, cells #807877-#9e9a97.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ind-rajasthan-sandstone-house (wall, added) | #d9a77c:.30 #c9a47a:.25 #e6b97c:.20 #c98f78:.10 #7fa6cf:.08 #e8e2d2:.07 | stone #a18773-#b88d6c, golden Jaisalmer #c68747, blue Jodhpur #485a85 (shade) | #c9a47a:.25 #b8906e:.25 #a88a74:.15 #c88a4c:.15 #6a80b0:.08 #e8e2d2:.07 #d9a77c:.05 | lit stone reads 15-20% darker and greyer than #d9a77c/#e6b97c; Jaisalmer's yellow stone is more orange; **cell-grid, 7 photos** |
| ind-rajasthan-sandstone-house (roof, added) | #b9a58a #c2b8a3 #a39f97 | no roof view | no change | not covered |
| ind-old-town-house (wall, taken over) | #e8e2d2:.40 #e6d9a8:.30 #a9c8dc:.20 #b9d6b0:.10 | Jodhpur blue #485a85-#57699c, Ajmer grey-white #756b67 | no change in pack; optional north-only #6a80b0 in place of #b9d6b0 | blue wash is deeper than #a9c8dc in Jodhpur; **cell-grid, 1 photo (shade) + eye 2** |
| ind-rcc-house-*, ind-plot-row-house, ind-village-pucca-farmhouse (taken over) | country palette | cream 6, grey 3, white 3 of 16 (eye) | no change | matches the country check |
| ind-exposed-brick-house (taken over) | #a4553a:.35 #8f4a34:.25 #9a6e5a:.25 #b5674a:.15 | dull brick #646256-#776f6a | no change | same finding as country pass (overcast, 2 photos) |
| ind-kutcha-house (taken over) | #b08a62 #c9a57a #9a8f80 #e8e2d2 | Guri mud #6c543e (partly shaded), Thar mud huts by eye buff | no change | **single photo**, shade |

## What the photos cannot settle
- Delhi builder floors and towers (country pass only); Chandigarh (no new photo).
- Rajasthan stone-slab roofs and Punjab flat roofs from above: one view.
- Shekhawati painted havelis: one gate, too ornamented to sample.
