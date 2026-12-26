# Photo colour check: Malaysia (mys-country 0.2.0), second attempt (25 Dec 2026, from 22:02 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Malaysia (44 files), Terraced
  houses in Malaysia (0), Shophouses in Malaysia (27), Terrace houses in Malaysia (0), Apartment
  buildings in Kuala Lumpur (10), Streets in Kuala Lumpur (50). 40 thumbnails (800 px). No
  refusal, no STOP. **Both terrace-house category names were empty**, so the commonest housing
  type has no dedicated photos.
- **17 samples from 14 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, check sheets `sheets/chk1.jpg`, `chk2.jpg`). Rule as for Argentina
  (`bin/pickhex.py`); 5 boxes rejected by the rule, 1 dropped by eye (box on sky).
- Not sampled: a woven-bamboo wall close-up, a rice field, a night street, a sign in front of
  trees, a raft and longhouse scene (Kapit), dark or backlit houses (CLHS, Kluang, Kuala Lah),
  glass and curtain-wall towers (The Pearl, Casa Green, 1-48D), traffic scenes.
- Mix (40): 17 houses (kampung timber, Malay and Chinese heritage, village block houses, a
  colonial bungalow), 10 shophouse streets, 3 apartment views, 10 Kuala Lumpur streets.
  Much of it overcast. Lightness +-10%.

## By class (measured)
- **Shophouses (5 photos)**: cream #e2e5cc (Malacca), #b1aaa0 (Kuala Terengganu); pink-salmon
  #ba8368 (Kuala Pilah), salmon #9c8172 (Kuala Lumpur); yellow-cream #a79167 (Ampang, part
  shade). Seen as well: many colours side by side in Seremban (blue, green, yellow, red).
- **Low-cost and medium-cost flats (2 photos, overcast)**: beige-peach #90816d (Taman Miharja),
  cream-peach #8a837b (Jalan Enggang); white blocks beside them (visual).
- **Rendered houses (3 photos)**: colonial bungalow white #b7b2ab (overcast); village house
  weathered grey-beige render #b0a87a; old house pale grey painted boards #a3abae.
- **Timber houses (2 photos)**: weathered grey boards #959592 (Sabah); white-painted timber with
  blue trim (Rumah Dari Melaka, visual); dark brown stained timber (Malay heritage houses, visual).
- **Roofs (6 photos)**: dark brown tile #4a3a37 (bungalow); weathered clay tile #8a6947
  (Malacca shophouses); red-brown metal #785e5e (Sabah); blue metal #4e5e80 (Selangor village);
  red metal, sky-lit #b08ba1 (Malay house); rusty corrugated iron, sky-lit #bab0b6 (Temoh).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mys-rumah-kedai-lama (wall) | #f2efe6:.30 #efe4c4:.18 #ead9a0:.12 #c9dbe6:.10 #cfe0c0:.10 #e6c3bd:.10 #d5cfc2:.10 | cream, pink-salmon #ba8368, salmon #9c8172, yellow-cream | #f2efe6:.20 #efe4c4:.18 #ead9a0:.12 #c9dbe6:.10 #cfe0c0:.10 #e6c3bd:.10 #d49a80:.10 #d5cfc2:.10 | 5 photos; 2 show a strong salmon missing from the palette |
| mys-rumah-kedai-lama (roof) | #a5502f:.40 #8c4a30 ... | weathered clay #8a6947; brown-orange (Red footed, visual) | move .20 of #a5502f to #8a6a4a | **single measured photo**, one more seen |
| mys-flat-kos-rendah, mys-pangsapuri (wall) | #f2efe6 / #efe4c4 lead; peach #e8a070 .10 or #e8c4a0 .12 | beige-peach #90816d #8a837b; white beside | flat-kos-rendah: move .08 from #f2efe6 to #d8c0a8; pangsapuri: #e8c4a0 .12 -> .20 (from #f2efe6) | 2 photos, overcast; beige-peach is the main colour |
| mys-rumah-kampung-kayu, mys-rumah-papan (wall) | browns #6b4a32 #8a6a4a, pale paints | weathered grey #959592, pale grey paint #a3abae, white paint (visual) | add #9a9a94:.15 (take .08 from #6b4a32, .07 from #8a6a4a) | 3 photos; unpainted timber greys with age |
| mys-banglo-setingkat, -dua-tingkat, mys-teres-* (roof) | #8c3a2e:.30 #6b4a3a:.22 #4a4b4d:.20 ... | dark brown tile #4a3a37 | no change | **single photo**; within #6b4a3a / #4a4b4d |
| mys-rumah-kampung-batu (roof) | #2f5d8a:.2 ... | blue metal #4e5e80; red-brown metal #785e5e | no change | 2 photos, both colours in the palette |
| mys-teres-kos-rendah, rendered houses (wall) | greys and pale tints | weathered grey-beige #b0a87a | no change | **single photo** |
| mys-banglo-*, mys-teres-*, offices, towers, industry, farm | as current | no terrace or modern bungalow photo measured | no change | not covered |

## What the photos cannot settle
- Terrace houses (the commonest dwelling): both category names were empty; none measured.
- Condominium towers and offices: glass or overcast; no box passed.
- Sabah and Sarawak: 3 photos; East Malaysian timber and longhouse colours stay as written.
- Absolute lightness: most photos are overcast; use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
