# Photo colour check: Solomon Islands (slb-country 0.3.0), second pass for a thin country (26 Dec 2026)

## What was fetched
- **First pass** (`../slb/`): 40 photos from Honiara, Buildings in Honiara, Buildings in the
  Solomon Islands, Houses in the Solomon Islands, Auki, Gizo; 11 readings from 9 photos.
- **Second pass** (this folder): Wikimedia Commons only. Category names checked in the shared
  `categoryinfo` calls (`../any/api/cats_09.json` to `cats_12.json`); 5 generator calls: Malaita
  (50 listed), Guadalcanal (50), Tulagi (8), Munda (3), Marovo Lagoon (9). No first-pass category
  reused; titles and sha1 checked against `../slb/provenance.csv`. 40 thumbnails (800 px). Every
  request returned 200; no refusal, no STOP.
- **Wrong place, skipped:** Category:Munda holds a "Munda House" from a tribal fair in
  Bhubaneswar, India (the Munda people), not Munda in Western Province; not downloaded.
  The Gizo problem of the first pass is therefore not resolved: Western Province is still absent.
- Mix (40): 33 Malaita (one 2012 Flickr set: leaf houses, artificial-island villages, a school,
  people, plants; and DFAT photos of a cocoa field day and roadworks), 4 Tulagi (a building site,
  bush, a wharf opening), 3 Guadalcanal (fields, an aerial of the Lunga plain, a poultry project),
  2 Marovo (an aerial of Batuna village, a ship). About 20 are portraits or plants with no wall.
- **5 box readings from 4 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 5 boxes dropped (shade under trees, mixed sky). Sheets `sheets/g0..g36.jpg`.
  Lightness +-10%.
- **Combined: 80 photos, 16 readings from 13 photos.**

## By class (measured; [2] = added by the second pass)
- **Leaf houses, Malaita** [2]: sunlit weathered sago thatch #ad9897 (artificial-island village
  off Malaita) and #775b52 (island village, part shade); weathered leaf and bamboo walls
  #7e6556, grey #746c68; new split-bamboo wall, sunlit, golden #d9af80. First pass: weathered thatch
  #8c7571 (Auki); new thatch golden by eye.
- **Village roofs by eye** [2]: the two island villages show about 14 leaf roofs and 2 iron roofs
  (silver); the cocoa field day hall is new golden thatch.
- **Block, timber and town buildings** [2]: no usable new photo (Tulagi building site only).

## Looks: current palette, photos, proposal
| look id | current | photos show (both passes) | proposed (hex:weight) | why |
|---|---|---|---|---|
| slb-leaf-house, slb-leaf-kitchen-house (thatch roof) | #8f7a55:.45 #6f5e44:.28 #a8956a:.17 #8c7a72:.10 | first pass #8c7571; **[2]** #ad9897 #775b52 | #8f7a55:.35 #6f5e44:.20 #a8956a:.15 #8c7a72:.15 #a8968f:.15 | **[2]** two more weathered-thatch readings, both grey to pinkish grey; the first pass proposed +.20 grey, 0.3.0 took +.10; 3 photos in Malaita only |
| slb-leaf-house, slb-leaf-kitchen-house (wall) | #8f7a55:.45 #74633f:.35 #a8956a:.20 | first pass grey-brown by eye; **[2]** weathered #7e6556 #746c68; new bamboo #d9af80 | #8f7a55:.35 #74633f:.25 #a8956a:.10 #7a6a60:.20 #d4ac80:.10 | **[2]** first measured walls: weathered leaf walls grey-brown, new bamboo golden; 3 photos, one Flickr set |
| timber, block, town and office looks | as current | nothing new | no change | not settled |

## What the photos cannot settle
- Honiara houses and shops close up: no new photo; first-pass eye counts stand.
- Western Province (Gizo, Munda, Noro): the Munda category is the wrong place; Marovo gave one aerial.
- Leaf-house evidence is one photographer's Malaita set plus two DFAT photos.
- Provenance: `provenance.csv` (40 rows).
