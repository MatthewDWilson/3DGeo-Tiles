# Photo colour check: Belarus (blr-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only. One shared `cats` call (`any/api/cats_04.json`): "Houses in Minsk" (3 files,
  16 subcats), "Wooden houses in Belarus" (204), "Apartment buildings in Minsk" (60), "Apartment
  buildings in Belarus" (68); "Khrushchyovkas in Belarus/Minsk", "Panel buildings in Belarus/Minsk",
  "Residential buildings in Minsk" and "Houses in Brest/Homiel/Viciebsk/Mahiloŭ" do not exist.
- 6 generator calls (the limit): Houses in Belarus (first 50 of 90), Wooden houses in Belarus (first
  50 of 204), Apartment buildings in Minsk (first 50 of 60), Apartment buildings in Belarus (first 50
  of 68), Streets in Belarus (first 50 of 66), Houses in Hrodna (25). 40 thumbnails (800 px). Skipped
  in selection: open-air museum houses, a 1941 photograph, mosaics, HDR drone shots. No refusal.
- **33 samples from 27 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheets `chk1.jpg` to
  `chk4.jpg`). Rule `bin/pickhex.py`; 7 boxes rejected by the rule (windows, small houses), 1 dropped
  by eye (roof box across sky and trees); boxes that first hit grass or shade were moved or removed.
- **Cell-grid readings only** (`bin/cells.py`): 7353 boarded house, sunlit pale yellow #cec29b
  #cfc39b; 4592 boarded house, overcast ochre #806f4d; Anharskaja (Minsk) brick towers, red-brown
  #a38b80 #9b7f76 #a5897b (haze); panoramio 116 (Minsk) brick towers, salmon #b49c8c #b69b88 and
  peach #c7b19f; 2015 (Minsk) painted towers, peach-red #c79b85 #be8d79; 4277 (Lida) cream render
  #eae4c9 #dad5c0.
- Not sampled: 3 distant village views, 1 dark overcast view through glass, 1 hazy roofscape, 1 photo
  with a strong purple cast (8815, ochre boards by eye), 3 boarded houses whose wall boxes fell on
  shade or foliage (by eye: 4256 yellow, Adamovcy yellow-olive, 4624 red-brown; also 7357's dark
  log wall), 2 towers seen from a park (backlit), 2 photos whose only boxes the rule rejected
  (Anharskaja, Lyubishino; cells used), 1 whose roof box was dropped (4296, blue-grey boards).
- Mix (40): 23 village or small-town houses (17 boarded or log, 6 masonry), 1 row of two-storey
  blocks, 16 apartment photos (11 Minsk, 5 other towns). Most are Hrodna Region and Minsk; summer.

## By class (measured)
- **Boarded and log houses (17 photos; counted by eye)**: yellow or ochre 8 (pale yellow #cec29b
  cells; ochre-brown #755c26, overcast ochre #867457); brown or bare log 5 (#68432b; dark #271d1e
  in shade); blue or blue-grey 2; red-brown 1; olive 1; green 0. Window frames white, teal or blue.
- **Masonry houses (6 photos)**: white render #e7e4d9 (kattedzh); cream render #eae4c9 (cells);
  grey block or weathered silicate #565b66; white silicate brick #868183 (winter light); mint-green
  render (by eye, 1 photo); red brick with white trim (by eye, 1 photo).
- **Roofs (12 measurable)**: grey fibre-cement 8 of 12: #48484b #535d6e #84808a #8f8a8d #939182
  #babaab #c0baa9 (sunlit ones pale); metal: red-brown #875949, blue #4c72a3, green #718d79;
  aged dark green #2c3427. No clay tile.
- **Two-storey blocks (1 photo)**: yellow render #ceb578; pale green and white render (shade #969997).
- **Apartments (16 photos)**: panel white or grey #a7a69d #87898c; beige panel #6e6e62 and warm
  grey #655e5c (shade); grey-green #6f756b, grey concrete #6a645e (overcast); stained grey silicate
  walk-ups (by eye); painted towers peach-red #b79e8d, yellow-white #aa9d87; brick towers peach
  #e7c8ab and red-brown (cells); Stalin-era yellow #615b4c (shade), #877a6b (winter); Bobruisk red
  render #4f2122 (shade).
