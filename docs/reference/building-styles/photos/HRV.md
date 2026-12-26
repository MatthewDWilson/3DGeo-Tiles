# Photo colour check: Croatia (hrv-country 0.2.0), second attempt (26 Dec 2026, from 01:40 UTC)

## What was fetched
- Wikimedia Commons only, 5 generator calls: Houses in Croatia (50 files), Houses in Zagreb (11),
  Apartment buildings in Croatia (16, many holiday-flat adverts, not selected), Streets in Croatia
  (50), Houses in Osijek (0). 40 thumbnails (800 px) downloaded. No refusal, no STOP.
  Provenance: `provenance.csv` (40 rows).
- **45 samples from 25 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule `bin/pickhex.py`; two passes (one box
  re-placed with `bin/cells.py`); 12 boxes rejected by the rule, 10 dropped by eye (shaded walls,
  windows, a backlit lime-green facade at Korenica).
- Not sampled: an interior photo (Croatia P8186072), a dusk photo (Dobrače), close-ups (Plomin
  arch, Šibenik doorway, Grozdije plaque), a sunset-lit estate (Sjenjak, Osijek: strong orange
  cast), a garden hidden by trees (Peklenica), distant or rejected boxes (Hvar town, Zadar tower,
  Medulin, Brgudac stone, Mala Subotica walls).
- Mix (40): **coast and islands 17** (Istria, Kvarner, Dalmatia, Hvar, Šipan), **inland 23**
  (Zagreb 3, Međimurje villages 5, Slavonia 3, Lika 2, Gorski kotar 1, Kordun 1, towns).

## By class (measured)
- **Coastal houses and stone (9 photos, 16 samples)**: limestone and rubble #b4a18a, #b1a692,
  #9d918a; white render #ffffff, #fffffd (sunlit, clipped); pink #b69882, #865d55; ochre #96692d
  (Labin); pale green #dadbcb (Jelsa). Roofs: orange clay #b9764f, #b45a3b, #b95e43, #d5926e,
  sunlit #eec29b, #fbb68c; weathered #a1675d, #ae735e, brown #917358; close-up tile #85381c.
- **Inland village houses (7 photos, 13 samples)**: pale yellow #e1e1bb, peach #f2debd, cream
  #feefd9, pale green #9cbec0 (one photo); bare brick #735743 (one photo); white render base
  #e6e7e0; weathered timber #54493c, dark stained wood #34291c. Roofs: brown-red tile #8f4f3b,
  #875f4a, #835947; weathered brown-grey #957571, #866b71, #776b68; dark brown #584741, #534441.
- **Inland towns and Zagreb (5 photos, 9 samples)**: grey render #939093, beige #b5a18e, cream
  #a29882, grey-pink #928782, ochre #716759 (overcast); Osijek yellow #a4a18d, blue-grey #5b616c,
  dark brown-red brick #614f52; roof dark brown tile #353132 (Zagreb).
- **Apartments**: no usable box (Zadar tower and Medulin rejected; Sjenjak colour-cast).
- No industrial or farm-shed photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| inland tile roofs (`#a8503a:.40 #b5683c:.30 #8f4a3a:.20 #6f5a50:.10`: obiteljska-kuca, cetverostresna, panonska, gradska, dvojna, visestambena, seoska, kuca-s-lokalom and others) | as left | #8f4f3b #875f4a #835947 #957571 #866b71 #776b68 #584741 #534441 #353132 | #8f4f3b:.25 #a8503a:.20 #7a5a50:.25 #5a4844:.20 #b5683c:.10 | all 9 inland roof samples (8 photos) browner and darker than #a8503a; weathered brown-grey common |
| coastal roofs (`#c98a5a #b5683c #b89a78 #9c5a3c`) | #c98a5a:.40 #b5683c:.30 #b89a78:.20 #9c5a3c:.10 | #b9764f #d5926e #b45a3b #b95e43 #a1675d #ae735e #917358 | no change (optionally #b45a3b:.10 from #c98a5a) | measured coastal tiles sit inside the pack's range |
| hrv-dalmatinska-kamena-kuca, hrv-dalmatinska-kuca-u-nizu, hrv-kamena-gospodarska (wall) | #d0c8b4:.40 #c0b8a4:.30 #dcd6c6:.20 #a8a090:.10 | #b4a18a #b1a692 #9d918a | #c0b8a4:.30 #b4a38c:.30 #d0c8b4:.20 #9d918a:.20 | 3 of 3 stone samples warmer and darker than #d0c8b4 (3 photos; old weathered stone) |
| hrv-primorska-kuca-u-nizu (wall) | #f0e0a8:.30 #e8c8a0:.20 #e0a890:.20 #f4f1e8:.20 #c8887a:.10 | pink #b69882; ochre #96692d; pale green #dadbcb | #f0e0a8:.25 #e8c8a0:.20 #e0a890:.18 #f4f1e8:.20 #c8887a:.07 #c8964a:.05 #dcdccb:.05 | ochre (**single photo**, Labin) and pale green (**single photo**, Jelsa) absent from the pack |
| hrv-gradska-kuca-zbukana, hrv-najamna-zgrada, hrv-poslovna-palaca (wall) | #f0e0a8:.30 #f1ead8:.30 #d8d4cc:.10 #e8c8a0:.10 #c8d0b8:.10 #e0b8a8:.10 | grey #939093, beige #b5a18e, yellow #a4a18d, blue-grey #5b616c | add #a8a6a8:.08 and #b5a18e:.07 (from #f1ead8, .30 to .15) | grey and beige town render on 3 photos (Zagreb, Benkovac, Osijek); blue-grey **single photo**, not added |
| village render looks (obiteljska-kuca, panonska, seoska) | #f1ead8 #f0e0a8 #f4f1e8 #e8c8a0 #d8d4cc (#c8d0b8) | #e1e1bb #f2debd #feefd9 #ffffff; pale green #9cbec0 | no change | consistent; pale green rests on **a single photo** and the pack already has #c8d0b8 |
| hrv-kuca-nezbukana (wall) | #b86a48:.50 #c47a54:.30 #a85c40:.20 | bare brick #735743 | no change | **single photo**, overcast, and brick rather than hollow block |
| hrv-drvena-staja (wall) | #6b5a48:.40 #8a7460:.30 #4a4036:.30 | #54493c; stained #34291c | no change | consistent (2 photos) |

## What the photos cannot settle
- Apartments of every period (walk-ups, tenements, new blocks): no usable sample.
- Unrendered hollow-block houses, a common inland sight: no clear photo.
- Industrial halls, barns and block sheds: no photo.
- Slavonia and Zagreb suburbs are thin (one or two photos each); Dalmatian hinterland is absent.
