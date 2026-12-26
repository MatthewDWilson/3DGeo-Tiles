# Photo colour check: Papua New Guinea (png-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../png/`): 40 photos from Port Moresby, Lae, Madang, Goroka, Stilt houses in
  Papua New Guinea, Villages in Papua New Guinea; 5 readings from 4 photos.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls:
  Buildings in Papua New Guinea (50 listed), Mount Hagen (26), Rabaul (50), Wewak (12), Arawa
  (14). No first-pass category reused; titles and sha1 checked against `../png/provenance.csv`.
  34 thumbnails (800 px): the pool of usable colour photos ran out before 40. Every request
  returned 200; no refusal, no STOP.
- **Wrong place, skipped:** the four "Korowai Treehouse" files in Buildings in Papua New Guinea
  show the Korowai of Indonesian Papua, not PNG. Most listings were 1880s engravings, war photos,
  butterflies and festival portraits.
- Mix (34): 2 lodges in bush-material style (Kumul Lodge, Enga; Kwatu Lodge, Western Province),
  2 Sepik haus tambaran, 1 highlands hut (distant), Koki stilt houses (2004 scan), 2 Buin scans
  of 1978 (strong cast, unused), Waigani and Mendi offices, the Pineapple Building, Rabaul from
  the observatory (too distant), and 17 people, market or landscape photos with no usable wall.
- **3 box readings from 2 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`) and 1 **cell-grid reading only** (Koki). 7 boxes rejected (sky, overexposed
  white, a dark overcast thatch). Sheets `sheets/g0..g24.jpg`. Lightness +-10%.
- **Combined: 74 photos, 9 readings from 7 photos.**

## By class (measured; [2] = added by the second pass)
- **Bush-material walls** [2]: weathered vertical boards #897c6f (Kumul, highlands) and #807363
  (Kwatu, lowland stilt house); woven panel #705c4b (Kumul, part shade). First pass: weathered
  grey timber #766e66 (Kokoda Track). Four readings in three places, all grey-brown; none golden.
- **Stilt houses, Koki** [2]: walls weathered grey about #a3a4a5 (**cell-grid only**); roofs bare
  silver iron by eye. First pass: Hanuabada white, pale grey and pale blue walls under silver
  roofs (eye).
- **Thatch** [2]: Sepik haus tambaran thatch reads near black under overcast (dropped); first
  pass sunlit sago thatch #a39693 #a88a90 #9a9294 (cells only).
- **Offices** [2]: Mendi and Waigani offices white render by eye (boxes clipped).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| png-bush-material-house, png-village-bush-house (wall) | #b89b6a:.45 #9c8256:.35 #8a6b4a:.20 | first pass #766e66; **[2]** #897c6f #807363 #705c4b | #b89b6a:.25 #9c8256:.25 #8a6b4a:.15 #857869:.25 #766e66:.10 | **[2]** three more readings, all grey-brown weathered timber; the first-pass proposal (+.20 grey) now rests on 3 photos in 3 provinces; the two lodges are tourist buildings in local style |
| png-highlands-house, png-highlands-village-house (wall) | #9c8256:.50 #b89b6a:.30 #77694f:.20 | **[2]** Kumul (Enga) woven #705c4b, boards #897c6f | #9c8256:.35 #b89b6a:.15 #77694f:.20 #857869:.30 | **single photo** (one highlands lodge) |
| png-village-iron-roof-house (wall) | #8a6b4a:.35 #7a736b:.05 #b89b6a:.25 #c9dbe6:.20 #c5d6bd:.15 | first pass #766e66; **[2]** Kwatu #807363 | #8a6b4a:.25 #7a736b:.15 #b89b6a:.25 #c9dbe6:.20 #c5d6bd:.15 | **[2]** a second photo of grey timber under iron; 2 photos |
| png-low-set / high-set / duplex looks (wall) | #efe8d2:.28 #c5d6bd:.18 #c9dbe6:.16 #f4f1e8:.16 #d8cdb0:.12 #b9c4b0:.10 | white, pale grey, pale blue (first pass, eye); **[2]** Koki grey #a3a4a5 (**cells**) | no change | palette fits; no house measured close up |
| thatch roofs, iron roofs, trade stores, offices | as current | nothing new measurable | no change | not settled |

## What the photos cannot settle
- Ordinary high-set and low-set town houses: still no close photograph in either pass; Commons
  has no houses category for PNG.
- Thatch: the only new thatch photo is overcast and dark.
- Roof shares: by eye only (first pass).
- Provenance: `provenance.csv` (34 rows).
