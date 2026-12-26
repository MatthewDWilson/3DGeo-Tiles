# Photo colour check: United Arab Emirates (are-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only. One shared `cats` call (`any/api/cats_04.json`, categoryinfo for 48 UAE and
  Belarus names): "Houses in Dubai", "Houses in Abu Dhabi", "Houses in Sharjah", "Residential areas
  in Dubai", "Residential buildings in Dubai/Abu Dhabi/Sharjah" and "Apartment buildings in Dubai"
  do not exist; "Villas in the United Arab Emirates" holds no files. So no villa or house category of
  any size exists on Commons for the UAE.
- 6 generator calls (the limit): Villas in Dubai (8), Mirdif (9; mostly mall shops and sweets),
  Streets in Dubai (27), Streets in Abu Dhabi (23), Streets in Sharjah (first 50 of 184), Streets in
  the United Arab Emirates (8). 40 thumbnails (800 px). No refusal, no STOP.
- **13 samples from 10 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheets `chk1.jpg` to
  `chk3.jpg`). Rule `bin/pickhex.py`; 3 boxes rejected by the rule (windows), 2 dropped by eye
  (box on a shaded terrace soffit; box across several hazy towers).
- **Cell-grid readings only** (`bin/cells.py`): Al Butina (Sharjah) blocks, sand-cream #d6c8b8
  #d3c2b2 #dbd2c4, pink-beige #d0c1b6, white #ebe9e6; Abu Shagara blocks in haze, cream #d8ccaf
  #c9bba3; Hamdan Street (Abu Dhabi) beige tower, overcast, #988b7b.
- Not sampled: 2 aerial views of Mirdif villas shot through an aircraft window (blue haze cast; one
  copy is heavily colour-graded), 2 night or neon shots, 1 sunset-cast Deira street, 1 black-and-white
  old-city lane, 5 Jumeirah Beach Road car views with no building, overexposed Al Karama, glass towers.
- Mix (40): 4 villa photos (2 of one Barjeel villa), 2 aerial villa districts, 19 apartment or shop
  streets (11 Sharjah or Al Nahda, 5 Abu Dhabi, 3 Dubai), 2 industrial streets, 13 with no usable
  building. Many samples are in shade or overcast: read hue, not lightness.

## By class (measured)
- **Villas (3 photos)**: cream render in shade #8d8573 #928774 (scaled to sunlit lightness this is
  the pack's #e6d8c0 hue); beige stone wing #b4ae95 (Al Barrari); white render clipped (by eye).
  Aerial views of Mirdif, **by eye only**: cream, sand and white walls, a few pale yellow; flat roofs
  pale grey or beige; tiled roofs rare.
- **Apartments (5 photos)**: sunlit sand #dbc7b2; white #e8e5e3; pink-beige #d0c1b6 (cells);
  cream in haze #d8ccaf (cells); several off-white blocks in shade read neutral grey (#949595
  Al Butina, #7e7770 Dubai), i.e. a neutral white, not cream.
- **Shops (2 photos)**: Fujairah strip, neutral white render #b1aca9 (dark exposure); Sharjah
  arcade, warm sand #7d6e62 under overcast. Mall beige in shade #797774.
- **Industrial (1 photo)**: blue-grey metal shed #45555b; block building beige in shade #776f61.
- No farm, compound row house or national-housing villa photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| are-lowrise-rendered-block, are-shop-strip (wall) | #e6d8c0:.30 #efe6d2:.25 #d9c8a8:.20 #f2efe6:.15 #cdb894:.10 | sand #dbc7b2, white #e8e5e3, neutral off-white in shade, pink-beige #d0c1b6 | #e6d8c0:.25 #efe6d2:.20 #d9c8a8:.15 #f2efe6:.10 #cdb894:.10 #e8e6e2:.12 #d6c4b6:.08 | 5 apartment + 2 shop photos; the neutral-white share rests partly on **hue of shaded samples**, the pink-beige on **cells only** (one photo) |
| are-balcony-developer-block, are-balcony-residential-tower (wall) | #efe6d2:.35 #e6d8c0:.30 #f2efe6:.20 (+grey .15) | cream #d8ccaf (haze, cells), beige #988b7b (overcast, cells) | no change | fits; **cells only** |
| villa looks with the cream render palette (are-villa-beige-flat, are-national-housing-villa, are-villa-tile-roof, are-twin-villa, are-developer-townhouse) | #e6d8c0:.30 ... | cream render, same hue (shade) | no change | 2 samples of **a single villa**; aerial views **by eye** agree |
| are-villa-stone-clad (wall) | #e0d2b4:.45 #d6c6a4:.30 #e8dcc4:.25 | beige stone #b4ae95 | no change; consider #c8bc9c:.15 | **single photo**, part shade |
| are-modern-white-villa, -townhouse (wall) | #f4f2ec:.60 ... | white villa, clipped | no change | **eye judgement only** |
| tiled roofs, flat roofs, farm looks, staff accommodation | as current | aerial views cast; not measurable | no change | not covered |

## What the photos cannot settle
- Villas: Commons has no UAE villa or house category; only 3 villa photos, 2 of one building.
- Roofs: the only overhead views carry a strong aircraft-window cast; tile share unknown.
- Abu Dhabi and Al Ain citizens' housing, compounds, farms and labour accommodation: no photo.
- Absolute lightness: most samples are shaded or overcast.
- Provenance: `provenance.csv` (40 rows).
