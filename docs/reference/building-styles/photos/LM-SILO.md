# Photo colour check: generic landmark look `silo` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. 6 generator calls: Grain elevators in Kansas, Grain elevators in Australia,
  Silos in the Netherlands, Silos in France, Silos in Poland, Grain elevators in Argentina
  (`../any/api/cats_19..20.json`; "Grain silos in the United States/Canada/Germany" missing).
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: Kansas 8, Australia 8, Netherlands 7, France 6, Poland 5 (one in Goerlitz), Argentina 6.
  Unused (6): a black-and-white graffiti photo (Marseille), a black-and-white silage silo (Lunteren),
  an aerial port view (San Lorenzo), an aerial town view (Bram), a dusk shot (Nantawarra), a backlit
  shot (Sublette); Liberal (golden sunset) and Halfweg (patterned cladding) are eye only.
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), lit cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`). `storage_tank` (also matched by the
  look) was not sampled.

## Samples (cell-grid)
- **Pale slip-formed concrete** (USA, Australia, France): Bavaria KS #c0c8c7; Dodge City #d2cbc6;
  Coolidge #c4c6ca; Holbrook (AU) #cac1b4 #c0bbb3; Gulnare (AU) #c2bfbb #c7c6c4; Champagne-Cereales (FR)
  #dcd3ca #ebe1d7; Mietkow (PL) #c9c2c3; Santes (FR) #abb0ae #cdd5d7; Mar del Plata (AR) #a6aaaa;
  Les Sables (FR) #c8b597; manure silos (NL) #b6af9f #c6bfb3.
- **Weathered or older concrete and render**: Port Giles (AU, overcast) #8d8883; Karoonda (AU) #8d867b;
  Tarnow (PL) #77726d #8e8881; Zierikzee (NL) #999d97; Goerlitz (render, mural) #b2a590; Fresne (FR)
  #847c85.
- **Galvanised steel bins**: Gostyn (PL) #aeb2b2 #dcdcda; Planta de Silos (AR) #8a887d #b0ac9e;
  Urdinarrain (AR) #8d9aa1; Mietkow bins #dbd8dc; Eko-Pasz (PL, overcast) #7b7675; Grenola (KS, old
  metal-clad timber elevator) #646060.
- **Roofs and heads**: manure silos grey metal #9699a5; Gostyn dome #869095 #a5abac; Combaning (AU)
  blue-grey metal #6e7d9c; Holbrook headhouse metal (sky reflection) #8290b6.
- **eye** walls (36 usable): pale concrete 18, weathered concrete or render 7, galvanised steel 9,
  painted with murals 2. Roofs (seen on 20): galvanised or grey metal 15, concrete 3, dark 2.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall | metal_ribbed; #b9bcbc:.40 #d6d6d0:.25 #cfc8b8:.20 #8d9193:.15 | concrete 25, steel 9 of 36; lit concrete #c0c4c4-#d2cbc6, weathered #8d867b-#a39d92 | #d0ccc4:.30 #c0c4c4:.20 #b9bcbc:.20 #a39d92:.15 #8a8780:.10 #dcdcda:.05 | concrete elevators outnumber steel bins about 2:1 and read warmer and lighter; add a weathered share; **cell-grid 27 photos + eye 36** |
| wall material | metal_ribbed 1.0 | concrete 25, steel 9 | if materials can mix: concrete_panel or render .65, metal_ribbed .35 | big elevators are slip-formed concrete, not ribbed metal (schema question for the Phase 2 agent) |
| roof | #c4c7c7:.60 #9aa0a4:.40 | grey and galvanised metal #869095-#a5abac, blue-grey #6e7d9c | #c4c7c7:.45 #9aa0a4:.40 #6e7d8c:.15 | add a darker painted-metal share; **cell-grid 4 + eye 20** - minor change |

## Split by region
- Weak. Pale concrete elevators and galvanised bins appear in every country sampled. Europe has more
  older brick or rendered silo towers (Netherlands, Germany, Poland), but they are a minority.

## What the photos cannot settle
- Oil and water storage tanks (white, grey, green paint), which OSM also tags `storage_tank`; Canada's
  painted timber elevators; Asia and Africa: not fetched.
