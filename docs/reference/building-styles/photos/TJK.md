# Photo colour check: Tajikistan (tjk-country 0.2.0), second attempt (26 Dec 2026, from 18:30 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`any/api/cats_00.json`; "Houses in Dushanbe" and "Streets in Khujand" do not exist, "Houses in
  Tajikistan" has 3 files, "Streets in Tajikistan" none). 4 generator calls: Villages in Tajikistan
  (50 files), Streets in Dushanbe (50), Buildings in Dushanbe (50), Houses in Tajikistan (3).
  40 thumbnails (800 px). No refusal, no STOP.
- Old scans skipped: the Prokudin-Gorsky style ethnographic plates of the 1870s (Pskent, Sudazhin)
  in the Villages category.
- **8 accepted samples from 8 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`). All 14 boxes were placed from the cell grid
  (`../bin/cells.py`); 6 fail the rule (windows in every box on towers and blocks). Their cell
  readings are given below as **cell-grid readings only**.
- Not sampled: 15 mountain and valley views with villages far off (Fan Mountains, Varzob,
  Mullomir, Boboi Vali, Elok, Khishortob, Kazdan, Lolazor), a photo with a strong blue cast
  (ua0141f1b9c) and one with a cyan cast (ubd8a571eef), snowy lanes (panoramio 28, 33, 44;
  Boboi Vali; Elok), tree-lined avenues (Rudaki, Streets in Dushanbe), a demolition site, a
  red-brown fenced mansion (Buildings in Dushanbe 01 and the plain file, colour unreliable), a
  photo with people in front of a dark doorway.
- Mix (40): 20 villages and mountain views, 20 Dushanbe.

## By class (measured)
- **Village and clay houses (3 photos)**: light mud plaster #faeec5 (sun), darker mud plaster
  #664b3a (in partial shade), village walls seen from afar beige #dbcbae. By eye on 8 village
  views: walls beige or white, roofs grey or silver corrugated metal in most, one maroon roof.
- **Dushanbe courtyard houses (1 measured, 4 by eye)**: grey cement-rendered courtyard walls
  #727678 (winter overcast); lanes in panoramio 28, 33, 44 show grey walls and grey roofs.
  Old houses seen from above: grey metal roofs #8e9499 (haze).
- **Town house (1 photo)**: white render #e9e4e4 (Kucha-i-Pavlov, sun).
- **Soviet public and housing blocks (3 photos)**: blue-grey render #8b9eac (public building);
  turquoise render #a1b2aa (old block); cell grid only: cream render about #e8dab0 on a
  Stalin-era block (warm cast), white about #d6d5d4 (Downtown).
- **New towers (2 photos, cell grid only)**: white about #e7e5e5 and cream about #c3bcb2
  (Buildings 25); grey-white about #acaead (Buildings 21, overcast).
- No brick house, shop, industrial or farm building could be sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| tjk-mahalla-courtyard-house (wall) | #d8c8a4:.31 #c8b48c:.23 #e8e0cc:.15 #b8a078:.08 #f2efe6:.23 | Dushanbe lanes: grey cement-rendered walls #727678; grey by eye in 4 photos | #d8c8a4:.26 #c8b48c:.18 #e8e0cc:.15 #b8a078:.08 #f2efe6:.18 #a8aaa6:.15 | grey render on city courtyard walls; **single measured photo** (winter), rest **eye judgement only** |
| tjk-clay-courtyard-house, tjk-clay-house-open-loft, tjk-farm-courtyard-house (wall) | #d8c8a4:.40 #c8b48c:.30 #e8e0cc:.20 #b8a078:.10 (courtyard) | #faeec5 (sun), #dbcbae (far), #664b3a (shade) | no change | consistent; light is the main spread |
| tjk-soviet-admin-block, tjk-white-columned-office (wall) | creams and whites | blue-grey render #8b9eac | add #9aaab6:.10 to tjk-soviet-admin-block (from #d8d0bc) | painted blue-grey public building; **single photo** |
| tjk-stalin-era-block, tjk-two-storey-flats (wall) | include #c8d8d8:.20 (Stalin) | turquoise #a1b2aa; cream about #e8dab0 (cell grid) | no change | consistent |
| tjk-new-residential-tower, tjk-new-housing-block (wall) | creams and whites | white #e7e5e5, cream #c3bcb2, grey-white #acaead (**cell-grid readings only**) | no change | consistent, low confidence |
| house roofs (fibre-cement and corrugated looks) | greys #9a9a94 #84847e #b0aea6 #8a8f93 | grey metal #8e9499; grey or silver in most village views | no change | consistent (1 measured, rest eye) |
| tjk-new-two-storey-house, tjk-new-street-house (roof) | #7a3a30:.40 #3a5a4a:.20 #3f5a7a:.20 #6a4a3a:.10 #5a3028:.10 | one maroon roof seen, rest grey | no change | not settled; new houses not shown close |
| brick looks, shops, industrial, farm sheds | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Brick courtyard and street houses (a large share of new building): none photographed close up.
- Village houses: Commons village files are mostly landscapes; wall and roof colour shares come
  from distant views.
- Khujand and the north are absent; Dushanbe winter photos dominate the courtyard evidence.
- Provenance: `provenance.csv` (40 rows).
