# Photo colour check: Tunisia (tun-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Tunisia (50 files), Streets in Tunisia (50), Streets in Tunis (50).
  40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: Tunis suburbs (El Ouardia/Mohamed Ali, Ariana, La Marsa, Monome, Izdihar, Bellevue), the
  Cap Bon coast (Hammamet, Nabeul), the south (Zarzis, Ben Gardane), Hammam Chatt villas, a
  colonial farm, Beni Hassen. Many street photos show only distant or shaded fronts. Sheets
  `sheets/g0..g36.jpg`; boxes `sheets/bx*.jpg`, `sheets/b/`; spec `sheets/spec.txt`; kept samples
  `sheets/accepted.txt`. Provenance: `provenance.csv` (40 rows).
- **12 measured samples from 9 photos** kept after checking every box by eye (17 passed the
  automatic rule; boxes on shade, a garage, cladding in shadow and an overcast farm dropped).
  Linear-light box means to sRGB; lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **White houses (3 photos)**: Hammamet boundary wall #b0b5c1 (sky-lit), El Ouardia #f5f5f9, Ben
  Gardane #d3c0a6 (overcast). Visual: white walls on most houses in the Tunis suburbs and Cap Bon
  (Mohamed Ali, Monome, Izdihar, Bellevue, Hammamet, Nabeul: about 10 photos), with blue or green
  joinery.
- **Ochre and sand render, south (2 photos)**: Zarzis #b5906c, lit dome #fce4c5; Ben Gardane
  #c19862. The pack has no ochre wall colour.
- **Villas (Hammam Chatt, 2 photos)**: yellow render #8a7b5c (shaded side); red tile roof #9e615c
  (**single measured photo**).
- **Shops**: beige #daceb9 (Hammam Chatt), #a69782 (Beni Hassen).
- **Apartments**: Ariana red-brown block #604e44 (**single photo**, distant).
- **Old town**: La Marsa weathered render #969592 (**single photo**).
- **Hollow brick**: visual only, seen unrendered on 2 or 3 houses at the edges of photos; not
  measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| tun-houch, tun-popular-row-house, tun-local-row (wall) | white #f6f4ee:.46-.60, #f0ece0, #e8e0cc, brick #b8694a | southern ochre #c19862 #b5906c | add #c19862:.15 (taken from #f6f4ee) | 2 photos (Zarzis, Ben Gardane); none of the white looks has ochre |
| tun-villa-etage, tun-villa-jumelee, tun-social-row-house (wall) | #f6f4ee:.40 #f0e8d4:.30 #e8d8b8:.20 #dcc8a0:.10 | white and cream; yellow villa #8a7b5c | no change | yellow villa is one shaded box |
| tun-shops-under-house, tun-local-row, tun-arcade-building (wall) | white-led | beige #daceb9 #a69782 | add #c8b8a0:.15 (from #f6f4ee) | 2 photos |
| tun-medina-house, tun-colonial-immeuble (wall) | #f6f4ee .5-.6 | weathered grey #969592 | add #a8a59e:.10 | **single photo** |
| tun-villa-tiled, tun-colonial-town-house (roof) | #a8563a:.30-.50 #8a4a36 ... | red tile #9e615c | no change | **single measured photo**; matches the range |
| tun-immeuble-white, tun-cite-block (wall) | white | Ariana red-brown #604e44 | not proposed | **single photo**, distant |
| white looks generally | #f6f4ee lead | white dominant in the north | no change | **eye judgement only**, about 10 photos |
| brick looks (hollow_clay_block) | #b8694a:.50 #a85c40:.30 #c47a58:.20 | 2 or 3 glimpses | no change | **eye judgement only** |
| offices, towers, industry, farm looks | as current | 0 or 1 photo each | no change | not settled |

## What the photos cannot settle
- Flat roof colours: no roof was seen from above.
- Hollow-brick share and colour: only glimpses at photo edges.
- Inland and western towns (Kairouan, Kasserine, Le Kef), Djerba menzels and the medinas: absent.
- Offices, industry and farm buildings: one overcast colonial farm, dropped.
- Absolute lightness: white walls range #b0b5c1 to #f5f5f9 with light alone.
