# Photo colour check: Côte d'Ivoire (civ-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../civ/`): 40 photos from Houses in Ivory Coast, Streets in Abidjan, Buildings in
  Abidjan, Villages in Ivory Coast; 13 readings from 12 photos; nothing usable for houses or roofs.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`, for all nine thin countries) and 5 generator calls:
  Buildings in Ivory Coast (50), Buildings in Bouaké (50), Korhogo (50), Buildings in Grand-Bassam
  (50), Buildings in Yamoussoukro (7). No first-pass category or file reused (titles and sha1
  checked against `../civ/provenance.csv`). 40 thumbnails (800 px). Every request returned 200; no
  refusal, no STOP. Skipped: 1900s postcards and 1991 scans, Korhogo cloth, statues, plants, people.
- Mix (40): 9 village and earth houses (Danané, Assuetia, Kofakoi, Gbogolo area, two thatch
  shelters), 12 Bouaké town buildings (shops, market, offices, clinic, murals), 7 Grand-Bassam
  colonial and town houses, 6 Korhogo (mostly roads, statues and fields), 3 Abidjan suburb
  phone photos (unused: dusk, an interior), 3 others (San Pédro street, lagoon stilt houses).
- **19 readings from 15 photos**: 12 box samples (`sheets/spec.txt`, rule `bin/pickhex.py`, then
  checked by eye: 13 boxes on shade, sky or windows dropped) and 7 **cell-grid readings only**
  (`bin/cells.py`). Kept: `sheets/accepted.txt`. Sheets `sheets/g0..g36.jpg`. Lightness +-10%.
- **Combined: 80 photos, 32 readings from 27 photos.**

## By class (measured; [2] = added by the second pass)
- **Earth (banco) houses** [2]: sunlit earth render #b37656 (Danané, box); Abron earth-brick house
  beige #ab9175 (box, overcast); Kofakoi banco #675743 (box, part shade); wet village wall #583417
  (box, overcast). First pass: #7a4623 (saturated photo).
- **Thatch** [2]: bleached grass thatch #d0cbbf (sunlit shelter, box); brown thatch #986948
  (village house, overcast, box). Two photos, one sample each.
- **Sheet roofs** [2]: dark weathered sheet #7b716f (Assuetia, box); weathered grey-brown #a0907d
  (Bouaké shop-house, **cell-grid only**); rust visible by eye on Kofakoi and first-pass village.
- **Rendered houses and shops** [2]: village lime wash #acad9c (overcast); market cream #bebfa8;
  shop-house white #cdc2b5 (**cells**); school ochre-beige #b29079 (Boundiali, **cells**); Bouaké
  commercial block tan #bda47e (**cells**); Grand-Bassam yellow-ochre #cc936a (box) and #c49a66
  (**cells**), salmon #b49482 (**cells**); Korhogo maroon paint #663a44 (box, **single photo**).
  First pass: cream or white on most Abidjan blocks; orange #d8a86c (**cells**).
- **Face brick** [2]: new Bouaké market shops in red face brick #7c4137 (box, 36/36 uniform);
  a second Bouaké shop and a campus building the same by eye (shade, not measured).
- **Shop roof** [2]: red painted sheet, sky-lit #9e7d86 (box).
- No measurable cour commune, villa, logement en bande, warehouse or northern round hut.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| civ-banco-house-tole, civ-thatched-earth-house, civ-northern-round-hut, civ-kitchen-hut, civ-northern-granary (wall) | #b0764e:.40 #a0683f:.30 #c48a5e:.20 #8a5a3a:.10 (banco-house-tole adds #e8d8b0:.17) | **[2]** #b37656 sun; #ab9175 plastered earth; #675743 #583417 shade or wet; first pass #7a4623 | earth part: #b0764e:.35 #a0683f:.25 #c48a5e:.20 #8a5a3a:.10 #a88e72:.10 | #b37656 confirms the main tone; the beige plastered-earth share rests on **a single photo** |
| all thatch roofs (civ-thatched-earth-house, -northern-round-hut, -plantation-shelter, -northern-granary, thatch part of -kitchen-hut, -maquis) | #9a8660:.60 #7d6c4c:.40 | **[2]** bleached #d0cbbf; brown #986948 | #9a8660:.45 #7d6c4c:.30 #c4bcac:.15 #966c4a:.10 | as for Malawi 0.3.0 (pale weathered share); **two photos, one sample each** |
| sheet roofs (corrugated_metal on house, shop and farm looks) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | **[2]** #7b716f; #a0907d (**cells**); rust by eye on 2 roofs | #b9bdc1:.25 #8f969c:.25 #8a5a42:.25 #6b4a3a:.10 #8e827a:.15 | both readings are weathered grey-brown, between the grey and rust tones; 2 photos |
| civ-block-house-tole, civ-shop-row, civ-shop-house-row, civ-owner-immeuble, civ-flats-over-shops, civ-shop-with-floor, civ-frame-midrise (wall) | #ebe4d0:.30 #e8d8b0:.30 #f0ece0:.20 #dcc8a0:.10 #e6b8a8:.10 (shop-row and cour looks add #a8a498) | creams and whites (both passes); **[2]** ochre-beige #b29079, tan #bda47e; first pass orange #d8a86c and ochre on 3 of ~12 blocks | #ebe4d0:.25 #e8d8b0:.25 #f0ece0:.20 #dcc8a0:.08 #e6b8a8:.07 #d8a060:.07 #c09a70:.08 (scale the render part in looks with #a8a498) | ochre and tan renders in 3 towns; replaces the first-pass +.07 orange alone; 3 of 4 readings are **cell-grid only** |
| civ-colonial-trading-house (wall) | #ebe4d0:.40 #e8d8b0:.30 #d9c8a0:.20 #c9b89a:.10 | **[2]** Grand-Bassam yellow-ochre #cc936a #c49a66, salmon #b49482 | #ebe4d0:.25 #e8d8b0:.20 #d9c8a0:.15 #c9b89a:.10 #cc9a68:.20 #c0a08c:.10 | 3 photos of one heritage town; 2 of 3 readings **cell-grid only** |
| civ-cour-commune, civ-cour-commune-row, civ-private-band-house (wall) | render with #a8a498:.23 | lime wash #acad9c (village, overcast) | no change | fits #a8a498 / #f0ece0 under overcast |
| new shops and public buildings in face brick | no face-brick look (only #b86a48 in civ-tiled-immeuble) | **[2]** red face brick #7c4137 | no change; note for the pack owner | **single measured photo**; may justify a brick share on civ-shop-row later |
| civ-plateau-concrete-tower, civ-tiled-immeuble, all other looks | as current | nothing new | no change | not settled |

## What the photos cannot settle
- Ordinary town housing (cour commune, logement en bande, villa): still no photograph; Commons has
  no "Houses in Abidjan" category and the national houses category is empty.
- The north (round huts, granaries): Korhogo files are roads, statues and fields.
- Thatch and sheet roofs: 2 photos each; roof shares are pointers, not measurements.
- Grand-Bassam colours are a heritage town's paint, not a national share.
- Provenance: `provenance.csv` (40 rows).
