# Photo colour check: DR Congo (cod-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 5 generator calls: Streets in Kinshasa (50 files), Buildings in Kinshasa (50), Streets in Goma
  (45), Buildings in Lubumbashi (25), Villages in the Democratic Republic of the Congo (33). The
  shared `cats` call showed "Houses in the Democratic Republic of the Congo" holds 1 file and
  "Houses in Kinshasa" does not exist, so street and building categories were used. 40 thumbnails
  (800 px) downloaded. Every request returned 200; no refusal, no STOP.
- Mix: 15 Kinshasa street views (2013 boulevards, the December 2016 crisis series, Ave Wagenia),
  6 Kinshasa buildings (guest house, 2013 Gombe tower, Lumumba frame, townhouses, commune office,
  party office), 7 Goma streets (wet or dusty, stone and block compound walls), 3 Lubumbashi
  (Belgian-quarter villa, university guest houses, a shop), 8 villages (Bandundu, Katanga, Kongo
  Central, Tanganyika). Unused: roads without walls, crowds, an HDR flood photo, the edited
  teal-sky Kinshasa street, the filtered Lubumbashi villa, the saturated Bandundu view.
  Sheets `sheets/g0..g36.jpg`; kept readings `sheets/accepted.txt`. Provenance: `provenance.csv` (40).
- **12 readings from 9 of the 40 photos, all cell-grid only** (`cells.py`, linear-light cell means
  to sRGB, uniform cells checked on the sheet). No boxes. Lightness +-10%; four readings overcast.

## By class (measured; all **cell-grid only**)
- **Village burnt-brick houses (2 photos)**: Kongo Central #725743 #765b44 #7a5e4a bare,
  #8c5c49 #94674d #ab755a orange-washed; Bantandu #866345 #8d6a4a #836748. Browner and darker than
  the pack's #a8583a.
- **Urban face brick (Goma, 1 photo, wet overcast)**: #c89884 #cc947b #c29b89 (paler, pinker).
- **Mud-plastered village house (1 photo)**: #b37443 #be824a #bd814c (orange, sunlit).
- **Thatch (1 photo)**: #8b725f #8d7860 #907860.
- **Sheet roof (1 photo)**: rusted corrugated iron #c4926a #c09067 (sunlit). Visual: grey new
  sheets on Bomili, dark rust in Kongo Central, red pressed-tile roofs on 2013 Kinshasa townhouses.
- **Town (4 photos)**: Lubumbashi pink-brown textured render #b99d8b #bba293; Gombe 1960s-70s
  tower grey #7b7c7d #838281 and white compound wall #969698 (overcast); bare concrete frame
  #7b8476 #898d7c (overcast); blue-painted shop #8298ad (overcast). Visual: blue-painted shop
  walls in the crisis series, orange and lime-green painted offices, purple-grey guest house.
- No apartment-block, depot, workshop, plank-house or township-row photograph usable.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| cod-burnt-brick-house, cod-plantation-building (wall) | #a8583a:.40 #b86a48:.30 #8f4a34:.20 #c27a55:.10 | village brick #866345 #8d6a4a #765b44 #94674d | #a8583a:.25 #b86a48:.20 #8c6448:.25 #8f4a34:.10 #c27a55:.10 #c4927e:.10 | 6 village readings browner; Goma face brick paler; 3 photos, **cell-grid only** |
| cod-mining-camp-semi, cod-brick-depot (wall brick part) | as above | not seen | same shift, scaled to the brick share | follows the brick look; **not measured** for these types |
| cod-adobe-house, cod-wattle-daub-house, cod-adobe-room-row (wall) | #b08a62:.40 #c9a57a:.30 #9a7652:.20 #a8704a:.10 | mud plaster #bd814c #b37443 | #b08a62:.35 #c9a57a:.25 #9a7652:.20 #a8704a:.10 #b87a48:.10 | orange plaster not in the pack; **single photo**, **cell-grid only** |
| cod thatch roofs (wattle-daub, outbuilding, palm shelter) | #9a8660:.60 #7d6c4c:.40 | #8b725f #8d7860 #907860 | #9a8660:.40 #8c7660:.30 #7d6c4c:.30 | browner, less yellow; **single photo** here, same as 3 Burkina photos; **cell-grid only** |
| sheet-roof looks (block, adobe, brick, rows) (roof) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | rust #c4926a #c09067; grey new sheet seen | #b9bdc1:.30 #8f969c:.25 #8a5a42:.25 #b8885f:.10 #6b4a3a:.10 | sunlit rust lighter than #8a5a42; **single photo**, **cell-grid only** |
| cod-modernist-tower (wall) | #c9c2b0:.40 #d9d0b8:.30 #b5b0a4:.30 | neutral grey #7b7c7d #838281 (overcast) | #c9c2b0:.35 #d9d0b8:.25 #b5b0a4:.25 #a3a3a0:.15 | reads grey, not beige; **single photo**, **cell-grid only** |
| cod-colonial-villa (wall) | creams #e8dcc0 ... | Lubumbashi pink-brown render #b99d8b | no change | **single photo**; a university building |
| all other looks | as current | nothing measurable | no change | not settled |

## What the photos cannot settle
- Kinshasa parcel houses and room rows (the largest share): no close sunlit photograph; the
  pastel-blue and green render shares in the pack stay unchecked.
- Tiled frame blocks and midrises: seen only at a distance.
- Roofs: one sunlit rust reading; new-sheet versus rust shares are unknown.
- Every number is a cell-grid reading; the overcast readings may be 10-20% too dark.
