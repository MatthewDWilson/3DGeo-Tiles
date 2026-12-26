# Photo colour check: Sudan (sdn-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 5 generator calls: Houses in Sudan (50 files), Streets in Khartoum (50), Buildings in Khartoum
  (50), Streets in Sudan (21), Villages in Sudan (14). The shared `cats` call showed "Houses in
  Khartoum" does not exist. 40 thumbnails (800 px) downloaded. Every request returned 200; no
  refusal, no STOP. Architect's drawings and the Abdel-Moneim Mustafa villa series were skipped.
- Mix: 17 houses (Atbara, Kassala, Dongola, Kerma, Al-Karafab, Nuba hills, Tuti Island, Toteil,
  Wadi Halfa, a colonial villa, an orange house, a nomad shelter, a farmer's straw house), 20
  Khartoum and Bahri streets and buildings, 3 other (Omdurman, Rofaa, Ageida). Unused: dark-shade
  walls (Kerma, Amarat, old centre, Tuti 003), the yellow-cast Ageida view, the sepia car photo,
  hospital entrance, the colonial villa (green-yellow cast), dash-cam and blurred bus views.
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv` (40).
- **13 readings from 12 of the 40 photos, all cell-grid only** (`cells.py`, linear-light cell means
  to sRGB, uniform cells checked on the sheet). No boxes. Lightness +-10%.

## By class (measured; all **cell-grid only**)
- **Brick (2 photos, both railway or colonial quarters)**: Atbara buff-brown #a68b74 #9e856f
  #a28771; Kassala sunlit #90725c #92725b (shade #6d4a30). Browner, less red than #a8603e.
  No close Khartoum red-brick photo.
- **Mud (jalous) houses (3 photos)**: Al-Karafab #c6a87f #c8a880 #bfa27b; Tuti Island in hard sun
  #e2bb8b #e6c18f #e9c592; Toteil reddish #9e6e51 #8b5d42 (part shade).
- **Nubian lime-washed houses (2 photos)**: weathered grey-white #9b907f #988c7b, #a59c91 #a79f98
  (diffuse light; the walls read darker than lime white).
- **Rendered town buildings (3 photos)**: cream #d5caa9 #d1c5a9 #cebe9f (sunlit); white house
  #a79f9d #a89f99 (hazy); brown two-storey shops #836041 #79583d.
- **Painted (2 photos)**: yellow-ochre shop #e4ac3f #e6b45a; orange house #e9843a (low sun).
- Visual only: blue-painted brick huts in Kassala; thatch and straw on Nuba, Toteil and farm huts;
  grey and blue glass towers in Khartoum.
- No warehouse, workshop, rakuba or flats-with-brick-infill photograph usable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sdn brick looks (hosh house, hosh row, room row, zinc house, bare-brick flats, warehouse, workshop, farm brick house) (wall) | #a8603e:.40 #b87450:.30 #94502f:.20 #c48a62:.10 | buff-brown #a68b74 #9e856f; #90725c #92725b | #a8603e:.25 #b87450:.20 #a08670:.20 #8f705a:.15 #94502f:.10 #c48a62:.10 | 2 photos browner; both railway or colonial brick, Khartoum not seen; **cell-grid only** |
| sdn-jalous-house, sdn-mud-row-house, sdn-farm-jalous-house, sdn-tukul, sdn-farm-tukul, sdn-farm-store (wall) | #b89a70:.40 #a88860:.30 #c9ac82:.20 #9a7a56:.10 | #c6a87f #c8a880; #e6c18f; #9e6e51 | #b89a70:.30 #c9ac82:.30 #a88860:.20 #dcb888:.10 #9a7a56:.10 | 2 of 3 lighter; 3 photos, **cell-grid only** |
| sdn-family-flats, sdn-commercial-block, sdn-shop-flats-above (wall) | #ece4d0:.40 #e6d8b0:.30 ... | cream #d5caa9 #d1c5a9 | move .10 from #ece4d0 to #d4c8a8 | **single photo**, **cell-grid only**; about 10% darker than #ece4d0 |
| sdn-souq-shop-row (wall) | #ece4d0 #e6d8b0 #b9cfe0 #c9d8c0 #d9c8a0 | yellow-ochre paint #e4ac3f; orange house | add #e0ac50:.05 (from #ece4d0) | **single photo** for the shop; orange house is residential |
| sdn-nubian-house (wall) | #e8dcc0:.40 #f2efe6:.30 #c9ac82:.20 #b9cfe0:.10 | grey-white #9b907f #a59c91 | no change | 2 photos in diffuse light; whitewash reads dark, not a hue change |
| all other looks | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Khartoum's red-brick courtyard houses and brick-infill flats (large shares): no close sunlit
  photograph; the brick shift rests on Atbara and Kassala.
- Flat-roof and zinc-roof colours: roofs not seen from above.
- Darfur, Kordofan and the south-east beyond one Nuba hill village.
- Every number is a cell-grid reading; the Tuti mud reading is in hard sun and may read light.
