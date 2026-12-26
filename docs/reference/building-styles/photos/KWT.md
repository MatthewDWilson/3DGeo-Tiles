# Photo colour check: Kuwait (kwt-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Kuwait (0, empty), Streets in
  Kuwait City (0, empty), Buildings in Kuwait City (50; mostly Souq Sharq mall and marina, 1980
  and 1991 scans), Streets in Kuwait (50), Buildings in Kuwait (50), Residential buildings in
  Kuwait (0, empty). 40 thumbnails (800 px). No refusal, no STOP.
- **4 samples from 4 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; raw `s1.txt`, `s2.txt`; boxes `sheets/b/`, check sheet `chk1.jpg`).
  Rule `bin/pickhex.py`. The first spec (12 boxes) was redone after the check sheet showed boxes
  on sky and on shaded faces; of the second spec, 2 boxes dropped by eye (Starbucks side wall in
  shade; a distant Al-Zahra villa in shade).
- **7 more readings from the cell grid only** (`bin/cells.py`): Kuwait City government block,
  sunlit sand tile #e3d8b0 #e1cfa2; Al-Shuhada Street office block #c9bfb2 #cbc3b9; aerial view of
  city-centre apartment blocks (Kuwait road), walls #ada28b #aaa28e and flat roofs #8f8773
  #908b78 (hazy).
- Not sampled: 7 views from inside a car or on highways with no buildings, 8 evening photos of
  towers along road 30 (low golden sun, e.g. #be9c74), a tilt-shift photo, a cyan-cast street, a
  greenhouse interior, a night souq street, a night underpass, skylines, a tower under
  construction. The three Al-Zahra villa streets (the only ordinary housing) are backlit: every
  villa face is in shade (#5c5452, #544e4c, #52463d, rejected).
- Lightness +-10%.

## By class (measured)
- **Villas (3 photos, all shaded)**: beige, pink-beige and brown-brick villas by eye; no usable
  reading.
- **Old courtyard house (1 photo)**: lime render #b5b2a2 (partly shaded).
- **Shops (2 photos)**: cream render #b8b39d and #86837d, both overcast and greyed.
- **Offices and government (3 photos)**: sand tile #e3d8b0 #e1cfa2 (cells); white-beige office
  #c9bfb2 #cbc3b9 (cells); tan stone #8a705e (high sun on a low block, Gulf Street).
- **Apartments (1 aerial photo)**: beige #ada28b #aaa28e; flat roofs grey-beige #8f8773 #908b78
  (cells, hazy).
- No industrial or farm photo.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| kwt-rendered-office-block, kwt-stone-clad-office (wall) | #e8e0cc:.40 #f0ece0:.30 #d9cdb4:.20 #d8d8d2:.10 / #e4d8bc ... | sand tile #e3d8b0 #e1cfa2; white-beige #c9bfb2 | no change | readings fit; **cells only** |
| kwt-stone-clad-office (wall) | #e4d8bc:.40 #d8c8a4:.30 #ece4d0:.20 #c8b890:.10 | tan stone #8a705e | no change | **single photo**; could justify a darker tan share later |
| kwt-rendered-apartment-building (wall) | #e8e0cc:.40 #f0ece0:.30 #d9cdb4:.20 #d8d8d2:.10 | beige #ada28b #aaa28e (hazy aerial) | no change | **cells only**, one photo, haze darkens |
| flat roofs of apartments and offices | #a39f97:.50 #8e8e8a:.30 #b8b2a6:.20 | #8f8773 #908b78 | no change | **cells only**, one hazy aerial photo; slightly warmer than pack |
| kwt-strip-shops, kwt-shops-with-flats (wall) | as current | cream #b8b39d #86837d under overcast | no change | 2 photos, overcast; hue fits |
| all villa, duplex, government house, workshop and farm looks | as current | no measurable photo | no change | not covered |

## What the photos cannot settle
- Villas and twin villas (most of the housing stock): the only photos are backlit.
- Government housing areas, Jahra, Ahmadi, farms and workshops: no photo.
- Whether the pack needs a tan or brown stone share: one photo only.
- Provenance: `provenance.csv` (40 rows).
