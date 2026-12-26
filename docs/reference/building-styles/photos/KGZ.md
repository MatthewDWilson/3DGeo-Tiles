# Photo colour check: Kyrgyzstan (kgz-country 0.2.0), second attempt (26 Dec 2026, from 05:35 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`twn/api/cats_00.json`; "Houses in Bishkek" and "Apartment buildings in Bishkek" do not
  exist). 5 generator calls: Houses in Kyrgyzstan (6 files), Villages in Kyrgyzstan (41), Streets
  in Bishkek (25), Buildings in Bishkek (63), Streets in Osh (10). 40 thumbnails (800 px). No
  refusal, no STOP.
- **10 accepted samples from 9 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Boxes placed with the
  cell grid on 15 photos; 6 rejected by the rule, 3 dropped on inspection: the orange side of a
  tower in a photo with strong colour saturation (Hochhaeuser, kept only for its sunlit cream
  face), a box on ground-floor windows, a box on a roof line.
- Not sampled: the "Villages" category is mostly road-entry views with name signs (13 photos:
  Dmitrievka, Krasnaya Rechka, Tong, Saruu, Orgochor, Chelpek, Kurmontu, Ananevo, Semenovka,
  Bosteri, Novopokrovka, Prokhladnoe, Temen-Suu) with houses only far off; road junctions in
  Bishkek (6); an office interior; two aerials; a heating pipe; a dusk view.
- Mix (40): 10 village and house photos, 17 village-sign views, 10 Bishkek, 3 Osh.

## By class (measured)
- **Village houses (2 photos, 3 samples)**: Jalal-Abad house pale blue-white #aebdbd
  (overcast) with a blue gate #528f9d; Alai dry-stone house #6f685a. By eye on 6 village
  photos with houses (Sary-Tash 2, Sarytash, At-Bashy, Jalal-Abad 2): walls white or pale blue
  in all; roofs grey sheet in most, with blue (3 houses) and red or maroon (3 houses) at
  Sary-Tash and Sarytash; window frames and gates often blue.
- **Bishkek old centre (4 photos, 4 samples)**: Stalin-era grey-beige stucco #757470
  (overcast); neoclassical cream #938c7a (overcast); pink-beige tuff cladding #b4a397;
  buff brick crenellated building #91816c (overcast).
- **Bishkek blocks (2 photos, 2 samples)**: Soviet tower cream-pink #eedfca (sunlit);
  new block painted blue #5a697c (shaded side). By eye: new blocks blue, purple-grey and
  white in one photo; panel blocks white-grey in one aerial (176).
- **Osh (1 photo, 1 sample)**: old building painted red #b95943.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| kgz-whitewashed-clay-house, kgz-two-family-house, kgz-farm-household (roof) | #9a9a94:.50 #84847e:.30 #b0aea6:.20 | grey most; blue and red-maroon on 6 of about 20 visible roofs | #9a9a94:.40 #84847e:.25 #b0aea6:.15 #3f5f8a:.12 #8a3a3a:.08 | coloured sheet roofs in villages; **eye judgement only**, 3 photos, houses far off |
| kgz-whitewashed-clay-house, kgz-two-family-house (wall) | #f2efe6:.50 #e8e4d8:.30 #dfe6ea:.10 #e8dcc0:.10 | pale blue-white #aebdbd; blue paint by eye | #f2efe6:.45 #e8e4d8:.25 #d8e4e8:.20 #e8dcc0:.10 | blue-white wash; **single measured photo** plus eye on a second |
| kgz-stalin-era-block, kgz-two-storey-flats (wall) | #f0e0a8:.30 #f1ead8:.30 #e0b8a8:.10 #c8d0b8:.10 #d8d4cc:.10 #e8c8a0:.10 | grey-beige stucco #757470, cream #938c7a (both overcast), tuff #b4a397 | #f0e0a8:.20 #f1ead8:.25 #d0c4b0:.20 #c8a898:.10 #e0b8a8:.10 #d8d4cc:.15 | centre reads grey-beige and pink tuff, less yellow; **3 photos**, two in dull light |
| kgz-new-brick-faced-block, kgz-new-residential-tower (wall) | #b86a48:.31 #c88a5a:.23 ... | painted blue #5a697c; buff brick #91816c | add #5a6a8a:.10 (from #e8dcc0) | blue-painted new blocks; **single photo** |
| kgz-panel-five-storey-block (wall) | #c8c4ba:.33 ... | white-grey by eye; cream-pink #eedfca | no change | consistent |
| kgz-house-with-shop, kgz-shop (wall) | render or metal | red paint #b95943 (Osh) | add #b95943:.10 to kgz-house-with-shop | **single photo** |
| kgz-shepherds-winter-station (wall) | adobe #c8b08a ... | dry-stone #6f685a | no colour change; a stone material would be a schema question | **single photo**; outside a colour fix |
| other looks | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Village houses close up: the Villages category gave road signs, not houses. Roof colours
  rest on distant views.
- New brick-faced towers (the biggest tower look, weight .50): none sampled in Bishkek.
- Several photos are overcast; the old-centre greys may be lighter in sun.
- Provenance: `provenance.csv` (40 rows).
