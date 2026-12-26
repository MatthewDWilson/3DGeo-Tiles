# Photo colour check: Samoa (wsm-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../wsm/`): 40 photos from Apia, Buildings in Samoa, Villages in Samoa, Buildings
  in Apia, Upolu, Savai'i; 13 readings from 10 photos plus eye counts of roofs.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls:
  Architecture of Samoa, Salelologa, Manono, Falealupo, Roads in Samoa. Titles and sha1 checked
  against `../wsm/provenance.csv`. The pool was small: **23 thumbnails** (800 px), all new.
  Every request returned 200; no refusal, no STOP.
- Mix (23): 9 Falealupo (a thatched faleo'o home, a beach fale, the cyclone-ruined church, the new
  church, the main road, a canopy tower), 5 Salelologa (roads with shops, the market hall, the
  wharf and terminal), 4 Manono (a thatched fale with an iron cap, coconuts, a boat, an aerial),
  3 churches and village people (Architecture of Samoa), 1 1970s Apia street slide, 1 lined road.
- **5 box readings from 5 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 8 boxes dropped (stripes on iron, sky, an underexposed white church that reads
  blue-grey, an underexposed terminal whose clouds read #afc2d3). Sheets `sheets/g0`, `g12`.
  Lightness +-10%.
- **Caution:** two second-pass photos are underexposed (white clouds read grey-blue), so their
  walls were dropped; eye judgements from the sheets look brighter than the pixels.
- **Combined: 63 photos, 18 readings from 15 photos.**

## By class (measured; [2] = added by the second pass)
- **Thatch** [2]: Falealupo faleo'o, weathered grey #6d6a6c (overcast); Manono fale, grey-mauve
  #9a949f. Both fales also carry a strip of corrugated iron along the ridge (rusty red and silver
  by eye; boxes rejected). First pass: no thatch measured; roofs counted were all iron.
- **Painted walls** [2]: Falealupo house next to the church, cream #ccbdab; a village church,
  cream #b4ad96 (soft light). Cream with dark-green trim on the church; white with blue trim on
  another church (underexposed).
- **Iron roofs** [2]: one church roof pale blue #9fb7d2 (half the sub-cells uniform). First pass
  eye count: blue 5, red 4, teal-green 3, silver 3, rust 2.

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| wsm-open-fale, small open fale (roof, thatch option) | iron colours only (#9c3b32 #a8605a #b5b7b6 #3f6b4c #3f736a #35629b #8a5a44) | **[2]** grey thatch #6d6a6c #9a949f on 2 village fales | add a thatch palette for the thatch option: #6d6a6c:.40 #9a949f:.35 #8f7a55:.25 | **[2]** first thatch readings for Samoa; 2 photos (Falealupo, Manono); the brown #8f7a55 is borrowed from the shared thatch base, **eye judgement** |
| wsm-open-fale (roof, iron) | #9c3b32:.15 #a8605a:.15 #b5b7b6:.25 #3f6b4c:.10 #3f736a:.10 #35629b:.15 #8a5a44:.10 | first pass eye counts; **[2]** pale blue #9fb7d2 | #9c3b32:.15 #a8605a:.15 #b5b7b6:.22 #3f6b4c:.10 #3f736a:.10 #35629b:.10 #8a5a44:.10 #9fb7d2:.08 | **[2]** the first pass proposed pale blue #84aab8; 0.3.0 did not add it; this pass measures one (a church roof); **single photo** |
| wsm-timber-house-on-piles, wsm-block-fale-palagi, duplex, flats (wall) | #f4f1e8:.18 #f2ead6:.16 #8fd0c4:.14 #f0dd7a:.12 #a9d08e:.12 #e8a9b0:.09 #7fb2d9:.10 #f2b27a:.06 #ab6d57:.03 | first pass white 5 of 10, turquoise; **[2]** cream #ccbdab #b4ad96 | no change | **[2]** cream fits #f2ead6 at the photos' lighting; nothing new to add |

## What the photos cannot settle
- Apia houses close up: no new photo (the Apia category was used in the first pass).
- How common thatch is against iron on fales: the second pass shows 2 thatched and several iron
  fales by eye; not counted.
- Provenance: `provenance.csv` (23 rows).
