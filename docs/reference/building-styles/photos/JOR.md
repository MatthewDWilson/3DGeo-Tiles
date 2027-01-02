# Photo colour check: Jordan (jor-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Jordan (6 files), Streets in
  Amman (50), Buildings in Amman (50), Residential buildings in Jordan (0, empty), Streets in Irbid
  (0, empty), Streets in Jordan (7). 39 thumbnails (800 px). No refusal, no STOP.
- **13 samples from 12 of the 39 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheets `chk1.jpg`,
  `chk2.jpg`). Rule `bin/pickhex.py`; boxes rejected by the rule (window bands, mixed faces) or
  dropped by eye (box in shade: Amman East lower house, the red roof in Amman Urban, an arcade at
  dusk, a shaded downtown pier). **6 more readings from the cell grid only** (`bin/cells.py`):
  Amman Urban city mass #e0bfa5 #e7c3a5; Jabal Tariq (Zarqa) apartments #b0ab82 #beb996 (hazy,
  yellow cast); hillside house (Irbid area) apricot #ddc29a; West Amman villa in evening sun
  #f1e0bc; Azraq rubble house #bfb39f; Amman office white stone, underexposed, #b0afa9.
- Not sampled: 2 night streets, distant skylines and panoramas, a museum interior-like close view,
  glass offices and malls, shaded alleys. All photos are Amman except Zarqa, Salt, Azraq and one
  Irbid-area hillside. Lightness +-10%.

## By class (measured)
- **Stone-clad houses and villas (3 photos)**: sunlit limestone near white #fcfaf2; warm villa
  #f1e0bc (evening, cells); beige #ebd7b7.
- **Stone apartments and offices (6 photos)**: cream-buff #e7d1a8, #cbc1a9; pink-beige #d2c3c2
  (overcast), #ddb89b, city mass #e0bfa5 #e7c3a5 (cells); hotel limestone in low sun #fddfa9;
  close-up weathered limestone #afaaa1 (overcast).
- **Rendered and block houses (3 photos)**: beige render #b1a08c; apricot render #ddc29a (cells);
  older grey render in East Amman #736f63, #88887f (one photo).
- **Old stone (3 photos)**: Ashrafiya rubble #c7baa1; Salt yellow stone #aba18f (shaded alley);
  Azraq rubble #bfb39f (cells).
- **Roofs**: flat, pale grey concrete with water tanks (visual); red tile on a few villas in
  Amman Urban and Amman Streets (visual, in shade, not measured).
- No industrial, workshop or farm photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| jor-stone-clad-villa, -stone-row-building, -stone-townhouse, -stone-apartment-building, -stone-shop-row, -stone-office-building, -stone-clad-tower (wall) | #efe9da:.40 #e6dcc6:.30 #f4f0e6:.20 #d8cdb4:.10 | white #fcfaf2 but mostly warmer: #ebd7b7 #e7d1a8 #ddb89b #d2c3c2 #fddfa9; cells #e0bfa5 #e7c3a5 | #efe9da:.30 #e6dcc6:.25 #f4f0e6:.15 #d8cdb4:.10 #e5cfae:.12 #dcbea2:.08 | 6 of 8 sunlit stone readings are warmer or pinker than #e6dcc6; 2 of them cells only |
| jor-stone-front-house, -stone-front-apartments, -shops-under-flats (wall) | #e6dcc6:.40 #efe9da:.30 #d8cdb4:.20 #dcc9a0:.10 | as above | #e6dcc6:.35 #efe9da:.25 #d8cdb4:.15 #dcc9a0:.10 #dcbea2:.15 | same pink-beige share |
| jor-two-floor-house, -rendered-farm-house, -block-row-house, -rendered-apartment-building, -rendered-shop-row, -farm-workers-house (wall) | #e0d8c4:.40 #d4ccb8:.30 #eae4d4:.20 #c4bca8:.10 | beige #b1a08c; apricot #ddc29a (cells) | #e0d8c4:.35 #d4ccb8:.25 #eae4d4:.15 #c4bca8:.10 #dcc39c:.15 | 2 photos; apricot share rests on cells only |
| jor-block-house, -camp-block-house, -block-workshop-row, -block-farm-store (wall) | #a6a39a:.50 #94918a:.30 #b6b2a8:.20 | weathered grey render #736f63 #88887f | #a6a39a:.40 #94918a:.25 #b6b2a8:.15 #85837b:.20 | **single photo** (Amman P1090953, two samples) |
| jor-old-stone-house, jor-old-stone-farm-building (wall) | #c4b494:.40 #b4a484:.30 #d0c4a8:.20 #a09070:.10 | #c7baa1; #bfb39f (cells) | no change | 2 photos; close to #c4b494 / #d0c4a8 |
| jor-old-yellow-stone-row, -block (wall) | #dcc9a0:.40 ... | Salt #aba18f in shade | no change | **single photo**, shaded |
| jor-tiled-roof-villa (roof) | #a8563a:.50 #8a4a36:.30 #b86a48:.20 | red tile seen, only in shade | no change | **eye judgement only** |
| all flat roofs, poultry house, other looks | as current | not measurable from the street | no change | not covered |

## What the photos cannot settle
- Flat roofs: no aerial view; only "pale grey concrete" by eye.
- Regions: almost all Amman; Irbid, Zarqa and Aqaba are thin or absent; the Jordan Valley none.
- Industrial, workshop, farm and camp looks: no photo.
- Absolute lightness: exposure varies (blue-sky photos underexpose white stone); use as relative.
- Provenance: `provenance.csv` (39 rows).
