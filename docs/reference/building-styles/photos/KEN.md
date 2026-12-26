# Photo colour check: Kenya (ken-country 0.2.0), second attempt (25 Dec 2026, from 21:13 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Kenya (50 files), Houses in Nairobi (0),
  Buildings in Nairobi (50), Streets in Nairobi (50), Houses in Mombasa (0). 40 thumbnails (800 px).
  No refusal, no STOP.
- **17 samples from 14 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`). Rule as for Argentina (`bin/pickhex.py`); 9 boxes rejected by the
  rule, 8 dropped by eye (deep shade or box off target).
- Not sampled: 4 interiors (A Kenya 9-12, a lodge), black-and-white (Kalenjin house), washed-out or
  backlit (James Makau, homestead with children), brush huts, distant estates (Membley), container
  post office, overcast skyline photos, night street, crowded streets (Eastleigh, Nai streets,
  Roads in Kenya, Murang'a, Luthuli, Random walk).
- Mix (40): 17 rural or coastal houses (mud, thatch, iron sheet, stone), 2 Nairobi estate houses,
  5 apartment or townscape views, 4 commercial buildings, 4 interiors, 8 street scenes.
  Lightness +-10%.

## By class (measured)
- **Mud walls (3 photos)**: #aa826a, #a68456, #7b6e5b; greyer and browner than the pack's #a8744a.
- **Thatch (2 photos)**: weathered grey #6c6764, #4e4b4b (Giriama); Faza makuti brown-grey (visual).
- **Iron sheet (1 measured, 6 seen)**: galvanised #cfd7d9; most rural roofs in view are bare grey sheet.
- **Stone (3 photos)**: Nairobi carved stone #7b6c59, machine-cut stone wall #706d66, coral rag
  (Faza) #6a6158.
- **Brick (2 photos)**: sunlit pale orange #e1b77f (1960s staff house), red #782e15 (Kilifi).
- **Apartments (2 photos)**: clay tile roofs faded #a58173, #a1786b; pale render #93877e.
- **Commercial (3 photos)**: cream render #d0b99a (Eastleigh), yellow-ochre tower #817655 and
  commercial block #8b8271 (both partly shaded).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| ken-mud-house-mabati, ken-mud-house-thatch, ken-row-rooms-mud, ken-farm-mud-house, ken-makuti-house (wall) | #a8744a:.50 #c09060:.30 #8a5a44:.20 | #aa826a #a68456 #7b6e5b | #a8744a:.35 #a68456:.20 #c09060:.15 #8a5a44:.15 #7b6e5b:.15 | 3 photos, all duller than #a8744a; one grey-brown |
| ken-mud-house-thatch, ken-makuti-house (roof) | #9a8a68:.50 #7a6a50:.50 | weathered thatch #6c6764 #4e4b4b | #9a8a68:.30 #7a6a50:.35 #605c58:.35 | 2 photos; old thatch greys |
| ken-stone-bungalow, ken-stone-flats (wall) | #b0a898:.40 #8f8a80:.30 #c0b8a8:.20 #a8a59c:.10 | #7b6c59 #706d66 #6a6158 | #8f8a80:.30 #b0a898:.25 #7a7064:.25 #c0b8a8:.10 #a8a59c:.10 | 3 photos darker and browner; partly in soft light |
| ken-plastered-flats-tiled, ken-row-maisonette, ken-council-estate-row (roof) | #a85a40:.50-.70 #6b4a32 ... | faded tile #a58173 #a1786b | ken-plastered-flats-tiled: #a85a40:.40 #a07a6c:.35 #6b4a32:.25; others: move .15 of #a85a40 to #a07a6c | 2 photos (Nairobi estates), tile faded pinkish |
| ken-apartment-tower, ken-commercial-plaza (wall) | no yellow or ochre | ochre #817655 #8b8271, cream #d0b99a | add #c8b070:.08 (from #f2efe6 / #e8dcc0) | 2 photos, both partly shaded |
| ken-brick-house (wall) | #a0553a:.40 #c47a50:.30 #8a5a44:.30 | #e1b77f, #782e15 | no change | 2 photos in opposite directions |
| iron-sheet roofs (shared) | #b9bdc1:.35 #8e8e8a:.25 ... | galvanised #cfd7d9 | no change | **single measured photo**; consistent |
| ken-swahili-plan-house, ken-swahili-town-house (wall) | render #e8dcc0 #f2efe6 ... | coral rag #6a6158, cream render (shaded) | no change | **single photo** (Faza) |
| ken-row-rooms-*, shops, kiosks, godowns, timber and farm looks | as current | no measurable photos | no change | not covered |

## What the photos cannot settle
- Nairobi's dominant urban stock (stone and block walk-ups, tenements, shop rows): photos are
  skylines and crowded streets; no wall boxes passed.
- Painted shop-row colours (green, red, yellow advertising paint): seen, not measurable.
- Coloured iron-sheet roofs (blue, green, red): none in the sample.
- Mombasa and the coast: the category returned no files; one Faza and one Kilifi photo only.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
