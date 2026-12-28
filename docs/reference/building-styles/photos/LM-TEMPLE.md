# Photo colour check: generic landmark look `temple` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. 6 generator calls: Buddhist temples in Thailand, Hindu temples in Tamil Nadu,
  Shinto shrines in Japan, Buddhist temples in China, Buddhist temples in Sri Lanka, Buddhist temples in
  Myanmar (`../any/api/cats_18.json` for file counts).
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: Tamil Nadu 9, Japan 8, Sri Lanka 8, Thailand 6, Myanmar 5, China 4 (one of them Korea). The China
  and Thailand direct files are mostly statues, interiors and drawings. Unused (9): 3 interiors or altars
  (Sichuan, 0B6X7755, Korea), a Buddha statue (Tasala), a rock-cut Buddha (Kadadora), a statue avenue
  (Muhudu), a misty black-and-white view (Mrauk U), a gopuram under green netting (Alangudi), a granite
  torii only (Habuhime); a hilltop shot (Chalermprakiat) and Bei Shaolin (HDR-edited) are eye only.
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`).

## Samples (cell-grid)
- **White and whitewash** (Sri Lanka, Myanmar, Thailand, Tamil Nadu): Dimbulagala #c5c0b9 #cec8c1;
  Kilinochchi #babbb8 #adaaa4; Kuthodaw stupas #c2c0bd #cfc9bf; Wat Pha Lat stucco #b9ad98 #a39c8c;
  Athivinayakar #b2b0b0 #a39e9c; old ubosot (Thailand) weathered #7f7968 #908e7f; Village temple #babcc0.
- **Yellow and cream**: Kataragama (LK) #d3ca90 #c9c183; Ayannar (TN) #bfae92 #aaa47f; Thai-Chinese
  temple cream wall #a7978b.
- **Vermilion**: Red Shrine (JP) #9e4637 #9f352c (cells to #602518); Kitakyushu shrine #996255 with dark
  red #6e3c3b; Sugahara #67403c.
- **Timber** (Japan): Akibajinjya #6b645a #75695a; Takinomiya bare wood #946952 #815742; Makunimiya
  #595b60 (dark-stained).
- **Brick and painted stucco**: Kakku (MM) orange-brown #a87953 #b68151; Anniyur vimana painted blue-grey
  #5c7f9c #6790b0; Hton Aing (MM) shaded white #5c5d62 (not used).
- **Roofs**: Japanese grey tile Makunimiya #77787e #7e8086; Kitakyushu #b2b1ad (sheen); Takinomiya
  copper-grey #a1a0aa; Akibajinjya weathered #918a76; Sri Lankan terracotta Dimbulagala #a6774f #946b49,
  Kilinochchi #7d4944; Tamil tiled mandapam #9c8c8a; Thai orange and gold #b08e4f #9c7c4f; Thai-Chinese
  yellow glazed #d6ba7c #cfb887; Hton Aing rusty metal #b7a39d, green #85978c; gold stupa #d09653.
- **eye** walls (30 usable): white or whitewash 12, yellow or cream 4, vermilion 4, timber 4, painted
  multicolour 2, brick or orange-brown 2, gold 2. Roofs (24 seen): dark or mid grey tile 7, terracotta 5,
  orange-red with gold (Thai) 3, white stupa or dome 4, gold 2, yellow glazed 1, green 2.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | #b23a2a:.25 #e8dcc0:.25 #d9a441:.15 #8a5a3a:.20 #f2efe8:.15 | white 12, yellow 4, red 4, timber 4, colour/brick/gold 6 of 30 | #ece8df:.34 #e8dcc0:.10 #d2c47e:.10 #b23a2a:.14 #8a5a3a:.10 #6b6258:.06 #a87953:.06 #d9a441:.05 #6488a4:.05 | whitewash is the commonest wall (Sri Lanka, Myanmar, Tamil Nadu, Thai stupas); red and timber are mainly Japan and China; **cell-grid 22 photos + eye 30** |
| roof | #4b4e52:.50 #3a5a4a:.20 #8a5540:.30 | grey tile 7, terracotta 5, Thai 3, white 4, gold/yellow 3, green 2 | #6e7076:.25 #4b4e52:.15 #94664a:.22 #b8562e:.10 #3a5a4a:.08 #d4b060:.12 #e8e4dc:.08 | lit grey tile reads lighter than #4b4e52; Thai orange, gold and yellow-glazed roofs and white stupas are missing; **cell-grid 12 + eye 24** - low confidence for China |

## Split by region
- **Strong: one look fits poorly.** Three families with almost no shared colours: East Asian (Japan,
  China, Korea: vermilion or dark timber, grey tile roofs), South Asian Hindu (Tamil Nadu: whitewash or
  painted stucco, towering painted gopuram, terracotta-tiled mandapam), Theravada (Sri Lanka, Myanmar,
  Thailand: white and gold, white stupas, orange-red and green tiered roofs). Recommended split by region:
  `temple-east-asia`, `temple-south-asia`, `temple-theravada`; the generic look keeps the mixed palette.

## What the photos cannot settle
- China proper (only one HDR exterior), Korea, Vietnam, Bali and North India: no usable photo.
