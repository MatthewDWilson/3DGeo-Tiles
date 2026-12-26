# Photo colour check: Ethiopia (eth-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../eth/`): 40 photos from Houses in Ethiopia, Streets in Addis Ababa, Streets in
  Ethiopia; 10 box samples from 7 photos plus 5 cell readings; no tukul close enough.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Buildings in Addis Ababa (50),
  Buildings in Ethiopia (50), Villages in Ethiopia (13), Gondar (20), Bahir Dar (14). No first-pass
  category or file reused. 40 thumbnails (800 px). No refusal, no STOP. Skipped: 1900s to 1939
  prints, Rohlfs and Gondar engravings, portraits, stamps, the Entoto palace, Erta Ale camps, monuments.
- Mix (40): 13 rural houses and villages (chika houses in Oromia and the south, Konso, Arbore,
  Mursi, Dareshe, Woldia to Lalibela, a farm compound), 13 Addis Ababa (Piassa stone building,
  Armenian-style house, shop block, aerials, roads, light rail), 6 towns (Bahir Dar avenues,
  Dessie, Awbare, Afar Abala and Afdera tin houses), 2 Gondar, 6 unused (cross-processed 2008 photo,
  sunset, Mursi from afar, avenues with no walls).
- **23 readings from 15 photos, all cell-grid readings only** (new `bin/cellsel.py`, the same
  linear-light cell maths as `bin/cells.py`, applied to cell blocks checked on the sheets to lie on
  one surface). Kept: `sheets/accepted.txt`; sheets `sheets/g0..g36.jpg`. Most rural photos are
  overcast (Nov 2007 rainy-season series), so chika walls read very dark; lightness +-15%.
- **Combined: 80 photos, 38 readings from 22 photos.**

## By class (measured; [2] = added by the second pass; all [2] values **cell-grid only**)
- **Chika (mud-and-pole) walls** [2]: sunlit mud plaster #a27b62 (ruined house); overcast
  #664d32, #5a4a3a, #4e3f2e, #67533f (4 photos); unplastered mud-and-pole #403024. First pass:
  orange plaster #a46e50 #a77053 (box, sun); cream-grey #c1b3ac (cells).
- **Thatch** [2]: Konso #ad978e (pink-grey); Amhara tukul #837f6d (grey, overcast); Arbore grass
  house #92775b (sun). First pass: none.
- **Tin roofs** [2]: light grey #b8b3ae, #cbc3b8, #aba8a0 (3 photos, sky-lit); weathered warm
  #bea784 (sun); rusty #8f776a; Addis rust from above #806e60. First pass: rust #54443b.
- **Stone** [2]: dry-stone compound wall #aa8c64 (sun); Konso basalt rubble #816658; Addis Piassa
  grey basalt #66635c. First pass: Tigray #967d77 (box), #a08268 (cells).
- **Render and paint** [2]: Awbare yellow #c0a05c; Piassa grey-olive #988c78; painted violet-blue
  chika house #46393d (overcast). Town from above, dusty #ae9e72.
- No measurable villa, condominium, industrial shed or Harar house in this pass.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| eth-chika-house, eth-kebele-row-house (wall) | #b08a62:.31 #c9a57a:.16 #a47050:.07 #9a7652:.15 #a89070:.08 #e8e0cc:.15 + #b9d6c0 or #a9c8dc:.08 | sunlit: first pass #a46e50 #a77053; **[2]** #a27b62; overcast **[2]** readings all dark brown | #b08a62:.25 #c9a57a:.10 #a47050:.18 #9a7652:.15 #a89070:.08 #e8e0cc:.16 + paint:.08 | 3 of 3 sunlit readings sit at #a47050, none at #c9a57a; 2 photos sunlit (1 box, 1 **cells**) plus 5 overcast **cells** that agree in hue |
| eth-chika-outbuilding, eth-thatched-store-hut, eth-tukul (wall) | #b08a62:.40 #c9a57a:.23-.30 #a47050:.07 #9a7652:.20 #a89070:.10 | as above | #b08a62:.33 #c9a57a:.15 #a47050:.20 #9a7652:.22 #a89070:.10 | same evidence, shifted the same way |
| eth-tukul, eth-thatched-store-hut, thatch on eth-chika-outbuilding and eth-pole-cattle-shelter (roof) | #9a8660:.60 #7d6c4c:.40 | **[2]** #ad978e, #837f6d, #92775b | #9a8660:.40 #7d6c4c:.30 #a8988a:.20 #857f6e:.10 | 2 of 3 thatch readings are grey, not yellow-brown; 3 photos, **cell-grid only**, one overcast |
| tin roofs (corrugated_metal, all looks) | #b9bdc1:.30-.40 #8f969c:.30 #8a5a42 or #7a5a4a:.20-.30 #6b4a3a or #3f6a8a:.10 | **[2]** light grey x3, warm weathered #bea784, rust #8f776a #806e60; first pass #54443b | no change | grey dominance and rust share confirmed (5 photos) |
| eth-highland-stone-house, eth-hidmo, eth-stone-byre (wall) | #9a8e7c:.35 #b0a48e:.26 #857866:.18 #a08068:.12 #a89a80:.09 | first pass #967d77 #a08268; **[2]** #aa8c64 (sun), Konso #816658 | no change | the 0.3.0 warm share is supported; Konso basalt is southern and has no look of its own |
| eth-block-house, eth-owner-flats, eth-frame-midrise (wall) | #e8e2d2:.40 #d9d0b8:.30 #ecd9a0:.20 #c9b89a:.10 | **[2]** yellow #c0a05c (Awbare), grey-olive #988c78 (Piassa) | no change | 2 photos; within the yellow and beige shares |
| eth-chika-house-l, eth-shop-row (wall, painted) | pastels incl. #a9c8dc #b9d6c0 | **[2]** saturated violet-blue #46393d; first pass blue #5e90bd (Harar), bright shop paints by eye | no change | strong paints appear in both passes but each is a **single photo** |
| all other looks | as current | nothing new | no change | not settled |

## What the photos cannot settle
- Lightness of chika walls: the second pass's rural photos are overcast; only one is sunlit.
- Southern villages (Konso, Arbore, Mursi) are distinct building cultures; their thatch and stone
  colours may not suit the national tukul look.
- Villas, condominiums, industry and Harar: no usable new photo.
- Provenance: `provenance.csv` (40 rows).
