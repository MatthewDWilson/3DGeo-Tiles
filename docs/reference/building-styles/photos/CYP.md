# Photo colour check: Cyprus (cyp-country 0.2.0), second attempt (26 Dec 2026, from 18:30 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`any/api/cats_00.json`; "Houses in Nicosia", "Houses in Limassol" and "Apartment buildings in
  Cyprus" do not exist). 6 generator calls: Houses in Cyprus (21 files), Streets in Nicosia (50),
  Streets in Larnaca (50), Buildings in Limassol (50), Streets in Limassol (22), Streets in
  Cyprus (18). 40 thumbnails (800 px). No refusal, no STOP.
- All 40 photos are from the Republic of Cyprus side; north Nicosia and Kyrenia files were
  skipped.
- **22 accepted samples from 17 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`). 30 boxes tried at first; 2 rejected
  by the rule, 5 dropped and 8 moved on inspection (boxes on plants, shutters, doors, a pole,
  sky; a facade in shade with a blue cast; an over-exposed alley); after the second run 1 more
  rejected by the rule and 1 dropped (a tile roof that read olive).
- Not sampled: Larnaca road views (6) with buildings far off, an interior (Lovely family corner),
  a beach house in sunset light (orange cast), a sunlit alley over-exposed (Kakopetria), tree-lined
  streets (City Centre 4, Leventi, Astromeritis, Beautiful Old house), Limassol office and seafront
  views (New area, Russian wave, Limassol street).
- Mix (40): 13 Nicosia, 11 Larnaca, 12 Limassol, 4 villages (Lefkara 2, Gourri, Kakopetria).

## By class (measured)
- **Old town houses, Nicosia and Limassol (8 photos, 12 samples)**: ochre or yellow render
  #957932, #ad9c77, #c3ba9e, #aea793, #a58d5f; sandstone (ashlar) #dcc8ab, #c3b095 (sun),
  #b49968 (weathered), #988260, #806439 (quoins, side light), #87807c (overcast); white render
  #fefefe (sun), #c9c7c3. By eye on 12 old-town fronts: ochre or yellow 5, bare sandstone 4,
  white 3; shutters and balconies blue, green or red.
- **Modern houses (1 photo)**: villa cream-peach #e6d4af under a terracotta hip roof.
- **Apartments and shop blocks (4 photos, 5 samples)**: off-white #dbd3c6, #cccbcb (shaded
  side), #bbc3cb (sky-lit side); grey-white office #aaa390.
- **Villages (2 photos, 3 samples)**: white render #d1d3d1 (Lefkara); grey render #b1a69a and
  grey-brown rubble stone #968672 (Gourri). By eye: grey and brown stone also at Lefkara and
  Kakopetria.
- **Roofs**: one tile roof measured, orange-brown #a57756 (Larnaca, warm light); by eye 6 tile
  roofs (terracotta) and flat concrete roofs on all blocks.
- No industrial or farm building could be sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| cyp-old-town-row (wall) | #e8dcc0:.30 #e2cfa0:.25 #f4f1e8:.25 #d9c08a:.20 | ochre render #957932 #ad9c77 #aea793 #a58d5f; sandstone #c3b095 #dcc8ab | #e8dcc0:.20 #e2cfa0:.20 #f4f1e8:.20 #d9c08a:.15 #b89a5a:.15 #c8b08a:.10 | stronger ochre and bare sandstone in 8 photos; pack too pale |
| cyp-village-stone-house, cyp-village-row, cyp-stone-farm-building (wall) | #d9c9a6:.35 #c9b58a:.30 #b8a88a:.20 #e2d6ba:.15 | grey-brown rubble #968672, grey render #b1a69a | #d9c9a6:.30 #c9b58a:.25 #b8a88a:.15 #e2d6ba:.10 #9a8a74:.20 | Troodos stone is darker; **single measured photo** (Gourri), eye on 2 more |
| tile roofs (cyp-tiled-roof-villa, cyp-old-town-row, cyp-village-*, cyp-holiday-apartments) | #b5573a:.50 #a5492f:.30 #c06a45:.20 | orange-brown #a57756 | #b5573a:.45 #a5492f:.25 #c06a45:.15 #b07a58:.15 | **single photo**, warm light; low confidence |
| cyp-tiled-roof-villa (wall) | #ece6d4:.35 #e8dcc0:.30 #f4f1e8:.20 #e6c890:.15 | cream-peach #e6d4af | no change | consistent (1 photo) |
| cyp-polykatoikia, cyp-small-block, cyp-block-over-shops, cyp-shop-with-flat | off-whites | #dbd3c6 #cccbcb #bbc3cb #aaa390 | no change | consistent; shaded sides read grey |
| cyp-flat-roof-house, cyp-semi-detached, cyp-maisonette-row | off-whites | not sampled (trees, distance) | no change | not settled |
| industrial, farm, towers, offices | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Suburban houses of 1970-2010 (the largest house looks): Commons streets show them only
  behind trees or far off; their whites are unchecked.
- Roof colours: only one tile roof measured; flat roofs are not visible from the street.
- The old-town sample is the most photographed part of Nicosia and Limassol; its ochre share
  should not spread to newer looks.
- Provenance: `provenance.csv` (40 rows).
