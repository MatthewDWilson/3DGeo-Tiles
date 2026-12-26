# Photo colour check: Mongolia (mng-country 0.2.0), second attempt (26 Dec 2026, from 05:35 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call (see
  `twn/api/cats_00.json`; "Ger districts" does not exist under that name). 4 generator calls:
  Houses in Mongolia (15 files), Streets in Ulaanbaatar (44), Apartment buildings in Ulaanbaatar
  (37), Buildings in Ulaanbaatar (50 of 54). 40 thumbnails (800 px). No refusal, no STOP.
- **15 accepted samples from 12 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg` to `bx2.jpg`). Boxes placed with the
  cell grid (`cells.py`) on 13 photos; 13 rejected by the rule (window bands on panel blocks,
  ornament), 4 dropped on inspection: a red roof seen through a car window with a warm cast
  (Kharkhorin road), a log house in shade (Mandal-Ovoo), a box on sky and a box half on a window.
- Not sampled: a night view (Songino Khairkhan), a car interior (city life 12), roads and
  pavements (Denver St, Amarsanaa Rd, Baruun Selbe, Great Mongolian State St, Seoul St), glass
  towers (Ulaanbaatar 003), a graffiti wall, an evening-lit tower (UB mass housing), distant
  views (little house and ger, Altai shepherd's house, Yaarmag).
- Mix (40): 10 houses outside the capital (Dalanzadgad, Orkhon, Ölgii, Sharyngol, Khatgal,
  Mandal-Ovoo), 13 Ulaanbaatar streets, 12 apartment views, 5 other buildings.

## By class (measured)
- **Houses (5 photos, 5 samples)**: whitewashed clay #f1f1ec (Ölgii); brick red-brown #aa8a7b
  (Mandal-Ovoo, sunlit); grey render on a two-storey block #6b6b68 (overcast). Roofs: rusty red
  sheet #9f6755 (Orkhon), red sheet #955f5e (Sharyngol estate), grey sheet #5b6265
  (Dalanzadgad). By eye on 8 houses: roofs red or red-brown 4, grey or black 3, flat earth 1; no
  green or blue roof in any photo.
- **Apartment blocks (6 photos, 7 samples)**: brick walk-up grey-brown #827d7a; brick blocks
  orange-red #855d4c and salmon #a47e6b; beige-brown walk-ups #646053 (overcast); ochre #988260
  (Baganuur); Stalin-era yellow #dec48a. Flat bitumen roofs #706a65. By eye on 12 apartment
  views: cream or yellow 5, brick or salmon 4, white panel 3.
- **Shops (2 photos, 2 samples)**: red-orange ground floor #c87f65; maroon-brown render
  #7c5e53 (Simple 50).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mng-brick-house, mng-brick-townhouse, mng-brick-row-house, mng-brick-farm-house, mng-brick-walkup-block, mng-brick-industrial-hall (wall) | #a4553a:.40 #b86a48:.30 #8a4a36:.20 #c9a57a:.10 | #aa8a7b #855d4c #a47e6b #827d7a | #a4553a:.25 #9a6a58:.30 #b0806c:.20 #8a4a36:.15 #c9a57a:.10 | brick reads browner and less saturated; **4 photos** |
| timber, rendered and brick house looks (roof `corrugated_metal`) | #3a7a4a:.25 #a03a30:.25 #2f5f9a:.17 #7a4a3a:.08 #b9bdc1:.17 #8f969c:.08 | red #9f6755 #955f5e; grey #5b6265; no green or blue seen | #3a7a4a:.15 #a03a30:.15 #9a6258:.20 #2f5f9a:.12 #7a4a3a:.08 #b9bdc1:.12 #5e6468:.10 #8f969c:.08 | red is muted, grey darker; green and blue **not seen but not disproved** (no ger-district photo); **3 photos** |
| mng-rendered-block-house, mng-l-plan-house (wall) | #f3f0e8:.31 #efe6cf:.23 ... | whitewash #f1f1ec | no change | **single photo**, consistent |
| mng-stalin-era-stucco-block, mng-socialist-era-office (wall) | #ecd9a0:.36 #e9c39a:.18 ... | yellow #dec48a; red-orange ground floor #c87f65 | no change | consistent; **single photo** |
| mng-five-storey-panel-block (wall) | #c9c4b8:.40 #b0aca3:.30 #e6e0d2:.20 #a9c8dc:.10 | beige-brown #646053 (overcast); ochre #988260 | add #a8906a:.10 (ochre, from #c9c4b8) | **2 photos**; panel faces mostly rejected (windows) |
| mng-rendered-office-midrise (wall) | #f3f0e8:.30 #e6e0d2:.30 #c9a57a:.20 #8a8f93:.20 | maroon-brown #7c5e53 | add #7c5e53:.10 (from #f3f0e8) | **single photo** |
| flat membrane roofs (blocks, offices) | #9a9c98:.50 #6f7072:.30 #c8c6be:.20 | bitumen #706a65 | #9a9c98:.35 #6f6a66:.45 #c8c6be:.20 | old roofs dark; **single photo** (Alley in UB) |
| timber looks, log house, ger-district sheds, industrial | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Ger-district houses and their painted roofs: none of the categories reached them; this is the
  biggest gap, since those plots make up much of Ulaanbaatar.
- Timber board houses and log houses: two distant or shaded photos only.
- New towers and estate townhouses: only distant views.
- Lightness: the dry, high-altitude sun makes sunlit walls very bright; values are relative.
- Provenance: `provenance.csv` (40 rows).
