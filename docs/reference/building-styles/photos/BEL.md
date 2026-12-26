# Photo colour check: Belgium (bel-country 0.2.0), second attempt (25 Dec 2026, from 20:36 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls: Houses in Belgium (50 files), Houses in Antwerp (50),
  Houses in Ghent (50), Houses in Brussels (0), Terraced houses in Belgium (0), Streets in Brussels
  (0). 40 thumbnails downloaded (800 px). No refusal, no STOP.
- 23 of the 40 photos were sampled (36 samples, `sheets/samples.txt`, `sheets/spec.txt`, boxes in
  `sheets/b/`). Not sampled: 10 Antwerp/Ghent "panoramio" photos with black frames, toning or strong
  saturation (heavily edited), 3 black-and-white heritage photos (Ghent), 4 distant or no-house views.
- Mix: 13 Walloon village and small-town houses (Havré, Oizy, Hamois, Soiron, Theux, Profondeville,
  Héron, Angre, Aubechies, Baronville), 4 Flemish village or farm houses (Rijmenam, Aaigem), 5 city
  terraced houses (Antwerp, Ghent), 1 suburban house. Flemish post-war brick villas and semi-detached
  houses, the pack's heaviest looks, are almost absent: Brussels categories were empty.
- Linear-light box means to sRGB; lightness +-10%; boxes on windows, sky or shade dropped.

## By class (measured)
- **Brick, 10 photos**: red-brown, lighter and browner than the pack: sunlit #948174, #a58274,
  #976541, #a56c5c, #b69685 (polychrome); overcast or shaded #584543, #685951, #574a42; one red-painted
  front #883e2e; yellow brick (Antwerp, 1 photo) #867f6a.
- **Whitewash and painted brick, 8 photos**: white to cream #c5c4bf, #d3c8b3, #a6ada4, sky-lit
  #9aa1a1, #8ea3bd, #a2afb0. Common in Walloon villages (5 of 13).
- **Render, 4 photos**: cream #eed9bf, pale grey #8899a6 (overcast), pink (Héron, shaded, visual
  only), yellow (Havré, visual only).
- **Stone, 4 photos**: sandstone #876a44 (Soiron), limestone #9a928c, dark schist barn #3e3f3a.
- **Roofs, 15 measurable**: dark slate or dark concrete tile 9 (#7f7d85, #60636b, #667484, #4e5051,
  #666567, #4c463b, sky-lit tile #586472, #495460, dark brown #2e241b); red-orange clay 5 (#ca8881,
  #a05a3f, #70574c, #884a3a, Aubechies orange visual).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| bel-villa-brique-rouge, bel-rijwoning-brique, bel-halfopen-brique, bel-winkelhuis-brique (wall) | #9c4a36:.30-.40 #8a4a3a:.20-.25 #6e3b30 #b5583a ... | brick + mortar browner and lighter: #948174 #a58274 #976541 #a56c5c | #9a6a55:.30 #a5735c:.20 #8a4a3a:.15 #6e4a40:.15 #9c4a36:.10 #c9a86a:.10 | all 5 sunlit brick samples lighter and less red than #9c4a36 (same finding as France) |
| bel-maison-ouvriere (wall) | #7a4034:.40 #6e3b30:.35 #5a3a34:.25 | Ghent/Antwerp terraces: dark red-brown #584543 #685951, painted #883e2e | #6e4a40:.35 #7a4034:.25 #5a3a34:.20 #883e2e:.10 #e6e1d5:.10 | painted fronts and browner brick; 3 photos |
| bel-fermette, bel-hoeve-langgevel, bel-ferme-carree (wall) | #9c4a36:.40-.45 #8a4a3a #f2efe6:.20-.40 ... | Walloon village farms and houses mostly whitewashed brick or stone | raise whitewash: #f2efe6:.35 #c9c6bd:.10 #9a6a55:.30 #8a4a3a:.15 #9c4a36:.10 | 5 of 13 Walloon photos whitewashed |
| bel-maison-pierre-ardenne, bel-ferme-pierre-ardenne (wall) | #8f8a82:.40 #a39a8a:.30 #b8ad98:.20 #7a756e:.10 | schist #3e3f3a, sandstone #876a44, limestone #9a928c | add #4a4844:.15 and #8a6e4c:.10 (from #a39a8a and #b8ad98) | dark schist and brown sandstone not in palette; 3 photos |
| looks with roof #a5492f:.30-.50 (tile) | #a5492f:.30 #7a3b2a:.20 #3d3f43:.35 #6b4a3a:.15 | dark roofs 9 of 15; red tile browner #70574c #884a3a | #3d3f43:.35 #5a6068:.15 #a5492f:.15 #8a4f40:.20 #6b4a3a:.15 | dark slate/tile majority; bright red only on 2 roofs |
| slate looks (#4a4f57/#3d3f43) | #4a4f57:.60 #3d3f43:.40 | slate #7f7d85 #60636b #667484 #4e5051 | #5a6068:.45 #4a4f57:.35 #7a7c84:.20 | measured slate lighter (sky reflection) |
| apartments, offices, industrial, recent dark-brick looks | as current | 0 photos | no change | not covered |

## What the photos cannot settle
- Flemish post-war brick villas, semi-detached pairs and recent dark-brick houses (the largest
  detached and attached looks): Commons categories empty or edited; brick evidence is from old houses.
- Brussels (0 files) and apartments, offices, industrial: no evidence.
- The edited Antwerp/Ghent photos show many painted fronts (white, cream, yellow, pink); not measured.
- Absolute lightness: use as relative evidence.
