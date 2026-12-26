# Photo colour check: China (chn-country 0.2.0), second attempt (25 Dec 19:00 UTC)

## What was fetched
- 5 generator calls: Houses in China, Residential buildings in China, Apartment buildings in
  China, Villages in China, Streets in China. 40 thumbnails (800 px) downloaded
  (`provenance.csv`). No refusal.
- Usable for colour: about 30. Dropped: 2 black-and-white (Yangshuo, village street), 1 old
  canal print, interiors and a portrait (Longji family), smog-hazed views.
- Mix: 14 village or rural houses (Beijing hills, Yunnan, Guangxi, Guizhou, Zhejiang, Jiangxi,
  Anhui, Heilongjiang, Liaoning), 8 walk-up blocks (Dalian, Beijing, Wuhan, Ningbo, Xining,
  Hubei), 8 high-rise estates (Jiangsu, Anhui, Nanjing, Chongqing, Shandong), 3 streets with shops.
- Sheets: `sheets/g0.jpg`, `g12.jpg`, `g24.jpg`, `g36.jpg`; boxes `sheets/c1.jpg`; specs
  `sheets/spec.txt`, `spec2.txt` (33 boxes, 25 kept). Tower boxes include windows, so they read
  greyer and darker than the paint; treat lightness as +-15%.

## By class (measured)
- **Rural houses (14)**: grey clay-tile roofs in 9 (#b0afac sky-lit, #7b7879 Lijiang, #757e8b
  Lishui, #818587 Hunan); red-brown or red tile in 3 (village houses in Guangdong/Fujian hills,
  Dalian villa); grey metal 1 (#b9b7bf, Heilongjiang). Walls: grey brick and stone #797263
  (Beijing hills), red brick #aa8b83 (overcast, behind a fence), white render 3, weathered white
  lime #918a84 (Anhui), rammed earth brown 2 (#635755 shaded, Zhejiang; Jiangxi), dark timber 3
  (Guizhou, Guangxi, Yunnan). Loess-buff flat roofs and walls in a Hebei village (#918371).
- **Walk-up blocks (8)**: beige-brown #a69388 (Dalian), pink #9b7b6b (Zhenhai), yellow 2
  (#aab19d under tree tint, #77603d in shade, Wuhan), red brick #796c6a (Beijing), white tile
  #9aa9a3 with added green pitched roofs (Xining; roof sky-lit #b2c3cb), grey-beige render 1.
- **High-rise estates (8)**: white or light grey 5 (#c0c7c4, #c1c5cd, #a4aba8, #9b9fa1, incl
  windows), brown-red with beige bands 1 (Kunshan, #5d5859 shaded), beige-orange 1 (#968875,
  Wuxi), tan 1 (Shandong).
- **Shop streets (3)**: white-tile blocks (Dongguan), red-brick-coloured render #76604b and buff
  brick #87766a (Gansu), painted shop signs dominate ground floors.
- Industrial sheds, offices and farm sheds: none usable (blue steel roofs visible only far off).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| chn-residential-tower-painted, chn-midrise-slab-painted (wall) | #e8dcc0:.3 #d8c8a8:.25 #c8b898:.15 #d8d4cc:.15 #8a6a58:.15 | white/light grey 5 of 8; beige 2; brown-red 1 | #e8e8e4:.25 #d8d4cc:.2 #e8dcc0:.2 #d8c8a8:.15 #8a6a58:.1 #a8705a:.1 | recent estates are mostly white or pale grey; brown-red towers occur |
| chn-walkup-slab-painted (wall) | #e8dcc0:.25 #d8c8a8:.2 #e4d0c0:.15 #c8b898:.15 #d8d4cc:.15 #b8846a:.1 | beige-brown, pink, yellow, grey | #e8dcc0:.2 #d8c8a8:.2 #e4c8b8:.15 #e0c890:.1 #c8b898:.15 #d8d4cc:.1 #b8846a:.1 | yellow ochre blocks seen twice (not in pack); pink deserves a stronger tint |
| chn-walkup-pitched-roof (roof) | #8a3a2c:.5 #b05a3c:.3 #4a5a7a:.2 | green glazed pitched roofs (Xining) | #8a3a2c:.4 #b05a3c:.2 #4a5a7a:.2 #4a7a6a:.2 | green added roofs not covered |
| chn-north-brick-house, chn-courtyard-house-l, chn-farmhouse-north-l (roof) | #9c4a34:.5 #8a3a2c:.2 #4a6a9a:.15 #7a7a78:.15 | grey clay tile in 9 of 14 rural houses | #9c4a34:.35 #6a6a6c:.25 #8a3a2c:.15 #4a6a9a:.15 #7a7a78:.1 | traditional grey tile is common outside the north-east |
| chn-north-brick-house (wall) | #a8523a:.4 #9a4a38:.35 #b8684a:.25 | red brick lighter, pinker #aa8b83; grey brick in Beijing hills | #a8523a:.35 #9a4a38:.25 #b07a6a:.2 #7a7a78:.2 | brick with mortar reads lighter; grey brick villages |
| chn-earth-house, chn-earth-farm-store (wall) | #b89a6a:.4 #a88858:.3 #c8a878:.3 | southern rammed earth brown-pink, darker | #b89a6a:.35 #a88858:.25 #8a7060:.2 #c8a878:.2 | Zhejiang and Jiangxi earth walls are browner |
| chn-grey-brick-courtyard (roof) | #5a5a58:.6 #4a4a4c:.4 | grey tile #7b7879-#818587 | #6a6a6c:.5 #5a5a58:.3 #4a4a4c:.2 | measured tile slightly lighter |
| sheds, offices, podiums, tile-faced looks | as current | 0-1 photos | no change | not settled |

## What the photos cannot settle
- Blue steel factory roofs and coloured sheds: only distant glimpses.
- Ceramic-tile facade shares in self-built village and urban-village houses: few close photos.
- Offices, malls, commercial podiums: no usable photo.
- Regional balance: the north-east, Sichuan and the Pearl River Delta are thin.
