# Photo colour check: Northland (nzl-provincial-north 0.3.0), second pass for a thin area (26 Dec 2026)

## What was fetched
- **First pass** (`../nzl-pnth/`, the whole provincial-north pack): 40 photos, 10 readings from 9
  photos; **Northland had 0 photos** in it.
- **Second pass** (this folder, Northland counted as one "country"): Wikimedia Commons only.
  Category names checked in the shared `categoryinfo` calls (`../any/api/cats_09.json` to
  `cats_12.json`); 5 generator calls: Whangārei, Buildings in Whangārei, Dargaville, Kaitaia,
  Kerikeri. Titles and sha1 checked against every `../nzl-*/provenance.csv` (`bin/cand3.py`).
  40 thumbnails (800 px). Every request returned 200; no refusal, no STOP.
- Mix (40): 15 Whangārei (5 Tikipunga suburban streets, the town hall, a dairy, the town basin,
  Northtec, a mall, a cemetery, the Hātea loop), 9 Dargaville (court, council, war memorial hall,
  boating club, radio station, lighthouse, the bridge, a street), 9 Kaitaia and the Far North
  (main street, bookshop, Te Ahu, Bushman's Hut, a 1992 cultural club, a whare, an Awanui cottage,
  a rural ruin, a view), 7 Kerikeri and Bay of Islands (fire station, library, Kauri shop villa,
  Taurikura store, aerials). Russell, Northland also appeared in the Te Anau category (see
  `../nzl-stl-2`); it was not used there.
- **18 box readings from 12 photos** (`sheets/spec.txt`, `samples.txt`, `accepted.txt`; boxes in
  `sheets/b/`); 8 boxes dropped (stripes, windows, shade). Sheets `sheets/g0..g36.jpg`.
  Lightness +-10%; overcast photos read white walls as #848889.
- **Combined: 40 photos with Northland content (0 + 40); 18 readings from 12 photos.**

## By class (measured; [2] = added by the second pass; all of it is new for Northland)
- **Houses** [2]: Tikipunga street (about 10 houses on a slope, **eye count**): white or cream
  weatherboard 9, one with a dark-grey wall; roofs red 3, grey or silver 4, blue-grey 1, green 1,
  charcoal 1. Measured: red roofs #bf6a6a #9a6c75, blue-grey roof #8aa2ba. Awanui cottage:
  weathered bare weatherboard #6e685e, faded red roof #966466. No house wall measured (boxes too
  small or shaded).
- **Dark-clad** [2]: **no dark-clad house** in 40 photos. The only dark timber is a 1970s Dargaville
  radio-station office in dark-brown stained weatherboard #534643 #483d38. Modern cladding: the
  Kerikeri library, blue vertical metal #54748b.
- **Brick** [2]: Kerikeri fire station, modern red-brown brick #8b4c38; Whangārei town hall
  terracotta pilasters #985d46 #985c45 (painted or brick, cannot tell). No brick house seen.
- **Other walls** [2]: Dargaville boating club white weatherboard #848889 (overcast); court
  grey-blue weatherboard #6e7477 (overcast); war memorial hall beige render #978f7e; Taurikura store
  cream weatherboard #9c9f98 (underexposed).
- **Other roofs** [2]: boating club silver #c3c5c4; Kerikeri villa dark green #172b3a; Bushman's
  Hut red #d0524c.

## Looks: current palette, photos, proposal
| look id | current | photos show | proposed (hex:weight) | why |
|---|---|---|---|---|
| weatherboard (roof, provincial-north) | #6b6f72:.25 #3a3d40:.20 #b8bcbd:.20 #8a3b2e:.15 #4a5a48:.10 #6e4c3a:.10 | **[2]** Tikipunga roofs red 3, grey/silver 4, blue-grey 1, green 1, charcoal 1; red #bf6a6a #9a6c75 #966466; blue-grey #8aa2ba; silver #c3c5c4 | #b8bcbd:.24 #6b6f72:.18 #3a3d40:.12 #8a3b2e:.12 #b0605c:.12 #4a5a48:.08 #6e4c3a:.06 #8aa2ba:.08 | **[2]** red is lighter and more common than the dark #8a3b2e, charcoal less common; shares rest on **one street, eye count**; hexes from 4 photos |
| weatherboard (wall, national) | #f2efe6:.30 #e3dccb:.19 #cfd6da:.12 #9aa7a0:.12 #6b6e70:.12 #3d3f41:.10 #26282a:.05 | first pass white 16/16; **[2]** white or cream 9/10, dark-grey 1/10 | supports the first-pass proposal (#f2efe6:.36 #e3dccb:.25 #cfd6da:.12 #9aa7a0:.12 #6b6e70:.08 #3d3f41:.05 #26282a:.02) | **[2]** a second region with nearly no dark walls; **eye judgement** |
| black-vertical-cladding | #26282a:.45 #3d3f41:.35 #4a3f36:.20 | **[2]** no dark-clad house; dark-brown stained timber #534643 on an office | no change | not settled: no house photo; the brown fits #4a3f36 |
| brick-units, brick-and-tile (wall) | #8c4a36:.40 #b79a7a:.35 #a0604a:.25 | **[2]** modern brick #8b4c38 (fire station) | no change | **single photo**, civic; matches #8c4a36 |
| farm and other looks | as current | **[2]** aerials and a rural ruin only | no change | not settled |

## What the photos cannot settle
- Ordinary Northland houses close up: one street only (Tikipunga); no house wall measured.
- **Dark-clad modern houses and brick houses: still not settled.** None appear in 40 photos.
- Provenance: `provenance.csv` (40 rows).
