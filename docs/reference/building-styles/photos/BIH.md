# Photo colour check: Bosnia and Herzegovina (bih-country 0.2.0), second attempt (26 Dec 2026)

## What was fetched
- Wikimedia Commons only, 6 generator calls (the cap): Houses in Bosnia and Herzegovina (20 files;
  several war-damage, archive or museum photos, skipped), Streets in Sarajevo (5), Apartment
  buildings in Bosnia and Herzegovina (0 files; sub-categories only), Houses in Sarajevo (5),
  Streets in Banja Luka (33), Streets in Bosnia and Herzegovina (5). 40 thumbnails (800 px)
  downloaded. No refusal, no STOP. Provenance: `provenance.csv` (40 rows; Cyrillic titles are
  saved under hashed names such as `u403ff3d04b.jpg`, see the `title` column).
- **The categories are thin.** Mix (40): **roads and avenues with no measurable facade 12**
  (Banja Luka), **Banja Luka town scenes 7**, **Sarajevo 7** (two photos show the same Ottoman
  house), **villages and small towns 14** (two Mahala photos carry a heavy colour filter and one
  "Maison de pierre" is an early autochrome; all three were not sampled).
- **14 accepted samples from 10 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`; raw
  `s1.txt`, `s2.txt`; boxes `sheets/b/`). Rule `bin/pickhex.py`; boxes placed with
  `bin/cells.py` 8x8 grids, then checked on box sheets. Dropped after inspection: shaded or
  tree-shadowed walls (Kuća Ferhatović, Banja Luka avenues, Walkway), eave undersides read as
  roofs (Štrpci, Moja kuća), a backlit village house; the Vrbno stone wall failed the rule.

## By class (measured)
- **Rendered family houses (5 photos, 5 samples)**: white-pink #c9cad0; cream #ceb494 (Štrpci
  ground floor); beige #d2ba92 (Sarajevo); peach #d4c5b5 (Međugorje); white #e0e3dc (Kreševo).
- **Exposed brick (2 photos, 2 samples)**: sunlit brick #a88566 (Sarajevo hillside); red brick in
  shade #67534b (Sarajevo).
- **Old town and Austro-Hungarian (3 photos, 4 samples)**: Banja Luka yellow-beige render #aca47f;
  Sarajevo ochre peeling render #a48a70 and grey rubble #68655a (Tin Ujević house); Ottoman house
  ochre-grey render #7a7267 (shade).
- **Timber (1 photo)**: brown boards of an upper floor #a07c57 (Štrpci).
- **Mountain village (1 photo)**: dark weathered stone #6c594e under a grey-brown timber shingle
  roof #71685d (Lukomir).
- **No tile roof passed the rule.** Cell grids (not accepted samples) read Štrpci tile as
  #825d4b in sun and #553f32 in shade.
- No apartment block, shop, industrial or farm photograph was sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| bih-family-house, bih-ground-floor-house, bih-house-with-wing, bih-semi-detached-house (wall) | #f2efe6:.22 #ead9a0:.20 #e8c9a0:.16 #e3c1b4:.12 #d9b36c:.10 #c5d2b8:.10 #c47a52:.10 | white, cream, beige, peach, white-pink (5 photos) | no change | the five measured renders fall inside the pack's whites, creams and peaches; no strong ochre (#d9b36c) or terracotta (#c47a52) seen, but 5 photos cannot remove them |
| bih-unrendered-block-house, bih-unrendered-ground-floor-house (wall) | #b5593c:.45 #a5553c:.30 #c46a48:.15 #b8b2a6:.10 | sunlit brick #a88566; shaded #67534b | #b5593c:.35 #a5553c:.25 #a8785a:.15 #c46a48:.15 #b8b2a6:.10 | the one sunlit brick wall is browner and paler than #b5593c; **single sunlit photo**, so only a small share moves |
| bih-austro-hungarian-town-house, bih-town-shop-house (wall) | pastel set | yellow-beige #aca47f; ochre #a48a70 | no change | 2 photos, consistent with #ead9a0 and #d9b36c once weathering is allowed |
| bih-mahala-row-house (wall) | #f2efe6:.70 #e8dcc0:.20 #d6d6d2:.10 | Kreševo white #e0e3dc | no change | **single photo**; matches |
| bih-herzegovina-stone-house, bih-stone-byre (wall) | #b8b2a6:.40 #c9c4b8:.30 #9a938a:.20 #d6d6d2:.10 | Lukomir dark stone #6c594e (central Bosnian highland, not Herzegovina) | no change | **single photo**, and from another region; a highland stone look would need its own photos |
| bih-timber-barn, bih-carsija-shop (wall) | dark and grey boards | brown boards #a07c57 | no change | **single photo** |
| all roofs | clay pantile reds | no accepted sample; cells #825d4b / #553f32 | no change | rests on **cell-grid readings only** (1 photo) |

## What the photos cannot settle
- Roofs: no tile roof sample passed the rule; the clay-red share is unchecked.
- Apartment blocks (weight .36 for the 1950s-60s block), developer blocks, shops, offices, halls
  and farm buildings: no usable photo.
- Herzegovina (Mostar, stone villages): only one stone wall, which failed the rule.
- With 14 samples from 10 photos, every Bosnian finding is a check, not a measurement; a further
  fetch should try "Houses in Mostar", "Buildings in Tuzla" or "Villages in Bosnia and Herzegovina".
