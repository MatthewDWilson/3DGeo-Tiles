# Photo colour check: Iraq (irq-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Iraq (24 files), Streets in
  Baghdad (50), Buildings in Baghdad (50), Streets in Erbil (0, empty), Houses in Baghdad (3),
  Streets in Basra (3). 40 thumbnails (800 px). No refusal, no STOP.
- **9 samples from 8 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheet `chk1.jpg`).
  Rule `bin/pickhex.py`; 3 boxes rejected by the rule (rough mud and brick texture), 4 dropped by
  eye on the check sheet (villa front in shade, shaded roof parapet, hazy tower, box on sky).
- **9 more readings from the cell grid only** (`bin/cells.py`): Qishla lane (Zuqaq al-Sarai),
  sunlit restored yellow brick #e8ca8f #f0d498; al-Rashid Street old brick #c1ac7b #c4b07f;
  village house mud render (US DoD photo) #a28865 #a58b66; Zakho upper wall tan render #8b6c4c;
  Saqlawiyah houses (hazy dusk) #a89781 #a18c72; Baghdad low-rise rooftops and parapets from above,
  overcast, #96836c #948672; Karrada aerial, white and grey blocks #c5c7cc.
- Not sampled: highway and road views (5), a sunset, an interior brick vault, a crowd in a market,
  a bus on a bridge, a shaded alley
  (Al-Fathel), the Basra market dust scene, car-window views with reflections.
- Mix (40): 33 Baghdad, 3 Kurdistan (Zakho 2, Sumel), 1 Anbar (Saqlawiyah), 2 Basra, 1 rural.
  Lightness +-10%.

## By class (measured)
- **Yellow-brick buildings (5 photos)**: restored, sunlit #e8ca8f #f0d498 (cells) and #bfa177;
  old al-Rashid brick #c1ac7b #c4b07f (cells); weathered or dull #87715d (Maidan); a commercial
  block in pinkish beige brick #b9a6a2.
- **Rendered houses (5 photos)**: Zakho salmon render #c38e73 and tan #8b6c4c (cells); Zakho old
  house beige #e2ceb8; Baghdad parapet warm beige #937351; grey render #ae9e90 (overcast);
  Kurdish new house white wall #bbb6b1 (overcast).
- **Bare block (1 photo)**: #7a7978 (overcast, Sumel).
- **Mud brick (1 photo)**: #a28865 #a58b66 (cells).
- **Roofs from above (1 photo)**: flat, brown-beige #96836c #948672 (cells, overcast).
- No industrial, farm or new housing-complex photo was measurable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| irq-yellow-brick-house, -l-plan, -row-house, -state-housing-row-house, -brick-walk-up-block, -brick-shop-row, -shop-house, -brick-commercial-block, -brick-workshop, -brick-farm-store (wall) | #d8c090:.35 #ccb07c:.25 #e0cca0:.20 #c0a070:.20 | two ends: bright sunlit yellow #e8ca8f #f0d498; weathered grey-brown #b9a6a2 #87715d | #d8c090:.30 #ccb07c:.20 #e0cca0:.15 #c0a070:.10 #e8c98f:.10 #a8957a:.15 | 5 photos; 2 of the readings are cells only; the weathered share is missing |
| irq-old-courtyard-house, irq-arcaded-brick-shops (wall) | #c8ac78:.40 #b89a68:.30 #d8c090:.30 | old brick #c1ac7b #c4b07f (cells); #87715d | no change | fits; **cells only** for the best readings |
| irq-rendered-house, -rendered-row-house, -mixed-use-apartment-building (wall) | #e6dcc4:.30 #d8c8a4:.25 #f0e8d8:.20 #c8b890:.15 #d8b8a0:.10 | beige #e2ceb8 #937351; grey #ae9e90; white #bbb6b1; salmon #c38e73 | no change | 5 photos; salmon rests on a **single photo** (Zakho) |
| irq-bare-block-house, irq-block-shed-sheet-roof (wall) | #a8a59c:.45 #9c988e:.30 #b8b4a8:.25 | #7a7978 overcast | no change | **single photo**, overcast |
| irq-mud-brick-village-house, irq-mud-brick-farm-building (wall) | #b08f66:.40 #a07f5a:.30 #c09f78:.30 | #a28865 #a58b66 | no change | **single photo**, cells only; fits |
| flat concrete roofs | #b5aa98:.40 #9c9488:.30 #c8c0b0:.20 #8a8074:.10 | #96836c #948672 | no change | **cells only**, overcast; fits the darker half |
| irq-stone-fronted-villa, -panel-fronted-*, -investment-complex-block, -housing-complex-tower and others | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- New housing complexes and panel-clad shops (common since 2010): no usable photo.
- Basra, Najaf, Mosul and the south: one dusty Basra scene only.
- Kurdistan render colours (salmon, tan): two Zakho photos; a separate regional share is plausible
  but unproven.
- Provenance: `provenance.csv` (40 rows).
