# Photo colour check: Kuwait (kwt-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../kwt/`): 40 photos from Houses in Kuwait (empty), Streets in Kuwait City
  (empty), Buildings in Kuwait City, Streets in Kuwait, Buildings in Kuwait, Residential buildings in
  Kuwait (empty); 4 box samples and 7 cell readings from about 7 photos; villas all backlit.
- **Second pass** (this folder): Wikimedia Commons only, 2 shared `categoryinfo` calls
  (`../any/api/cats_07.json`, `cats_08.json`) that showed most Kuwaiti town and district names
  missing on Commons (Salmiya, Hawalli, Jahra, Fahaheel, Jabriya, Villas in Kuwait, Residential
  areas in Kuwait, Houses in Kuwait City), then 5 generator calls: Kuwait City (50), Al Jahra (27),
  Ahmadi Governorate (5), Hawalli Governorate (1, a map), Mubarak Al-Kabeer Governorate (1, a map).
  Only 32 suitable files; 32 thumbnails (800 px). No refusal, no STOP. Skipped: 1960s Jahra scans,
  military and ceremony photos, sunsets, birds, logos, maps.
- Mix (32): 12 Jahra views (hospital, governorate offices from a window, roads from a car, a mall,
  a villa garden), 3 Fahaheel and Kuwait City panoramas from a hotel roof, an aerial view, the
  Mubarakiya souq (covered), an old souq shopfront, 2 night photos, 4 sunsets, a farm greenhouse,
  a map and a clinic interior. Sheets `sheets/g0..g24.jpg`; kept `sheets/accepted.txt`.
- **8 readings from 6 photos, all cell-grid readings only** (`bin/cells.py`; boxes not used, as the
  first pass found box placement unreliable on these distant views). Not sampled: the villa garden
  (stone wall in shade, blue cast), the Fahaheel hotel-roof view (strong cyan cast), night and car
  photos. Lightness +-10%; haze and dust in most Jahra photos.
- **Combined: 72 photos, 19 readings from about 13 photos.**

## By class (measured; [2] = added by the second pass)
- **Tan stone or brick** [2]: Fahaheel low blocks #ac8a68 (sun, saturated panorama); Jahra older
  block #806a4f (hazy); first pass Gulf Street #8a705e (high sun, box). Three photos, three places.
- **Sand and beige render** [2]: Jahra hotel #bea480 (hazy); Fahaheel block sand-yellow #c9ab78
  (saturated); Jahra town blocks far #9a8678 (haze). First pass: sand tile #e3d8b0 #e1cfa2,
  apartments #ada28b (aerial, haze).
- **Offices** [2]: Jahra hospital block warm grey-beige cladding #b6aaa5 (morning sun). First pass:
  white-beige office #c9bfb2.
- **Old souq** [2]: plastered wall #bcaf9f (sun). First pass: old courtyard house #b5b2a2.
- **Roofs** [2]: aerial mean of city roofs and walls #7d6f5a (altitude haze, very low weight).
- **Villas**: still no measurable photo. By eye (both passes): beige, pink-beige and brown-brick
  villas in Jahra and Al-Zahra; one red-tiled villa roof edge (Jahra garden photo).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| kwt-stone-clad-villa, kwt-stone-clad-twin-villa, kwt-stone-clad-apartments, kwt-stone-clad-office (wall) | #e4d8bc:.40 #d8c8a4:.30 #ece4d0:.20 #c8b890:.10 | first pass #8a705e (box); **[2]** #ac8a68, #806a4f | #e4d8bc:.32 #d8c8a4:.25 #ece4d0:.15 #c8b890:.13 #a88a68:.15 | a tan-stone share now has 3 photos; **[2]** readings are **cell-grid only**, one saturated and one hazy |
| kwt-sand-brick-villa, kwt-older-brick-block (wall) | #e0d0a8:.40 #d4c298:.30 #c8b488:.20 #e8dcc0:.10 | the same tan readings may be sand brick | no change | cannot tell tan stone from weathered sand brick at this distance |
| kwt-rendered-apartment-building, kwt-flats-over-shops, kwt-shops-with-flats (wall) | creams #e8e0cc ... / #d6ccb6 ... | first pass #ada28b (aerial); **[2]** #bea480, #c9ab78, #9a8678 | no change | readings are warmer than #e8e0cc but haze and saturation explain it; **cells only** |
| kwt-rendered-office-block, kwt-stone-clad-office (wall) | #e8e0cc:.40 ... / #e4d8bc:.40 ... | first pass #e3d8b0 #c9bfb2; **[2]** #b6aaa5 | no change | **single photo** for the greyer cladding |
| flat roofs (all looks) | #d8d4ca / #b5aa98 / #a39f97 families | first pass #8f8773 (aerial); **[2]** #7d6f5a (aerial mean) | no change | both are distant aerial means with haze |
| all villa, government house, workshop and farm looks | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- Villas and twin villas (most of the housing stock): Commons has almost no ordinary Kuwaiti
  housing photographs; the district categories tried do not exist.
- Whether the tan readings are stone, brick or weathered render: all are distant.
- Government housing areas, Ahmadi and farms: no usable photo (Ahmadi Governorate held 5 files).
- Provenance: `provenance.csv` (32 rows).
