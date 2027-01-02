# Malta closed timber balconies (gallarija): measured colours (27 Dec 2026)

Local photos only (the 40 in `refs/mlt/`, provenance `provenance.csv`); no network. Method as PHOTO.md:
linear-light mean of 10x10 (or 20x20) cell blocks inside a window, blocks on painted panels or rails only
(no glass, sky, stone corbels). Scripts and crops: scratchpad `mlt/bin/crop.py`, `mlt/bin/blk.py` (same maths as
`refs/bin/cellsel.py`). 26 samples accepted from 10 photos. Rejected: Merchant's Street (balconies 2-3 px wide,
blocks fell on stone), first coarse blocks on Dimech and Colorful (mixed with stone, re-taken tighter).

## Samples (photo | hex | light | family)
| photo | hex | light | family |
|---|---|---|---|
| Balcones_..._Dimech_Sliema | #6d5354 | overcast | maroon |
| Balcones_..._Dimech_Sliema | #6b718d | overcast | blue (slate) |
| Colorful_Balconies | #2e6fa1 | overcast | blue (bright) |
| Colorful_Balconies | #33352c / #4d4e34 | overcast | dark green / olive green |
| Colorful_Balconies | #7c1b18 | overcast | red |
| Colorful_Balconies | #736f6d / #948e8b | overcast | grey (two balconies) |
| Immeuble_La_Valette | #2a2f29 / #363a34 | diffuse, side | dark green |
| Immeuble_La_Valette | #c9b389 / #b49f85 / #b9ac96 | diffuse | cream (three balconies) |
| Immeuble_La_Valette | #7a8992 | shade | white (reads blue-grey) |
| 2024_Street_in_Valletta | #5a6263 | overcast | blue-grey (teal) |
| 2024_Street_in_Valletta | #c0b3a7 | overcast | white / off-white |
| Houses_in_Valletta_and_chimney | #5c4a3e / #8b725c | shade / low sun | beige (stone colour) |
| Houses_in_Valletta_and_chimney | #283241 | shade | navy blue |
| Malta_Valletta_Windmill_Street_01 | #2e3943 | shade | dark green |
| Malta_Valletta_Windmill_Street_01 | #4f6180 / #98b2c8 | sun | blue frame / light-blue panel |
| Malta_Valletta_South_Street_Old_Mint | #2b2e20 | shade | dark green |
| A_house_in_Triq_il_addiema_urrieq_04 | #af9d85 | overcast | buff (stone colour) |
| 176_Old_Bakery_Street_Valletta | #7f776f | diffuse, shade | pale grey frames on white stone base |
| Builds_in_Bkara_15 | #695a4c | sun | worn brown (paint stripped) |

## Counts (eye, closed timber balconies; photos where the family appears)
green 11 balconies / 5 photos (Colorful, Immeuble, Windmill, South St, Calle de la Valeta by eye);
cream-beige 11 / 3 (Immeuble 5, chimney 5, Zurrieq 1); blue 7 / 6 (incl. Merchant's 2 by eye);
white-pale grey 5 / 4; maroon-red 3 / 2; grey 2 / 1; worn brown 1 / 1. 40 balconies in 12 photos.
The first pass's "green 5, maroon/red 4, blue 3, brown 2" were photo counts; it missed cream/beige balconies
(it likely read them as stone) and white ones.

## Proposed balcony palette (max 6; weight = mean of balcony share and photo share, brown dropped)
| hex | weight | family | support | from |
|---|---|---|---|---|
| #3a3c30 | .26 | dark bottle green | 5 photos, 6 samples | mean of 4 diffuse samples; shade samples #2b2e20-#2e3943 |
| #546987 | .23 | blue | 5 photos sampled (6 seen), 7 samples | mean of #2e6fa1 #6b718d #5a6263 #4f6180 |
| #baa78a | .22 | cream / stone colour | 3 photos, 6 samples | mean of #c9b389 #b49f85 #b9ac96 #af9d85 |
| #c0b3a7 | .16 | white / off-white | 3 photos sampled, 3 samples | **one sample in good light (2024 Street)**; others in shade |
| #753e3e | .08 | maroon / red | 2 photos, 2 samples | mean of maroon #6d5354 and red #7c1b18 |
| #85807d | .05 | grey | **single photo** (Colorful), 2 samples | mean of #736f6d #948e8b |

## Stone / open vs closed timber
Of 26 photos showing any balcony: 12 have closed timber balconies, 14 only open ones (54%): 6 stone
balustrade (Lija, Gharghur 15, Mosta, Balzan 08, Zejtun, the arcade u134), 8 wrought iron on a stone slab
(Balzan 32, Flats Valletta, Gharghur walk, Green and Red, House 3780, Attard, Gzira, Rabat). Gudja unclear;
13 photos show no balcony; 2 modern blocks have aluminium/glass balconies (not counted).

## Caveats
- Sample is skewed: 7 of 10 sampled photos are Valletta/Sliema, two photos hold 10 of 11 cream balconies,
  and the "Balconies in Malta" category favours colourful streets. Village balconies are mostly open stone.
- Values are as photographed, not albedo: overcast samples are desaturated, shade samples 30-50% darker.
  The blue family is wide (bright #2e6fa1 to slate #6b718d); a renderer may want two blues instead of the mean.
- Maroon and red are merged on two balconies only; grey rests on one photo; white on one good-light sample.
- Balcony colours are facade rendering (workstream H), not the wall palette; no pack was edited.
