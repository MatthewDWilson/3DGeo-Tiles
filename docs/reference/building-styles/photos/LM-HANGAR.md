# Photo colour check: generic landmark look `hangar` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. 6 generator calls: Hangars in the United States, in the United Kingdom, in
  France, in Russia, in Japan, in Germany (`../any/api/cats_19..20.json`; "Aircraft hangars" and
  "Aircraft hangars in the United States" missing or empty).
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: USA 7, UK 7, France 10, Russia 6, Japan 7, Germany 3 (one of them an old aerial of Gleiwitz).
  Many direct files show aircraft or interiors. Unused (9): 5 interiors (Aeroflot, Coast Guard, AATLSE,
  Nagoya, Brandis), a captioned doorway shot (Guantanamo), a black-and-white aerial (Gleiwitz), an
  earth-covered shelter pair (Orlovka), Rendcomb (too distant); Carpentras, Riberac, Chofu, Iruma,
  Helilagon, Lufthansa and North Killingholme are distant: eye only.
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`).

## Samples (cell-grid)
- **White and light grey cladding**: Bruyeres (FR) doors #cfd0ca #d3d4d0; Challes (FR) #ecebe4 #e2e2de;
  Burkes Sheds (UK) #b9c4c6 #bdcac9; Moscow (RU) white render #dad9d9, corrugated panels #bfbdbb #c2c1c2;
  Floyd Bennett (US) cast stone #c1c2b7.
- **Mid grey and grey-green metal**: Arbois (FR) #838479 #86877c; former airfield (UK) #646e73 #657076;
  RAF Gibraltar #757f88 (cells to #aecadc in sun); Champagnole (FR) weathered #a49a91 #b8b6b2;
  Shimofusa (JP, shade) #535e69.
- **Dark green and black** (WWII and Soviet types): T2 hangar (UK) #485247 #394044; Zabelsky (RU) #434842;
  outside view (UK) #2e302e.
- **Beige and khaki**: Puerto Rico ANG (US) #a7a497; car-park hangar (US) beige #a3a2a2; Kobe (JP) khaki
  (eye; cells mixed with sky).
- **Timber**: Uzurano (JP) weathered boards #7a7767 #7c7867.
- **Roofs**: Arbois grey #9c9a90; Bruyeres rusty grey #b3b2af #8a8a88; T2 grey #a7b1ba; Kawamitsu (JP)
  arch #96928b #9b9183; Uzurano rust-brown #63584c; Zabelsky black arch #403b44; Champagnole red;
  Quonset (RU) galvanised; a blue-painted arch (RU) #69798d.
- **eye** walls (31 usable): light grey or white metal 10, mid grey 6, dark green or black 5, beige or
  khaki 5, weathered timber or rust 3, brick or cast stone 2. Roofs (25 seen): grey metal 13, dark or
  black 5, rust brown 3, red 1, blue 1, galvanised arch 2.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | #a9adad:.35 #d6d8d6:.25 #6e7a6a:.15 #8a8f93:.15 #f0efea:.10 | light 10, mid grey 6, dark green 5, khaki 5, timber 3 of 31 | #a9adad:.25 #d6d8d6:.25 #8a8f93:.15 #4f5a4c:.12 #a39a7e:.10 #f0efea:.08 #7a7767:.05 | military green reads much darker than #6e7a6a; beige and khaki cladding is a real share (US, Japan); **cell-grid 20 photos + eye 31** |
| roof | #b8bcbd:.50 #8c8c88:.30 #6e7a6a:.20 | grey 13, dark 5, rust 3 of 25 | #b8bcbd:.40 #8c8c88:.30 #4a4a4e:.15 #63584c:.10 #6e7a6a:.05 | dark painted and tarred arch roofs and rusty sheet are common on older hangars; **cell-grid 9 + eye 25** |

## Split by region
- Weak by region, moderate by age: modern civil hangars are light grey or white everywhere; WWII and
  Cold War military hangars (UK T2, Soviet arches) are dark green or black. One look with a mixed palette
  fits; an "old military" variant would help where OSM tags `military=*` or `historic=*`.

## What the photos cannot settle
- Large modern maintenance hangars at major airports (few exterior photos); Germany (3 files only);
  airship hangars (not fetched).
