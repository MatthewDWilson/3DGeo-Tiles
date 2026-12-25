# Photo colour check: Netherlands (nld-country 0.2.0), second attempt (25 Dec 18:50 UTC)

## What was fetched
- 6 generator calls: Houses in the Netherlands (50 files, mostly RCE heritage scans), Row houses in the
  Netherlands (0), Apartment buildings in the Netherlands (0), Farmhouses in the Netherlands (15,
  mostly 1950s-70s black-and-white), Terraced houses in the Netherlands (50, many in Hoorn),
  Residential buildings in the Netherlands (0). 40 thumbnails downloaded (`provenance.csv`). No refusal.
- Dropped before sampling: 3 black-and-white or archive photos, 3 views hidden by trees or dusk, 1 snow
  scene. 27 photos sampled, 37 boxes (`sheets/spec3.txt`, `sheets/samples3.txt`, boxes in `sheets/bx3/`,
  `sheets/c*.jpg`). Many boxes were redrawn after checking; those on glass, sky or shade were dropped.
- Mix: 22 terraced rows (1910s to 2020s; 12 in Hoorn), 1 town terrace (Zwolle), 1 villa, 4 farms.
  No apartment block, shop, office or industrial photo. Lightness +-10%; a third is overcast.

## By class (measured)
- **Red and brown brick rows (14)**: sunlit brick incl. mortar is brown-red, not orange-red:
  #876b58, #987866, #a8958c, #8c7b74, #796157; overcast or half-shaded #66544c, #716865, #6e644f,
  #5e5b4c, #646360; very dark interwar brick #45403c, #342e2f. Bright red #9c4a36 never measured.
- **Yellow and buff brick (5 of 19 brick photos)**: #d3bc92 (Wieringerwerf, 1930s polder), #cdab90,
  #a09379 (2021 row), #8a7259, pale #aea39d.
- **Render (4)**: white or cream rows and town houses #b8bec0, #b5b5be, cream #938a7f (overcast).
- **Timber (2)**: dark brown cladding #3f3a33; black-stained shed #212731.
- **Roofs (13 samples)**: dark grey concrete or glazed tile 6 of 13: #39393e, #55595f, #4d4c4f,
  #64686c, #7c7c78, #81796f; red-brown tile 4: #af8576, #815843, #7c6e6e (overcast), #a96a56; old
  mossy pantile #453c33; thatch new #ad8362, old #333232.
- **Farms (4)**: brown-red brick #876b58, #987866; yellow brick (overcast) #767361; whitewashed brick
  #796e6a; thatch, pantile and dark glazed tile roofs.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| nld-rijtjeshuis, nld-vrijstaand-baksteen, nld-twee-onder-een-kap (wall) | #8a4a3a:.3 #9c4a36:.25 #6e3b30:.2 #c9a86a:.15 #b89a6a:.1 | brown-red #876b58-#a8958c; dark brown; buff 5 of 19 | #8a6a58:.3 #7a5a4c:.2 #6e3b30:.1 #8a4a3a:.1 #5a4a44:.1 #c9a86a:.12 #b89a6a:.08 | brick+mortar browner, less saturated; dark interwar brick common |
| nld-jaren30-woning, nld-jaren30-rij, nld-stadswoning-oud, nld-bovenwoningen (wall) | #6e3b30:.4 #7a4a3a:.3 #5a3a34:.3 (+#f2efe6 in oud) | dark purple-brown #716865, #5e5b4c, #45403c, #342e2f | #5e4e48:.3 #6e3b30:.25 #7a5a4c:.25 #45403c:.2 | measured interwar brick greyer and darker |
| same rows (roof) | #a5492f:.35 #b5583a:.15 #3d3f43:.35 #6b4a3a:.15 | dark grey tile 6 of 13; red-brown 4; mossy 1 | #4a4b50:.4 #3d3f43:.1 #8a5a48:.2 #a96a56:.15 #6b4a3a:.15 | dark tile dominates; red tile browner than #a5492f |
| nld-jaren30-woning, nld-jaren30-rij, nld-mansardekap-woning (roof) | #a5492f:.5-.55 #7a3b2a:.2-.25 #3d3f43:.2-.25 | dark glazed tile (Hoorn), red-brown tile | #a96a56:.3 #8a5a48:.25 #4a4b50:.3 #3d3f43:.15 | same as above; glazed dark tile on 1920s-30s rows |
| nld-rij-nieuwbouw, nld-appartement-nieuwbouw (wall) | #8a4a3a:.25 #4a3a36:.2 #3d3a3a:.15 #c9b9a0:.2 #9c4a36:.2 | buff brick #a09379 (2021); grey-beige brick | #c9b9a0:.25 #a09379:.15 #8a4a3a:.15 #4a3a36:.2 #3d3a3a:.15 #8f8a82:.1 | recent rows lean buff and grey, not red |
| nld-hallenhuis, nld-langgevelboerderij, nld-kop-hals-romp, nld-stolpboerderij (wall) | #8a4a3a:.45-.5 #6e3b30:.3 #7a4a3a or #9c4a36:.2-.25 | brown-red #876b58 #987866; yellow brick; whitewash | #8a6a58:.4 #6e3b30:.2 #7a4a3a:.15 #c9b48a:.15 #e6e2d8:.1 | yellow brick and whitewashed farms seen |
| thatch on nld-hallenhuis, nld-rietgedekte-villa, farm looks (roof) | #6b6250:.6 #5a5244:.4 (villa) / #6b6250 share | new thatch golden #ad8362; old dark #333232 | #ad8362:.2 #6b6250:.35 #4a4640:.3 #333232:.15 | new thatch is much lighter; old thatch near black |
| nld-schuurwoning-zwart, nld-schuur-zwart-hout (wall) | #2a2c2e:.6-.7 #3a3d40 or #3a3632:.25-.3 #4a3a36:.15 | #212731, #3f3a33 | no change | matches |
| nld-modern-wit, nld-portiekflat, nld-flat-jaren80, shops, offices, industrial | as current | 0 to 3 photos | no change | not settled |

## What the photos cannot settle
- Apartments (portiekflat, galerijflat, new blocks), shops, offices and industrial halls: no photos;
  two of the six categories were empty.
- Region: 12 of 27 photos are from Hoorn (Noord-Holland); Limburg, Brabant and the north-east are
  barely sampled, so the yellow-brick and dark-tile shares are uncertain.
- Brick values include mortar; a third are overcast and read darker.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
