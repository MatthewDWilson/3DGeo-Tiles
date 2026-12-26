# Photo colour check: Papua New Guinea (png-country 0.2.0), second attempt (26 Dec 2026, from 06:41 UTC by the workstation clock)

## What was fetched
- Wikimedia Commons only. Category names checked with the two shared `categoryinfo` calls for the
  six Pacific countries (`any/api/cats_01.json`, `cats_02.json`; "Houses in Papua New Guinea",
  "Houses in Port Moresby" and "Streets in Port Moresby" do not exist). 6 generator calls: Port
  Moresby (50 files listed), Lae (50), Villages in Papua New Guinea (26), Stilt houses in Papua New
  Guinea (6, all old scans), Madang (50), Goroka (25). 40 thumbnails (800 px). No refusal, no STOP.
- **The categories are thin for houses**: most files are maps, climate charts, wildlife, people,
  wartime and 19th-century scans. Of the 40 thumbnails, about 14 show buildings well enough to
  judge, and only 6 gave a box.
- **5 accepted samples from 4 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`). First run 11 boxes; 4 rejected by
  the rule (thatch texture, windows), 2 on sky (Koki market roofs) moved; second run 7 boxes, 5
  accepted. Cell-grid readings (`bin/cells.py`) for the Koki market roof and two thatch roofs.
- Skipped: a colour-cast old print (Eastern Highlands village), a dance group, people at a market,
  a crowd, landscapes, panoramas too small to sample, a pond.
- Mix (40): 12 Port Moresby (city views, Hanuabada stilt village, markets), 13 Lae (mostly thin
  panoramas of roadside buildings), 7 villages, 4 Madang, 4 Goroka. Lightness +-10%.

## By class (measured)
- **Village and bush-material houses (4 photos)**: weathered grey timber #766e66 (Naduri, Kokoda
  Track, overcast); sago-thatch roofs, sunlit, grey-brown to pinkish grey about #a39693, #a88a90
  (Sepik, cells only) and #9a9294 (Fergusson Island, cells only). By eye walls of woven or split
  palm and bamboo are grey-brown, not golden.
- **Stilt houses, Hanuabada (2 photos)**: pale painted walls #8e8f91 (backlit, so too dark); by eye
  white, pale grey and pale blue walls under bare silver iron roofs; the aerial view of the stilt
  village shows nearly all roofs bare silver iron (eye).
- **Town and institutional (3 photos)**: hotel tan tile #a1937c with white render bands (Lae);
  mission hall white wall #89817c (overcast) under a brown roof #736861 (Ukarumpa); market hall
  faded red iron roof about #e39f97 (Koki, cells only, 2 photos of one building).
- **Roofs by eye (city views of Port Moresby, Walter Bay, Goroka)**: mostly bare silver or white
  iron, with a share of red and some green and blue; no measurement possible at that scale.
- Trade stores: Madang store front painted bright yellow and red (signage), not measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| png-bush-material-house, png-village-bush-house (wall) | #b89b6a:.45 #9c8256:.35 #8a6b4a:.20 | weathered grey timber #766e66; grey-brown woven walls (eye) | #b89b6a:.30 #9c8256:.30 #8a6b4a:.20 #8a8178:.20 | **single measured photo** plus eye judgement; golden tones look too warm |
| png-bush-material-house, png-village-bush-house, highlands looks (roof) | #8d7a5b:.50 #77694f:.30 #b5b7b6:.20 (highlands #8d7a5b:.60 #77694f:.40) | sunlit sago thatch #a39693 #a88a90 #9a9294 | add #9c908c:.20 (take .10 from #8d7a5b, .10 from #77694f) | **cell-grid readings only**, 2 lowland photos; highlands thatch not seen |
| png-village-iron-roof-house (wall) | #8a6b4a:.40 #b89b6a:.25 #c9dbe6:.20 #c5d6bd:.15 | grey weathered timber #766e66 | move .10 from #8a6b4a to #7a736b | **single photo** |
| png-low-set / high-set / duplex looks (wall) | #efe8d2:.28 #c5d6bd:.18 #c9dbe6:.16 #f4f1e8:.16 #d8cdb0:.12 #b9c4b0:.10 | white, pale grey and pale blue painted walls (Hanuabada, eye) | no change | palette already matches; backlit reading not usable |
| shared 5-colour iron roof | #b5b7b6:.40 #3f6b4c:.20 #8a5a44:.18 #9c3b32:.12 #35629b:.10 | mostly bare silver; red share; faded red market roof #e39f97 | no change; optionally swap .04 of #9c3b32 for #c87c74 | **eye judgement** plus one building (cells only) |
| png-trade-store (wall) | #efe8d2:.30 #c9dbe6:.20 #c5d6bd:.20 #9c9c98:.15 #e0c36a:.15 | bright yellow and red store front (Madang) | no change | **single photo, not measured** |
| offices, apartments, industrial, plantation looks | as current | hotel tan #a1937c, mission hall white | no change | 1 photo each |

## What the photos cannot settle
- Ordinary town houses (high-set and low-set fibre-cement houses), the most common urban look:
  no category of houses exists and no usable photo was found.
- Highlands houses and thatch: the Goroka files are landscapes and crowds.
- Roof shares: by eye only, from distant city views.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
