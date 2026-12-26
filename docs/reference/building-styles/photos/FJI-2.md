# Photo colour check: Fiji (fji-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../fji/`): 40 photos from Buildings in Fiji, Streets in Suva, Buildings in
  Suva, Levuka, Lautoka, Villages in Fiji; 19 readings from 17 photos (16 of them one informal
  settlement near Suva, one CC0 phone set).
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in shared
  `categoryinfo` calls for all thirteen second-pass areas (`../any/api/cats_09.json` to
  `cats_12.json`); 5 generator calls: Suva (50 listed), Nadi (50), Sigatoka (50), Ovalau (31),
  Savusavu (19). No first-pass category reused; titles and sha1 checked against
  `../fji/provenance.csv`. 40 thumbnails (800 px). Every request returned 200; no refusal, no STOP.
- Mix (40): 16 Nadi town-centre streets and 2 Nadi house gardens, 13 Sigatoka streets and 6
  Sigatoka drone views (town centre and hillside houses), 4 Savusavu (harbour, rocks; unusable),
  1 Savusavu meeting room (interior, unused), 1 Lovoni village (Ovalau, small scan). Suva listing
  was museum, guard and postcard files; none taken.
- **Caution:** the 2019 Sigatoka drone set is strongly HDR-processed (saturated reds and blues).
  Nadi 2014 set is wide-angle and partly backlit. Lightness +-10%.
- **10 readings from 4 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`). 7 boxes dropped on inspection (shade, sky, a plinth in shade). Sheets
  `sheets/g0..g36.jpg`.
- **Combined: 80 photos, 29 readings from 21 photos.**

## By class (measured; [2] = added by the second pass)
- **Roofs, town and hillside houses** [2] (Sigatoka drone views, **eye count** on about 28 roofs):
  silver or grey iron 18, red or maroon 5, blue 2, turquoise 2, green 1, faded tan 1. Measured
  grey #859098 #99a5ab, red #863748 #882536, blue #477faf, faded tan #af9a7d, faded pink
  #b4a9ad (one HDR photo, **single photo**). First pass: about 6 in 10 silver on one Suva aerial
  (eye), rust roof #736466.
- **House walls** [2]: cream block house in Nadi #847f5a (overcast, reads dark; cream by eye) with
  a maroon plinth (eye); Lovoni village white wall #eff0ef (clipped scan), roofs red-maroon 2 and
  silver 4 by eye. First pass: settlement iron 8 of 14 weathered, blue 3, yellow 1.
- **Town shops** [2] (eye count on 15 Nadi and Sigatoka street views): white or cream 9, blue or
  turquoise 4, red 2. Measured blue upper floor #5587be (Nadi). First pass: cream #e7e0d3
  #e3dcd2; strong colours on 4 of 18 Suva and Lautoka streets (eye).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| block, timber, duplex, flats and shop looks sharing the 5-colour roof | #b5b7b6:.32 #9c3b32:.22 #3f6b4c:.18 #35629b:.10 #8a5a44:.18 | first pass ~6/10 silver (eye); **[2]** silver 18 of 28, red 5, blue 2, turquoise 2, green 1; blue #477faf | #b5b7b6:.42 #9c3b32:.18 #3f6b4c:.08 #4a7fae:.08 #6fa8b8:.08 #8a5a44:.10 #ae9c84:.06 | **[2]** a second town agrees with the first-pass Suva count: silver dominant, green and rust smaller; shares by **eye count**; blue and tan hexes from **one HDR photo** |
| fji-town-shop-with-awning, fji-single-storey-shop (wall) | #f2ead6:.30 #f4f1e8:.20 #c9dbe6:.15 #f0dd9a:.15 #cfe0c4:.10 #e9c9c0:.10 | first pass cream measured, strong colours 4/18 (eye); **[2]** 4/15 blue or turquoise, 2/15 red; blue #5587be | #f2ead6:.28 #f4f1e8:.18 #c9dbe6:.10 #f0dd9a:.10 #cfe0c4:.08 #e9c9c0:.08 #4f86b8:.12 #c8503c:.06 | **[2]** same share in Nadi and Sigatoka as in Suva and Lautoka, so the first-pass proposal now rests on 4 towns; shares **eye count**, blue hex from **a single photo** |
| fji-concrete-block-house, fji-farm-block-house (wall) | #f2ead6:.25 #f4f1e8:.20 ... #d8d2bf:.08 | **[2]** one cream block house (overcast) | no change | **single photo**; fits |
| fji-corrugated-iron-house (wall and roof) | as 0.3.0 | no new iron-walled house | no change | first-pass evidence stands |
| apartments, public rental, offices, industrial, farm | as current | nothing measured | no change | not covered |

## What the photos cannot settle
- Formal suburbs and Indo-Fijian cane-belt houses close up: the Nadi and Sigatoka files are town
  centres; houses are seen only from the air or behind gardens.
- Village houses outside Suva: one small Lovoni scan.
- Roof shares: eye counts on HDR drone views; hexes from one processed photo.
- Absolute lightness and saturation: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
