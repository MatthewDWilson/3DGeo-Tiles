# Photo colour check: Finland (fin-country 0.2.0), second attempt (25 Dec 2026, from 20:36 UTC)

## What was fetched
- Wikimedia Commons only, 4 generator calls: Houses in Finland (50 files, mostly museum archive
  scans of 1895 to 1982, many black-and-white or 350 px), Wooden houses in Finland (50), Apartment
  buildings in Finland (50), Houses in Helsinki (50; many 2000s "panoramio" street photos).
  40 thumbnails downloaded (800 px); archive scans excluded at selection. No refusal, no STOP.
- 18 of the 40 photos were sampled (22 samples, `sheets/samples.txt`, `sheets/spec.txt`, boxes in
  `sheets/b/`). Not sampled: fog or snow scenes, ivy-covered or distant houses, over-exposed early
  digital "panoramio" photos (Kiviportintie, Kompassiruusu, Nallenmäentie), boxes on windows or shade.
- Mix: 10 detached houses (Helsinki suburbs, Espoo, Rauma), 9 apartment blocks (Heinola, Hyvinkää,
  Riihimäki, Kerava, Kankaanpää), 2 shop blocks, 1 farm. Several Helsinki photos have a blue or
  magenta camera cast (Rantakiventie roof #bc92cd); lightness and hue +-10%.

## By class (measured)
- **Detached houses, 10 photos**: white render #dfe0e5; beige-yellow boards #d0c09e (station
  house); grey boards #727983; dark brown stained boards #2f3a45, #48332d; beige render #7c7069,
  grey-beige #b1a397; red-ochre log farm #8b5539. Red-brown or brown boards in 3 of 10.
- **Apartment blocks, 9 photos**: beige or cream render and panels #978962, #dbd5c2, #7d6b59,
  #938071; yellow render #b8a085; exposed aggregate grey-brown #7f8183; orange brick #d7a683; red
  brick (visual in 3: Alavus, Heinola, Kankaanpää; shaded); red brick shop block #6e4b41.
- **Roofs, 7 measurable**: red or red-brown metal or profiled tile 5 (#bd9ea5 cast, #756c69,
  #877b7e, #bc92cd cast, Rantakiventie), green metal #647f4c, dark #534e3f; grey metal on station.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| fin-matala-puutalo-1970, fin-rintamamiestalo (wall) | #e3cf8c:.22-.30 #f1efe8:.20-.22 ... #4e3a2c:.15 | dark brown and red-brown stained boards #48332d #2f3a45 in 3 of 10 houses | raise #4e3a2c to .20 and add #5a3328:.10 (from #e3cf8c) | brown stain more common than the pack suggests in suburban Helsinki; 3 photos |
| fin-elementtikerrostalo-pesubetoni (wall) | #b9aa92:.30 #a08c72:.25 #c9cac6:.25 #f1efe8:.20 | buff panels #938071, exposed aggregate #7f8183 | #b9aa92:.30 #a08c72:.25 #8f8a80:.25 #f1efe8:.20 | aggregate panels greyer and darker than #c9cac6; 2 photos |
| fin-rapattu-kerrostalo-1950 (wall) | #e3cf8c:.30 #e9e2cf:.25 ... | beige-yellow #978962 #b8a085 #7d6b59 | no change | consistent within lightness error |
| roofs #2a2a2c dominant on houses | #2a2a2c:.30-.35 #7c2f28 ... | red or red-brown metal on 4 of 6 house roofs | swap weights of #2a2a2c and #7c2f28 on fin-rintamamiestalo and fin-puutalo-uusi | 4 photos; casts make hue uncertain |
| fin-punamultatalo, fin-navetta-punamulta (wall) | #7d2e25:.85-.90 | red-ochre log #8b5539 | add #8b5539:.20 (from #7d2e25) | rests on a single photo |
| brick, office, industrial, farm looks | as current | red brick blocks shaded; no farm or industry | no change | not settled |

## What the photos cannot settle
- Brick row houses and brick detached houses of the 1970s and 1980s (heaviest attached look): no
  measurable photos.
- Farm buildings (red-ochre barns), wooden-town houses (Rauma boxes failed), offices, industry.
- Hue of roofs: camera casts on early digital photos.
- Absolute lightness: use as relative evidence.
