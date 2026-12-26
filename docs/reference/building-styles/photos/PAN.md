# Photo colour check: Panama (pan-country 0.2.0), second attempt (26 Dec 2026, from 04:30 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Panama (50 files, about 30 of
  them 1900s to 1960s scans, not used), Streets in Panama City (50), Houses in Panama City (empty),
  Houses in Bocas del Toro (empty), Historic District of Panamá (50; Casco Viejo; name checked by
  web search first), Streets in Panama (34). 40 thumbnails (800 px). No refusal, no STOP.
- **18 samples from 13 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Rule as for Colombia
  (`bin/pickhex.py`); 8 boxes rejected by the rule, 14 dropped by eye (windows, shade under eaves,
  sky, a sign, cars, a grey sky-lit tile roof).
- Not sampled: lake and river views (Bocas house 2, Kusapín, Bastimento, Río Chicanaque), a thatch
  hut far off, Boquete panorama, Panama City avenues seen from a car (6), the Casco ruin, tower and
  portrait, Almirante market shed (shade).
- Mix (40): 3 former Canal Zone houses (Gatún), 9 interior or Azuero and Darién houses, 2 Bocas
  del Toro, 10 Panama City streets and suburbs, 7 Casco Viejo, 2 Colón and Chitré streets, 7 other.

## By class (measured)
- **Canal Zone houses (3 photos, all Gatún)**: white boards and render #faf4eb, #e7e4e3; roofs
  pale metal or white #f7f7fb, #eae7e6 (near the sky's brightness); pale green-grey on Bldg 115 by
  eye. None of the three has a red roof.
- **Interior and Azuero town houses (4 photos)**: yellow render #e4ce88 (Veraguas), dull yellow
  #838656 (Monagrillo, with green and turquoise doors); pale green-cream #75826e (Coclé); quincha
  earth render #e0b881 (1 photo). Clay tile on Monagrillo and La Mochila by eye (boxes rejected);
  tan-brown sheet #c2a97d (Veraguas).
- **Timber houses, Darién and Bocas (2 photos)**: turquoise boards #298b78, yellow boards #79784c;
  bright cyan-blue render #1988b0 (Bocas), cream neighbour #b7b7a5.
- **Casco Viejo (3 photos measured, 7 seen)**: white #d9dee2, #b5bcc1; cream #c9c9c0. By eye on 7:
  white or cream 5, yellow 1, terracotta 1; clay tile roofs.
- **Other**: red sheet roof #745658 (Barro Colorado, 1 photo); Colón tenement pale green #75826d
  (overcast). Suburban Panama City (Condado del Rey, Bethania): cream and pink houses with brown
  tile roofs by eye, overcast, boxes failed.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| pan-casa-zona-del-canal (roof) | #7a3b32:.40 #a33a2e:.30 #9a9da0:.30 | pale metal or white #f7f7fb #eae7e6; pale green-grey by eye | #d8d8d4:.35 #b8bcbd:.25 #9a9da0:.15 #9fae9a:.10 #7a3b32:.15 | 3 of 3 Gatún roofs pale, none red; **all 3 from one town**; pale green **eye judgement only** |
| pan-casa-zona-del-canal (wall) | #f2efe6:.50 #e8dcc0:.30 #d8d2c0:.20 | white #faf4eb #e7e4e3 | #f2efe6:.65 #e8dcc0:.15 #d8d2c0:.20 | all 3 white, not cream |
| pan-casa-madera, pan-casa-de-madera-dos-altos (wall) | ... #9cc4a4:.15 #a9c7dc:.15 #5d8fc4:.10 ... | turquoise #298b78, cyan-blue #1988b0 | replace half of #9cc4a4 by #2a8a78:.08 and add #1a88b0:.06 (from #a9c7dc) | measured blues and greens much stronger than the pastels; **2 photos** |
| pan-casa-bloque-zinc, pan-casa-interiorana, pan-casa-de-pueblo-portal (wall) | #e6c25a:.10 #edb98a:.12 ... | yellow #e4ce88 #838656, green-cream #75826e | #e6c25a:.14 #e4ce88:.06 (from #f2efe6) | yellow on 3 of 4 interior photos by eye |
| pan-casa-casco (wall) | #f2efe6:.30 #e8dcc0:.20 #e6c25a:.15 #edb98a:.13 #a9c7dc:.12 #d98a6a:.10 | white #d9dee2 #b5bcc1, cream #c9c9c0; 5 of 7 white or cream by eye | #f2efe6:.38 #e8dcc0:.22 #e6c25a:.12 #edb98a:.08 #a9c7dc:.08 #d98a6a:.12 | restored Casco is mostly white and cream; 3 measured photos |
| pan-casa-campo-quincha (wall) | #f2efe6:.45 #b89a78:.35 #c8ad8a:.20 | earth render #e0b881 | #f2efe6:.40 #b89a78:.25 #d8b07e:.20 #c8ad8a:.15 | **single photo** |
| sheet roofs (pan-casa-bloque-zinc and sharers) | #9a9da0:.35 #b8bcbd:.20 #a33a2e:.20 #7a3b32:.10 #3f6a4a:.08 #8a5a44:.07 | red #745658; tan-brown #c2a97d | add #b8a07a:.05 (from #9a9da0) | **2 photos, one each** |
| suburban, apartments, towers, offices, industrial, farm | as current | no usable sample | no change | not settled |

## What the photos cannot settle
- Panama City barriadas, suburbs and towers: every street box hit windows, cars or shade.
- Canal Zone roofs rest on 3 houses in Gatún; Balboa and Ancón (often red tile) are absent.
- Clay tile colour: 2 photos by eye, no accepted measurement.
- Industrial and farm buildings: no photos.
- Provenance: `provenance.csv` (40 rows).
