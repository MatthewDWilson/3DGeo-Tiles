# Photo colour check: South Aegean islands (grc-south-aegean 0.1.0, 28 Dec 2026)

## What was fetched
- 6 category calls: one categoryinfo check of 24 names (Buildings in Naxos (town), Mykonos (town), Kos (town),
  Streets in Naxos (town) do not exist; Oia has 0 files), then 5 generator calls: Houses in Naxos (27 files),
  Houses in Santorini (50), Houses in Symi (31), Houses in Lindos (21), Churches in Santorini (50).
- 40 thumbnails (`provenance.csv`): Naxos 9, Santorini houses 9, Symi 9, Lindos 5, churches 8 (7 Santorini, 1 Symi).
  No refusal, no STOP. Missing: Rhodes town, Kos, Mykonos, Paros (no call left), so the Dodecanese towns are thin.
- 82 boxes in two rounds (`sheets/spec1.txt`, `spec2.txt`; results `samples1.txt`, `samples2.txt`; overlays `sheets/b/`).
  The contact sheets look brighter than the files: many "white" boxes fell in shade (#979695, #a5a9b1, #626768)
  (hue only); shaded or off-target boxes were dropped on inspection of the overlays.

## Samples kept (file, box, hex, what)
| file | box | hex | what |
|---|---|---|---|
| Santorini721; Simi_Case; Apeiranthos; Greek_house | | #f4f4f6 #f1f5f6 #d2cfd3 #e0deec | white walls in sun (last one cool cast) |
| Reknown_blue_domes (Firostefani) | .60,.50,.72,.65 | #f0eae3 | church wall, sun |
| Pyrgos; Megalochori_6 | .42,.62,.68,.78; .16,.26,.33,.37 | #ccb59d #c6b4a4 | cream-apricot renders |
| House_in_Oia | .02,.65,.15,.88 / .72,.60,.82,.80 | #c4998c / #ecddcb | pink render / pale apricot |
| Fira; Kato Sagkri 8618; Santorini721 | | #9d6f67 #b7968d #aa9fa1 | red-pink, peach, beige-pink render |
| Colorful_houses_Symi_2 | .115,.733,.156,.772 / .766,.624,.792,.686 | #e5d4b0 / #dfd7bc | cream-yellow fronts |
| Simi_Case_caratteristiche | .40,.398,.443,.43 | #fce5c1 | pale yellow front, noon |
| Ano_Symi_2014; Simi_Case | .55,.25,.60,.35; .88,.76,.95,.83 | #c5b490 #7d6d69 | ochre front; salmon front, half shade |
| 20210715_7419 / Upper_town_of_Symi | .45,.55,.75,.80 / .10,.30,.30,.55 | #9f826c / #6b574c | brown rubble stone |
| Simi_Case / Church_Vothonas | .76,.70,.85,.78 / .40,.60,.55,.75 | #777d81 / #827776 | grey ashlar / stone with mortar |
| Symi_2 x2; Lindos2a | .22,.90,.33,.915; .47,.665,.57,.68; .68,.605,.78,.625 | #976048 #876859 #864e3d | tile roofs |
| Lindos2a; Lindos11; Agia_Faneromeni | | #afa296 #d6c6b6 #d3cdc7 | flat roofs from above; white vault (overcast) |
| Greek_house; Korfos x2; Megalochori; Imerovigli gate; Blue_doors_Symi | | #143470 #064790 #42679b #055693 #203f7c #2f4a6a | blue doors |
| Pyrgos door; DSCN1237 shutter | | #60554f / #675d57 | natural / brown wood |
| 8618 door | .54,.25,.60,.36 | #8b7e7d | oxblood door (mixed light) |
| St_Spirou x2; Vothonas; St_Artemios | | #115eb8 #6ea9d4 #0c52c0 #6b87a9 | church domes (deep, light, deep, hazy) |

## Counts by eye (40 photos; joinery counted per house)
- House walls: Naxos almost all white (old Kastro mansions faded ochre or stone); Santorini 4 white, 5 coloured
  (cream, apricot, pink, red-pink); Lindos about 90% white cubes plus a few yellow neoclassical; Symi about 80%
  colour-washed (cream, yellow, ochre, salmon, lilac-blue), 10% grey stone, 10% white, all with white pilasters.
- Joinery (about 22 houses): blue 9, brown or natural wood 5, oxblood or red-brown 4 (mostly Naxos), green 2 (Symi
  shutters), turquoise 2. Santorini leans blue, Naxos brown and oxblood, Symi green, brown and blue.
- Roofs: Cyclades flat, whitewashed at parapets; Lindos flat roofs are buff-grey pebble plaster, not white; Symi
  nearly all hipped or gabled red-brown tile. Churches: blue domes 4, white 3, red tile 1 (Symi).
- Dodecanese vs Cyclades: Symi is colour-washed neoclassical under tile; Lindos is Cycladic but with buff roofs.

## Proposal (apply nothing here)
| palette | current | photos | proposed | why |
|---|---|---|---|---|
| WHITE | f7f6f1 .78, efe9dc .14, e6e2d8 .08 | neutral to cool whites f4f4f6, f1f5f6, f0eae3, d2cfd3 | #f6f6f3:.70 #eeebe4:.18 #e2e0dc:.12 | whites read neutral, not cream; small change |
| JOINERY | 2f5fa8 .32, 3a7a4c .16, 7a3b2e .14, 6b4a30 .24, 3a8fa0 .14 | blues deeper (143470 to 42679b); green rarer | #1f4f96:.30 #42679b:.12 #6b4a30:.22 #7a3b2e:.18 #3a7a4c:.10 #3a8fa0:.08 | blue 42% of doors, two shades; green only Symi |
| COLOURED | e3d3b0 .3, d8a65a .25, c46a4a .2, efe9dc .15, b8b0a2 .1 | pale ochres, apricot, salmon-pink; no saturated d8a65a or c46a4a | #e6d6b0:.28 #e3c58e:.20 #dab59c:.20 #c4968a:.15 #b0705f:.07 #efe9dc:.05 #c8c8d0:.05 | measured hues are paler; lilac-blue from Symi by eye only |
| STONE | b8b0a2 .45, a89c86 .35, c4b8a0 .2 | warm brown rubble 9f826c, 6b574c; grey ashlar 777d81, 827776 | #a8907a:.35 #b8b0a2:.25 #8f8478:.25 #9a9a98:.15 | stone is browner and greyer than drafted; 4 readings |
| WHITE_ROOF | ecebe6 .55, d8d4cc .3, bdb8ae .15 | Cyclades white; Lindos buff afa296, d6c6b6 | #ecebe6:.45 #d8d4cc:.25 #cbbfb0:.20 #b0a496:.10 | Dodecanese flat roofs buff pebble (Lindos, 2 photos) |
| TILE_ROOF | b5552e .6, 9a5a44 .3, 8a8d8f .1 | weathered 976048, 876859, 864e3d; nothing as bright as b5552e | #9a5a44:.40 #a8683f:.25 #8a5a4a:.25 #8a8d8f:.10 | same finding as grc-country; 3 readings |
| CHURCH_WALL | f6f5f0 .85, ece8de .15 | white, but Vothonas stone-and-mortar, Symi ochre | #f4f2ec:.75 #e9e5dc:.13 #9a8c80:.07 #e3cfa0:.05 | stone and ochre each single photo |
| CHURCH_ROOF | 2f5fa8 .6, ecebe6 .28, 9a5a44 .12 | domes 115eb8, 0c52c0 deep; 6ea9d4 light; white 3 of 8 | #1a5bb5:.40 #6aa0d0:.08 #ecebe6:.37 #9a5a44:.15 | blue is deeper; 7 of 8 churches are Santorini, so blue is likely over-sampled; Dodecanese use tile or white |
| CHURCH_DOOR | 2f5fa8 .5, 6b4a30 .35, 7a3b2e .15 | doors too small or dark to measure | keep; if changed, blue #1f4f96 | no evidence |

## Look shares
- Coloured looks look too rare for the Dodecanese (Symi about 80% coloured under tile): suggest detached
  chromatisto + keramidi 0.14 -> about 0.20, attached neoklasiko + limani-seira 0.22 -> about 0.30. Judgement:
  needs Rhodes town and Kos photos to settle. White shares are right for the Cyclades (Naxos, Lindos).
- Stone looks (0.10) are plausible (Kastro mansions, field houses, Symi side walls).

Applied in full to grc-south-aegean 0.1.0 before its first release; the coloured looks' shares were raised a little (detached 0.07 to 0.10, harbour rows 0.10 to 0.14).
