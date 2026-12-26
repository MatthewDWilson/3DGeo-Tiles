# Photo colour check: Azerbaijan (aze-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Azerbaijan (11 files; one, "A
  waterfall at Sardai", is in Pakistan and was skipped), Streets in Baku (30), Residential
  buildings in Baku (43, mostly old-town listed houses), Streets in Azerbaijan (5), Streets in
  Sheki (0 files), Streets in Ganja (0 files). 40 thumbnails (800 px) downloaded. No refusal, no
  STOP. Provenance: `provenance.csv` (40 rows).
- **The categories are thin outside Baku.** Mix (40): **Baku old town and oil-boom streets 22**
  (Zargarpalan Street, Sabit Orujov, Fountains Square), **Baku new and Soviet districts 7**,
  **villages and towns 9** (Nic, Laza, Khinalug, Sheki, Balakan, Oguz, Imamqulukend, Nabran),
  **close-ups 2** (street-name plates on limestone).
- **Photos sampled: 40 looked at; 17 box samples accepted from 16 photos, plus cell-grid readings
  on 4 sunlit photos** (`sheets/cells.txt`). One box pass (33 boxes, `sheets/spec.txt`, `s1.txt`,
  `s2.txt`); 6 rejected by the rule `bin/pickhex.py`, 10 dropped by eye after drawing the boxes
  (`sheets/b/`, `sheets/bx0.jpg`, `bx15.jpg`): sky (Baku2010), a balcony underside, a phone booth,
  dusk backlight (Bayil), deep shade (Saftar Quliyev, Sheki wall, Baku 152331), haze (Hezi
  Aslanov), a shaded new house (Royal Park). Accepted list: `sheets/samples.txt`.
- Not usable: Khinalug (too distant), Nabran (hedge), a dark arcade (Good Old Guys), a
  billboard-painted kiosk, road views (Moskva pr., Narimanov, Oguz x2, Imamqulukend, Baku 15 08).

## By class (measured; "cells" = cell-grid reading only)
- **Baku limestone, sunlit**: sawn blocks, cells #d5bd9f #d9c1a4 (Balakan); oil-boom facades, cells
  #c0b18c #cabe98, #b3a693 #a79c8a; box #b29e8a (Hidayetzade close-up). Warm sand-beige, a step
  darker and less yellow than the pack's #e0d4b0.
- **Baku limestone, overcast or shaded** (Zargarpalan 5, 9, 31, 66; Fuad Abdurrahmanov; Sabit
  Orujov; Vali Akhundov; Baku 114105; 8 photos): #75726c #606165 #544c49 #5e5d5d #585851 #747669
  #716656 #73735e. Relative evidence only: old limestone reads grey-beige, often soot-greyed.
- **Plastered and painted old houses**: ochre plaster #825d3f (Zargarpalan 119, shade), pink
  render #a19088 (Jabbar Garyagdy), red painted facade #9f6f6b (1910 bey house).
- **New building cladding**: grey stone panels #8e8886 (Yasamal).
- **Villages**: white lime render #ecf1f2 with blue trim, grey corrugated roof #6d6766 (Nic);
  green metal roof #647471 (Laza); weathered red roof #7e5956 (Sheki).
- No shop, office, industrial, farm or Soviet panel block was measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| limestone looks (`#e0d4b0:.40 #d8c8a0:.30 #e8dcc0:.20 #c8b88c:.10`: limestone-block house, settlement street house, limestone five-storey block, shop row, stone workshop; and the courtyard, Stalin-era, oil-boom variants) | as left | sunlit #d5bd9f–#d9c1a4, #c0b18c–#cabe98, #a79c8a–#b3a693, #b29e8a; overcast grey-beige on 8 photos | #d4c0a0:.30 #c8b896:.25 #e0d4b0:.15 #b4a690:.20 #a8a090:.10 | sunlit limestone is darker and less yellow than #e0d4b0 (5 photos; **4 of them cell-grid readings only**); old Baku stone reads greyer (8 overcast photos, relative only) |
| aze-oil-boom-stone-block, aze-oil-boom-commercial-building (wall) | #d8c8a0:.40 #c8b88c:.30 #e0d4b0:.20 #b8a880:.10 | as above; most samples are from this class | #c8b896:.30 #b4a690:.25 #d4c0a0:.25 #a8a090:.10 #c8b88c:.10 | same evidence; oil-boom facades are the old-town majority |
| aze-rendered-veranda-house, aze-farm-household (wall) | #f2efe6:.38 #e8e4d8 #dfe6ea #e6dcc0 #e8dcc0 | white lime render #ecf1f2 with blue trim | no change | consistent (**single photo**; the blue trim is a window colour, not a wall) |
| village roofs (`#9a9a94:.38 #84847e:.23 #b0aea6:.15 #8a8f93:.23`) | as left | grey corrugated #6d6766; green metal #647471; weathered red #7e5956 | #9a9a94:.30 #84847e:.20 #6d6766:.15 #b0aea6:.10 #8a8f93:.15 #647471:.05 #7e5956:.05 | darker grey sheet (**single photo**), green and red metal roofs on one photo each: small weights only |
| aze-brick-town-house (wall) | #a8563c:.40 #9a4a36 #b86a48 #8a4634 | Sheki brick wall in shade (dropped) | no change | not measured |
| aze-baku-courtyard-house (wall, extra) | limestone only | ochre plaster #825d3f, pink render #a19088, red paint #9f6f6b | add #b8906a:.05 and #c09890:.05 (from #e0d4b0) | painted or plastered old houses on 3 photos, **each a single photo** |
| aze-new-stone-faced-block, aze-new-residential-tower (wall) | #f0e8d4 #e8dcc0 #f4f0e4 #e0d4b0 (#d8d4cc) | grey stone cladding #8e8886 | no change | **single photo**, close-up of one building |
| shops, offices, panel blocks, industrial, farm | as current | none measured | no change | not settled |

## What the photos cannot settle
- Village houses outside Baku (the pack's biggest house weights): 3 usable photos; Sheki and Ganja
  categories were empty, and the per-country cap was reached.
- Absheron flat-roofed houses, new two-storey stone houses, two-family houses: none measured.
- Panel blocks, shops, offices, factory halls and farm buildings: no measured photo.
- Most Baku stone samples are overcast or shaded; the limestone shift should use the sunlit values
  (mostly cell grids) and be rechecked against more sunlit photos.
