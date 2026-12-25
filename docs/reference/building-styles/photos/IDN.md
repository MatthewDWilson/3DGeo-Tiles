# Photo colour check: Indonesia (idn-country 0.2.0), second attempt (25 Dec 19:00 UTC)

## What was fetched
- 6 generator calls: Houses in Indonesia, Houses in Jakarta (2 files), Residential buildings in
  Indonesia (1 file), Shophouses in Indonesia (mostly colonial archive scans), Streets in
  Indonesia, Streets in Jakarta (mostly Tropenmuseum archive). Country-level categories are thin.
  37 thumbnails (800 px) downloaded (`provenance.csv`). No refusal.
- Usable for colour: about 18. Dropped: land-for-sale shots, empty roads, fog, sun flare (Medan),
  motorbike traffic with no facades, distant views, interior.
- Mix: 13 houses (Java 7, Sumatra 3, Kalimantan 1, Flores 1, Bali 1), 4 shophouse streets
  (Padang 2, Bangka, Jakarta), several kampung lanes. No apartment, office or industrial photo.
- Sheets: `sheets/g0.jpg`, `g12.jpg`, `g24.jpg`; boxes `sheets/c1.jpg`; specs `sheets/spec.txt`,
  `spec2.txt` (28 boxes, 16 kept). Strong tropical sun: tile roofs read pale where sunlit and the
  box mean includes dark tile gaps (luminance spread 0.3-0.4); use roof values as hue evidence.

## By class (measured)
- **Houses, rendered (Java, Sumatra)**: white 4 (#d9e0e1 sunlit), cream 2 (#ebe9ce, #aea48a in
  shade), pink base and cream on a Minang house 1, bare red brick under rebuild 1.
- **Tile roofs (Java, 7 photos)**: unglazed terracotta, sunlit and pale: #d0855e (orange, clean
  sample), #b88364 (brown, Bogor villa), #cab9a9 and #d3c3ab (Madura and West Java, including
  sheen and mortar), #cfbeb6 (new tile). Estate houses with maroon metal or glazed tile #775f5a
  (evening light). No dark grey concrete tile seen.
- **Metal roofs (3)**: galvanised and rusting zinc #acadb5 (Flores), rust-brown patches on estate
  extensions #b6a29a; dark grey-brown metal on a Minang gonjong roof.
- **Timber (2)**: Flores stilt houses weathered grey timber #504d4f with blue-painted plank walls
  #58658e; Banjar house ironwood shingle roof #877e6f.
- **Shophouses (4)**: cream render #aea48a with red-brown plinth #795b56 (Padang); weathered white
  and grey colonial ruko (Padang, Sungailiat); dark red metal roofs (not measurable, sky glare).
- Apartments, offices, industrial, farm sheds: no usable photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| idn-rumah-tembok-genteng, idn-rumah-desa-genteng, idn-ruko-lama (roof) | #a5502f:.4 #8c4a30:.25 #b5603a:.15 #6b4a3a:.2 | unglazed Java tile orange to pale salmon in sun; old tile brown | #b5603a:.3 #c8805a:.25 #a5502f:.2 #8c5a44:.15 #6b4a3a:.1 | sunlit tile reads lighter and more orange than #a5502f |
| idn-perumahan-tipe-36, idn-rumah-deret-dua-lantai (roof) | #8c3a2e:.3 #6b4a3a:.22 #4a4b4d:.2 #2f5d8a:.12 #3d6b4a:.08 #a5502f:.08 | estate roofs maroon and orange-red; no blue or green seen | #8c3a2e:.3 #6b4a3a:.2 #a5502f:.2 #4a4b4d:.15 #2f5d8a:.08 #3d6b4a:.07 | orange tile common on estates too (Perumahan sheet) |
| idn-rumah-tembok-seng, idn-rumah-kayu-panggung, idn-rumah-desa-kayu (roof) | #b5b8b8:.3 #8c2f2a:.2 #7a5a44:.17 #2f5d8a:.13 #3d6b4a:.1 #c9cbc8:.1 | galvanised zinc with rust; no painted blue or green sheet seen | #b5b8b8:.35 #8a6a58:.25 #8c2f2a:.15 #c9cbc8:.1 #2f5d8a:.08 #3d6b4a:.07 | rust-streaked zinc is the common look |
| idn-rumah-kayu-panggung (wall) | #6b4a32:.35 #8a6a4a:.25 #4a3526:.15 #a8a59c:.1 #5f7f8f:.08 #6f8a5f:.07 | weathered grey timber #504d4f; blue planks #58658e | #6b4a32:.25 #8a6a4a:.2 #5a5650:.2 #4a3526:.1 #5f6f9a:.15 #6f8a5f:.1 | weathered timber greys; painted blue planks |
| idn-rumah-tembok-genteng, -seng, perumahan (wall) | #f2efe6:.34 #efe4c4:.2 #ead9a0:.12 #cfe0c0:.1 #c9dbe6:.08 #e8c4a0:.08 #d5cfc2:.08 | white and cream dominate | no change | photos agree |
| idn-ruko-lama, idn-ruko (wall) | white, cream, yellow, light colours | cream and weathered white; red-brown plinth | ruko-lama: add #c9c2b0:.1 (from #f2efe6) | old ruko weather grey |
| apartments, offices, industrial, farm, minimalis looks | as current | 0 photos | no change | not settled |

## What the photos cannot settle
- Apartments (rusun, kos), offices, malls, factories and farm sheds: no photos at all.
- Jakarta and Surabaya streetscapes: the Jakarta categories hold mostly colonial archive scans.
- Roof lightness: sun, sheen and tile gaps make roof box means unreliable for lightness.
- Painted metal roof shares (blue, green) cannot be judged from 3 metal-roof photos.
