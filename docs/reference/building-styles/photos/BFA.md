# Photo colour check: Burkina Faso (bfa-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 4 generator calls: Houses in Burkina Faso (26 files), Streets in Ouagadougou (50), Buildings in
  Ouagadougou (50), Streets in Burkina Faso (21). One shared `cats` call (categoryinfo for 50 names,
  all six countries of this batch) chose them. 40 thumbnails (800 px) downloaded. Every request
  returned 200; no refusal, no STOP.
- Mix: 16 rural house photos (Kononga, Péyiri, Pama, Rouko, Tiébélé, Guibaré, Gurunsi, Dori), 12
  Ouagadougou street views (traffic, avenues, 2004 dirt streets), 6 Ouagadougou buildings (maquis,
  yellow block, downtown midrises, Ouaga 2000 aerial), 6 roadside views (Banfora road, Fada market,
  Secteur 17). Unused: Tiébélé door from inside (dark), crowds, a dashboard view, the gold-miners'
  camp (tents), distant villages, a hazy Secteur 17 view, the saturated Gurunsi painted house.
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv` (40).
- **12 readings from 11 of the 40 photos, all cell-grid only** (`cells.py`, linear-light cell means
  to sRGB; uniform cells checked on the sheet to lie on one surface). No boxes. Lightness +-10%;
  three of the readings are overcast and read dark.

## By class (measured; all **cell-grid only**)
- **Banco houses (2 photos)**: block wall, Kononga, sun #9c6944, front #8d532e #844d2c (redder and
  darker than the pack); Banfora road banco render #a17952 #93714e #88623e (through a bus window).
- **Earth- or cement-rendered houses (3 photos, 2 overcast)**: Péyiri earth render #867861 #8f846e;
  Péyiri plastered block house #8d734e #8b6944; Dori parapet #7f6e5a #78634d. Ochre-brown and
  grey-brown, far below the cream #e8d8b0 of the pack even allowing for light.
- **Town midrises (3 photos)**: ochre-salmon render, downtown #d6a67c #c59e77 #bc9473 (sunlit);
  rosy-brown fronts on Avenue Kwame-Nkrumah #7b5b54 #735a56 (low sun); a yellow-painted block
  #d1bf6c (saturated scan, **single photo**).
- **Thatch (3 photos)**: grey-brown #847c79 #8f8176 #7a665e #877568 #937c6b #756f67; greyer than
  the pack's #9a8660.
- Visual only: sheet roofs barely visible from the street; the maquis is painted green and orange
  slats; laterite or burnt-brick walls (Fada market, one downtown block) in shade, not measured.
- No industrial, warehouse, celibaterium, villa or farm-store photograph usable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| bfa-banco-house-tole, bfa-banco-row, bfa-flat-roof-banco-house, bfa-round-hut, bfa-granary, bfa-banco-store (wall) | #b8845a:.36-.40 #a8744c:.27-.30 #c8966a:.18-.20 #98663f:.09-.10 (+#a8a498) | banco #9c6944 #8d532e #a17952 #93714e; earth render #867861 #8f846e | #b8845a:.30 #a8744c:.27 #98663f:.15 #8e5c3a:.13 #8a7a62:.08 #c8966a:.07 (keep #a8a498 where present) | all 7 banco readings darker than #b8845a; Kononga redder; Péyiri greyer; 3 photos, **cell-grid only** |
| bfa-block-house-parapet, bfa-concession, bfa-shop-house-row, bfa-celibaterium (wall) | #e8d8b0:.23-.30 #dcc8a0:.23-.30 #ebe4d0:.15-.20 #d9a56a:.08-.10 #c9b08a:.08-.10 | plastered houses #8d734e #8b6944 #7f6e5a | move .15 from #e8d8b0/#ebe4d0 to #a08460 (earth-washed render) | 2 rural photos, overcast; **cell-grid only**; towns may be lighter |
| bfa-neo-sudanese-midrise (wall) | #c9a070:.40 #b88a5c:.30 #d4b084:.20 #a87a50:.10 | #d6a67c #c59e77 #bc9473 | #c9a070:.30 #c89a74:.25 #b88a5c:.25 #d4b084:.10 #a87a50:.10 | pinker than the pack; **single photo**, **cell-grid only** |
| bfa-frame-midrise, bfa-flats-over-shops (wall) | cream #e8d8b0 ... no salmon | rosy-brown fronts #7b5b54 #735a56 (low sun); salmon fronts seen | add #c4917a:.10 (from #e8d8b0) | **eye judgement** backed by 2 low-light readings |
| bfa-round-hut, bfa-granary, bfa-stalk-shelter (thatch roof) | #9a8660:.60 #7d6c4c:.40 | #847c79 #8f8176 #7a665e #937c6b #756f67 | #8a7a68:.40 #9a8660:.30 #7d6c4c:.30 | weathered thatch greyer; 3 photos, **cell-grid only** |
| sheet-roof looks, laterite looks, maquis, glazed, industrial, farm stores | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Sheet-roof colours (rust share against new grey): roofs not visible at street level.
- Urban block houses and celibateria (the largest share): no close sunlit photo in Ouagadougou.
- Laterite and pressed-block buildings: seen only in shade.
- Every number is a cell-grid reading; the overcast Péyiri readings may be 10-20% too dark.
