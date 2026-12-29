# Photo colour check: lux-gutland-eislek 0.1.1 (Gutland, Moselle, Éislek), regional pass (30 Dec 2026)

## What was fetched
- Wikimedia Commons only. Names checked in the two shared `categoryinfo` calls (`../any/api/cats_*.json`;
  no "Houses in <town>" category exists). 6 generator calls: Farmhouses in Luxembourg, Buildings in Mersch,
  Buildings in Echternach, Buildings in Remich, Buildings in Clervaux, Buildings in Wiltz. 40 thumbnails
  (960 px, the API's `thumburl`), all 200; no refusal, no STOP. `provenance.csv`; sheets `sheets/g0, g12, g24,
  g36.jpg` (index = order in `../bin/lux-gutland-eislek_dl.txt`).
- Mix: 10 farms (Holzem, Oberpallen, Junglinster, Breidweiler, Bour, Hunsdorf, Heisdorf, Leudelange,
  Useldange, one undated), 6 Mersch commune (Mersch, Rollingen, Reckange, Moesdorf), 7 Echternach, 7 Remich
  (Moselle), 6 Clervaux commune (Clervaux, Marnach, Munshausen, Hupperdange, Lieler), 4 Wiltz commune
  (Wiltz, Eschweiler, Selscheid). Unusable: one Remich roofline against cloud, one Clervaux view in leaves.
  Ettelbruck, Diekirch, Vianden and Grevenmacher not sampled (6-call limit).
- Readings: `../bin/boxf.py` boxes (linear-light, darkest 25% and brightest 10% dropped; via `bx.sh`).
  About half overcast; lightness +-15%.

## Samples
- **Village and town fronts** (eye count, 51 fronts in 30 photos): white or off-white 15, cream or pale
  yellow 8, grey, grey-beige or **pale blue-grey 8 (blue 4: Remich x3, Mersch)**, **pink, rose or salmon 6**
  (Echternach, Remich x2, Marnach, Hupperdange, a Remich winery), yellow ochre or orange 5, sandstone ashlar 3
  (Echternach x2, Clervaux), tan or brown 3, oxblood red 1 (Remich), exposed rubble or schist 2.
- **Farms** (10): white, cream or weathered grey-white 6, terracotta-red with sandstone quoins 1 (Holzem),
  raspberry-oxblood with a pink annex 1 (1789 farm), yellow ochre 1 (Junglinster), sage green 1 (Bour).
- White #d4cdc3 (Munshausen, box), #cccbc8 (Hunsdorf farm, sunlit, box). Ochre #c6a57c trimmed, #c89a66
  median (Junglinster farm). Terracotta #a96749 / #a54924 median (Holzem). Raspberry-oxblood #7f4e4d /
  #803839, pink annex #986160 (farm). Pink #a28e8a (Echternach, rue Ste-Claire), #a18783 (Hupperdange,
  overcast), mauve-brown weathered #7c6b5d (Marnach). Pale blue #7d8a98 (Remich, shade). Oxblood #934f46
  and ochre #907c5f (Remich, rue St-Nicolas, shade). All pink and blue readings are overcast or shade.
- **Stone**: grey schist or rubble house #807f7b trimmed / #6f7072 median (Selscheid), weathered ochre-brown
  render #615441 (Selscheid barn end); exposed rubble under renovation (Remich, grey-brown).
- **Roofs** (34 readable): natural or fibre-cement slate on 32; fresh orange clay tile on 1 (Bour,
  #c37c5e median); mossy weathered slate on 1 (Marnach). Sunlit pitched slate #424c58-#555f6b (Hunsdorf,
  the 1789 farm; blue cast from the sky); overcast #717276-#9b9ea0 (Heisdorf, Holzem). Barns under the same
  slate; Leudelange barn grey corrugated sheet.

## Proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| gutland-half-hip-village-house (own), gutland-village-cafe-shop (own) (wall) | #f1efe6:.38 #e6dcc6:.30 #e6d2a3:.14 #d2c0a0:.10 #cfccb9:.08 | white 15, cream 8, grey/blue 8, pink 6, ochre 5 of 51 | #f1efe6:.32 #e6dcc6:.20 #e6d2a3:.12 #cecbc3:.10 #d2c0a0:.07 #d9b2a6:.08 #d8bc84:.06 #b9c6d8:.05 | a pink, a yellow ochre and a pale blue; **eye count, 51 fronts** |
| moselle-town-house (own) (wall) | #e6dcc6:.28 #e6d2a3:.22 #f1efe6:.18 #c9a877:.12 #b9c6d8:.10 #a8503f:.10 | Remich: grey, pale blue x3, pink x2, oxblood, ochre, cream, white | #e6dcc6:.20 #f1efe6:.18 #e6d2a3:.16 #b9c6d8:.12 #d9b2a6:.12 #c9a877:.10 #a8503f:.07 #cecbc3:.05 | pink is the commonest colour after white and cream on the Moselle; **eye count, 7 photos** |
| gutland-row-farmhouse (own) (wall) | as village house | farms: 6 white/grey, terracotta, raspberry, ochre, green | as gutland-long-farmhouse in `../lux-national.md` | |
| eislek-stone-row-house (own) (wall) | #a89c84:.40 #8a8478:.35 #c2b08c:.25 | Selscheid schist grey #807f7b-#6f7072 | #8a8478:.40 #a89c84:.30 #75756f:.20 #c2b08c:.10 | Éislek stone is greyer than buff; **2 photos** |
| eislek-stone-barn (own) (wall) | #8a8478:.40 #a89c84:.35 #6f6a62:.25 | Selscheid; Lamadelaine (Minett) dark grey-brown #6b5e4f | no change | fits; **2 photos** |
| gutland-residence-hip-u (own) | white-led | not seen | no change | |
| roofs of all own looks | #3d424b-led slate | 32 of 34 slate; sunlit #424c58-#555f6b | no change here; see `../lux-national.md` | |

## What the photos cannot settle
- Post-war detached houses and estate houses (0.58 of detached houses): only Lieler, Eschweiler and one
  Mersch row show them; the shares are not read from these photos.
- Pink and pale blue hexes: all in shade or overcast; the shares are firmer than the colours.
- North-south difference within the region: Clervaux and Wiltz show white, pink and grey schist; Echternach
  and Remich show the most colour. 40 photos cannot split the region further.
- Sage green farm render (Bour) is one building; no green entry is proposed.
