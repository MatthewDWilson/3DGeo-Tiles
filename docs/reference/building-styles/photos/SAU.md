# Photo colour check: Saudi Arabia (sau-country 0.2.0), second attempt (25 Dec 2026, from 22:00 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Saudi Arabia (8 files),
  Streets in Riyadh (15), Streets in Jeddah (25), Buildings in Riyadh (50), Buildings in Jeddah
  (50), Streets in Dammam (5). 40 thumbnails (800 px). No refusal, no STOP.
- **6 samples from 5 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, check sheet `sheets/chk1.jpg`). Rule as for Argentina
  (`bin/pickhex.py`); 7 boxes rejected by the rule (window bands), 3 dropped by eye (box on sky
  haze, box on windows, low golden sun). **4 more readings from the cell grid only**
  (`bin/cells.py`, windows included, spread above the rule): Riyadh apartment tower apricot-beige
  #d6bda5, Riyadh shop building pink-beige #c4a48e, Jeddah apartments cream-white #d2cfbb, Jeddah
  office stone pink-beige #c5ad9a; Al-Balad coral house lime render #e4ddd0.
- Not sampled: a house seen through tinted car glass (Al-Ahsa, cyan cast), a black-and-white
  1960s photo, night and sunset scenes (Al Doho, Batha from Amal, 7arat Almazlum), sea-front roads
  with no buildings (Sary, Sari Streets), distant skylines, glass towers, a backlit villa.
- Mix (40): 4 houses, 13 Riyadh and 22 Jeddah street or building views, 1 Dammam. No villa
  district photo (the most common stock). Lightness +-10%.

## By class (measured)
- **Apartments and shop buildings, Riyadh (4 photos)**: older blocks weathered beige #867163,
  #8e7c63 (Al Dirah, sunlit but dull); apricot-beige tower #d6bda5 and pink-beige shops #c4a48e
  (cells only); office cream #f2ece8.
- **Apartments, Jeddah (2 photos)**: cream-white #d2cfbb (cells only), white (Nasif, visual).
- **Stone-clad offices (3 photos)**: beige stone #decbaf (bank), pink-beige stone #c5ad9a
  (cells only), yellow stone trim #bd9d79 with cream panels (visual).
- **Old mud-brick (1 photo)**: #a18a70 (Al Dirah, Riyadh).
- **Coral houses, Al-Balad Jeddah (1 photo)**: lime render #e4ddd0 (cells only), weathered
  lower walls tan; dark brown timber rawashin (visual).
- No villa, duplex, popular house, workshop or farm photo was measurable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sau-rendered-apartment-building, sau-rendered-office-block, sau-strip-shops (wall) | #e6d9bc:.40 #d9c8a8:.30 #f0e8d4:.20 #c8b08a:.10 | sand beige and cream; also apricot or pink beige (#d6bda5 #c4a48e) and cream-white (#d2cfbb #f2ece8) | #e6d9bc:.30 #d9c8a8:.25 #f0e8d4:.15 #c8b08a:.10 #d4b8a0:.10 #ece8de:.10 | 5 photos; pinkish beige and near-white missing; 3 of the 4 readings are cells only |
| sau-old-district-row, sau-older-balcony-block (wall) | #d9c8a8:.40 #cfc4b0:.30 #e0d2b4:.20 #b8a888:.10 | weathered beige #867163 #8e7c63 | #d9c8a8:.35 #cfc4b0:.25 #e0d2b4:.15 #b8a888:.10 #a08c74:.15 | 2 photos (one district); darker, browner weathered render |
| sau-stone-clad-villa, -row-villa, -apartments, -office (wall) | #e8dfc8:.35 #e0cfa4:.30 #d4c090:.20 #f0ebdc:.15 | #decbaf; pink-beige #c5ad9a; yellow trim #bd9d79 | no change | 3 photos; fits the palette; pink-beige stone rests on cells only |
| sau-hijazi-old-town-house (wall) | #e8e0cc:.40 #d8ccb0:.30 #f0ebe0:.20 #c8b89c:.10 | lime render #e4ddd0 | no change | **single photo** |
| sau-walled-villa, sau-duplex-villa, sau-popular-house, sau-modern-villa and all others | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- Villas and duplexes behind walls (the commonest housing): no photo in these categories.
- Flat roofs: not visible from the street.
- Eastern Province and Asir: one Dammam street, no Asir photo.
- Absolute lightness: use as relative evidence; several Jeddah photos are hazy.
- Provenance: `provenance.csv` (40 rows).
