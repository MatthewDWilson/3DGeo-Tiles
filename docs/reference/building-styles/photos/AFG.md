# Photo colour check: Afghanistan (afg-country 0.2.0), second attempt (26 Dec 2026, from 18:30 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`any/api/cats_00.json`; "Houses in Kabul", "Apartment buildings in Kabul" and "Streets in
  Mazar-i-Sharif" do not exist). 6 generator calls: Houses in Afghanistan (18 files), Streets in
  Kabul (50), Buildings in Kabul (50), Streets in Herat (17), Villages in Afghanistan (24),
  Streets in Afghanistan (9). 40 thumbnails (800 px). No refusal, no STOP.
- One photo (Afghan houses taken from the Tajik side) shows houses on the Afghan bank of the
  Panj; it is in Afghanistan but was not sampled (distance, foliage).
- **7 accepted samples from 7 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`). All 17 boxes were placed from the cell grid
  (`../bin/cells.py`); 6 fail the rule, and 4 more were dropped on inspection (boxes on windows
  or in shade: the brown office, the Soviet mikrorayon block, a sunlit Kabul house box over a
  window, the upper floor of the suburban house). Those are given as **cell-grid readings only**
  or **eye judgement only** below.
- Not sampled: street scenes full of cars and people (Kabul Street, Herat 2009 x2, Street in
  Herat, Afghanistan street scene 2), streets without close buildings (Kabul street, Deboori,
  Sedarat, Ishkashim), an aerial (Kabul busy street), a square panorama, a construction site,
  a dark 2008 market photo, a blurred mikrorayon photo through a window, distant villages
  (Herat x2, Wardak, Jam, Herat town).
- Mix (40): 13 villages and rural houses, 23 Kabul, 4 Herat streets.

## By class (measured)
- **Mud-brick and adobe houses (5 photos)**: village house #a79c89 (Panjshir-type, sun);
  old Kabul house #ab9d87 (sun); Faryab village #b1a786 (sun, distant); Herat domed houses
  #c0b1a3 (pinkish grey, flat light); Kabul hillside houses #807463 (overcast). All are greyer
  and less yellow than the pack adobe (#c8b08a, #b89c74).
- **New city houses (1 measured, 3 by eye)**: grey cement compound wall #aca89f (suburban house);
  by eye grey render on the villa, cream render on a two-storey house (cell grid about #b0a98e,
  rejected), pink render on a shop house (cell grid about #dbccc3, rejected).
- **Hillside settlements, Kabul (1 measured, 2 by eye)**: turquoise paint #467f7d (in side
  light); by eye bright blue, yellow, pink and green houses on the same hills (Colorful hill
  dwellings, Hillside homes).
- **Apartment blocks (cell grid only)**: new white-rendered block about #c3c4c4; 2000s flats with
  cream and brown bands about #bda48e; the Soviet mikrorayon block reads dark grey-brown, about
  #4f4b4b in overcast and backlight (exposed brick-coloured panels by eye).
- **Commercial (eye judgement only)**: brown and orange-brown cladding with mirror glass
  (brown building, about #4c3c3e on a box that includes windows); orange-red and pink tiled
  towers (Apartments in Kabul street).
- No farm, industrial or container building could be sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| afg-mud-brick-compound-house, afg-two-storey-mud-house, afg-old-city-courtyard-house, afg-village-lane-house and other adobe looks (wall) | #c8b08a:.40 #b89c74:.30 #d4c09c:.20 #a88c68:.10 | #a79c89 #ab9d87 #b1a786 #c0b1a3 #807463 | #c8b08a:.25 #b89c74:.20 #d4c09c:.15 #a88c68:.10 #aa9d88:.30 | dried mud reads grey-beige in 5 of 5 photos |
| afg-domed-mud-house (wall and roof) | adobe as above; roof #c8b48c:.50 #b8a078:.30 #a89878:.20 | Herat domes #c0b1a3 | add #c0b1a3:.25 to wall and roof (taking from #c8b08a and #c8b48c) | pinkish-grey Herat clay; **single photo** |
| afg-hillside-mud-stone-house (wall) | #b89c74:.40 #c8b08a:.30 #a88c68:.30 | mud #807463; painted turquoise #467f7d; blue, yellow, pink by eye | #b89c74:.25 #c8b08a:.20 #a88c68:.20 #8a7e6c:.10 #4a8a88:.10 #3f7ab8:.05 #e0b840:.05 #d8a0a8:.05 | painted hillside houses of Kabul; turquoise from a **single photo**, other paints **eye judgement only** |
| afg-brick-concrete-house, afg-city-row-house, afg-bazaar-shop-house (wall) | #c8c4b8 #d8d4c8 #b8b4a8 #e8dcc0 #f0e8d4 | grey compound wall #aca89f; grey, cream, pink render | no change | consistent |
| afg-prefabricated-panel-block (wall) | #c8c4ba:.33 #b0aca2:.25 #d8d4cc:.17 #9a968c:.08 #e8dcc0:.17 | dark grey-brown, about #4f4b4b (**cell-grid readings only**, poor light) | add #7a6e66:.15 (from #c8c4ba) | weathered Kabul mikrorayon panels; **single photo**, cell grid only |
| afg-mirror-glass-business-centre, afg-market-building | glass greens and blues; tile creams | brown and orange-brown cladding, red-orange towers | no pack change; note for the facade code | **eye judgement only** |
| roofs (flat concrete and mud) | #c8b48c #b8a078 #a89878 | not visible except Herat domes | no change | not settled |

## What the photos cannot settle
- Commons Afghanistan files are thin and old (many 2008 to 2011); recent Kabul building is
  under-represented, and Mazar-i-Sharif, Kandahar and Jalalabad are absent.
- Flat-roof colours were not visible in any usable photo.
- The adobe correction rests on 5 photos taken in various light; it is the one firm result.
- Provenance: `provenance.csv` (40 rows).
