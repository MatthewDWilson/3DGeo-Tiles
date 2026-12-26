# Photo colour check: Burkina Faso (bfa-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../bfa/`): 40 photos from Houses in Burkina Faso, Streets in Ouagadougou,
  Buildings in Ouagadougou, Streets in Burkina Faso; 12 readings from 11 photos, all cell-grid only.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls:
  Bobo-Dioulasso (50 listed), Banfora (50), Ouahigouya (50), Koudougou (31), Buildings in Burkina
  Faso (28). No first-pass category reused; titles and sha1 checked against `../bfa/provenance.csv`.
  40 thumbnails (800 px). Every request returned 200; no refusal, no STOP.
- Mix (40): 3 drone and ground views of a village compound (Takaledougou, near Banfora), 9 rural
  banco and thatch scenes (Dori road, Rikou, Somiaga, Konsa, a Kassena compound, mud-brick
  building, a pigsty, a cereal bank, Gando teachers' houses), 12 Bobo-Dioulasso (streets, market,
  cinema, alleys, offices, a 1920s postcard), 6 Banfora, 5 Koudougou, 5 others (Dano, Youga, Dori
  maquis, Ouagadougou cola market, Centre Noomdo). Ouahigouya listing was workshop and ceremony
  photos; none taken. Unused: portraits, shop interiors, the postcard, pots.
- **24 box readings from 14 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 13 boxes dropped (shade, sky, glass, smoke haze, a tent). Sheets
  `sheets/g0..g36.jpg`. Lightness +-10%; the drone views are in hard overhead sun and read light.
- **Combined: 80 photos, 36 readings from 25 photos** (first pass all cell-grid; second pass boxes).

## By class (measured; [2] = added by the second pass)
- **Sheet roofs** [2] (Takaledougou drone views, 6 roofs): bare grey #cfd0d1 (1), rust-mottled
  and dusty #d4b3a5 #e0b09a #dbc5b7 #cdb3a1 (4), pale grey-beige #d2cbc4 (1); red-painted sheet 1
  more by eye (Koudougou hotel). First pass: roofs not visible.
- **Thatch** [2]: #867c81 #7e7273 #827067 (Takaledougou), #86715f (Dori), #855a3e (Somiaga, low
  sun). First pass (cells): #847c79 #8f8176 #7a665e #877568 #937c6b #756f67.
- **Banco and earth brick** [2]: sunlit earth brick #c29279 (Takaledougou), Dori banco #c08e74,
  Somiaga #9a5e3c and Konsa #975846 (redder, low sun or overcast), new mud bricks #91755c,
  earth-washed shop render #a8926e (Banfora). Compressed-earth teachers' houses #da8755 (Gando,
  an architect's project; not counted). First pass (cells): #9c6944 #8d532e #a17952 #93714e.
- **Town renders** [2]: Bobo cinema cream #cac1b4, regional council cream #d4c9b6, alley houses
  salmon #bf9686, colonial landmark tan #907956 (not counted), cereal bank cement grey #72685f
  (dark exposure). First pass: downtown ochre-salmon #d6a67c #c59e77, rosy-brown fronts.
- **Maquis** [2]: yellow-painted sheet kiosk #e3c32d (Dori, **single photo**).
- Seen, not measured: red fired brick front (Ouagadougou cola market, glass in box), laterite
  brick (Centre Noomdo, shade).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| all sheet-roof looks (corrugated_metal fallback) | #b9bdc1:.40 #8f969c:.30 #a8846a:.20 #8a5a42:.10 | **[2]** 6 roofs from above: 1 bare grey, 4 rust-mottled dusty, 1 pale grey-beige | #b9bdc1:.32 #8f969c:.13 #c0a492:.25 #a8846a:.20 #8a5a42:.10 | **[2]** first view of roofs: mottled dust-and-rust dominates; hex darkened ~8% from the overhead-sun readings (**eye judgement**); one village, 2 photos |
| bfa-round-hut, bfa-granary, bfa-stalk-shelter (thatch) | #9a8660:.45 #7d6c4c:.35 #8a7a68:.20 | first pass 6 cell readings grey-brown; **[2]** #867c81 #7e7273 #827067 #86715f; warm #855a3e at low sun | #8a7a68:.30 #807270:.25 #9a8660:.25 #7d6c4c:.20 | **[2]** 4 more grey-mauve readings in 3 places confirm the greying; first-pass proposal (#8a7a68:.40) adopted part-way in 0.3.0 |
| banco looks (house-tole, row, flat-roof, round hut, granary, store) (wall) | #b8845a:.32 #a8744c:.26 #c8966a:.12 #98663f:.11 #a8a498:.09 #8e5c3a:.06 #8a7a62:.04 (shares vary by look) | first pass darker, cells; **[2]** sunlit #c29279 #c08e74; red-brown #9a5e3c #975846; mud brick #91755c | #b8845a:.24 #a8744c:.24 #c0907a:.10 #c8966a:.10 #98663f:.11 #a8a498:.09 #8e5c3a:.08 #8a7a62:.04 | **[2]** sunlit banco is pinker than #b8845a in 2 photos; red-brown and grey-brown spread confirmed; 6 photos |
| bfa-frame-midrise, bfa-flats-over-shops, bfa-shop-house-row (wall) | #e8d8b0:.30 #dcc8a0:.30 #ebe4d0:.20 #d9a56a:.10 #c9b08a:.10 (shop-house adds #a08460) | first pass salmon fronts (eye, 2 low-light readings); **[2]** salmon #bf9686, neutral creams #cac1b4 #d4c9b6 | #e8d8b0:.24 #dcc8a0:.24 #ebe4d0:.14 #d0c6b6:.10 #c09484:.10 #d9a56a:.09 #c9b08a:.09 | **[2]** a measured salmon wall (Bobo) backs the first-pass +.10 salmon; neutral cream in 2 Bobo photos; one photo each |
| bfa-maquis (wall) | #7a6a56:.33 #8a7a64:.25 #5e5246:.17 #4a4038:.08 #2f5f9a:.17 | **[2]** yellow sheet kiosk #e3c32d | no change; note a yellow share for later | **single photo** |
| block-house, celibaterium, villa, laterite, glazed, industrial, farm | as current | nothing new measurable | no change | not settled |

## What the photos cannot settle
- Urban block houses and celibateria in Ouagadougou (the largest shares): still no close
  sunlit photo; Bobo gives two cream readings only.
- Sheet-roof shares rest on one village seen from a drone (6 roofs).
- Laterite and fired-brick buildings: seen, not measured.
- Provenance: `provenance.csv` (40 rows).
