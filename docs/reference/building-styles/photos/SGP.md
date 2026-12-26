# Photo colour check: Singapore (sgp-country 0.2.0), second attempt (26 Dec 2026, from 05:35 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call (see
  `twn/api/cats_00.json`). 4 generator calls: Shophouses in Singapore (50 of 93 files), Public
  housing in Singapore (50 of 87), Houses in Singapore (20), Streets in Singapore (50 of 162).
  40 thumbnails (800 px). No refusal, no STOP.
- **12 accepted samples from 9 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg` to `bx2.jpg`). Boxes placed by eye on
  the grid sheets; 22 rejected by the rule (shutters, window bands, ornament, small far roofs),
  20 dropped on inspection (boxes that fell on shaded walls under eaves, windows, palms, sky or a
  tower behind; Purvis St, Killiney Rd, Lorong Telok, Niven Rd, Crescent Green, Dakota Cres,
  Bury Rd, Jervois Rd, Lorong Buangkok, Seah St salmon block, Mohammed Sultan Rd).
- Not sampled: two HDB photos at dusk or sunset with a strong purple or orange cast (Block of
  HDB flats 2009, Bukit Panjang 1 and 24), a painted mural (Pasir Panjang), roads lined with
  trees (Buyong Rd, Bedok N Ave 3, Dickenson Hill Rd), a cool-cast bungalow (Wing Loong Rd).
- Mix (40): 15 shophouse streets, 11 public-housing blocks, 6 houses (kampong, black-and-white,
  cluster, Peranakan), 8 general streets.

## By class (measured)
- **Shophouses (6 photos, 7 samples)**: beige render #dad2cb (Seah St); cream, overcast
  #89847c; taupe #695f59 (shaded side); Peranakan fronts green #a3ad99, blue #82adbf, grey
  #8a9193; red paint #bf636c (Jalan Pinang). By eye on 12 shophouse streets: white or cream 6,
  bright pastel rows 5, taupe 1.
- **Public housing (3 photos, 3 samples)**: cream end wall #a2a198 (overcast); white #b7b7b2;
  yellow-orange #86806b (Redhill, mixed with windows). By eye on 9 blocks: white or cream with one
  strong accent band in 7 (maroon or red 4, blue trim 1, orange-yellow 1, red screen 1); plain
  cream 2.
- **Roofs (2 photos, 2 samples)**: clay pantile on shophouse rows #a66056, #b4706e (pinkish red,
  lighter than the pack's #a5502f). By eye: orange-red clay on 6 shophouse photos; rusty maroon
  zinc on both kampong houses; dark brown or grey tile on the Jervois and Bury Rd houses (not
  measured).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| sgp-shophouse, sgp-terrace-shophouse-house, sgp-black-and-white (roof) | #a5502f:.40 #8c4a30:.25 #b5603a:.15 #6b4a3a:.20 | clay pantile #a66056 #b4706e | #a5502f:.30 #ad6560:.25 #8c4a30:.20 #b5603a:.10 #6b4a3a:.15 | measured tile is pinker and lighter; **2 photos** (Joo Chiat rows) |
| sgp-shophouse, sgp-terrace-shophouse-house (wall) | #f2efe6:.30 #efe4c4:.15 #c9dbe6:.12 #cfe0c0:.12 #e6c3bd:.11 #ead9a0:.12 #d5cfc2:.08 | green #a3ad99, blue #82adbf, grey #8a9193, red #bf636c, beige #dad2cb | add #c86a70:.05 (red) and #a8b6c0:.05 (grey-blue), from #f2efe6 and #d5cfc2 | strong red and grey fronts exist, pastel set otherwise right; **3 photos**; white share **by eye only** |
| sgp-hdb-slab-block, sgp-hdb-newer-block, sgp-hdb-tower, sgp-hdb-point-block (wall) | #f2efe6:.40 #efe4c4:.20 #e8c4a0:.10 #d9d6cf:.10 #c9dbe6:.07 #c96a4a:.05 #9fbf8f:.04 #7fa6c2:.04 | cream and white bodies; accent bands maroon or red in 4 of 9 by eye | #f2efe6:.40 #efe4c4:.20 #e8c4a0:.08 #d9d6cf:.10 #c9dbe6:.05 #c96a4a:.05 #8a3a3c:.05 #9fbf8f:.03 #7fa6c2:.04 | maroon accent seen often but absent; **eye judgement only** (the maroon band box was rejected); accents may belong in trim, not body colour |
| sgp-shophouse-modern (wall) | #f2efe6:.45 #efe4c4:.25 #d5cfc2:.20 #c9dbe6:.10 | cream #89847c (overcast) | no change | **single photo**, consistent |
| houses, condos, industrial, farm | as current | 0 to 2 usable photos each | no change | not settled |

## What the photos cannot settle
- Landed houses (bungalows, semi-detached, terrace): only five photos, and every usable box fell
  on shaded walls or windows; roof colours by eye only.
- HDB accent shares: most blocks are photographed with deep shade on one face, and the accent
  bands are narrow.
- Condominium towers, industrial and farm buildings: none sampled.
- Lightness: half the photos are overcast; white walls read about #a0a0a0 to #b8b8b8.
- Provenance: `provenance.csv` (40 rows).
