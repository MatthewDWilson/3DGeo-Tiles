# Photo colour check: Montenegro (mne-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Montenegro (16 files), Streets
  in Podgorica (8), Streets in Montenegro (14), Residential buildings in Podgorica (0), Streets in
  Herceg Novi (36), Streets in Kotor (26). 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows, with title, author, licence and URL).
- **Photos sampled: 40 looked at; 17 box samples accepted from 12 photos.** One box pass (45 boxes,
  `sheets/spec.txt`, `s1.txt`, `s2.txt`); 12 rejected by the rule `bin/pickhex.py`, 16 dropped by
  eye after drawing the boxes (`sheets/b/`, `sheets/bx0.jpg`, `bx15.jpg`): shaded walls, boxes on
  windows or mountains, an overexposed wall, an air-conditioner, a wall box that fell on a roof.
  Accepted list: `sheets/samples.txt`. One night photo (Herceg Novi) was skipped.
- Mix (40): **inland and mountain houses 14** (Kolašin and Plav area July 2017 set, Kurikuće,
  Velji Potok, Zupci), **Podgorica 7**, **Herceg Novi and Boka villages 11**, **Kotor 4**,
  **Budva 2**, **Cetinje 1**, **Risan 1**. No Ulcinj, Bar town or Nikšić photo.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Mountain and inland houses**: render #9d9b9f (Kurikuće, overcast, white), grey #646674
  (render left plain, 0154), plaster #8a837b (Zupci, abandoned), stone base #6f6661. Visual over
  10 inland houses: white or off-white render 6, grey plain render 2, yellow 2 (0195, 19_10),
  lilac 1 (0187), stone 1 (0185); unrendered red clay block on 1 (Velji Potok, being built).
- **Mountain roofs**: brown or purple-brown profiled metal #878599 #8f8588 #89706d, red metal
  #9d888d, dark brown #473f41 (morning shade), grey fibre-cement or sheet #777580 (old house).
  Visual: metal on 7 of 10 inland roofs, all brown, red-brown or purple-brown; clay tile on 3.
- **Coast**: cream render #878278 (Herceg Novi, overcast), clay tile #7d5145, Kotor tile #a68674.
  Visual: orange clay tile on every coastal roof seen (about 12).
- **Old stone towns**: Kotor ashlar #b3a798 (sun), Podgorica Stara varoš rubble #989586. Visual:
  Herceg Novi and Budva lanes are grey-beige limestone, partly rendered beige or pink.
- **Apartments**: white render #9e9d9e (Podgorica, shaded face). Visual: pink and cream blocks
  with tiled mansard roofs in the Podgorica overview (1 photo).
- **Barns**: weathered grey boards #cebeb7 (sunlit, 0226). Visual: 2 small grey timber barns.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mne-mountain-house (roof) | #8c8c88 ... metal family | brown and purple-brown metal #878599 #8f8588 #89706d, red metal #9d888d | add #7a5a58:.25 #8a4a44:.10 (from grey #8c8c88) | 7 of 10 inland roofs are brown or red metal; 4 photos measured; Kurikuće grey sheet #777580 keeps some grey |
| mne-family-house, mne-semi-detached-house (roof, inland) | #a5492f:.45 #7a3b2a ... | brown metal on most mountain houses | add #7a5a58:.10 | same photos; the coast keeps clay tile |
| mne-mountain-house (wall) | #f2efe6 #e8dcc0 #d6d6d2 #ead9a0 | white #9d9b9f (overcast), grey plain #646674 | add #9a9a98:.10 (from #f2efe6) | grey unpainted render on 2 of 10 inland houses; **single measured photo** (0154) |
| mne-family-house (wall) | creams, #e3c1b4, #d6d6d2 | white, yellow, lilac (visual) | add #c8b8d0:.05 (from #f2efe6) | lilac seen on **a single photo**, not measured (the box fell on a window); low weight |
| mne-coastal-stone-house, mne-coastal-old-town-house (wall) | #d8d2c4 #c9c4b8 #e8dcc0 #b8b2a6 | Kotor ashlar #b3a798 (sun) | no change | matches #b8b2a6 to #c9c4b8 in shade; **single sunlit photo** |
| mne-old-town-low-house (wall) | pastel renders | Stara varoš rubble #989586 | no change | **single photo**; a stone wall, not this look's render |
| coastal roofs (barrel and pantile looks) | #b5593c:.45 #a5492f:.30 #c46a48 #7a3b2a | #7d5145, #a68674 (Kotor, faded) | add #a07060:.10 (from #b5593c) | faded tile on 2 photos |
| mne-mountain-timber-barn (wall) | #8a7a6a:.40 #9a938a:.30 #6b4a3a #3b2e25 | sun-greyed boards #cebeb7 | add #b8aca4:.15 (from #8a7a6a) | **single photo** |
| apartments, shops, industrial, katun huts | as current | one shaded block, white | no change | not settled |

## What the photos cannot settle
- Podgorica apartment blocks: only one usable face; the overview is too far away to measure.
- Coastal holiday blocks and row villas (Budva, Bečići): no photo in the sample.
- Dark modern houses and rows: none seen.
- Katun huts, precast halls and old factories: no photo.
- The unrendered-block share (.14): only one house being built, so the weight stays as it is.
