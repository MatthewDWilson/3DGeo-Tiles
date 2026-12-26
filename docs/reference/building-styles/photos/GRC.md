# Photo colour check: Greece (grc-country 0.2.0), second attempt (26 Dec)

## What was fetched
- 6 generator calls: Houses in Greece (24 files), Apartment buildings in Greece (10), Streets in
  Athens (50), Polykatoikia (0), Houses in Crete (10), Houses in Athens (50). 40 thumbnails downloaded
  (`provenance.csv`). No refusal.
- Dropped before sampling (10): a sepia old print (Aegion), a demolished house, a distant hillside
  village (Crete 2010), a black-and-white staircase (Crete), a monastery with churches (Hermosas casas),
  a construction-site panorama (Zep), a duplicate of the Athens cafe row (1786), two tilted shopping
  streets full of people and signs, and a mural-covered corner (Athens 191).
- **30 photos sampled, 45 boxes** (`sheets/spec3.txt`, `sheets/samples3.txt`; boxes checked with a
  10 x 10 cell probe, `bin/cells.py`). Most photos are in summer sun, so values on sunlit walls are
  bright and shaded walls read 30-40% darker; judge hue more than lightness.
- Mix: 15 houses (8 village or island, 7 town), 7 apartment blocks, 8 Athens neoclassical or town
  facades. Roofs: 6 tile boxes.

## By class (measured)
- **Village and island houses**: white render #f7f4eb (Galaxidi, sun), #c8c6c0, #cac4bf, #c8c9ce
  (Cyclades), #8e8b7f and #8a8a79 (overcast or shade); ochre gable #9f8a81 (Desfina), film photo
  ochre #9d7a55 (1999, single photo); blue-grey shutters #555267.
- **Stone**: grey limestone #949698 (Steiri), grey-brown rubble #7c6f6c (Desfina), honey stone
  #c0a885 (Epirus village), town stone base #a19a8d.
- **Town houses**: beige render #998a70, grey #7f7f7d (shade), beige #9a9591, white #c7c0b6.
- **Roof tiles (6)**: weathered brown #84614e, #916455, #785a4d, grey-brown #807673; sunlit pale
  orange-buff #c5a081, faded pink-buff #b6a19e. None as bright as #b5683c.
- **Polykatoikia (7)**: boxes include balconies and awnings: grey-beige #989287, #918e83, cream
  #a5957d, sunlit beige #ddd6c1, salmon #817168 (shade), yellow #888a73 (shade side), white flats
  #a9b0ae (Kos); concrete grey #6a5e53, #b6b7b6.
- **Athens neoclassical (8 boxes, 6 photos)**: white or grey-white #d7d7d8, #cfcfcf, #9f9e98; cream
  #d3cebd, #b5b3ac, #aba79e, #e8e5dd; ochre #726b5a (shade); pink cafe #b27c82 (single photo).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| clay-tile roofs (monokatoikia-keramidi, mezoneta, didymi, agrotiko-spiti) | #b5683c:.4 #c07a50:.3 #a05a3c:.2 #c98a5a:.1 | weathered brown #84614e #916455 #785a4d; pale buff #c5a081 | #b5683c:.2 #c07a50:.15 #8a5f4e:.3 #a05a3c:.15 #c5a081:.1 #807673:.1 | 4 of 6 tile boxes are weathered brown |
| palio-isogeio, neoklasiko, isogeio-seira, petrino-seira (roof) | #c98a5a:.4 #b5683c:.3 #b89a78:.2 #9c5a3c:.1 | as above | #c98a5a:.25 #b5683c:.15 #b89a78:.2 #8a5f4e:.25 #9c5a3c:.15 | same weathering |
| grc-neoklasiko (wall) | #e6c890:.3 #e8dcc0:.3 #d9a078:.2 #f1ead8:.1 #c8887a:.1 | 5 of 6 white, grey-white or cream; 1 ochre, 1 pink | #f1ead8:.3 #e8dcc0:.25 #dcdcd8:.15 #e6c890:.15 #d9a078:.08 #c8887a:.07 | Athens neoclassical facades are mostly pale; strong ochre and peach over-weighted |
| grc-petrino, petrino-seira, petrino-agrotiko (wall) | #b0a48c:.4 #9c9484:.3 #c4b8a0:.2 #8a8274:.1 | grey limestone #949698, grey-brown #7c6f6c, honey #c0a885 | #b0a48c:.3 #9c9484:.25 #c4b8a0:.15 #9a9a98:.15 #8a7e76:.15 | 2 of 3 stone walls greyer than the pack |
| grc-polykatoikia, -mikri, -pilotis (wall) | cream #f1ead8 #ece8dc #e8dcc0 | grey-beige and cream; salmon and yellow 1 each | #ece8dc:.35 #e8dcc0:.2 #d8d2c6:.2 #e6c890:.1 #e0b898:.1 #d0ccc2:.05 | greyer beige; salmon and yellow are 1 photo each, keep weights small |
| grc-palio-isogeio (wall) | #e6c890:.3 #e8dcc0:.3 #d9a078:.2 #f1ead8:.1 #c8887a:.1 | white render on 5 of 7 village houses; ochre 2 | #f1ead8:.3 #e8dcc0:.25 #e6c890:.2 #d9a078:.1 #c8887a:.05 #ecece6:.1 | whitewash dominates the village photos |
| grc-nisiotiko (wall) | #f8f6f0:.9 #ece6d4:.1 | white #c8c9ce (in shade-lit alley) | no change | matches; **2 photos** |
| shops, offices, industrial, farm sheds | as current | 0 usable photos (shop streets dropped) | no change | not settled |

## What the photos cannot settle
- Flat-roof slabs: no roof views of polykatoikia or plaka houses.
- Shops (ground floors are awnings and signs), offices, industry and farm buildings.
- Lightness: strong sun and deep shade; the pack's light tones are plausible for sunlit render.
- Houses lean to Athens and the mainland; Crete and the islands are thin (2 island photos).
