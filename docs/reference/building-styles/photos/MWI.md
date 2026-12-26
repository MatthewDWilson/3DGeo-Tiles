# Photo colour check: Malawi (mwi-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 6 generator calls: Houses in Malawi (10 files), Streets in Lilongwe (17), Buildings in Lilongwe
  (36), Blantyre (0; the category holds only sub-categories), Villages in Malawi (9), "Blantyre,
  Malawi" (44). 39 thumbnails (800 px) downloaded (only 39 suitable files). Every request returned
  200; no refusal, no STOP. Skipped: two Mozambique (Tete) photos filed under Houses in Malawi, the
  National Archives and 1890s to 1960s Blantyre scans, DPLA prints, `.tif` files, museum objects.
- Mix: 4 house photos (a lakeshore mud-and-thatch beach, the Zomba colonial facade, an earthbag house
  at Rumphi, a village house with people), 14 Lilongwe streets, 12 Lilongwe buildings (Capital Hill
  office slabs, City Centre, hotel, bus station, 2 photos of a building under bamboo scaffolding),
  4 villages (one with a strong colour filter), 5 Blantyre (one is an aircraft in the sky, one a
  mountain view; both unused), 1 sepia print of old Lilongwe (unused). Sheets `sheets/g0..g36.jpg`;
  spec `sheets/spec.txt` (boxes drawn on whole grid cells, read from the grid sheets); kept
  `sheets/accepted.txt`. Provenance: `provenance.csv` (39 rows).
- **19 readings from 12 of the 39 photos**: 7 box samples from 5 photos passed the rule (5 rejected:
  mixed boxes); 12 are **cell-grid readings only** (`cells.py`). Linear-light means to sRGB;
  lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Mud houses**: ochre mud plaster #c29971 (box) with a grey-green lime wash dado #abb599 (box,
  **single photo**). Visual: mud-walled houses under thatch on 4 village photos; burnt brick seen
  only at the foot of a scaffolded building and in far Blantyre houses.
- **Plastered houses**: pale blue paint #8ed0f4 (earthbag house, **single photo**).
- **Shops (colonial and trading centre)**: weathered cream #beb183 and #aa9968 (Zomba, boxes);
  Lilongwe old town cream #b7a790 and #b7ab9a, beige-salmon #c6a986 (Nchesi) (all **cell-grid
  only**); green paint #839170 (Bwaila, box, overcast). Visual: cream arcades in old Lilongwe;
  painted company colours on 3 shops.
- **Offices and hotels**: warm cream #cfb394 and #c9b296 (City Centre, evening); Capital Hill
  concrete #bcb59b; hotel cream #ada7a3 (overcast) (all **cell-grid only**).
- **Roofs**: thatch #bba18a (lakeshore, box); bleached thatch #d8d5d2 (**cell-grid only**,
  **single photo**); dark thatch #807d45 lit and grey #737a7d (**cell-grid only**); green sheet on
  the Zomba building, about #3a5030 (**cell-grid only**, **single photo**); weathered grey-brown and
  rusty sheet #958e83, #a49284 (Blantyre, **cell-grid only**). Visual: rust-streaked sheets on most
  Blantyre houses.
- No measurable burnt-brick house, room row, staff line, estate line, warehouse, tobacco barn or
  granary.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mwi-mud-brick-house, mwi-brick-thatch-house, mwi-brick-kitchen, mwi-granary, mwi-tobacco-barn, mwi-livestock-khola (roof, thatch) | #9a8660:.60 #7d6c4c:.40 (mud-brick house adds sheet colours) | #bba18a; bleached #d8d5d2; grey #737a7d; #807d45 | #9a8660:.40 #7d6c4c:.25 #b8a08a:.20 #8a8580:.15 (scale the thatch part only) | 3 of 4 thatch readings are paler or greyer; only 1 is a box |
| mwi-asian-quarter-shop, mwi-two-storey-shop-office, mwi-owner-flats (wall) | #e8dcc0:.30 #ecd9a0:.20 #f2efe6:.20 #a9c8dc:.10 #b9d6c0:.10 #e6b8a8:.10 | weathered cream #beb183 #aa9968 #b7a790 #b7ab9a; #c6a986 | #e8dcc0:.25 #ecd9a0:.20 #f2efe6:.15 #c8b890:.15 #a9c8dc:.10 #b9d6c0:.05 #e6b8a8:.10 | all 5 readings (3 photos) darker than the pack creams; 3 are **cell-grid only** |
| mwi-mud-brick-house (wall) | #b08a62:.40 #c9a57a:.30 #9a7652:.20 #a8704a:.10 | #c29971; grey-green dado #abb599 | no change | within the palette; the dado is on **a single photo** |
| mwi-plastered-house-l (wall) | ... #a9c8dc:.10 ... | pale blue #8ed0f4 | no change | supports the blue share (**single photo**) |
| mwi-brick-concrete-office, mwi-1970s-flats (wall) | brick plus #c9c2b0; #e4dccb family | #cfb394 #bcb59b #ada7a3 | no change | within the palettes (**cell-grid only**) |
| sheet roofs (corrugated_metal) | #b9bdc1:.30 #8f969c:.30 #8a5a42:.30 #6b4a3a:.10 | rusty grey #958e83 #a49284; green on 1 | no change | rust share already present; green on **a single photo** |
| mwi-burnt-brick-house, mwi-rental-room-row and all brick looks | #a8583a family | nothing measurable | no change | not settled |

## What the photos cannot settle
- Burnt brick, the main wall material of the pack (houses, room rows, staff lines, hostels, barns):
  no photo shows it close enough to measure. This is the biggest gap.
- Rural houses beyond the lakeshore, tobacco barns and granaries: absent; Villages in Malawi held 9
  files, 4 of them archive scans.
- Mzuzu, Zomba town and the tea estates: absent apart from one Zomba facade.
- Absolute lightness: Lilongwe photos are hazy dry-season light; City Centre is in evening sun.