- No industrial, farm or shop photo was measurable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| blr-boarded-village-house (wall) | #c9a25a:.24 #7a8a5a:.20 #5a7a8a:.16 #6b4a3a:.14 #8a7a6a:.14 #e8dcc0:.12 | yellow-ochre 8/17, brown 5/17, blue 2/17, green 0/17 | #c9a25a:.30 #d2c08e:.12 #6b4a3a:.18 #8a7a6a:.12 #5a7a8a:.12 #7a8a5a:.06 #8e4a36:.05 #e8dcc0:.05 | 17 photos; shares **counted by eye**; pale yellow on **cells only** |
| village roofs (boarded, log, silicate, two-flat, outbuildings) | #8c8c88:.45 #6f7072:.30 #3d3f43:.15 #a5492f:.10 | fibre-cement 8/12, sunlit pale #babaab #c0baa9; red-brown metal #875949 | #8c8c88:.35 #b4b2a6:.20 #6f7072:.20 #3d3f43:.10 #875949:.10 #a5492f:.05 | 12 roofs in 12 photos |
| blr-kattedzh, blr-new-duplex (roof) | #6b4a3a:.30 #3d3f43:.25 #a5492f:.20 #2f4a3a:.15 #8c8c88:.10 | blue metal #4c72a3; green metal #718d79; red-brown #875949 | #6b4a3a:.25 #3d3f43:.20 #875949:.15 #2f4a3a:.10 #718d79:.10 #4c72a3:.10 #8c8c88:.10 | blue and green rest on **one photo each** |
| blr-kattedzh (wall) | #ead9a0:.25 #e8dcc0:.25 #f2efe6:.20 #d9c08a:.15 #d6d6d2:.15 | white #e7e4d9, cream #eae4c9, mint (eye) | #ead9a0:.22 #e8dcc0:.25 #f2efe6:.20 #d9c08a:.13 #d6d6d2:.12 #c5d2b8:.08 | mint on **eye judgement only**, one photo |
| blr-silicate-brick-house (wall) | #e4e2dc:.50 #d6d6d2:.30 #c9c4b8:.20 | weathered grey #565b66 (bluish, bright sky) | no change | **single photo**; fits #c9c4b8 |
| blr-two-storey-block (wall) | #e4e2dc:.40 #d6d6d2:.20 #ead9a0:.20 #e8dcc0:.20 | rendered yellow #ceb578, pale green, white | #e4e2dc:.30 #d6d6d2:.15 #ead9a0:.20 #e8dcc0:.15 #c5d2b8:.15 #d9c08a:.05 | **single photo** (Tikhinichi row) |
| blr-monolith-tower (wall) | #f2efe6:.35 #d6d6d2:.25 #e8dcc0:.15 #d9b36c:.10 #5a7a8a:.15 | white #a7a69d; peach-red #c79b85; yellow-white | #f2efe6:.35 #d6d6d2:.20 #e8dcc0:.15 #d9b36c:.10 #c79b85:.10 #5a7a8a:.10 | 2 photos; peach on **cells** |
| brick residential towers (no look) | none | red-brown #a38b80, salmon #b49c8c, peach #e7c8ab | candidate look: brick tower #b49c8c:.4 #a38b80:.3 #e7c8ab:.3 | 2 photos, mostly **cells only**; a missing look, not a palette fix |
| blr-brick-walk-up (wall) | #e4e2dc:.45 #d6d6d2:.25 #c9c4b8:.15 #8e4a36:.10 #e8dcc0:.05 | stained grey silicate and concrete | #e4e2dc:.35 #d6d6d2:.25 #c9c4b8:.20 #a8a49c:.10 #8e4a36:.10 | 3 photos, overcast; grey share by **hue of shaded samples** |
| blr-stalin-era-block, blr-old-town-house, others | as current | yellow-ochre in shade and winter | no change | fits |

## What the photos cannot settle
- Industrial, farm, shop and civic looks: no measurable photo.
- Absolute lightness: many samples are overcast or shaded; the sample leans to Hrodna Region.
- Gomel, Vitebsk and Mogilev regions are barely represented.
- Provenance: `provenance.csv` (40 rows).
