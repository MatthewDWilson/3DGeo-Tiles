# Photo colour check: chn-south-coast 0.1.1 (Fujian, Guangdong, Guangxi, Hainan, Hong Kong, Macao), regional pass (27 Dec 2026)

## What was fetched
- Wikimedia Commons only. Category names checked in the shared `categoryinfo` calls
  (`../any/api/cats_13..15.json`; "Village houses in Hong Kong", "Qilou", "Streets in Xiamen/Quanzhou/
  Shenzhen" missing or empty; "Villages in Hong Kong" holds sub-categories only). 6 generator calls:
  Streets in Haikou, Streets in Guangzhou, Houses in Guangdong, Tai O, Public housing in Hong Kong,
  Lingnan architecture. 40 thumbnails (800 px), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: 7 Haikou (old-town arcades, streets, 3 rural roads with no houses), 13 Guangzhou streets
  (2005-2026), 11 Guangdong houses (Kaiping Majianglong, Zhongshan former residences 3, Guangzhou
  2 lane houses, Heyuan Nanyuan Hakka village 4, a 1978 farmhouse), 6 Tai O (Hong Kong stilt-house
  village; 1 night, 3 mostly water), 2 Hong Kong public housing (an estate under construction, an
  atrium interior), 1 Panyu ancestral hall. Fujian and Guangxi: nothing.
- Readings: **cell-grid** (`cellsel.py` on `sheets/g*.jpg`), lit cells only. Guangzhou streets are
  hazy and overcast (pink arcades read grey); lightness +-15%.

## Samples (cell-grid)
- **Lingnan grey brick** (added `chn-lingnan-brick-house`): Zhongshan residence sunlit #a6a39b
  (cells #a39f97-#a9a79f), shaded #585956; Kaiping Majianglong #928a84 (lit cells #8e867e-#98908c);
  Guangzhou lane house upper floor #9d9c96; Heyuan Hakka brick wall #908c89 (overcast). Grey with a
  faint warm cast, never the green-grey of #7a8078.
- **Lingnan roofs**: grey clay tile, Heyuan #99948f (overcast, light), Majianglong dark grey (eye).
- Hakka earth walls (Heyuan ruins) #9a8f7e; Zhongshan residence lime render #bcb6a4.
- **Arcade streets (qilou)**: Haikou old town cream-grey #b0ae9e and yellow #c8b894; Guangzhou
  arcades pink, salmon and ochre by eye (haze). Guangzhou walk-ups: grey-white tile #a3a4a1 (2026),
  beige-pink tile (eye). Modern brown wall tile on a 2026 lane house #8a7360 (**single photo**).
- **Hong Kong**: Tai O stilt houses clad in corrugated aluminium/zinc, silver-blue #a2b6c6 (sky
  reflection, **single photo**); Tai O village houses white and cream, far off; Tak Long Estate towers
  pale #d9d9d4-#edece8 with dark bands (under construction, far off).

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-lingnan-brick-house (wall, added) | #7a8078:.45 #6e746c:.30 #8a8e86:.25 | sunlit grey brick #a6a39b; #928a84 and #9d9c96 elsewhere; shade #585956 | #a4a19a:.30 #8e8882:.30 #7a7a76:.25 #6a6a68:.15 | "blue brick" reads neutral to warm grey and lighter in sun; **cell-grid, 4 photos, 3 towns** |
| chn-lingnan-brick-house (roof, added) | #5a5a58:.50 #6a6a6c:.30 #4a4a4c:.20 | grey tile #99948f overcast | no change | one overcast photo; fits the hue |
| chn-arcade-shophouse (wall) | #e8dcc0:.35 #d8d0c0:.30 #e4d0c0:.20 #c8d0c8:.15 | Haikou cream and yellow, Guangzhou pink and ochre (eye) | #e8dcc0:.30 #d8d0c0:.25 #e4d0c0:.20 #d8c490:.10 #c8d0c8:.15 | Haikou yellow #c8b894 and Guangzhou ochre are missing; **cell-grid 1 photo + eye**, low weight |
| chn-urban-village-block (wall) | #f0eee6:.35 #e4dccc:.25 #c8a8a0:.20 #b8b4ac:.20 | grey-white tile; one brown-tiled house | no change | brown tile **single photo** |
| chn-nt-village-house, chn-hk-public-housing-tower (added) | as drafted | village houses and estate towers only far off | no change | not covered |

## What the photos cannot settle
- Fujian (tulou, red-brick Minnan houses) and Guangxi: no listing in these six calls.
- New Territories village houses and Hong Kong public housing blocks close up.
- Pink and ochre arcade hexes in Guangzhou: haze.
- Village roof shares: no drone view.
