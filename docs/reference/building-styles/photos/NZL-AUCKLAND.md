# Photo colour check: Auckland (nzl-auckland 0.1.0), 26 Dec 2026

## What was fetched
- Wikimedia Commons only (`bin/wm.py`), no refusal. Two shared `cats` calls for all six New Zealand
  packs (`any/api/cats_05.json`, `cats_06.json`): "Houses in Auckland" 13 files; "Villas in Auckland",
  "Houses in Ponsonby", "Houses in Mount Eden/Remuera/Freemans Bay" have no files or do not exist.
- 6 generator calls (the limit): Houses in Auckland (13), Streets in Auckland (first 50 of 53),
  Houses in Onehunga (7), Houses in Devonport, New Zealand (4), Houses in New Zealand (first 50 of
  121; listing reused by the other five NZ folders, no new request), Corrugated iron buildings in
  New Zealand (11, none used here). 40 thumbnails (800 px).
- Mix (40): 13 villas and bungalows (Onehunga, Devonport, Remuera-type), 4 modern houses, 15 street
  views (Ponsonby, Grey Lynn, Parnell, Grafton, Te Atatu, Glen Innes, Mt Albert, Pinehill,
  Stonefields), 2 aerials of industrial estates, 6 with no measurable building (path, cycleway,
  building site, garden). Skipped in selection: a 1947 black-and-white state-housing photo.
- **20 samples from 15 of the 40 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheets `chk1.jpg`, `chk2.jpg`). Rule `bin/pickhex.py`;
  3 boxes rejected by the rule, 3 dropped by eye (roof box on sky, wall box on a window, a roof box
  on a fence). A first box set was largely off target and was redone after the check sheets.
- **Caution:** 9 of the 13 villa photos are one Flickr author's "Old House" series (Onehunga,
  Devonport), which is strongly processed (saturated, sky clipped to cyan); their walls read bluer
  than they are. Those samples are relative evidence only.

## By class (measured or counted)
- **Villas and bungalows (13 photos; walls counted by eye)**: white or cream 9 (white #c1bab1,
  cream in shade #837e65, pink-white #9e988b), pale blue-grey 3 (#5c7c95 shaded, processed), yellow
  1 (#f3d9a5), dark 0. Roofs: dark grey or charcoal 3 (#5e656d, #354152, tile #525d6b); white or
  galvanised 4 (#cad5e5, #e1eaf1, pale #95b0c4; Onehunga galv by eye); grey-green 2 (#95978d,
  sky-lit #80a1ac).
- **Post-war bungalows and state houses (street views, 4 photos)**: brick or cream walls; roofs
  red-brown tile #6c4b4b (Mt Albert), green corrugated #7f919e (Te Atatu), brown tile (Glen Innes,
  by eye).
- **Modern houses (4 photos)**: grey-blue cladding #6b7477 with roof #687584 (Pinehill); dark
  brick or clad terrace #36494e in shade (Stonefields); pink render and grey render (Remuera
  hillside, boxes in shade; eye only).
- **Industrial (2 aerials)**: roofs pale #c8d1d9, #c5cbcf.
- Apartments, shops and offices: no measurable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| villa (wall, national) | #f2efe6:.36 #e3dccb:.22 #cfd6da:.10 #9aa7a0:.10 #c9b38c:.08 #6b6e70:.07 #3d3f41:.07 | white or cream 9/13, pale blue-grey 3/13, yellow 1/13, dark 0/13 | #f2efe6:.36 #e3dccb:.22 #cfd6da:.16 #9aa7a0:.10 #c9b38c:.08 #6b6e70:.05 #3d3f41:.03 | shares **counted by eye**; blue samples from processed photos |
| villa (roof, Auckland) | #8a8a88:.24 #6e7271:.23 #cbcbc8:.14 #ecebe9:.14 #afa59d:.14 #4c5558:.11 | charcoal 3, white or galv 4, grey-green 2 of 9 villa roofs | #8a8a88:.21 #6e7271:.23 #cbcbc8:.14 #ecebe9:.14 #afa59d:.07 #4c5558:.11 #8a9c94:.10 | grey-green rests on **2 photos** (Devonport, Ponsonby) |
| weatherboard (roof, Auckland) | same six greys | red-brown tile on post-war bungalows | #8a8a88:.18 #6e7271:.23 #cbcbc8:.14 #ecebe9:.14 #afa59d:.14 #4c5558:.11 #6c4b4b:.06 | **one sampled photo** (Mt Albert); Glen Innes and Te Atatu by **eye only** |
| townhouse-dark, black-* looks | dark palettes | dark grey-blue and dark brick terraces | no change | 2 photos, fit |
| intl-steel-portal-shed, intl-tilt-slab-warehouse (roof) | #c4c7c7:.39 ... | #c8d1d9 #c5cbcf | no change | fits #c4c7c7 |
| brick-and-tile, plaster, apartments, shops, offices | as current | 0 to 1 photo each | no change | not settled |

## What the photos cannot settle
- The share of brick and plaster houses: Commons' Auckland house photos are heritage villas; post-war
  brick and 1990s plaster houses appear only far off in street views.
- Black and dark-clad houses: 2 modern photos; their share is not measurable here.
- Apartments, shops, offices, towers and farm buildings: no measurable photo.
- Absolute lightness: the villa series is processed and many street views are overcast.
- Provenance: `provenance.csv` (40 rows).
