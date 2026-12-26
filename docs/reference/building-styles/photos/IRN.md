# Photo colour check: Iran (irn-country 0.2.0), second attempt (25 Dec 2026, from 21:57 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the limit): Houses in Iran (30 files), Streets in
  Tehran (50), Residential buildings in Tehran (1, an interior), Streets in Isfahan (50), Streets
  in Shiraz (50), Streets in Tabriz (50). 40 thumbnails (800 px). No refusal, no STOP.
- **7 samples from 5 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, check sheet `sheets/chk1.jpg`). Rule as for Argentina
  (`bin/pickhex.py`); 3 boxes rejected by the rule, 4 dropped by eye (a black-and-white photo,
  a box half in trees, two boxes under coloured lamp light at Laft).
- **The sample is poor for walls.** Most street photos are crowds, traffic, motorways, trees,
  night, sunset or backlit scenes; one is black-and-white, one has a strong green cast (Tabriz
  Amriye). Not sampled for that reason: 27 of 40.
- Mix (40): 8 houses or villages (incl. Abyaneh and Yazd landmarks), 13 Tehran, 8 Isfahan,
  5 Shiraz, 6 Tabriz street views. Lightness +-10%.

## By class (measured)
- **Apartments, Tehran (2 photos)**: buff facade (render or stone, windows in box) #b8b2a8;
  white render, clipped #fffffe; grey render #bfb8b9.
- **Apartments, Tabriz (1 photo, overcast)**: beige-pink render #978983; pitched red-brown roofs
  on the estate (visual).
- **Old buff brick (1 photo, part shade)**: #897d77 (Tehran side street).
- **Adobe (1 photo)**: ruined mud-brick houses #997550. Abyaneh red earth #c47b79 is a single
  listed village and is not used.
- Seen, not measurable: buff brick fronts in Tehran (1063 Street, Akhuni District), stone or
  white fronts over shops (1118 Street), composite-panel shop fronts and big signs (1078 Street),
  terracotta and cream mass-housing blocks (Tabriz Amriye), cream point blocks (Marzdaran).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| irn-brick-yard-house, irn-brick-row-house, irn-shop-row, brick farm and industrial looks (wall) | #d0b080:.40 #c4a070:.30 #dcc090:.20 #b89060:.10 | buff brick #897d77 (shade), buff facade #b8b2a8; seen buff to tan | #d0b080:.35 #c4a070:.30 #dcc090:.15 #b89060:.10 #b8ac98:.10 | 2 photos; a greyer buff is missing; small change only |
| irn-rendered-village-house, irn-rendered-row-house, irn-rendered-older-block, irn-shops-under-flats (wall) | #d4ccbc:.40 #c4bcac:.30 #e0d8c8:.20 #b0a898:.10 | grey render #bfb8b9 | no change | **single photo**; matches #c4bcac |
| irn-mass-housing-block (wall) | #e0d8c8:.30 #d4ccbc:.30 #c8b8a0:.20 #d8c8b0:.10 #c4c8c8:.10 | beige-pink #978983 (overcast) | no change | **single photo**, overcast |
| irn-adobe-village-house, irn-adobe-lane-house, irn-adobe-barn (wall) | #b8a078:.50 #a48c64:.30 #c8b088:.20 | #997550 | no change | **single photo** (ruins); suggests a darker, redder earth |
| irn-classical-facade-apartment, irn-travertine-apartment (wall) | white and cream stone | white render (clipped) | no change | not measurable |
| all other looks | as current | not measured | no change | not covered |

## What the photos cannot settle
- Almost everything: the travertine-fronted infill blocks that dominate Tehran, the dark-brick new
  builds, panel-clad shops, Caspian houses and metal roofs, mountain stone houses and towers have
  no measurable photo.
- A further attempt would need categories of facades or neighbourhoods (for example Tehran
  districts or Iranian apartment buildings) rather than "Streets in"; the 6-call limit was spent.
- Absolute lightness: use as relative evidence.
- Provenance: `provenance.csv` (40 rows).
