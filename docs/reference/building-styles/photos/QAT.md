# Photo colour check: Qatar (qat-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Qatar (0, empty), Streets in
  Doha (1), Buildings in Doha (50), Streets in Qatar (50), Buildings in Qatar (13), Residential
  buildings in Qatar (41). 40 thumbnails (800 px). No refusal, no STOP.
- **16 samples from 14 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheets `chk1.jpg`,
  `chk2.jpg`). Rule `bin/pickhex.py`; 3 boxes rejected by the rule (windows), 2 dropped by eye on
  the check sheets (box on an air-conditioner; old house wall in shade).
- **8 more readings from the cell grid only** (`bin/cells.py`): Al-Murra apartments, sunlit pale
  yellow #e8cf9c #efdcae #e3cea3; Al-Hilal apartment block in low sun, apricot-sand #e1bc89
  #e0bc89; Al-Hilal block, pink-beige #d9c1b6 #dbbdb0; Al-Thakhira villas, distant and overcast,
  #a6957e.
- Not sampled: a night street, motorway and Mapillary road views with no buildings near (6), a
  dusk wall under flowers, construction sites, a villa backlit at sunset, the restored souq hotel.
- Mix (40): 15 north-Qatar village photos (Al Khor, Al Khurayb, Simaisma, Umm Garn and others,
  all overcast, March 2015), 5 other villa or village photos, 20 Doha and Al Rayyan streets. The overcast set reads about a third darker than
  sunlit Doha; compare hues, not lightness.

## By class (measured)
- **Villas and houses, north (9 photos, overcast)**: sand #9f856d #967f61 #977d65 #a8947a
  (walls); cream #c1b299 #bfb099 #cdb498 #c1a88e; grey-white boundary wall #9b999b; one
  terracotta-orange villa #957055 (Al Khor; also orange, peach and yellow villas there by eye).
- **Older Doha houses (3 photos)**: white render #ebe4da; salmon render #c39d8c (Al-Ghanim,
  historic arcaded house); ochre yellow #9d864b (overcast, Fereej Al Nasr); a second ochre house
  in shade (Al Asmakh, by eye).
- **Apartments (3 photos)**: pale yellow #e8cf9c #efdcae; apricot-sand #e1bc89 (low sun);
  pink-beige #d9c1b6 (all cells only).
- **Offices (1 photo)**: cream tower #beaa92.
- **Souq Waqif (1 photo)**: mud render #b49a6c.
- **Roofs**: flat everywhere except one small red-tiled bungalow #884145 (Al Khor).
- No industrial, labour-camp or farm photo was measurable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| qat-walled-villa, qat-twin-villa (wall) | #e6d9bc:.40 #d9c8a8:.30 #f0e8d4:.20 #c8b08a:.10 | sand and cream, plus orange, peach and yellow painted villas | #e6d9bc:.30 #d9c8a8:.25 #f0e8d4:.15 #c8b08a:.10 #dcae86:.10 #e8d4a0:.10 | 9 photos; the terracotta share rests on **one sample** plus **eye judgement**; yellow on cells |
| qat-rendered-apartment-building, qat-rendered-residential-tower, qat-strip-shops, qat-rendered-office-block (wall) | #e6d9bc:.40 #d9c8a8:.30 #f0e8d4:.20 #c8b08a:.10 | pale yellow #e8cf9c; apricot #e1bc89; pink-beige #d9c1b6; cream #beaa92 | #e6d9bc:.30 #d9c8a8:.25 #f0e8d4:.15 #c8b08a:.10 #e6cc9c:.10 #dcc0b0:.10 | 4 photos; yellow and pink shares rest on **cells only** |
| qat-popular-house, qat-old-district-row, qat-flats-over-shops, qat-shops-with-flats (wall) | #d9cdb4:.40 #cfc4b0:.30 #c4b498:.20 #e0d8c8:.10 | white #ebe4da; ochre #9d864b; salmon #c39d8c | #d9cdb4:.35 #cfc4b0:.25 #c4b498:.15 #e0d8c8:.10 #d6bd86:.10 #d4ab98:.05 | 3 photos; ochre and salmon **one sample each** |
| qat-compound-villa, qat-compound-townhouse, qat-modern-villa, qat-stone-clad-* (wall) | as current | cream #c1b299 #cdb498 under overcast | no change | fits; overcast |
| qat-tiled-roof-townhouse (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | dull red tile #884145 on a village bungalow | no change | **single photo**, not the waterfront type |
| all flat roofs, workers' accommodation, workshops, farm looks | as current | not measurable | no change | not covered |

## What the photos cannot settle
- Sunlit villa colours: the villa set is all overcast; only hue shares are usable.
- Compounds, West Bay towers, labour camps and industrial areas: no usable photo.
- Flat roofs: no aerial view.
- Provenance: `provenance.csv` (40 rows).
