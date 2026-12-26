# Photo colour check: Norway (nor-country 0.2.0), second attempt (25 Dec 2026, from 20:36 UTC)

## What was fetched
- Wikimedia Commons only, 4 generator calls: Houses in Norway (50 files), Wooden houses in Norway
  (50), Houses in Oslo (50), Apartment buildings in Norway (50). 40 thumbnails downloaded (800 px);
  paintings and archive scans excluded at selection. No refusal, no STOP.
- 24 of the 40 photos were sampled (30 samples, `sheets/samples.txt`, `sheets/spec.txt`, boxes in
  `sheets/b/`). Not sampled: distant fjord or village views (Aubosund, Jakobsbakken, Onstad, Rekvik,
  Oslofjord), a building site, a dark edited photo (Lena), boxes on windows, trees or shade.
- Mix: 14 detached or chain houses (Oslo, Risør, Hønefoss, Bergen, Block Watne estates), 5 old
  wooden-town houses (Oslo, Kabelvåg, Vesterålen), 5 apartment blocks, 3 farm or log buildings,
  1 outbuilding.
- Linear-light box means to sRGB; lightness +-10%.

## By class (measured)
- **White, light grey and grey timber, 10 photos**: white #cacbba, #ccd0d4 (block), light grey
  #ccccc8, #bfc0c2, #abaaaa; grey-beige #9d9386, #a9a8a2 (box house); overcast #959692, #757471.
  Light grey and grey-beige are as common as white (6 of 10).
- **Yellow and ochre, 6 photos**: ochre #d49a63 (Vesterålen row), yellow #ecdca9, #86715a (shade),
  render #887b59, #9e8f6a, timber block #f5d89b.
- **Red, 4 photos**: crimson outbuilding #802d37, red #77645b (shade); red houses and boathouses in
  4 distant views, not measured.
- **Brown, dark and natural, 5 photos**: weathered #595440, log #6a5d4d, black (sunlit) #665e54;
  brown-stained and orange-stained houses (Risør, Maridalsveien) visible but boxes failed.
- **Blue and green, 2 photos**: blue #6a7f8f, green #78a77e.
- **Roofs, 7 measurable**: black or dark grey 2 (#3a3f4b, plus 4 dark roofs visual); red tile
  #ab836f, #715041; red metal #ac636d; red-brown #594143. Sod roofs in 3 photos (Heidal, Korsvoll,
  Grefsen garage).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| nor-hvitt-trehus (wall) | #f1efe8:.85 #e9e2cf:.15 | white plus light grey | #f1efe8:.65 #d6d7d3:.20 #e9e2cf:.15 | light grey boards in 3 of 4 white-house photos |
| nor-tomannsbolig, nor-firemannsbolig, nor-rekkehus-tre (wall) | #f1efe8:.40 #8a8f8c:.20 #d2a94e ... | grey-beige #9d9386 #a9a8a2, light grey #bfc0c2 | #f1efe8:.30 #bfc0bd:.20 #a39d92:.15 #d2a94e:.15 #7d2e25:.12 #6f8593:.08 | measured greys lighter than #8a8f8c |
| nor-farget-trehus (wall) | #7d2e25:.25 #d2a94e:.20 #8a8f8c:.20 ... | ochre #d49a63; crimson #802d37 | #d2a94e -> split into #d2a94e:.10 #d49a63:.10 | warm ochre seen in north; red shade not settled (1 photo) |
| nor-ferdighus-1970 (wall) | #4e3a2c:.30 #6b4a32:.12 ... | weathered brown #595440 #6a5d4d | no change | consistent |
| roofs #2f3033/#2a2a2c dominant | as current | dark roofs on most new houses | no change | consistent |
| nor-trehusrekke-by, nor-trehus-forretning (roof) | #a5492f:.55 ... | old tile browner #ab836f #715041 | #a5492f:.30 #8a5a48:.25 (rest as current) | 2 photos |
| nor-stabbur, nor-uthus-graatt (roof) | ... #6f7d4a:.20-.25 | sod roofs common on old farm buildings | keep #6f7d4a; consider .30 on stabbur | sod roofs in 3 photos |
| apartments, offices, industrial | as current | 5 block photos, mixed render and panels | no change | not settled |

## What the photos cannot settle
- Share of red versus white versus yellow houses nationally: red houses were mostly distant.
- Brick blocks, offices, shops, industrial and modern farm buildings: no measurable photos.
- Northern versus southern regional differences: sample too small.
- Absolute lightness: use as relative evidence.
