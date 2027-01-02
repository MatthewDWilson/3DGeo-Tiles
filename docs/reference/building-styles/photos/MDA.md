# Photo colour check: Moldova (mda-country 0.2.0), second attempt (26 Dec 2026, from 18:30 UTC)

## What was fetched
- Wikimedia Commons only. Category names checked with the shared `categoryinfo` call
  (`any/api/cats_00.json`; "Houses in Chișinău" does not exist, "Villages in Moldova" has only 2
  files). 5 generator calls: Houses in Moldova (23 files), Streets in Chișinău (50), Apartment
  buildings in Chișinău (50), Streets in Moldova (29), Buildings in Chișinău (50). 40 thumbnails
  (800 px). No refusal, no STOP.
- One photo is from Rîbnița, on the left bank (Transnistria); it was not sampled.
- **13 accepted samples from 12 of the 40 photos** (`sheets/spec.txt`, `sheets/samples.txt`,
  `sheets/accepted.txt`; boxes `sheets/b/`). A first spec of 29 boxes placed by eye kept only 15
  samples, many on windows, plants or shade; it was replaced by 18 boxes placed from the cell
  grid (`../bin/cells.py`), of which 13 pass the rule. Two more blocks (Blok w Kiszyniowie, the
  Ceucari towers) fail the rule and are given as **cell-grid readings only**.
- Dropped on inspection: a winter block with a purple cast (Housing in the outskirts), a white
  house with a strong blue cast (Moldova 034), a panel block in shade (Dave Proffer).
- Not sampled: street views where trees hide the houses (Buiucani, Buna Vestire, Botezatu in
  backlight, Florarii, green lane, Studentilor, Danceni, 2006 Moldova), a field view with houses
  far off, snow (Small town), a garden (Orheiul Vechi), an aerial (Botanica 16 storeys).
- Mix (40): 9 houses and villages, 3 other towns and roads, 28 Chișinău (13 streets,
  10 blocks, 5 old buildings).

## By class (measured)
- **Village houses (2 photos)**: limewash reads bluish white, #809096 (under trees) and
  #9a9b9d (overcast, Paladea). By eye: thatch roofs at Butuceni (museum), grey corrugated
  fibre-cement at Paladea, brown tile on a painted blue village house.
- **Town houses, Chișinău (3 photos)**: salmon render #b18b72 (Schusev house, sun); yellow render
  #9d9682 (19th-century building, overcast); grey-pink render #938382 (Lazo 12, overcast).
- **Limestone block (kotelets) buildings (2 photos)**: #beae91 (Alba Iulia block, lower floors,
  sun); grey #8d8f93 (Tiraspol street house, winter overcast).
- **Panel and concrete blocks (4 photos)**: grey #878f96 (Miron Costin), #817f7f (Cetatea Alba,
  side wall); cell grid only: Blok w Kiszyniowie cool grey about #969fa9, Ceucari towers
  grey-white about #cacac5. White render on a later attic block #d0d2dd.
- **Recent towers (1 photo)**: ochre or apricot #fce3b3 (sunlit, 3104667035).
- **Roofs (2 photos)**: red tile on a house #725e5e (in side light); red metal on a shop
  #996262; brown attic roof on Alba Iulia (failed the rule).
- No industrial or farm building could be sampled.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| intl-precast-slab-block, intl-precast-apartment-block (country override) | international default | grey concrete #878f96 #817f7f; cell grid #969fa9 | no pack change; note for the intl palette: Chișinău panels read mid-grey | 4 photos agree; overcast and side light |
| mda-bloc-cotilet, mda-bloc-mansardat, mda-cladire-veche, mda-atelier-cotilet (wall) | #e0d6bc:.35 #d6c9a6:.30 #c9bc9a:.20 #c9c4b8:.15 | #beae91 (sun), #8d8f93 (winter) | #e0d6bc:.25 #d6c9a6:.30 #c9bc9a:.20 #c9c4b8:.15 #b8ab90:.10 | weathered block reads darker; **2 photos**, one in winter |
| mda-casa-de-targ, mda-pravalie-veche (wall) | #ead9a0:.30 #e8dcc0:.25 #f2efe6:.15 #e3c1b4:.15 #c5d2b8:.15 | salmon #b18b72, grey-pink #938382, yellow #9d9682 | #ead9a0:.25 #e8dcc0:.25 #f2efe6:.15 #e3c1b4:.10 #c99a80:.10 #c5d2b8:.15 | stronger salmon on old town houses; **single photo** in sun |
| mda-casa-batraneasca, mda-casa-gospodarie (wall) | #f2efe6:.50 #e4ecf2:.15 #b8c7d6:.20 #e8dcc0:.15 | bluish limewash #809096 #9a9b9d; blue paint by eye | no change | pale blue already .20; consistent (2 photos, poor light) |
| mda-turn-nou, mda-bloc-nou (wall) | #f2efe6:.40 #d6d6d2:.25 #e8dcc0:.15 #d9b36c:.10 #5a7a8a:.10 (tower) | apricot #fce3b3; grey-white #cacac5 (cell grid) | #f2efe6:.35 #d6d6d2:.25 #e8dcc0:.15 #d9b36c:.05 #f0d8a8:.10 #5a7a8a:.10 | apricot towers; **single photo** |
| house roofs (pressed metal and tile looks) | #6b4a3a:.30 #3d3f43:.25 #a5492f:.20 #2f4a3a:.15 #8c8c88:.10 | red-brown #725e5e, red metal #996262 | no change | 2 roofs only |
| industrial, farm, offices | as current | 0 usable photos | no change | not settled |

## What the photos cannot settle
- Village houses: only two usable, both in poor light; the blue-white limewash is supported but
  not measured in sun. Roof shares (fibre-cement grey against metal tile) are unknown.
- The limestone block walk-ups, the largest apartment look, have one sunlit sample.
- Many Chișinău street photos are dominated by trees; the panoramio set is mostly lanes.
- Provenance: `provenance.csv` (40 rows).
