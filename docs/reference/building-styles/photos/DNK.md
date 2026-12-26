# Photo colour check: Denmark (dnk-country 0.2.0), second attempt (26 Dec 2026, from 00:55 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Denmark (40 files), Houses in
  Copenhagen (15), Apartment buildings in Denmark (50), Half-timbered houses in Denmark (0),
  Terraced houses in Denmark (2), Farmhouses in Denmark (30, many open-air museum copies, not
  selected). 40 thumbnails (800 px) downloaded. No refusal, no STOP. Provenance: `provenance.csv`.
- **46 samples from 28 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw `s1.txt`,
  `s2.txt`; boxes `sheets/b/`, `sheets/bx*.jpg`). Rule `bin/pickhex.py`; two passes; 23 boxes
  rejected by the rule (timber framing, windows, foliage), 6 dropped by eye (backlit houses at
  Kildebakken and Billund, windows, tree shade).
- Not sampled: ivy-covered block (Danasvej), distant farms (Lolland, Roslev), tower at Brøndby,
  house hidden by trees, modern glass house (Vejlesø), small houses (Bengts gård, Billund 2),
  Fynbohus and Doktorboligen (boxes all rejected), Ommel (rejected).
- Mix (40): 16 village and rural houses (thatched, half-timbered, white-rendered; Zealand, Funen
  islands, Ærø, Jutland), 6 market-town or Copenhagen street houses, 3 newer detached houses,
  3 terraces, 8 apartment blocks (1940s to 2000s), 4 farms. **Ordinary parcelhus estates are
  almost absent** (Commons has few photos of them in these categories).

## By class (measured)
- **Village houses (10 photos, 14 samples)**: white render #edefe3, #e0e1e0, #ced0d5, overcast
  #b2b3af; thatch #5c5048, #584e44, #47443e, mossy #473c34, weathered #746e68, sunlit pale grey-
  green #b4bba4; ochre half-timber infill #66481e (underexposed), ochre band #8f7058; black wood
  #322e2b, sunlit #545659.
- **Red clay tile roofs (5 photos)**: #c57252, #b86459 (sunlit), #9f583d, weathered #996758,
  #997579 (overcast). All lighter and more orange or pink than #a5492f.
- **Dark roofs (4 photos)**: #282b33, #484043, dark brown tile #34211a (overcast); slate #616d7d
  (Copenhagen); grey fibre cement #858489 (farm).
- **Town houses, colour-washed (5 photos, 10 samples)**: red-oxide #9a5647, #8c4a3c (Ærøskøbing);
  ochre #d5b280; orange-brown #836048; pale blue #cfdbe0; green-grey #8d9086; pale grey #cfc7bf,
  #8b8a87 (Christianshavn); yellow #83786d (Gilleleje, overcast). Red brick #bb8370, #6d574f.
- **Apartments (8 photos, 10 samples)**: red brick #9d5634, #cd9c8a (sunlit); yellow brick
  #c0ad8f, #9b8c73, #8c7a5b (overcast); grey brick #b6b3ab; blue cladding #7792b3; roofs red tile
  #996758, dark #484043, #282b33.
- **Newer houses (3 photos)**: white render #c4c3c7, brown wood cladding #6f4f31; terrace yellow-
  grey brick #5b5853 (overcast).
- **Farms (3 photos)**: red-painted barn #593434 (distant); grey fibre cement roof #858489.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| clay-tile roofs (`#a5492f` in murermestervilla, statslaanshus, etagehus, koebstad, byhus, raekkehus-rod and others) | #a5492f:.45-.80 (+#7a3b2a) | #c57252 #b86459 #9f583d #996758 #997579 | replace #a5492f by #b5603f:.45 + #a5492f:.25 + #98685c:.30 of its weight | 5 of 5 tile samples lighter and more orange; weathered tiles pinkish brown |
| thatch (dnk-bindingsvaerk-laenge, dnk-stuehus-hvidt) | #8a7a5c:.70 / .15 | #5c5048 #584e44 #47443e #473c34 #746e68; one sunlit #b4bba4 | replace #8a7a5c by #5e5248:.55 + #746e68:.25 + #8a7a5c:.20 of its weight | 5 of 6 thatch samples darker and greyer than #8a7a5c (6 photos) |
| yellow-brick looks (parcelhus-gul, raekkehus-gul, etagehus-gul, vaerksted, butikstorv) | #cfae6c:.70-.75 #d9c08a:.20-.25 (#b99658:.10) | #c0ad8f #9b8c73 #8c7a5b; grey #b6b3ab | #c4ae88:.40 #cfae6c:.25 #a89878:.25 #d9c08a:.10 | measured yellow brick much less saturated than #cfae6c (3 photos, all apartment blocks; **no parcelhus photo**) |
| red-brick looks (vinkelhus, murermestervilla, raekkehus-rod, etagehus-rod, laenge) | #9c4a36:.60-.75 #a85a40 #7a5238 / #5a3a30 | #9d5634 #bb8370 #cd9c8a #6d574f | #9c4a36:.45 #b47a62:.25 #7a5238:.15 #6d574f:.15 (keep each look's yellow share) | half the red brick reads lighter and pinker (4 photos) |
| dnk-byhus-pudset, dnk-koebstad-butikshus (wall) | #d2a94e:.35 #f1efe8:.20 #c9897a:.15 #7d2e25:.10 #e3cf8c:.20 | red-oxide, ochre, pale blue, green-grey, pale grey | #d2a94e:.25 #f1efe8:.15 #e3cf8c:.15 #c9897a:.08 #9a5647:.12 #7d2e25:.05 #cfdbe0:.08 #8d9086:.06 #cfc7bf:.06 | red-oxide wash between the pack's pink and dark red (Ærø); **pale blue and green-grey each rest on a single photo** |
| black wood looks (sort-traehus, taet-lav-trae, lade) | #2a2a2c:.40-.60 #3a3a3a #3a2d24 | #322e2b; sunlit #545659 | add #4e5053:.15 (from #2a2a2c) | sunlit black boarding weathers grey (2 photos) |
| dark roofs (#2a2a2c, #2f3033), fibre cement #8c8c88, white render #f1efe8 | as current | #282b33 #484043; #858489; #edefe3 #e0e1e0 #ced0d5 | no change | consistent with the pack |
| dnk-taet-lav-trae (wall) | #2a2a2c:.40 #4e3a2c:.35 #5a5f58:.25 | brown boards #6f4f31 on a new house | no change | **single photo**, not a cluster house |

## What the photos cannot settle
- Parcelhus and vinkelhus estates, the largest house class: no photo shows one clearly.
- Industrial sheds, pig houses, offices and shopping parades: no photo.
- Yellow versus red brick shares: the sample is too small and leans to old villages.
- Absolute lightness: strong sun on most photos, overcast on four; use as relative evidence.
