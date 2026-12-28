# Photo colour check: generic landmark look `glasshouse` (landmarks.json), 28 Dec 2026

## What was fetched
- Wikimedia Commons only. 6 generator calls: Greenhouses in the Netherlands, in Germany, in the United
  Kingdom, in the United States, in Belgium, in Japan (`../any/api/cats_19.json`; "Glasshouses" missing).
- 40 thumbnails (800 px, upload.wikimedia.org), all 200; no refusal, no STOP. `provenance.csv`.
- Mix: Netherlands 7, Germany 8, UK 6, USA 8, Belgium 6, Japan 5. Unused (13): 6 interiors (Kerkrade,
  Kew, Trompenburg, Laken, Shoreline, a strawberry house), 3 old prints or photos (Bristol TN, Ballego,
  Torquay), a night shot (ORNL), a glass-roof close-up (Holland), Linwood (a brick office) and Foster
  (glasshouse hidden).
- Readings: **cell-grid** (`cellsel.py`, 10x10 cells, linear-light mean), daylight cells only.
  **eye** = counted on the contact sheets (`sheets/g0..g36.jpg`).
- Note: glass takes the colour of what it reflects or shows through. Roofs mostly reflect sky; walls
  mostly show plants and shade inside.

## Samples (cell-grid)
- **Glass walls** (seen from outside): Doorn (NL) #737971 #969b9c; Shinjuku (JP) #6a7e8e #688296; Volunteer
  Park (US) #8e98a0 #a5b4c1; Caprington (UK) #858986 #a6acb0; Seymour (US) #7e7e78 #aaa9a7; Osnabrueck
  (DE) #6f6b5e #9b9689; Midzeelhoeven (BE) #a4a5a1 #bfc1c2; Hortus Amsterdam (NL) #778188 #898b83; old
  green-tinged glass (DE) #7e8976; low-sun reflections Glass Pharms (UK) #b0a488 #b8ab89.
- **Glass roofs**: Edinburgh palm house (UK) #c6c3b8 #cecbc4; Doorn #b3b8ba #c0c4c7; Brown University (US)
  #c6c9cb #d1d7db; Breckelenkamp (NL) sky reflection #a4b5cc #abbfd8; Leuven (BE) #bbb7c4.
- **Plastic film and polycarbonate**: polytunnels near Ladenburg (DE) #bab8b2 #d0cfca; garden tent (DE)
  #e5ede7 #f2f4f1; vinyl house (JP) #b1b1bc #b5b5c1; tunnels in Japan reflecting blue sky #4f6e95;
  polycarbonate panels (DE) #b9bbba #aeb5ac.
- **Frames** (eye): white-painted timber or iron 8, grey aluminium 9, brown timber or rusted iron 3.
- **eye** types (27 usable): modern glass with aluminium frames 9, Victorian or white-framed glass 8,
  plastic film tunnels 6, polycarbonate 2, old glass with green algae tint 2.

## Proposal
| part | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| wall (glass) | #cfdcd8:.50 #b8c9c6:.30 #e4ebe8:.20 | walls through glass read mid grey-green #7e8a84-#a6acb0; film white | #9aa6a2:.30 #7e8a84:.25 #b8c4c4:.20 #a4b5cc:.10 #dfe3df:.15 | current palette is far too light for glass walls, which show plants and shade inside; keep a white share for plastic-film houses; **cell-grid 14 photos + eye 27** |
| roof | #dfe6e4:.60 #c4ceca:.40 | sky-reflecting glass #c0c4c7-#d1d7db, sky blue #a4b5cc, film #bab8b2-#e5ede7 | #d6dad8:.40 #c4ccca:.30 #e8ecea:.15 #a4b5cc:.15 | close; add a sky-blue reflection share and a whiter film share; **cell-grid 9** - minor change |
| trim | #d9dcdc | white-painted 8, aluminium 9, brown 3 | no change (or #d9dcdc:.5 #f0f0ea:.3 #6b5a48:.2 if trim takes a palette) | white frames on historic glasshouses read lighter than aluminium |

## Split by region
- Weak by region, strong by kind: commercial glass (Netherlands, Belgium) and botanical Victorian glass
  share colours; plastic polytunnels (Spain, Japan, much of Asia and Africa, tagged `greenhouse` in OSM)
  are milky white. A "polytunnel" variant (white film walls and roof, no frames) would help if the
  library gains a film material.

## What the photos cannot settle
- Almeria and Asian plastic-greenhouse regions: one Japanese tunnel field only. Whether the renderer's
  `glass_curtain` already darkens or reflects (then the light palette may be intended): not checkable here.
