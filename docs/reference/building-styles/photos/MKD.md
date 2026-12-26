# Photo colour check: North Macedonia (mkd-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in North Macedonia (50 files; mostly old
  village houses), Streets in Skopje (50), Streets in North Macedonia (2), Streets in Bitola (47),
  Residential buildings in Skopje (32). 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows; Cyrillic Bitola titles are saved under names such as
  `01_u9aeeb34e7e.jpg`; the long "(picture made by mobile) Skopje ..." and "2015 Скопје ..."
  titles share a prefix but kept distinct names; see the `title` column).
- **Photos sampled: 40 looked at; 18 box samples accepted from 12 photos.** One box pass (54 boxes,
  `sheets/spec.txt`, `s1.txt`, `s2.txt`); 17 rejected by the rule `bin/pickhex.py`, 19 dropped by
  eye after drawing the boxes (`sheets/b/`, `sheets/bx0.jpg`, `bx15.jpg`, `bx30.jpg`): sky above
  roofs, shaded or backlit facades (Bitola centre, Skopje towers, Aerodrom blocks), trees, an
  overexposed white wall, a veranda. Accepted list: `sheets/samples.txt`.
- Mix (40): **village and small-town houses 15** (old houses 6, recent large family houses 6,
  Resen 2, Faik Sadiku), **Bitola 9**, **Skopje 14** (Aerodrom, Centar, Karpoš, new classicist
  front), **Štip 1** (snow, not sampled), **close-up 1**. Recent family houses are fewer than the
  pack's weights suggest; Skopje blocks are mostly shaded.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Family houses, recent**: grey-brown render #6f645d #74706b (Belovište), grey #7c8185
  (Vratnica), white #d3cfd5 (Faik Sadiku), beige #8d8376, red-brown render #5e4540 (Bitola
  suburbs, overcast). Visual: grey or taupe facades on 3 of 6 recent large houses; cream-yellow
  on 1 (Grnčari); white on 2.
- **Old town and old village houses**: ochre render #967551 #835939 (Sveti Nikole, Bitola), pink
  render #c1a9a0, white lime #c2bfb9 (Kratovo), rubble stone #797466 (Gradovci), brick or clay
  block #7f6d5e (Sveti Nikole).
- **Roofs**: clay tile, mostly weathered: #824945 #8e5e4e (Grnčari), #8f7e7d (Resen), #9e7471
  (Faik Sadiku, overcast), #9c6d55 (Bitola), grey-brown #6c646d. Visual count over 19 roofs:
  orange or red clay tile 16, dark grey or anthracite concrete tile 3 (Velešta, Džepčište,
  Vratnica). Bright new orange tile appears on 4 photos but was not measured in sun.
- **Apartments**: no accepted sample. Visual: red-brick or red-panel towers in Karpoš (2
  photos), white and pastel blocks in Aerodrom (3), a white classicist front (Skopje 2014).
- No shop, office, industrial or farm building was measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| clay-tile house roofs (`#a5492f:.35-.45 #7a3b2a #6b4a3a #3d3f43 ...`: family, semi-detached, small hip, seventies row, large family, small apartment) | as left | weathered tile #824945 #8e5e4e #8f7e7d #9e7471 #9c6d55; anthracite tile on 3 of 19 | add #8e6a5e:.15 (from #a5492f) | measured tile is browner and paler than #a5492f on 5 photos (overcast); keep #3d3f43, which matches the anthracite roofs |
| mkd-old-village-house, mkd-old-quarter-row-house, mkd-old-town-house (roof) | #b5593c:.40-.45 #a5492f:.30 ... | old tile #9c6d55 #6c646d | #9a6a58:.25 #b5593c:.25 #a5492f:.25 #c46a48:.10 #7a3b2a:.15 | old barrel tile reads weathered brown (2 photos) |
| mkd-family-house, mkd-semi-detached-house, mkd-large-family-house (wall) | #f2efe6 #ead9a0 #e8c9a0 #e3c1b4 #d9b36c #c5d2b8 #c47a52 | grey-brown #6f645d #74706b, grey #7c8185, beige #8d8376, red-brown #5e4540 | add #8a807a:.10 and #8a6a60:.05 (from #f2efe6 and #c5d2b8) | grey and taupe render on 3 recent houses (2 photos measured, overcast); red-brown **single photo** |
| mkd-bitola-town-house, mkd-town-shop-house, old-town looks (wall) | #ead9a0 #e8dcc0 #f2efe6 #e3c1b4 #c5d2b8 #d9b36c #b8c7d6 | ochre #967551 #835939, pink #c1a9a0, white lime #c2bfb9 | no change | consistent (3 photos) |
| mkd-unrendered-block-house (wall) | #b5593c:.45 #a5553c:.30 #c46a48:.15 #b8b2a6:.10 | brick or clay block #7f6d5e (old, weathered) | no change | **single photo**, an old house rather than a recent block house |
| mkd-stone-byre (wall) | #b8b2a6 #c9c4b8 #9a938a #d6d6d2 | rubble stone #797466 (house) | no change | darker, but **single photo** of a house, overcast |
| apartments and towers (developer block, sixties block, concrete block) | as current | no accepted sample; visual red-brick towers in Karpoš | no change | not settled |
| shops, offices, industrial, farm | as current | none measured | no change | not settled |

## What the photos cannot settle
- Unrendered hollow-block houses (weight .18): none clearly seen in the sample.
- Apartment blocks and Skopje towers: every box fell in shade or haze; a sunlit set is needed.
- Industrial halls, cooperative farm halls, byres and drying barns: no photo.
- Bright new tile versus weathered tile: the sunlit new tile was not measured, so the weathered
  shift should stay a minority share.
