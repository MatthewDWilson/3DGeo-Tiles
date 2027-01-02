# Photo colour check: Libya (lby-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 5 generator calls: Streets in Benghazi (17 files), Buildings in Benghazi (24), Streets in Libya
  (15), Buildings in Libya (16), Ghadames (50). The shared `cats` call showed "Houses in Libya" has
  no files and "Streets/Buildings in Tripoli, Libya" do not exist, so Benghazi and national
  categories were used. 38 thumbnails (800 px) downloaded (no more suitable files). Every request
  returned 200; no refusal, no STOP.
- Mix: 13 Benghazi (alleys, Sabri flats, roundabouts, Via Torino, school, 602 state housing,
  a shopping centre, a lake view), 11 other towns (Tobruk, Qaryat Umar al-Mukhtar, Jadu, Raqdalin,
  Wazzin, Hun, Yafran, Gharyan, a hotel, a road-side shop, one night view), 8 Ghadames old town.
  Unused: night, a group portrait, 4 Ghadames interiors, a shop doorway, a pit-house courtyard,
  low-resolution and under-exposed views.
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv` (38).
- **12 readings from 10 of the 38 photos, all cell-grid only** (`cells.py`, linear-light cell means
  to sRGB, uniform cells checked on the sheet). No boxes. Lightness +-10%. No Tripoli photograph.

## By class (measured; all **cell-grid only**)
- **Rendered flats and houses, sunlit (4 photos)**: warm sand Benghazi flats #dfbc85 #d9b582
  #d5b27d; Jadu houses #e9cea8 #d1ad87 #e9cfa4 #dbba84; hotel #cdb487 #c5b08a. Warmer and more
  saturated than the pack's creams. Wazzin houses greyer beige #c9bea5 #cdc2ab #cec7af.
- **Rendered walls in shade (3 photos)**: Benghazi alleys #95846c #908368; pinkish-grey #93807d;
  shaded Sabri flats #a48c68.
- **State housing blocks (1 photo, overcast)**: white-grey #c7c8c7 #bbbbb4 #b0b0a7 (neutral, not warm).
- **Roofs from above (1 photo, mixed light)**: Jadu parapets and slabs #a08b6d #b5936b #a38c71.
- **Ghadames (2 photos)**: mud band #765842 #7b5c44 under white lime; earth roof terraces #dbc6a9
  #d4bea1 #c6b59f. Visual: lime-white walls, blown out, not measured.
- Visual only: yellow and orange-brown two-tone fronts in Raqdalin and Hun; grey cement-rendered
  house (panoramio 4884) in shade; arcaded Italian-period Via Torino block, damaged and dusty.
- No industrial, poultry, farm or Italian settler farmhouse photograph.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| lby-compound-villa(-l-plan), lby-rendered-row-building, lby-twin-villa, lby-shop-house, lby-private-apartment-block, lby-mixed-use-rendered-block (wall) | #e8dcc0:.30 #f0e8d4:.25 #dcc8a0:.20 #f4f2ec:.15 #d0b890:.10 | sunlit sand #dfbc85 #d9b582 #e9cfa4 #dbba84 #cdb487; grey beige #c9bea5 | #e8dcc0:.25 #dcc8a0:.20 #d8b888:.20 #f0e8d4:.15 #f4f2ec:.10 #c8bea6:.10 | 4 photos warmer sand; Wazzin greyer; 5 photos, **cell-grid only** |
| lby-state-housing-block, lby-state-housing-house, -row-house (wall) | #e6dcc8:.35-.40 #d8ccb0:.25-.30 #f0ece0:.20-.30 #c8b898:.20 | 602 blocks neutral white-grey #c7c8c7 #bbbbb4 | move .20 from #e6dcc8/#f0ece0 to #d8d8d2 | **single photo**, overcast; **cell-grid only** |
| lby-oasis-earth-house, lby-oasis-earth-store (wall) | #b08f66:.40 #a07f5a:.30 #c09f78:.30 | Ghadames mud #765842 #7b5c44 | #b08f66:.30 #a07f5a:.25 #c09f78:.20 #866650:.25 | earth band darker and browner; **single photo**, **cell-grid only** |
| same (roof) | #a88c66:.50 #9a8468:.30 #b5aa98:.20 | roof terraces #dbc6a9 #d4bea1 #c6b59f | #a88c66:.35 #9a8468:.20 #b5aa98:.20 #d4bea0:.25 | terraces lighter; **single photo** (Ghadames only), **cell-grid only** |
| flat-roof looks with #b5aa98 slab (roof) | #b5aa98:.40 #9c9488:.30 #c8c0b0:.20 #8a8074:.10 | Jadu slabs and parapets #a08b6d #b5936b #a38c71 | #b5aa98:.35 #9c9488:.25 #c8c0b0:.15 #a88c6c:.15 #8a8074:.10 | warmer; **single photo**, mixed light, **cell-grid only** |
| lby-rendered-row-building, lby-shop-house (wall, extra) | no yellow or two-tone | yellow and ochre-brown fronts (Raqdalin, Hun) | no change | **eye judgement only**, 2 photos; a two-tone scheme needs a schema choice |
| bare-block, medina, Italian-colonial, panel, industrial, farm looks | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Tripoli: no category with photographs was found; Benghazi and the western hills stand in.
- Whitewash in the medina and Ghadames: blown out in every photo.
- Unrendered block houses: only one photo, in shade.
- Every number is a cell-grid reading; sunlit sand shades may be a little saturated by the cameras.
