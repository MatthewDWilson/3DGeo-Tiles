# Photo colour check: Cuba (cub-country 0.2.0), second attempt (26 Dec 2026, from 04:30 UTC)

## What was fetched
- Wikimedia Commons only, 3 generator calls: Houses in Cuba (50 files, about 10 of them 1899 to
  1983 scans, not used), Streets in Havana (50), Houses in Havana (50, many interiors, not used).
  40 thumbnails (800 px). No refusal, no STOP.
- **19 samples from 15 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`, `sheets/bx0.jpg`, `bx1.jpg`). Rule as for Colombia
  (`bin/pickhex.py`); 9 boxes rejected by the rule, 17 dropped by eye (shade under portals and
  porches, sky, ornament, windows, plants).
- Not sampled: two Cojímar photos with a strong magenta colour cast (heavily edited or faded),
  a distant country road (Casa en la calle Real), forest houses (Escambray old houses), Viñales
  under trees, a rural valley (El Nicho), traffic and avenues (Calles de La Habana, 5ta Avenida),
  backlit or dusk views (Arroyo Naranjo), a pavement close-up (Barrio Vedado), Obispo balconies.
- Mix (40): 13 Havana (Habana Vieja, Centro, Vedado), 9 Baracoa and Sancti Spíritus streets,
  10 rural or small-town houses, 2 Cojímar blocks, 6 other.

## By class (measured)
- **Havana old city and Centro (8 photos, 11 samples)**: cream #c7c4a6, #c5b9a0, #cdc4aa;
  white-grey #c0bcb9; weathered grey stucco #9f9a93; orange #d5945a; ochre #b8977a; red #805755;
  bright turquoise #b4f5f2; teal plinth #2f5d67; overcast villa grey-cream #746a5c. By eye on 13
  Havana photos: cream or weathered grey 6, strong colour (turquoise, blue, red, orange, ochre) 6,
  white 1; peeling paint over grey stucco on most.
- **Town houses, Sancti Spíritus and Baracoa (3 photos)**: pale blue #c6dee2; turquoise #648a95;
  blue #86a2bb, #6488ac (two-storey house). By eye on 9: pastel blue or green 5, white or cream 3,
  yellow 1; tile roofs on one-storey colonial houses.
- **Rural (3 photos)**: palm thatch bohío #a5958b; white boards #a9b5bc (Rincón; teal boards by eye,
  box rejected); new rendered house yellow by eye with dark red plinth (boxes in shade).
- **Roofs**: clay tile #594331 (Baracoa); red tile #904a41 (Vedado villa). Flat placa roofs on
  Cienfuegos road and Jibacoa photos by eye, not measured.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| cub-casa-portal-corrido and sharers (casa-de-altos, portal-publico, edificio-eclectico, comercio-portal, bodega-esquina) (wall) | #c9c4b8:.28 #e8dcc0:.20 #d9cdb0:.14 #a9c7dc:.10 #e8b4a8:.10 #b9d4c0:.08 #edd9a0:.10 | cream #c5b9a0 #c7c4a6 #cdc4aa; grey stucco #9f9a93; orange #d5945a; ochre #b8977a; red #805755; turquoise #b4f5f2 | #c9c4b8:.22 #c8bea4:.14 #e8dcc0:.10 #9f9a93:.10 #a9c7dc:.08 #7fd8d8:.06 #d5945a:.06 #b8977a:.06 #e8b4a8:.06 #805755:.04 #b9d4c0:.04 #edd9a0:.04 | Havana fronts are darker and more weathered than the pastels, and strong colours make up about half; orange, ochre, red and turquoise **each rest on a single photo** |
| cub-casa-placa and sharers (dos-plantas-placa, placa-adosada, edificio-biplanta, campesina-mamposteria) (wall) | #e8dcc0:.20 #f2efe6:.16 #edd9a0:.12 #a9c7dc:.12 #b9d4c0:.11 #f0c9a0:.09 #e8b4a8:.08 #7fb5c4:.06 #c9c4b8:.06 | blue #86a2bb #6488ac, turquoise #648a95, pale blue #c6dee2 | #a9c7dc:.12 -> .10, #7fb5c4:.06 -> .08, add #6a8cb0:.06 (from #f2efe6 and #edd9a0) | blues more saturated than #a9c7dc; **3 photos** |
| colonial and portal looks (facade note) | none | teal plinth #2f5d67 (Havana), dark red plinth (Vega Alta) by eye | note for the facade code: plinth band | **1 measured photo** |
| cub-casa-colonial-tejas (roof) | #b4603c:.50 #8a5a44:.30 #a04a34:.20 | #594331 (Baracoa), #904a41 (Vedado) | #8a5a44:.35 #b4603c:.25 #a04a34:.20 #5e4636:.20 | **2 photos**, one each |
| cub-bohio (roof) | #8a7a5a:.50 #8e8e8a:.30 #9a9da0:.20 | palm thatch #a5958b | #8a7a5a:.40 #a5958b:.20 #8e8e8a:.25 #9a9da0:.15 | **single photo** |
| cub-casa-madera, cub-casa-madera-adosada (wall) | #a9c7dc:.20 #b9d4c0:.18 #8a7a66:.20 ... | white boards #a9b5bc, teal by eye | no change | **single photo** |
| apartments (microbrigada), 1950s modern, towers, offices, industrial, farm | as current | Jibacoa biplantas and Cojímar blocks not measurable | no change | not settled |

## What the photos cannot settle
- Microbrigada and Soviet-era blocks: the Cojímar photos have a magenta cast and the Jibacoa box was
  in shade; cub-edificio-microbrigada stays unchecked.
- Flat placa roof colours (the commonest roof): no accepted sample.
- Vedado and Miramar villas: two overcast photos.
- Eastern towns other than Baracoa, and Trinidad: absent.
- Provenance: `provenance.csv` (40 rows).
