# Photo colour check: generic landmark look `stadium` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. 6 generator calls: Stadiums in Germany, Stadiums in Brazil, Stadiums in
  Nigeria, Stadiums in China, Stadiums in Spain, Stadiums in Australia (`../any/api/cats_19..20.json`;
  "Stadiums in England", "Football stadiums in Spain" empty; "Stadiums in the United States" holds only
  sub-categories).
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: Germany 7, Brazil 6, Nigeria 7, China 7, Spain 7, Australia 6. Most photos are taken from inside,
  looking at the pitch and the stands; only about 12 show an outer wall. Unused (8): 2 sunset or
  night shots (Augusto Schmidt, Hohhot), a vignetted interior (Abuja), a wet car park with no stand
  (Lagos), a close-up of seats (Eket), 2 distant aerial views (La Maruca, Salto del Caballo) and a
  floodlit evening shot (Baetao).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`). Seat colours are left out.

## Samples (cell-grid)
- **Grey concrete**: Corinthians (BR) #8c8a88 #a5a29f; Luoyang (CN) #888985; Lekan Salami (NG, aerial
  terraces) #948e8c; Castanheiras (BR) #9e9c98 #abaaa9; Serrada (ES, overcast) #707179.
- **White and light render or panels**: GEBERIT-Arena (DE) #b5b1a2 #b9b4a9; Alcalde Navarro annex (ES)
  #a8aaab; Hildesheim frames #d6d6d6.
- **Buff block and sand render**: Alcalde Navarro (ES) #a69473 #b4a079; Gombe and Pantami gates (NG)
  peach render #c4b298 #e5cca8 #f2d9b8.
- **Coloured cladding**: Hildesheim (DE) blue #5d8db8; Wallan (AU) khaki-green shed #786a42; Serrada
  green-painted wall; Western Sydney (AU) dark steel frame under the roof #5d5e5e.
- **Roofs**: SCG (AU) white #c5c7cc #cdced2; Western Sydney #b0b5b9 #bec2c4; Shenzhen University Town
  (CN) silver #c2c9d8 #b9c1d2; Changping (CN) membrane #b2b3b4 (cells to #6d7274); Lekan Salami metal
  #aba79e #b8af9e; Wallan grey metal #949a9d; Wenzhou (CN, dusk) #646e7c.
- **eye** walls (26 usable): grey concrete 9, white or light grey 6, buff or sand 3, peach or yellow
  render 3, coloured metal cladding (blue, green) 3, dark steel and glass 2. Roofs (20 seen): white or
  light grey metal or membrane 12, mid grey 4, dark 3, red 1.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | #bdbab3:.35 #d9d8d3:.25 #8d8f90:.20 #f0f0ec:.10 #3f5d7a:.10 | concrete 9, white 6, buff 3, peach 3, coloured cladding 3 of 26 | #bdbab3:.30 #d9d8d3:.20 #8d8f90:.20 #f0f0ec:.07 #b4a079:.08 #e5cca8:.05 #3f5d7a:.05 #5d6b4e:.05 | current palette fits the concrete and white majority; small buff, peach and green shares appear in Spain, Nigeria and Australia; **cell-grid 12 photos + eye 26** |
| roof | #d6d8d8:.50 #a7abad:.30 #f2f2ee:.20 | light 12, mid grey 4, dark 3 of 20 | #d6d8d8:.45 #a7abad:.30 #f2f2ee:.10 #6d7274:.15 | add a dark share for older steel roofs and dark membranes; **cell-grid 8 + eye 20** - minor change |

## Split by region
- Weak. Concrete and light metal roofs everywhere; one look fits. Seat colours (club colours) dominate
  how a stadium reads from inside, but the look has no seat material.

## What the photos cannot settle
- The outer walls of large modern arenas (glass, coloured facade panels, Allianz-type cushions):
  few exterior photos in the direct files. USA and UK: not fetched.
