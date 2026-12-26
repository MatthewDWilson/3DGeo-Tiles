# Photo colour check: Madagascar (mdg-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- 3 generator calls: Houses in Madagascar (50 files), Streets in Antananarivo (50), Buildings in
  Antananarivo (50). 40 thumbnails (800 px) downloaded. Every request returned 200; no refusal, no
  STOP. Skipped: churches, the Rova and other landmarks, interiors, maps, old postcards and
  black-and-white scans, aerial views.
- Mix: 12 house photos (highland red-earth houses at Ambositra, Fianarantsoa and Antananarivo,
  2 white-plastered Merina balcony houses, coastal plank and palm-leaf houses at Ambalihabe, Nosy
  Be and Antsirabe Nord), 20 Antananarivo streets (2019 series, many backlit or late evening),
  8 Antananarivo buildings and views (hillside houses, Analakely, a brick barn at Antanety, a lake
  view). Sheets `sheets/g0..g36.jpg`; spec `sheets/spec.txt`; kept `sheets/accepted.txt`.
  Provenance: `provenance.csv` (40 rows).
- **24 readings from 15 of the 40 photos**: 9 box samples from 8 photos passed the rule and were
  checked by eye (6 rejected: mixed boxes; 6 more dropped by eye: 2 hit sky, 4 in deep shade or
  under-exposed); 15 are **cell-grid readings only** (`cells.py`). Linear-light means to sRGB;
  lightness +-10%.

## By class (measured; "visual" = counted on the sheets, not measured)
- **Red-earth houses** (highlands): sunlit orange earth #d39e7a, #dda071, #cd8e5e (Ambositra farm
  house); red-orange render #cf6c3b, #e28358, #ed926b (Fiahonana two-storey house); #cf7851,
  #d17f54, #da996c (Fianarantsoa) (all **cell-grid only**); Antananarivo earth house #aa7668
  (box); a weathered overcast house #705a41 (box). Visual: 6 of 7 earth houses are orange-red, not
  the deep brick red of the pack.
- **Merina balcony houses (trano gasy)**: white lime render #c7ced2 and #afb8c6 (boxes, overcast,
  read blue-grey; seen as white). Visual: dark brown timber balconies, dark grey slate-like roofs;
  bare brick only on the farm house and the Antanety barn.
- **Plank houses**: weathered grey planks #6e6966 (Ambalihabe, box). Visual: silver-grey planks on
  3 of 3 plank-house photos; no painted planks seen.
- **Town houses and shops (Antananarivo)**: pink render #97796f (box, shaded side); yellow shop
  render #ae8e5b (box); hillside houses cream-yellow #e1c69b, #d5bb93 and pale pink #f0d7bc
  (**cell-grid only**). Pale salmon brick lattice wall #d2b49c, #d7b59a (**cell-grid only**,
  **single photo**).
- **Roofs**: thatch grey #697675 and pale grey #b5b1b1 (boxes); brown tile #9d7f6b, #b2876b on the
  hillside houses (**cell-grid only**, **single photo**). Visual: red sheet roofs on 3 Antananarivo
  photos; grey sheet on the coast.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| mdg-earth-house, mdg-farm-earth-house (wall) | #a8502e:.40 #b8603a:.30 #944428:.20 #c27048:.10 | orange earth #cd8e5e-#dda071; red-orange #cf6c3b-#ed926b; #aa7668; weathered #705a41 | #b8603a:.25 #c87850:.30 #d49070:.15 #a8502e:.15 #8a5e44:.15 | 9 of 11 readings lighter and more orange than the pack; most are **cell-grid only** |
| thatch (all mdg thatch roofs) | #9a8660:.60 #7d6c4c:.40 | grey #697675, pale grey #b5b1b1 | #9a8660:.35 #7d6c4c:.25 #77807c:.20 #b0aca8:.20 | both boxed thatch roofs (2 photos) are grey, none brown |
| mdg-trano-gasy (wall) | brick #b05a38 family | white render on 2 of 3 trano gasy photos | keep brick, and add a rendered variant: #ebe8e0:.35 with the brick weights scaled to .65 | **eye judgement** plus 2 boxes; needs a pack decision (render on a brick look) |
| mdg-plank-house, mdg-plank-row, mdg-stall, mdg-timber-workshop (wall) | #8a6a4a:.40 #6b4a32:.20 #a08060:.20 #4a7a9a:.10 #3a7a5a:.10 | weathered grey #6e6966; silver-grey visual | #8a6a4a:.30 #6b4a32:.15 #a08060:.15 #7a7670:.25 #4a7a9a:.10 #3a7a5a:.05 | **single photo** measured; grey seen on 3 photos |
| mdg-town-row-house, mdg-brick-shop-house (wall) | #b05a38 family | pale salmon brick #d2b49c #d7b59a | add #c8a080:.15 (scale the rest) | **single photo**, **cell-grid only** |
| render looks (highland house, block house, villa pair, walk-up, shop row) | #ece0c4 #e8cf9a #e6b89a family | #e1c69b #d5bb93 #f0d7bc; #ae8e5b; pink #97796f | no change | within the palettes |
| tile and sheet roofs | #8a4a36 #a8563a; grey sheet | brown tile #9d7f6b #b2876b | no change | **single photo**, **cell-grid only** |

## What the photos cannot settle
- Falafa (palm stem) walls: only far views at Nosy Be; not measured.
- Bare-brick blocks, cité estates, the colonial arcades of Antananarivo and Mahajanga, and the
  commercial blocks: the street series is mostly backlit or in evening light.
- The dry south and west (Toliara): absent.
- Absolute lightness: most Antananarivo street photos face into the sun; the earth-house readings
  are in strong sun and may run light.
