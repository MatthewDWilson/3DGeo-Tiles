# Photo colour check: Sweden (swe-country 0.2.0), second attempt (25 Dec 2026, from 20:36 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls: Houses in Sweden (50 files, many museum archive scans),
  Wooden houses in Sweden (50, mostly black-and-white K. W. Gullers scans), Apartment buildings in
  Sweden (21), Houses in Stockholm (9), Houses in Gothenburg (0), Red houses in Sweden (50).
  40 thumbnails downloaded (800 px), archive and black-and-white scans excluded at selection.
  No refusal, no STOP.
- 22 of the 40 photos were sampled (32 samples, `sheets/samples.txt`, `sheets/spec.txt`, boxes in
  `sheets/b/`). Not sampled: distant or landscape views, a 1900s sepia print (Lysekil), a toned or
  very dark photo, boxes that hit windows, trees or shade.
- Bias: 8 photos came from "Red houses in Sweden", so the share of Falu red below is inflated;
  only the colour of Falu red is measured, not its share.
- Linear-light box means to sRGB; lightness +-10%.

## By class (measured)
- **Falu red timber, 8 photos**: sunlit #be5041, #c44726, #bf6544, #9c4e37; shade or overcast
  #804232, #836258, #975e57. Sunlit Falu red is lighter and more orange than the pack's #7d2e25.
- **Painted pale timber, 5 photos**: yellow #997e5b, pale yellow #aba78b, cream (Skellefteå,
  visual), white-grey #c6c7c3, fibre-cement panels #dcd9d1.
- **Dark or natural timber, 4 photos**: black #272a31, weathered grey-brown #34332f, new stained
  cladding (orange-brown) #3d2112, grey (Kläppvallen, shade).
- **Apartments, 8 photos**: brick lamella blocks red-brown (3, visual; one measured buff #cba784);
  render apricot #a18261, orange #a0684f, salmon #806559, red #db8871, yellow #c4a177; white funkis
  #c0c0c0; new white block #8e8e9c (overcast).
- **Roofs, 11 measurable**: red tile or red metal 5 (#9e635d, #845b51, #a57060, #ca8677, corrugated
  #847374); dark 2 (#434140, #4d3c2a); grey metal 2 (#757c7e, #5e6263); mossy thatch-tile 1 (#666976).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| swe-faluroed-villa, swe-ladugard-faluroed, swe-loge-brutet-tak (wall) | #7d2e25:.80-1.0 #8f3a2c:.10-.20 | sunlit #be5041 #c44726 #bf6544 #9c4e37 | #a8452f:.40 #8f3a2c:.35 #7d2e25:.25 | 4 sunlit samples all lighter and more orange; shade samples near #804232 |
| other Falu red entries (radhus, mangardsbyggnad, timmerbod) | #7d2e25 | as above | replace #7d2e25 by #8f3a2c (same weight) | keeps a mid value between sun and shade |
| roofs with #a5492f (tile) | #a5492f:.35-.60 | red tile browner #a57060 #845b51 #9e635d #ca8677 | split #a5492f into #a5492f:half + #9a6656:half | 4 of 5 red roofs browner than #a5492f |
| swe-ljus-traevilla (wall) | #e3cf8c:.30 #f1efe8:.30 ... | yellow #997e5b, pale #aba78b | add #c8a86a:.10 (from #e3cf8c) | measured yellow is deeper ochre; 2 photos |
| swe-stenstad-puts, swe-affarshus-stenstad (wall) | #e9e2cf:.25 #d2a94e:.20 #e3cf8c:.20 #c9cac6:.15 #d9a79a:.10 #b8a48a:.10 | apricot, orange, salmon, red render | add #c98a62:.10 (from #e9e2cf) | orange-apricot renders in Stockholm and Trollhättan; 3 photos |
| swe-svart-traevilla, swe-radhus-moerkt-nytt | #2a2a2c:.50 ... | black #272a31; new cladding brown #3d2112 | no change; optional add #5a3a22:.15 | the brown cladding rests on a single photo |
| brick looks, offices, industrial | as current | brick blocks visual only; 1 buff sample | no change | not settled |

## What the photos cannot settle
- The share of Falu red versus pale painted houses (category bias).
- Brick houses of the 1960s and 1970s, chain houses and row houses (heavy looks): almost no photos.
- Offices, shops, industrial: no photos.
- Absolute lightness: use as relative evidence.
