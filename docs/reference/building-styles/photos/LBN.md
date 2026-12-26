# Photo colour check: Lebanon (lbn-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Lebanon (25 files), Streets in
  Beirut (40), Buildings in Beirut (50), Streets in Lebanon (6), Houses in Beirut (50), Buildings
  in Lebanon (26). 40 thumbnails (800 px). No refusal, no STOP.
- **10 samples from 7 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`;
  8 boxes rejected by the rule (windows, foliage, mixed faces); 6 dropped by eye: 5 boxes in shade
  or haze (Mountain heritage house, Hasroun street, Achrafieh street, two old Beirut sandstone
  houses) and 1 on a heavily saturated panoramio photo (Marjayoun villa roof).
- **5 more readings from the cell grid only** (`bin/cells.py`): Achrafieh ochre mandate house
  (Beirut Beyrouth 020, sunlit) #dec29d #d4af83 and its neighbour 019 #d5a97d; Hamra apartment
  block beige #c9b9a8 #cfbfa9; unfinished concrete tower (Beirut 435) #a5a09a.
- Not sampled: a three-photo collage (Houmine), a 2006 night photo, glass towers, traffic and sign
  views, close-ups under trees, an orange-saturated villa photo (colour boosted).
- Mix (40): 16 mountain and coastal village houses, 24 Beirut streets and houses (12 of them old
  Achrafieh and Gemmayzeh houses from one 2016 series). Lightness +-10%.

## By class (measured)
- **Old stone houses, villages (5 photos)**: limestone greyer than the pack: Byblos #c6bdae,
  Amioun #aeaaa1, Bdebba #91856f (sunlit but dull); yellow sandstone seen by eye in Hasroun and
  Mountain heritage houses (shade, not measured).
- **Old Beirut houses (5 photos)**: white render #dedbdd; peeling yellow render #968a6b; ochre
  mandate paint #dec29d #d4af83 #d5a97d (one street, cells only); orange-brown ramleh sandstone
  by eye (444, 565, shaded).
- **Apartments, Beirut (3 photos)**: white render #fcefde; yellow render #fae2b0; beige
  #c9b9a8 #cfbfa9 (cells); Rabweh: white blocks with red tile hats (visual, hazy).
- **Bare block and concrete (2 photos)**: #a7aac2 (blue sky cast); #a5a09a (cells).
- **Red tile roofs (2 photos measured)**: Byblos sunlit terracotta #c77e5f; Amioun weathered
  brown-mauve #705962. Seen by eye on Marjayoun, Houmine and Rabweh roofs.
- No industrial or farm photo was measurable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| lbn-central-hall-house, -old-town-stone-house, -souk-stone-shops, -mandate-commercial-block, -old-stone-farmhouse-store (wall) | #d8b878:.40 #cca868:.30 #e0c890:.30 | grey limestone #c6bdae #aeaaa1 #91856f; yellow sandstone by eye | #d8b878:.30 #cca868:.20 #e0c890:.15 #c4bba8:.20 #a89c84:.15 | 3 of 3 measured village stones are grey, not yellow; Beirut sandstone not measured |
| all looks with clay_pantile roofs (lbn-stone-villa-tile-roof, -central-hall-house, -tile-roof-town-house, -old-stone-farmhouse-store) | #b4452f:.50 #a83c2a:.30 #c0553a:.20 | terracotta #c77e5f; weathered #705962 | #b4452f:.30 #a83c2a:.15 #c0553a:.15 #c27a5c:.25 #7a5e5e:.15 | 2 photos, **one sample each**; pack reds more saturated than either |
| lbn-mandate-apartment-block (wall) | #e8d8b0:.40 #e0c890:.30 #f0e8d4:.30 | ochre-apricot paint #dec29d #d4af83 #d5a97d | #e8d8b0:.35 #e0c890:.25 #f0e8d4:.25 #d8ae80:.15 | **cells only**, one street (two neighbouring houses) |
| lbn-tile-roof-town-house (wall) | #e8d8b0:.35 #f0e8d4:.25 #e0b8a0:.20 #d8c890:.20 | white #dedbdd; yellow #968a6b (peeling) | no change | 2 photos; fits |
| lbn-rendered-family-house, -family-building, -balcony-apartment-block, -shops-under-flats (wall) | #e8e0cc:.30 #f0ece0:.25 #d8ccb0:.20 #e0c8a0:.15 #c8c4b8:.10 | #fcefde #fae2b0; beige #c9b9a8 (cells) | no change | 3 photos; fits the palette |
| lbn-bare-block-house, -infill-building, -block-farm-store (wall) | #a8a59c:.45 #9c988e:.30 #b8b4a8:.25 | #a7aac2 (sky cast); #a5a09a (cells) | no change | 2 photos; fits |
| lbn-stone-faced-villa, -stone-clad-apartment-block, -stone-clad-office-block, -balcony-residential-tower and all others | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- New limestone-clad villas and towers (common outside Beirut): none measured.
- Beirut's orange ramleh sandstone: only shaded photos; may need its own shade later.
- Flat roofs: no aerial view.
- Regions: Bekaa, Tripoli, the south: one Marjayoun photo only.
- Provenance: `provenance.csv` (40 rows).
