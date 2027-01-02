# Photo colour check: Algeria (dza-country 0.2.0), second attempt (25 Dec 2026, from 21:55 UTC)

## What was fetched
- Wikimedia Commons only, 4 generator calls: Houses in Algeria (41 files), Streets in Algiers (50),
  Buildings in Algiers (50), Streets in Oran (50). 40 thumbnails (800 px). No refusal, no STOP.
- **20 samples from 18 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, check sheet `sheets/chk1.jpg`). Rule as for Argentina
  (`bin/pickhex.py`); 5 boxes rejected by the rule, 3 dropped by eye (box in shade or on a door).
  One more reading from the cell grid only (`bin/cells.py`, windows included): Algiers corner
  block, ochre-beige about #b9ab8d.
- Not sampled: two line drawings (Hautes plaines), a sunset desert scene, a garden (My Sweety Home),
  backlit or washed-out photos (Belades, Alger la blanche 4, Casbah street), a hazy village
  (Bourenane), shaded street canyons (Algiers 1 and 2, Alger Centre 12), road and seafront views.
- Mix (40): 23 houses (Home + Habitat in Africa contest photos, old houses in Biskra, Kabylia,
  the Aurès and the oases), 14 Algiers street or apartment views, 3 Oran views. Lightness +-10%.

## By class (measured)
- **Whitewashed and white-rendered houses (5 photos)**: #e4e3de, #dfe0e6, #e4dcd5, #c1c4c9,
  #c0c1c3 (part shade). Neutral to cool white; none of them beige.
- **Cream render (1 photo)**: #b1ad9c (Biskra town house).
- **Earth and earth plaster (4 photos)**: Saharan ochre #d79c4d (Biskra oasis), earth plaster on
  rubble #a88a63, red-brown earth #7b502a (El Kantara), Kabyle earth render #bab78c.
- **Colonial blocks, Algiers (5 photos)**: weathered white #9ea5ac, overcast white #8a8b88,
  cream-pink #928985, Art Deco grey #988a76, ochre-beige #b9ab8d (cells only). Light was soft or
  overcast; the hue, not the lightness, is the evidence: white to grey-white, some cream and ochre.
- **State-housing towers (1 photo)**: beige #91887c (overcast) and one grey tower (visual).
- **Bare concrete-block building (1 photo)**: #bdb5a5 (Oran).
- **Tile roofs (1 measured, 3 seen)**: weathered clay #936e5e (Bellat row); Kabyle and Zemmoura
  roofs are weathered orange-brown (visual).
- Other: green dado #079c78 (**single photo**); a prefab house with grey siding and a blue-grey
  roof (Tipaza, ignored as atypical). No shops, industry or farm buildings measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| dza-rendered-villa-flat-roof, dza-villa-tile-roof, dza-rendered-row-building, dza-lotissement-twin-villa (wall) | #e6d8be:.28 #efe6d2:.20 #d9c3a0:.17 #f2efe6:.15 #e0b8a0:.10 #d8c890:.10 | neutral whites #e4e3de #dfe0e6 #e4dcd5 #c1c4c9; cream #b1ad9c | #e6d8be:.22 #efe6d2:.18 #d9c3a0:.12 #f2efe6:.15 #e2e2de:.13 #e0b8a0:.10 #d8c890:.10 | 5 house photos white, not beige; adds a neutral white |
| dza-colonial-apartment-block (wall) | #f4f2ec:.60 #ece8dc:.30 #e0d8c4:.10 | white to grey-white, some cream and ochre (#928985, #b9ab8d) | #f4f2ec:.45 #ece8dc:.20 #e0d8c4:.10 #c8c8c4:.10 #d8c8a0:.15 | 5 photos; weathered grey and ochre facades missing; ochre rests on 2 photos (one cells only) |
| dza-colonial-commercial-block (wall) | #f4f2ec:.60 #ece8dc:.40 | as above | #f4f2ec:.50 #ece8dc:.30 #c8c8c4:.10 #d8c8a0:.10 | same photos |
| dza-colonial-cite-row-house, dza-colonial-town-house, dza-kabyle-stone-house (roof) | #b0563c:.45 #a04a34:.25 #c06a4a:.20 #8f4a38:.10 | weathered clay #936e5e; weathered orange-brown (visual) | #b0563c:.35 #a04a34:.20 #c06a4a:.15 #8f4a38:.10 #94705f:.20 | **single measured photo**, 2 more seen |
| dza-saharan-ochre-house (wall) | #d8b078:.35 #c89c66:.25 #e0c090:.20 #c88a5a:.10 #e8dcc0:.10 | #d79c4d | no change | **single photo**; within the palette's range |
| dza-ksar-earth-row-house, dza-oasis-earth-store (wall) | #b08f66 #a07f5a #c09f78 #e8dcc0 | #7b502a, #a88a63 | #b08f66:.25 #a07f5a:.20 #c09f78:.20 #e8dcc0:.20 #7b5a3a:.15 | 2 photos; darker red-brown earth missing |
| dza-kabyle-stone-house (wall) | #b8a888:.40 #a89878:.30 #c8baa0:.30 | earth render #bab78c over rubble | no change | **single photo**; close to #b8a888 |
| dza-social-housing-block, dza-state-housing-tower (wall) | whites, sand, pink, pale green and blue | beige #91887c (overcast) | no change | **single photo** |
| dza-bare-block-frame-house and other bare-block looks | brick red #b5694a ... plus grey | bare concrete #bdb5a5 | no change | **single photo**; no bare hollow brick measured |
| shops, offices, industrial, farm looks | as current | not measured | no change | not covered |

## What the photos cannot settle
- The most common modern stock (bare hollow-brick houses, rendered family buildings over shops,
  state housing estates): seen only far off; no measurable box.
- Flat roofs: not visible from the street.
- Constantine, the Hautes plaines and the far south: only drawings or single photos.
- Colonial facade lightness: Algiers photos are overcast or shaded; use hue only.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
