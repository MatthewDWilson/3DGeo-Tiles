# Photo colour check: Lebanon (lbn-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../lbn/`): 40 photos from Houses in Lebanon, Streets in Beirut, Buildings in
  Beirut and others; 10 box samples from 7 photos plus 5 cell readings. Old village stone read
  greyer than the pack, tile reds less saturated; 0.3.0 took part of that in (#c4bba8 #a89c84,
  #c27a5c #7a5e5e added at small weights).
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) and 5 generator calls: Byblos, Batroun, Zahlé,
  Villages in Lebanon, Tyre, Lebanon (refugee-camp archive scans, none used).
  No first-pass category or file reused. 40 thumbnails (800 px). No refusal, no STOP.
- Mix (40): 15 Batroun (old house, Zayn house, old street, port, harbour, the "old village"
  resort), 14 Byblos (old town, souk, harbour, coast, a central-hall house on the tell), 6 villages
  (Mdoukha, Akkar, Shanay, Ain Bouswar, Bissarieh, Bechtoudar), 4 Zahlé and the Bekaa, 1 Aarsal.
  Unused: 4 HDR-edited Batroun resort photos (`@youssef`, colour boosted), a soft-play interior, a
  riverside café under trees, harbour and coast views with no walls, distant hill panoramas.
- **15 readings from 14 photos, all cell-grid readings only** (`bin/cellsel.py`, linear-light
  cell means as in `bin/cells.py`, cell blocks checked on `sheets/g0..g36.jpg`). Kept:
  `sheets/accepted.txt`. Lightness +-15%; the Batroun port photo has a warm evening cast.
- **Combined: 80 photos, 30 readings from 21 photos.**

## By class (measured; [2] = added by the second pass, all **cell-grid only**)
- **Old stone houses and old towns** [2]: Batroun sandstone #8f7f66, ramleh wall #9d8c75;
  Zayn central-hall house #878075 (overcast); old-street wall #726b5a (shade); Byblos #857765,
  #978777; harbour front #ab7d4e (evening sun, warm cast). First pass: #c6bdae #aeaaa1 #91856f.
- **Render** [2]: pale pink-beige #938576 (lane light); Zahlé cream and stone #a2998c; Bissarieh
  salmon #897562.
- **Towns from above** [2]: Zahlé #8f8278 and #8a8277 (two photos, walls and tile roofs mixed);
  Aarsal grey block town #7e797a; Bekaa town #9e9993 (haze).
- **Red tile roof** [2]: Byblos central-hall house #94685d (**single cell**, pink cast). First
  pass: #c77e5f #705962.
- Visual only: Mdoukha and Zahlé show many red tile roofs on rendered and stone houses; Aarsal is
  almost all bare grey block with flat roofs.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| lbn-central-hall-house, -old-town-stone-house, -souk-stone-shops, -mandate-commercial-block, -old-stone-farmhouse-store (wall) | #d8b878:.38 #cca868:.25 #e0c890:.19 #c4bba8:.10 #a89c84:.08 | first pass #c6bdae #aeaaa1 #91856f; **[2]** #8f7f66 #9d8c75 #878075 #857765 #978777 (5 photos) | #d8b878:.20 #cca868:.15 #e0c890:.10 #c4bba8:.20 #a89c84:.15 #b8a688:.20 | 8 of 9 old-stone readings (8 photos, both passes) sit between #a89c84 and #cca868 in hue; only the warm-cast evening photo reaches #d8b878's saturation. Pass 2 is **cell-grid only** |
| clay_pantile roofs (lbn-stone-villa-tile-roof, -central-hall-house, -tile-roof-town-house, -old-stone-farmhouse-store) | #b4452f:.40 #a83c2a:.20 #c0553a:.20 #c27a5c:.13 #7a5e5e:.07 | first pass #c77e5f #705962; **[2]** #94685d | #b4452f:.30 #a83c2a:.15 #c0553a:.15 #c27a5c:.25 #7a5e5e:.15 (first-pass proposal, kept) | 3 of 3 tile readings are browner than #b4452f; the new one is a **single cell** |
| lbn-bare-block-house, -infill-building (wall) | #a8a59c:.45 #9c988e:.30 #b8b4a8:.25 | first pass #a5a09a; **[2]** Aarsal town #7e797a (aerial mean) | no change | fits in hue; the aerial mean includes shade |
| lbn-rendered-family-house, -family-building, -balcony-apartment-block (wall) | #e8e0cc:.30 #f0ece0:.25 #d8ccb0:.20 #e0c8a0:.15 #c8c4b8:.10 | first pass #fcefde #fae2b0 #c9b9a8; **[2]** #a2998c, salmon #897562 | no change | salmon render seen on **one photo**; too thin for a new share |
| lbn-tile-roof-town-house (wall) | #e8d8b0:.35 #f0e8d4:.25 #e0b8a0:.20 #d8c890:.20 | **[2]** pink-beige #938576 | no change | fits #e0b8a0; single photo |
| lbn-stone-faced-villa, -stone-clad-apartment-block, -stone-clad-office-block, -balcony-residential-tower | #e0d4b8:.35 #d8c8a4:.25 #e8e0cc:.20 #ccb88c:.20 | none measurable close up; Zahlé and Bekaa aerials only | no change | not settled |

## What the photos cannot settle
- New limestone-clad villas and towers: no close photo in either pass.
- Absolute lightness of old stone: most pass-2 stone readings are in soft light or shade; the
  proposal moves hue and saturation, it does not darken the palette.
- Provenance: `provenance.csv` (40 rows).
