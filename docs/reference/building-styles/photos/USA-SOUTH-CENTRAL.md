# Photo colour check: usa-south-central 0.1.1 (TX, OK, AR, LA), regional pass, batch A (31 Dec 2026, UTC)

## What was fetched
- Wikimedia Commons only. 6 generator calls (29 Dec, cached in `api/`): Houses in Austin (Texas), Houston, Little
  Rock (Arkansas), New Orleans, Oklahoma City, Texas. 40 titles (`../bin/usa-south-central_dl.txt`).
- All 40 thumbnails fetched on 31 Dec, no refusal. `provenance.csv` (40 rows). Sheets `sheets/g0..g36.jpg`
  ([n] = list order); zooms `z_a.jpg` [4 2 10 25], `z_b.jpg` [27 33 9 39].
- Unusable for walls: [1] (behind trees), [34] (construction site, far roofs only), [28] (close-up of shutters).
  37 usable; [37] is a tornado-damaged house (walls readable).
- **Bias: mostly historic.** Austin NRHP houses (2026 set), Oklahoma City Heritage Hills, Little Rock listed houses,
  New Orleans wards. Ordinary or recent: Houston new townhouses [9], Tartan Lane ranch [11], Lakeway [36],
  Forney [37], Levelland [38], Pflugerville subdivision [34].
- Readings: `../bin/bx.sh` boxes and eye counts; mostly bright sun; lightness +-15%.

## Samples (box readings)
- Orange-red brick Tudor [4] Austin #a57a61 (sunlit). Red-brown brick [39] Denison (box missed; eye: red-brown).
- **Buff or cream brick** [25] New Orleans #ebdac0 (sunlit); new townhouses [9] Houston: beige brick #5b574a (shade),
  pale khaki siding #a6a388.
- Cream siding [2] Austin #e8e5db (sunlit). Rock-faced brown stone [33] Oklahoma City #56423a.
- Roofs: grey [2] #7b7570, [4] #8b8d8f, [25] #a8a29e, [33] #a2a2a8; light grey [10] #e3e5e6 (sunlit).

## Eye counts (38 fronts)
- **Brick 15 (.39):** red or orange-red 10, buff or cream 3, white-painted 2. **Stone 5 (.13):** brown rock-faced
  [16] [19] [33], tan stone [35], limestone [36].
- Siding or render 18: white or light grey 4, beige or cream 5, blue, grey-blue or teal 3, sage 1, pink 1 [14], coral
  or red painted 2 (New Orleans), grey stucco 1; modern 2 ([12] white, [20] weathered wood).
- Roofs (32 readable): dark grey or black 12 (.38), mid or light grey 10 (.31), brown 5 (.16), red clay tile 2,
  light metal 1, flat 3 ([12] modern, [20] modern, [30] near-flat Prairie).
- **Roof form:** houses pitched (hip and gable); New Orleans raised doubles hip or gable; flat only on 2 modern houses.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| roof palette on brick-ranch, brick-two-storey, sided-ranch and the SC overrides | 5a4a3c:.35 6b6b6b:.25 3a3a3c:.20 8a7a66:.12 a9adb0:.08 | dark .38, grey .31, brown .16, tile .06, metal .03 | 6b6b6b:.30 3a3a3c:.28 5a4a3c:.16 8a8a88:.10 8a7a66:.08 a9adb0:.08 | **brown-led roof not seen**: grey and dark lead; **eye count, 32 roofs** |
| sided-ranch (own; also the sided-townhouse-row override) | f2f0ea:.30 c9b99a:.24 9a9c98:.18 e6d9a8:.10 6f8597:.08 8a9a7a:.06 8a5a44:.04 | white .33, beige/cream .25, blue/teal .25, sage .08, coral .08 of 12 | f2f0ea:.30 c9b99a:.20 6f8597:.14 9a9c98:.14 e6d9a8:.10 8a9a7a:.08 8a5a44:.04 | more blue; beige a little less; **eye count, 12 sided fronts** |
| brick-ranch, brick-two-storey, brick-duplex (national, as used here) | 9c4a38:.28 b08968:.22 8a5a44:.16 c9b99a:.14 d8d0c0:.10 7d3a2c:.06 f2f0ea:.04 | red/orange .67, buff .20, painted white .13 of 15 | no change | fits; orange-red sunlit #a57a61 sits between 9c4a38 and 8a5a44 |
| limestone-ranch (own) | e6dcc4:.45 d8ccb0:.30 c9b99a:.15 f0ebe0:.10 | [36] Lakeway: cream limestone | no change | **single photo** |
| (no look) brown rock-faced stone | none | 4 of 38 fronts in Oklahoma City, Little Rock, Dallas (historic) | parent: a stone share (56423a, 8a6a50) on brick-two-storey here | **eye count 4, box 1**; historic only |
| shotgun-house, double-shotgun (own) | f2f0ea:.25 e6d9a8:.13 6f8597:.12 8a9a7a:.12 d8a8a0:.10 c9b99a:.10 7ab0b0:.08 b0766a:.06 4a4f55:.04 | New Orleans [23]-[29]: teal, grey-blue, red base, coral, buff brick | no change | the pastel mix fits; **eye count, 6 photos** |
| creole-townhouse, stucco-garden-walk-up, podium-midrise | as pack | [14] pink stucco, [29] grey stucco with red tile | no change | not the targeted forms |

## What the photos cannot settle
- The Texas post-war brick ranch (pack .40) appears in 3 photos only ([11], [37], [38]); its brick shares stand.
- Houston and Dallas suburbs, Arkansas towns, Louisiana outside New Orleans: none or one photo.
