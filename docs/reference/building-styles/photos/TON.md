# Photo colour check: Tonga (ton-country 0.2.0), second attempt (26 Dec 2026, from 06:41 UTC by the workstation clock)

## What was fetched
- Wikimedia Commons only. Category names checked with the two shared `categoryinfo` calls for the
  six Pacific countries (`any/api/cats_01.json`, `cats_02.json`; "Houses in Tonga" and "Villages in
  Tonga" do not exist). 6 generator calls: Buildings in Tonga (36 files listed), Nuku'alofa (43),
  Tongatapu (50), Neiafu (35), Vava'u (27), Buildings in Nuku'alofa (4). 38 thumbnails (800 px);
  the pool of suitable photos ran out before 40. No refusal, no STOP. Maps, flags, churches,
  tombs and the royal palace skipped at selection.
- **9 accepted samples from 9 of the 38 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`). Boxes set from cell-grid readings (`bin/cells.py`);
  13 boxes, 1 rejected by the rule (shop windows), 3 more dropped: a pink wall box that took in a
  blue fascia, a red roof that measures magenta (colour-processed photo), and a white hotel box
  mixed with arcade shade. **Cell-grid readings only** for the pink Pangai shop (about #95687b).
- Not sampled: a 1900s black-and-white plate (Nufualoka), five 1991 film scans with date stamps
  and vignetting, four Neiafu panoramio photos with a strong pink cast, a satellite view, harbour
  views, people at work, a market and a meal.
- **Ordinary houses are nearly absent**: only two photos show houses close enough to read
  (Neiafu harbour roofs, a two-storey Nuku'alofa house). Most evidence is town buildings.
- Values are the stored pixel values, without colour management. Lightness +-10%.

## By class (measured)
- **House roofs (eye count on about 14 roofs in 3 photos)**: silver or white 8, red 3, blue-grey 2,
  green 1. Measured white-painted iron #ecf0f1 (Neiafu); blue-grey iron #5c758e (Nuku'alofa).
- **House walls (eye count, 8 houses)**: white or cream 6, pink 1, yellow 1.
- **Town (6 photos)**: cream shop render #b5ae9f (Nuku'alofa main street); clinic white render
  #c9cacc (shade, Kolovai); yellow-painted timber shop #c8b97b and a pink shop next door
  (Pangai, by eye with blue trim); red office render #bb7f87 (Fund Management House); blue
  metal shed #2f60ad (Nuku'alofa service station); white render on a landmark #eadfd7 (old
  Prime Minister's Office, not counted for houses). Bank with fale-form roofs: brown #594335.
- Mint-green timber supermarket front in Neiafu by eye (box rejected).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| shared 5-colour iron roof (block house, sheet house, timber houses, duplexes, flats, stores) | #b5b7b6:.34 #8a5a44:.20 #9c3b32:.20 #3f6b4c:.16 #35629b:.10 | silver or white 8 of 14, red 3, blue-grey 2, green 1 | #b5b7b6:.36 #dfe3e4:.14 #8a5a44:.10 #9c3b32:.18 #3f6b4c:.08 #5c758e:.14 | white-painted roofs and blue-grey from **single photos each**; shares by **eye count** over 3 photos |
| ton-block-house, ton-timber-house-low-piles, duplex, flats (wall) | #f4f1e8:.30 #f2ead6:.22 #c9dbe6:.13 #cfe0c4:.12 #f0dd9a:.10 #e9c9c0:.07 #d8d2bf:.06 | white or cream 6 of 8; pink 1; yellow 1 | no change | consistent with current; too few houses to refine |
| ton-village-store (wall) | as block house | yellow #c8b97b, pink, mint green; blue trim | #f4f1e8:.24 #f2ead6:.18 #c9dbe6:.12 #cfe0c4:.08 #e6d27a:.12 #e0a0b4:.10 #8fd4a8:.10 #d8d2bf:.06 | stronger shop paints, **eye judgement** on 2 photos (Pangai, Neiafu) plus one measured yellow |
| ton-town-shop-with-awning (wall) | #f1ede2:.30 #e3dccb:.20 #cfd8dc:.14 #e6cf9a:.12 #b9c7b0:.12 #e0b9a0:.12 | cream #b5ae9f; red render #bb7f87 | #f1ede2:.30 #e3dccb:.22 #cfd8dc:.14 #e6cf9a:.10 #b9c7b0:.10 #e0b9a0:.08 #c0646e:.06 | red render on **single photo** (an office) |
| ton-old-iron-shed, ton-open-iron-shed (wall) | #a9abaa:.40 #8a5a44:.30 #6f7f8a:.15 #5d7a5f:.15 | blue cladding #2f60ad | #a9abaa:.40 #8a5a44:.26 #6f7f8a:.12 #5d7a5f:.12 #2f60ad:.10 | **single photo** (a service-station shed) |
| ton-rendered-concrete-office (wall) | #f1ede2:.40 #e3dccb:.25 #cfd8dc:.15 #d9c9a8:.10 #b9c7b0:.10 | white render, clinic #c9cacc | no change | matches |
| other looks (villa, two-storey, farm, rental row) | as current | not seen | no change | not covered |

## What the photos cannot settle
- Ordinary houses in Tongan villages: almost no close photos in these categories.
- The red roof share: the one clear red roof (a landmark) is colour-processed.
- Absolute lightness and saturation: no colour management; use as relative evidence.
- Provenance: `provenance.csv` (38 rows).
