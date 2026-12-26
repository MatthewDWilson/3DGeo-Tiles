# Photo colour check: Austria (aut-country 0.2.0), second attempt (25 Dec 2026, from 20:36 UTC)

## What was fetched
- Wikimedia Commons only, 6 generator calls (one request each): Houses in Austria (21 files),
  Houses in Vienna (8), Apartment buildings in Austria (5), Farmhouses in Austria (5), Houses in
  Lower Austria (21), Houses in Tyrol (0). 40 thumbnails downloaded (800 px). No refusal, no STOP.
- 33 of the 40 photos were sampled (57 samples, `sheets/samples.txt`, boxes in `sheets/spec.txt`,
  drawn in `sheets/b/`). Not sampled: paintings excluded at selection; hut/garage, 1970s magazine
  style prints, vignetted (Duckionary), shaded or distant views (Mayerling, Graz landscape, Saalfelden).
- Mix: 10 old burgher or town houses (Hadersdorf, Klagenfurt, Klosterneuburg, Linz, Perchtoldsdorf),
  8 village street houses and press houses (Lower Austria), 6 Vienna houses and tenements, 3 alpine
  or rural houses, 2 recent prefab houses, 1 row-house street, 1 apartment block, 2 workers' houses.
  Lower Austria and Vienna dominate; Tyrol, Vorarlberg, Styria and Carinthia (except Klagenfurt) thin.
- Samples are linear-light box means converted to sRGB. Exposure varies; treat lightness as +-10%.
  Boxes with luminance spread above 0.25 or that hit sky, windows or shade were dropped.

## By class (measured)
- **Old town and village houses (render), 24 photos**: yellow or ochre 13 of 24 (Hadersdorf
  #bcb884, #cab471; Kleinzell #ac9963; Strass #cab190; Wiedner Gürtel #a9896c, #ac8463; Klein-
  Neusiedl #a29d84; Gumpoldskirchen cream #b3a888; light #ebe1c4, #e6ddc4); white or pale grey-blue 7
  (#b0ada8, #c4d3d9, #becfce, #b5bfc9, #c5c3bd); grey or grey-beige 5 (#878787, #7d7f7e, #a59b91,
  #697675); pastel accents 3 (pink #c9b7b7, mint #9caea8, pale blue #b2b8be); orange 1 (#d3b18a).
- **Roofs, 20 measurable**: red-brown clay tile 12 (#824135, #9c5643, #826159, #806670, #816262,
  #72554e, #937061, #6e4b30, weathered #917c7b, alpine #87717e; new/bright only #cc9782, #bf947f);
  mid-grey slate, fibre cement or metal 8 (#74716d, #757d82, #6a6d7b, #74707a, #858484; sky-lit
  slate #8699af).
- **Alpine house (1 photo)**: dark timber upper storey #3d2c2f over white render.
- **Recent houses (2)**: white render with anthracite trim; not measurable cleanly.
- **Apartments, offices, industrial, farm buildings**: 0 to 2 photos each, not measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| aut-old-town-buergerhaus, aut-town-shop-house (wall) | #ead9a0:.25 #e8dcc0:.20 #f2efe6:.15 #e3c1b4:.12 #c5d2b8:.10 #d9b36c:.10 #b8c7d6:.08 | yellow/ochre dominant and more saturated than #ead9a0; grey-blue whites | #d6bf78:.30 #e8dcc0:.15 #f2efe6:.12 #c9cfd2:.12 #e3c1b4:.10 #c5d2b8:.08 #b8c7d6:.08 #c98f5e:.05 | 13 of 24 old renders yellow/ochre; mean sunlit yellow about #c4b47a |
| aut-village-street-house, aut-altes-landhaus (wall) | #f2efe6:.35 #ead9a0:.25 #e8dcc0:.20 ... | same yellow share; pale grey-blue whitewash on press houses | #f2efe6:.25 #d6bf78:.25 #e8dcc0:.15 #c9d3d8:.15 #c5d2b8:.10 #e3c1b4:.10 | yellow and blue-white seen in Lower Austria villages |
| aut-gruenderzeit-zinshaus, aut-gruenderzeit-commercial (wall) | #e8dcc0:.30 #d6d6d2:.25 #ead9a0:.20 #c9c4b8:.15 #d9b36c:.10 | ochre-tan tenements #a9896c #ac8463; grey #878787 | #e8dcc0:.25 #c9a77e:.20 #d6d6d2:.20 #c9c4b8:.15 #d9b36c:.10 #9a9a98:.10 | darker ochre and grey tenements (4 photos) |
| all looks with roof #a5492f:.35-.45 (tile) | #a5492f:.35 #7a3b2a:.15 #6b4a3a:.15 #3d3f43:.25 #8c8c88:.10 | old tile red-brown, darker and less saturated than #a5492f | #8a4f40:.35 #a5492f:.10 #7a3b2a:.15 #6b4a3a:.10 #74757a:.25 #3d3f43:.05 | 12 tile samples centre on #84594f; bright red only on new roofs |
| aut-siedlungshaus, aut-rendered-workshop etc. (roof) | #8c8c88:.45 #6f7072:.30 #3d3f43:.15 #a5492f:.10 | grey roofs mid-grey #74716d to #858484 | #7a7a7c:.45 #6f7072:.30 #3d3f43:.10 #8a4f40:.15 | measured greys between the two lighter pack greys |
| aut-alpine-wide-eaves-house (wall) | #f2efe6:.75 #e8dcc0:.25 | white base, dark timber upper | add #4a3530:.20 (from #f2efe6) | rests on a single photo |
| aut-recent-*, aut-flat-roof-*, apartments, farms, industrial | as current | 0 to 2 photos | no change | not settled |

## What the photos cannot settle
- Western Austria (Tyrol 0 files, Vorarlberg, Salzburg): alpine looks rest on 2 photos.
- Recent single-family houses (the largest look, aut-putz-einfamilienhaus w0.38): only 2 prefab
  show houses; the yellow share above applies to older houses, not to new ones.
- Apartments (Gemeindebau, post-war blocks), offices, industrial and farm buildings: not covered.
- Absolute lightness: exposure and sky light shift values; use as relative evidence.
