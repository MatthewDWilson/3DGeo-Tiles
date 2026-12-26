# Photo colour check: Gisborne (nzl-provincial-north 0.3.0), second pass for a thin area (26 Dec 2026)

## What was fetched
- **First pass** (`../nzl-pnth/`, the whole provincial-north pack): 40 photos; **Gisborne had 0
  photos** in it ("Gisborne" held 10 files, not fetched; "Houses in Gisborne" 1 to 2 files).
- **Second pass** (this folder, Gisborne District counted as one "country"): Wikimedia Commons
  only. Category names checked in the shared `categoryinfo` calls (`../any/api/cats_09.json` to
  `cats_12.json`); **6 calls (the limit)**: 4 generator calls (Buildings in Gisborne, Houses in
  Gisborne, Ruatoria, Te Karaka) and 2 sub-category listings (Gisborne District, Gisborne; a
  `subs` command added to `bin/wm.py` for this, one request each). The sub-categories "Buildings
  in the Gisborne District" and "Streets in the Gisborne District" were found but could not be
  fetched within the limit. Titles and sha1 checked against every `../nzl-*/provenance.csv`.
  The pool was small: **11 thumbnails** (800 px). Every request returned 200; no refusal, no STOP.
- Mix (11): 6 photos of the 2007 Gisborne earthquake damage on Gladstone Road shops (Bernina,
  Whitcoulls, Health 2000), 1 Wainui church, 1 abandoned farmhouse, 1 river (Te Karaka), 2 black
  and white archive images (a 1950s publicity view of Gisborne houses by a river; Ruatoria
  aerial). The black and white images were not sampled.
- **6 box readings from 4 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 4 boxes dropped (sky, shade, a window). Sheet `sheets/g0.jpg`.
  Lightness +-10%.
- **Combined: 11 photos with Gisborne content (0 + 11); 6 readings from 4 photos.**

## By class (measured; [2] = added by the second pass; all of it is new for Gisborne)
- **Houses** [2]: one abandoned farmhouse (bay villa with a lean-to): sunlit white weatherboard
  gable #f4f8fa (near clipping), side walls bare grey timber by eye, rusty red iron roof by eye
  (box rejected). The archive view shows white weatherboard houses with pale roofs (no colour).
- **Dark-clad and brick houses** [2]: none seen.
- **Shops (Gladstone Road)** [2]: brown-grey brick pier and plinth #665f55 #6a6159 (under an
  awning); a two-storey 1920s block with brown pilasters #695d4e and green panels by eye.
- **Church** [2]: Wainui, white vertical boards #99a6b2 #a1adb9 (overcast, blue cast).

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| weatherboard, villa (wall, national) | #f2efe6:.30 #e3dccb:.19 #cfd6da:.12 #9aa7a0:.12 #6b6e70:.12 #3d3f41:.10 #26282a:.05 | **[2]** white farmhouse #f4f8fa; white church boards | no change | **single photo** of a house; fits #f2efe6 |
| rendered-shop, art-deco-shop (wall) | #f2efe6:.35 #e3dccb:.35 #c9b38c:.30 / art-deco pastels | **[2]** brown pilasters #695d4e, green panels by eye, brick #665f55 | no change | 2 photos of one damaged street; brown and green trims are accents the look does not model |
| all other looks | as current | nothing | no change | not settled |

## What the photos cannot settle
- **Ordinary and modern Gisborne houses, dark-clad houses and brick: still not settled.** The
  category pool holds one modern-era house photo (an abandoned farmhouse).
- Next step if a later pass is allowed: "Buildings in the Gisborne District" and "Streets in the
  Gisborne District" (seen, not fetched).
- Provenance: `provenance.csv` (11 rows).
