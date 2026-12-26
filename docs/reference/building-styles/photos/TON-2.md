# Photo colour check: Tonga (ton-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../ton/`): 38 photos from Buildings in Tonga, Nuku'alofa, Tongatapu, Neiafu,
  Vava'u, Buildings in Nuku'alofa; 9 readings from 9 photos plus a roof eye count (14 roofs).
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); most candidate Tongan
  categories were either used in the first pass, empty or non-existent. **2 generator calls**:
  'Eua, Roads in Tonga. Titles and sha1 checked against `../ton/provenance.csv`. **30
  thumbnails** (800 px), the whole usable pool. Every request returned 200; no refusal, no STOP.
- Mix (30): 21 frames of one 1991 'Eua slide set (earth oven, banana plots, pigs, horses, a
  poultry shed, a farm sign; date-stamped, colour-shifted), 4 recent 'Eua photos (cliffs, papaya,
  a road with houses), 3 roads (Tongatapu or Vava'u streets, Niuafo'ou in black and white), 1
  airstrip slide (Hango), 1 road-project sign. Only **3 photos show houses**.
- **4 box readings from 2 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 4 boxes dropped (stripes, windows, a colour-shifted 1991 slide). Sheets
  `sheets/g0`, `g12`, `g24`. All readings are overcast. Lightness +-10%.
- **Combined: 68 photos, 13 readings from 11 photos.**

## By class (measured; [2] = added by the second pass)
- **Houses** [2]: 'Eua: a white timber house with a silver iron roof #d4d1d0, wall #b2b0b0
  (overcast). Town street: a two-storey house of **bare grey concrete block** #5a5a5e (overcast)
  under a rusty iron roof (by eye); a dusky pink house #5d4c4c (overcast, in shade); a blue and
  white house by eye. First pass: white or cream 6 of 8, pink 1, yellow 1.
- **Roofs** [2]: by eye in the 3 house photos: silver 4, rusty 2, red 1. First pass: silver or
  white 8 of 14, red 3, blue-grey 2, green 1.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| ton-two-storey-block-house (wall) | #f4f1e8:.40 #f2ead6:.30 #e6cf9a:.12 #c9dbe6:.10 #e9c9c0:.08 | **[2]** bare grey block #5a5a5e on the one two-storey house seen | #f4f1e8:.34 #f2ead6:.26 #e6cf9a:.10 #c9dbe6:.10 #e9c9c0:.08 #9a9a96:.12 | **[2]** unpainted block is plausible for unfinished upper floors; **single photo**, overcast, so the hex is lifted to a sunlit grey by **eye judgement** |
| shared 5-colour iron roof | #b5b7b6:.34 #8a5a44:.20 #9c3b32:.20 #3f6b4c:.16 #35629b:.10 | first pass silver 8/14; **[2]** silver 4/7, rusty 2/7 (eye); silver #d4d1d0 | supports the first-pass proposal (more silver) | **[2]** a second eye count agrees; silver measured once |
| ton-block-house and other wall looks | as current | **[2]** white #b2b0b0, dusky pink #5d4c4c | no change | fits the white and #e9c9c0 shares |

## What the photos cannot settle
- Ha'apai and outer islands: no photos. 'Eua evidence is mostly a 1991 slide set of food and farms.
- Shop and office looks: nothing new.
- Provenance: `provenance.csv` (30 rows).
