# Photo colour check: Hawke's Bay (nzl-provincial-north 0.3.0), second pass for a thin area (26 Dec 2026)

## What was fetched
- **First pass** (`../nzl-pnth/`, the whole provincial-north pack): 40 photos; Hawke's Bay had
  **1 photo** (a Havelock North house from "Houses in New Zealand"); "Buildings in Napier" had no
  files then and the art-deco-shop look had **0 photos**.
- **Second pass** (this folder, Hawke's Bay counted as one "country", Napier and Hastings
  included): Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls: Napier, New Zealand; Buildings
  in Napier, New Zealand; Havelock North, New Zealand; Waipukurau; Wairoa (Wairoa is in the
  Hawke's Bay region). "Houses in Hastings" (256 files) is Hastings, England, and was not used.
  Titles and sha1 checked against every `../nzl-*/provenance.csv`. 40 thumbnails (800 px).
  Every request returned 200; no refusal, no STOP.
- Mix (40): 22 Napier (15 art deco and Spanish-mission facades in sun, a lane, a stone wall, a
  public toilet at night, the YHA in two old houses), 7 Waipukurau (main-street shops, a hotel,
  an archive club photo in black and white), 5 Hastings and Havelock North (3 views from Te Mata
  Peak, a fountain, a pub), 4 Wairoa (streets, waterfront, a town view), 2 other.
- **23 box readings from 14 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 8 boxes dropped (windows, fluting, shade, an HDR-processed house photo). Sheets
  `sheets/g0..g36.jpg`. Lightness +-10%: sunlit pale paints read 10 to 20% darker than the pack
  hexes, and white walls pick up a blue cast from the sky (#b9c1cd, #c5cfda).
- **Combined: 41 photos with Hawke's Bay content (1 + 40); 23 readings from 14 photos.**

## By class (measured; [2] = added by the second pass)
- **Art deco and inter-war facades, Napier** [2] (15 facades, **eye count**: cream or beige 7,
  white 4, peach or salmon 3, pale yellow, mint or sage 3, pink 2, blue 1; many carry two
  colours). Measured: cream #caaa86 #ad9783 #a49487, Public Trust (classical) #c0ad9f #c6b09e;
  peach #d7b6a0 #cfbab1, shaded peach #917368; pale yellow #ddddc5; white #c0b8b9 #b9c1cd
  #c5cfda; sage-green trim #9ba193; salmon-pink arch #c3a086; green glazed tile roof #5e877e.
- **Main-street shops, Waipukurau** [2]: 1925 block mint parapet #bbd7d7 with pale pink piers
  #dbd0c7; a 1936 shop painted charcoal, sunlit #78757c #74737d; a cream 1922 block by eye.
- **Houses** [2]: few. The Napier YHA (two 1920s two-storey houses): grey-green weatherboard,
  dark tile roof (HDR-processed, boxes rejected, **eye judgement**). Havelock North pub (former
  house): grey slate roof #696f77. Waipukurau hotel: white weatherboard, grey iron roof (sky
  tinted #92a6c3). Napier hill houses behind the deco street: white walls, red and grey roofs
  (eye). Te Mata Peak views: Hastings roofs too far to read.
- **Dark-clad and brick houses** [2]: none seen.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| art-deco-shop (wall, provincial-north) | #f2efe6:.30 #ead9b0:.20 #e9cfc0:.15 #cfe0d0:.15 #d8e2ea:.10 #e3dccb:.10 | **[2]** cream 7, white 4, peach 3, pale yellow/mint/sage 3, pink 2, blue 1 of 15 (eye); cream #caaa86 #ad9783; peach #d7b6a0; mint #bbd7d7; yellow #ddddc5 | #f2efe6:.24 #ead9b0:.16 #d8bc98:.16 #e9cfc0:.08 #e0b8a0:.10 #cfe0d0:.08 #c4dcd8:.06 #d8e2ea:.06 #e3dccb:.06 | **[2]** first evidence for this look: beige-cream is the commonest colour and is warmer and deeper than #ead9b0; peach deeper than #e9cfc0; shares on **eye count**; hexes from 9 photos |
| art-deco-shop (trim, if modelled) | none | **[2]** sage #9ba193, dark green, red, blue trims by eye | note only | trim colours are not in the look; for the Phase 2 agent |
| rendered-shop (wall, national) | #f2efe6:.35 #e3dccb:.35 #c9b38c:.30 | **[2]** Waipukurau: mint, pale pink, cream, one charcoal (#78757c sunlit) | #f2efe6:.32 #e3dccb:.30 #c9b38c:.26 #c4dcd8:.06 #5c5c62:.06 | **[2]** pastel and one dark repaint; **single photo** each |
| weatherboard, villa, bungalow (wall and roof) | as current | **[2]** grey-green weatherboard, dark tile, slate grey #696f77 (2 photos) | no change | too few houses; **eye judgement** |

## What the photos cannot settle
- **Ordinary and modern Hawke's Bay houses, dark-clad houses and brick: still not settled.**
  The categories hold civic and commercial facades; "Houses in Hastings" is in England.
- Hastings town centre (its own Spanish-mission and deco streets): not in the listings fetched.
- Provenance: `provenance.csv` (40 rows).
