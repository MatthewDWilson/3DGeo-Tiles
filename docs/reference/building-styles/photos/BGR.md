# Photo colour check: Bulgaria (bgr-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 4 generator calls: Houses in Bulgaria (22 files, many hotels, huts
  and heritage houses), Houses in Sofia (50, mostly memorial-plaque houses), Apartment buildings
  in Bulgaria (18, many city panoramas), Streets in Bulgaria (50, village main streets).
  40 thumbnails (800 px) downloaded. No refusal, no STOP. Provenance: `provenance.csv` (40 rows;
  `u9659e6c28e.jpg` is "Къщи в село Съботковци", renamed by the download script).
- **23 samples from 16 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; three passes, most boxes re-placed with
  `bin/cells.py` after the first pass fell on windows and eaves; 16 boxes rejected by the rule,
  5 dropped by eye (shade under an overhang, a balcony, a foliage-covered wall, an eave line).
- **The sample is thin.** Village main-street photos are wide views with small, often backlit
  houses; Sofia houses are hidden by trees. Not sampled: Gara Elin Pelin, Bobov dol, Dzhebel
  (two), Sliven, Slivnitsa, Kiten, Pozharevo, Semchinovo, Malo Konare, Nedelevo, Ovcha Kupel
  (three), Krushuna (house under vines), Hristo Danovo (shade side), Krushovitsa and Aprilovo
  (boxes rejected), a Revival shop house (Rural house in Bulgaria) and Yasna Polyana.
- Mix (40): **village streets and houses 22**, **Sofia houses 8**, **towns 4**, **blocks 6**.
- Houses in Sofia E1 and E2 show **the same house**; their samples count as one photo below.

## By class (measured)
- **Village houses (9 photos, 12 samples)**: white #e8ecf0; beige #ead3c2, #c9ad91; pale yellow
  #e9cca7, #b4a792; grey-white #acacac (Съботковци); grey-beige #9b9687 (Lopyan, overcast);
  stone plinth #75736a, stone-faced base #bdab9c (Radilovo). Roofs: weathered red-brown tile
  #887068, #997063 (Strupets); dark brown old tile #4e423d (abandoned house, Vaksevo).
- **Revival timber (1 photo)**: weathered boards #aa917b (Bulgarien2); a second photo rejected.
- **Sofia and towns (4 photos, 6 samples)**: ochre render #917535, #96793e (one house); bare or
  worn facade #a59179 (Ekzarh Iosif); strong red render #c54e40 (Breznik, civic building).
  Roof: brown tile #8a7d75, #806e64 (the same house).
- **Apartments (2 photos, 4 samples)**: beige panel #9f9c97, grey panel #898e8f (Berkovitsa,
  hazy); pink-grey gable #8a838a and red-brown band #7e656b (Pernik).
- No industrial or farm photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| tile roofs of village houses (`#a5492f:.45 #b5593c:.25 #7a3b2a:.20 #6b4a3a:.10`, bgr-single-storey-brick-house, bgr-brick-house-hip; same family on bliznak and others) | as left | #887068 #997063 #8a7d75 #806e64 #4e423d | #a5492f:.30 #b5593c:.15 #8a7068:.25 #7a3b2a:.15 #6b4a3a:.15 | 5 of 5 roof samples (3 photos) are weathered red-brown or brown, none bright; few samples, so a moderate shift only |
| bgr-old-village-house (roof) | #b5593c:.40 #a5492f:.30 #c47a52:.20 #7a3b2a:.10 | #4e423d | no change | **single photo** (an abandoned house) |
| village render (bgr-single-storey-brick-house, bgr-brick-house-hip, bgr-bliznak) | #e8dcc0 #f2efe6 #d6d6d2 #c9c4b8 #ead9a0 | #e8ecf0 #ead3c2 #e9cca7 #c9ad91 #b4a792 #acacac | add #e8cfb4:.10 (peach-beige; from #d6d6d2) | warm peach-beige on 3 photos (Radilovo, Plakovo, Belitsa); otherwise consistent |
| bgr-town-street-house, bgr-town-shop-house (wall) | #ead9a0 #e8dcc0 #f2efe6 #e3c1b4 #c5d2b8 #d9b36c #b8c7d6 | ochre #917535/#96793e; red #c54e40 | add #b8913f:.06 (from #f2efe6) | deep ochre on **a single house** (two photos); strong red on **a single photo** of a civic building, not added |
| bgr-prewar-tenement (wall) | #e8dcc0 #c9c4b8 #ead9a0 #d6d6d2 #e3c1b4 | worn facade #a59179 | no change | **single photo**; within #c9c4b8 once weathering is allowed |
| bgr-brick-cooperative-block, intl precast blocks | #e8dcc0 #c9c4b8 #ead9a0 #d6d6d2 #e3c1b4 | #9f9c97 #898e8f; pink-grey #8a838a, red-brown band #7e656b | no change | hazy or distant (2 photos); panel blocks with painted bands belong to the shared intl looks |
| bgr-revival-house, bgr-revival-row-house (timber share #8a7a6a) | #8a7a6a:.15 (or .10) | weathered boards #aa917b | no change | **single photo**; silvered boards slightly lighter than #8a7a6a |

## What the photos cannot settle
- Bare-brick houses, yard outbuildings and hollow block: none sampled.
- Bliznak twins and three-storey family houses (weights .34, .18): no clear photo.
- New brick-infill blocks, resort blocks, Sofia city centre: no sample.
- Cooperative cowsheds, factories, halls: no photo.
- With 23 samples from 16 photos, all Bulgarian changes rest on very few photos; treat the roof
  shift as a weak hint and the rest as checks that the palette is roughly right.
