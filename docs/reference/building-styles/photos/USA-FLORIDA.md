# Photo colour check: usa-florida 0.1.1 (FL), regional pass, batch A (31 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (29 Dec, cached in `api/`): Houses in Coral Gables, Florida, Fort
  Lauderdale, Jacksonville, Orlando, St. Petersburg. 40 titles (`../bin/usa-florida_dl.txt`).
- All 40 thumbnails fetched on 31 Dec, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg`
  ([n] = list order); zooms `z_a.jpg` [9 6 3 28], `z_b.jpg` [36 24 1 26].
- Unusable for walls: [10] (fence and sign), [12] (far canal view), [20] (hidden in plants), [30] (black and
  white); [15] is an aerial of a Fort Lauderdale suburb (roofs only). 35 usable.
- **Bias:** Coral Gables (7, Mediterranean Revival and a Chinese Village house), St Petersburg waterfront villas
  (8), historic districts in Jacksonville and Orlando. Ordinary block-and-stucco ranches: [9] (a 1990s-2000s
  suburban house), [29], [33], [34]; the aerial [15] shows the post-war grid.
- Readings: `../bin/bx.sh` boxes and eye counts; strong sun, some haze ([3]); lightness +-15%.

## Samples (box readings)
- **Coral render** [6] Coral Gables #ed9876 (sunlit), its trim #ebd4bf. Pink villa [36]: tile roof #cc8979 (median).
- Grey-beige stucco ranch [9]: wall #6e7783 and garage door #7f8994 (front in shade), roof grey-brown #6d6561.
- Ochre render [28] #756f41 (shade under trees). Sage siding [24] Jacksonville #687462.
- Blue-grey render [1] Coral Gables; orange bungalow [26] Orlando (box missed; eye: orange-terracotta).
- Light grey roof [26] #a7a193. Hazy white render [3] #a9a9a6 (haze; not used).

## Eye counts (34 houses)
- **Rendered or block houses (22):** white or off-white 9 (.41), cream, tan, buff or ochre 7 (.32), pink, coral,
  salmon or orange 4 (.18), grey or blue-grey 2, vivid blue 1 [17].
- **Frame houses (12, mostly Jacksonville and older St Petersburg):** white 6, sage 1, bright green 1, maroon 1,
  pale yellow 1, red-brown brick 2 ([21], [38]).
- Roofs (33 readable): grey asphalt 12 (.36), **terracotta or red clay tile 10 (.30)**, white or very light (light
  tile, white metal, flat white) 6 (.18), brown 2, light brown tile 1, yellow glazed tile 1 [2]. The aerial [15]
  shows mostly light grey and white roofs with some red tile.
- **Roof form:** 30 of 33 pitched (hip leads); flat only on the 1940s Moderne [25], a new cube house [16] and a low
  ranch [34]. The pack's hip roofs fit; flat roofs belong to the walk-up and condo looks.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| fl-stucco-hip-house, fl-stucco-two-storey, fl-stucco-townhouse, fl-villa-duplex (wall) | f0ead8:.25 e3cfa8:.20 f5f5f0:.15 e8c9a0:.12 d9c27a:.08 b9c9c4:.08 c9a58a:.07 9a9c98:.05 | white .41, cream/tan .32, pink/coral .18, grey .09 | f0ead8:.24 f5f5f0:.18 e3cfa8:.16 e8c9a0:.10 d9c27a:.08 e8a890:.08 b9c9c4:.06 9a9c98:.06 c9a58a:.04 | **adds a coral** (Coral Gables #ed9876, Orlando, St Pete pink); a little more white; **eye count, 22 rendered fronts** |
| same looks (roof) | 6b6b6b:.25 8a7a66:.20 3a3a3c:.15 5a4a3c:.15 b06a4a:.15 dcdcd8:.10 | grey asphalt .36, red tile .30, white or light .18, brown .06 | 6b6b6b:.25 b06a4a:.22 dcdcd8:.15 3a3a3c:.12 8a7a66:.12 5a4a3c:.08 a8553a:.06 | more red tile and light roofs, less brown; **eye count, 33 roofs plus the aerial** |
| fl-mediterranean-house (roof) | b06a4a:.40 a8553a:.25 b08a6a:.20 8a7a66:.15 | sunlit barrel tile reads #c39da1-#cc8979 | b06a4a:.35 c47c5e:.15 a8553a:.20 b08a6a:.18 8a7a66:.12 | a lighter sunlit tile; **box, 2 photos** |
| fl-mediterranean-house (wall) | f0ead8-led cream, tan, ochre | Coral Gables and St Pete: cream, buff, ochre, pink | no change | fits; **eye count, 9 fronts** |
| fl-block-ranch, fl-block-duplex (wall) | f5f5f0:.30 f0ead8:.20 f3d9c4:.14 b9c9c4:.12 e8c9a0:.10 f0e0a0:.08 c9d8e6:.06 | [9] [29] [33] [34]: white 3, grey-beige 1 | no change | fits; **4 photos** |
| fl-deco-walk-up, fl-urban-townhouse, fl-block-walkway-apartments, fl-concrete-condo-midrise | as pack | [7] a tan or buff high-rise; [25] white Moderne | no change | **single photos** |
| sided-townhouse-row, brick-ranch (national, small shares) | national | frame houses: white .50; brick 2 | no change | fits |

## What the photos cannot settle
- Post-war block ranches and 1990s-2000s suburbs (the commonest stock) are thin: 4 ground photos and one aerial.
- Barrel-tile colour varies with age and sun (#b06a4a-#cc8979); the coral share (.08) rests on 4 houses.
