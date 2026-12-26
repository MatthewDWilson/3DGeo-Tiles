# Photo colour check: Mexico (mex-country 0.2.0), second attempt (25 Dec 18:00 UTC)

## What was fetched
- 4 generator calls (one request each): Houses in Mexico, Houses in Mexico City, Apartment
  buildings in Mexico City, Shops in Mexico. 40 thumbnails (800 px) downloaded. No refusal.
- Not usable for colour: interior collage, a dirt yard, a balcony from below, a street with no
  facade, a market, a mural, a backlit block, a ground-floor shade shot: 8. Usable: 32.
- Mix of usable photos: 20 houses (Mexico City colonias, Zacatecas, Nuevo Laredo, small towns, a new
  gated estate), 9 apartment blocks (Mexico City, Iztapalapa), 3 rural (block house, thatched adobe
  hut, whitewashed yard). Sheets `sheets/g*.jpg`, boxes `sheets/b0.jpg`, `b12.jpg`, `b2.jpg`,
  specs `sheets/spec.txt`, `spec2.txt`. Provenance: `provenance.csv`.
- Samples are linear-light box means to sRGB; 31 kept after the box check.

## By class (measured)
- **Houses (about 33 facades counted across 20 photos, Zacatecas and hillside views included)**:
  white or off-white 11 (33%), yellow, ochre or tan 6 (18%), red or terracotta 5 (15%), bare grey
  block or concrete 4 (12%), pink 3 (9%), blue 3 (9%), green 1 (3%). Samples: white #ebe5e0,
  #e7dfd3, #cacaca, whitewash in shade #b2bbc4; ochre #f1b87c, #a8933b; tan #deb58c, #796257;
  colonial red #b55c54, terracotta #a76f6c; pastel blue #8ea6c0, Zacatecas blue #637ba4; dusty pink
  #b79b9d, #ab8783; grey block #787d83, #b4aca1; green paint #8d917e. A dark red plinth band
  (#682f2d) is common on older houses.
- **Roofs**: flat slabs are rarely visible from the street; one small-town clay tile roof #7e3839.
- **Apartments (9)**: bright red #f66d64, orange-red #ad340b with cream #bca161, terracotta
  #a76f6c, brick-tone blocks #86736e (Iztapalapa), white towers with coloured panels.
- **Rural (3)**: bare concrete block #787d83; whitewash; adobe and thatch hut (1980 photo).
- Shops, offices and industrial: no usable photograph.

## Looks: current palette, photos, proposal
Shared colonia palette (used by mex-casa-losa-*, mex-colonia-popular-aplanado, mex-local-*,
mex-edificio-autoconstruido): #f2efe6:.22 #e8dcc0:.14 #e6c25a:.12 #e08a3c:.1 #c8643c:.08
#d9708f:.07 #5d8fc4:.08 #9cc4a4:.07 #edb98a:.07 #9a9690:.05.

| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| colonia palette (all looks above) | as listed | pink is dusty, blue is pastel, red is deep, grey block common, green and orange rare | #f2efe6:.24 #e8dcc0:.12 #e6c25a:.1 #e0a050:.08 #b55c54:.08 #c8643c:.06 #d4a0a0:.07 #8ea6c0:.08 #9cc4a4:.04 #edb98a:.05 #9a9690:.08 | counts above; #d9708f and #5d8fc4 are more saturated than any sample |
| mex-casa-block-aparente, mex-colonia-block-aparente, mex-bodega-rural | #9a9690:.6 #aaa69e:.25 #85817a:.15 | block #787d83, #b4aca1 | #9a9690:.5 #aaa69e:.2 #85817a:.15 #7a7e84:.15 | a cooler darker block tone seen |
| mex-casa-centro-una-planta, mex-comercio-portal | includes #a3412e:.1 | colonial red #b55c54, red plinths | #a3412e -> .06, add #b55c54:.08 (from #f2efe6) | deep red facades common in old colonias |
| mex-casa-residencial-teja, mex-fraccionamiento-teja, mex-casa-adobe-teja (roof) | #b4603c:.5 #8a5a44:.3 #a04a34:.2 | tile #7e3839 (one roof) | #b4603c:.4 #8a5a44:.3 #7e3839:.3 | weak evidence: one photo |
| mex-multifamiliar | #e8dcc0:.25 #f2efe6:.2 #edb98a:.15 #c8643c:.12 ... | white towers with colour panels; brick-tone blocks; strong reds | add #b55c54:.06 (from #e8dcc0) | 3 of 9 apartment photos red or terracotta |
| mex-edificio-tabique-aparente | #a5523a:.5 #b8683f:.3 #8a4632:.2 | brick-tone blocks #86736e at distance | no change | distance haze, not settled |
| mex-casa-contemporanea, mex-interes-social-hilera | white and neutrals | new gated estate white render with palm thatch | no change | consistent |
| offices, towers, industrial, farm sheds | as current | no photos | no change | not settled |

## What the photos cannot settle
- Shares outside Mexico City: only Zacatecas, Nuevo Laredo and a few small towns appear; the Yucatán,
  the north-west and Oaxaca are absent.
- Roof colours: slabs are not visible from the street; one tile roof only.
- Interés social estates: only distant Iztapalapa views; their pastel schemes are not measured.
- Offices, towers, industrial and farm sheds: no photographs.
