# ADR 0097: The br-utm21 region and sites without LiDAR (Tapajós)

- **Status:** proposed (the region is in use; the no-LiDAR design waits on P2-22 for the M14 exit criteria)
- **Date:** 2026-12-21
- **Context:** the owner's work plan (hub #24): Tapajós TAP_A03 and Mamirauá várzea through
  the no-LiDAR workflow, compared with the LiDAR epochs. This is plan M14 (the international
  fallback) and Phase 2 D4 (vegetation without LiDAR).

## Decision

### 1. Region `br-utm21`
- **Horizontal:** SIRGAS 2000 / UTM zone 21S (EPSG:31981), the datum of IBGE and of the
  ORNL DAAC Sustainable Landscapes LiDAR.
- **Vertical:** EGM2008 height (EPSG:3855), the height system of Copernicus GLO-30. It uses
  the PROJ-data grid `us_nga_egm08_25.tif` (as `lu`), composed onto the horizontal operation.
- **Check point:** TAP_A03 (727381, 9654424). h − H = −17.81 m; range [−19.0, −16.5].
- **Grid:** `br-utm21s-q`, as the other UTM grids.
- **Mamirauá:** in zone 20S. It gets its own region (`br-utm20`) when it is built.

### 2. Sources without a login (spike, 2026-12-21)
- **Copernicus GLO-30:** one 1° COG per tile on the public AWS bucket
  (`copernicus-dem-30m`; TAP_A03 is `S04_00_W055_00`, 50 MB). It is a surface model, not
  bare ground.
- **GLO-30 licence (checked 2026-12-22, from the licence PDF, "Licence for the use of the Copernicus WorldDEM-30", instance COP-DEM-GLO-30-F):**
  - **Article 4** grants reproduction, distribution, communication to the public, and adaptation, modification and combination with other data, worldwide and free of charge (Article 5). There are no non-commercial, share-alike or no-derivatives terms, so the licence gate (ADR 0105) doesn't refuse it.
  - **Article 6** requires, for adapted data, the notice "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved" (6(b)) and the sentence "The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30" (6(c)). It also forbids implying endorsement (6(d)), and these obligations bind later users (6(e)).
  - **Applied:** both notices are in the modelled sources' attribution, so they reach ATTRIBUTION.md.
- **Meta/WRI canopy height (CC BY 4.0):** EPSG:3857 tiles of 65,536² px (about 1.2 m),
  Byte metres, about 870 MB each, by zoom-9 quadkey (TAP_A03 is `210110201`). The files
  are striped, not tiled, but a window read through `/vsicurl/` fetches only the AOI's
  rows: 26 s for 5 km².
- **What TAP_A03 shows:**
  - **Canopy heights:** median 8 m (clearings and regrowth); 60% of the AOI at 5 m or
    more; p99 only 26 m, where Tapajós canopy reaches 30–40 m. That fits the known
    underestimate of this product in tall forest.
  - **Terrain:** GLO-30 minus canopy height is 9 m higher under forest than in the open.
    Only the LiDAR terrain (P2-21) can say whether that is relief or bias.

### 3. Design: a modelled point cloud (proposed)
The pipeline is built around classified LiDAR (prepare, vegetation segmentation,
buildings). Rather than a parallel raster-only path through four stages, a source adapter
writes a **modelled point cloud** from the rasters:

- **Ground (class 2):** a terrain model from GLO-30. It is taken as ground where the
  canopy is under 2 m, and interpolated under the forest.
- **Vegetation (class 5):** points at ground plus canopy height.
- **Provenance:** the cloud is flagged as modelled. Every feature derived from it records
  `height_source: model` with a lower confidence, and the QA report says which layers are
  inferred.

Downstream stages then run unchanged, and the comparison with the LiDAR epochs (P2-21)
measures the result.

## Alternatives
- **A raster-only path** (DEM, CHM rasters) through prepare, vegetation and buildings:
  more code in four stages for the same result.
- **FABDEM** (forest and buildings removed from GLO-30): CC BY-NC-SA, so not usable.

## Amendment: algorithm 4 (2026-12-21)

The modelled point cloud gives each vegetated 1 m cell 2 × 2 returns, one per 0.5 m
sub-cell, jittered within ±0.4 of it (clear of the LAZ 0.01 m scale). With one return per
cell, most cells of the vegetation stage's 0.5 m CHM were empty and every lone return was
a tree top: 151,563 trees (~300/ha) where the canopy raster has ~20 peaks/ha. With
algorithm 4 the build has 19,578 trees with merged, flat crowns, so tree detection on the
1 m modelled canopy is not good enough for closed forest; the canopy REPLACE spike (hub
#24) follows.

## Amendment: the LiDAR and GEDI comparison (P2-22 item 4, 2026-12-23)
`scripts/evaluate/tapajos_lidar.py` measures the TAP_A03 build (algorithm 4, prepare `1148453ea23989e1`) against two references. They need the Earthdata login (P2-21). The comparison is reported, not gated (P2-22).
- **Airborne LiDAR** (ORNL DAAC 1644, 2018 epoch, 8 tiles): ground (class 2) and first-return surface gridded at 1 m on the build's grid.
  - The tiles carry no CRS. The guide gives WGS 84 / UTM 21S and no vertical datum.
  - The heights are orthometric: GEDI ground, converted from the ellipsoid to EGM2008, is 1.7 m above them (median; n = 100). Ellipsoidal heights would put them about 18 m away.
- **GEDI L2A** v002: 183 quality shots (quality flag 1, not degraded, sensitivity at least 0.95), subset by NASA Harmony.

| Build minus reference (m) | Median | Mean | p05 | p95 | RMSE |
|---|---|---|---|---|---|
| Ground vs LiDAR, all (3.62 M cells) | 8.45 | 9.90 | −2.14 | 28.19 | 13.59 |
| Ground vs LiDAR, under forest (LiDAR canopy at least 10 m; 54%) | 8.07 | 9.17 | −3.01 | 28.06 | 12.92 |
| Ground vs LiDAR, open (LiDAR canopy under 2 m) | 4.20 | 7.21 | −0.02 | 21.87 | 10.33 |
| Ground vs GEDI | 8.75 | 8.38 | −4.99 | 24.83 | 12.78 |
| Canopy height vs LiDAR, all | −2.54 | −4.27 | −17.26 | 5.05 | 8.08 |
| Canopy height vs LiDAR, under forest | −6.33 | −6.99 | −20.25 | 4.23 | 10.27 |
| Canopy height vs GEDI rh98 | −4.19 | −5.00 | −17.62 | 9.71 | 9.79 |

Canopy height percentiles: build p50 9.5, p90 21.7, p99 25.3 m; LiDAR p50 12.5, p90 29.1, p99 39.5 m.

**What it shows:**
- **Ground:** the modelled ground is about 8 m too high. Two independent references agree on this, so the "9 m higher under forest" noted above is bias, not relief. GLO-30 is a radar surface model, and its phase centre sits inside the canopy. Interpolating under the forest from clearings does not remove the bias, because the clearings themselves are only about 4 m off: they are regrowth and edges, not bare ground.
- **Canopy:** the Meta/WRI canopy heights underestimate tall forest by about 6 m (p99 25 m against 40 m), as expected for this product.
- **Effect on the model:** the two errors partly cancel in the surface: tree tops are about 2 m too high in absolute terms.

**Possible follow-up (not done; it would change the no-LiDAR ground):** lower the GLO-30 ground under forest by a share of the canopy height, fitted on this comparison. Published GLO-30 penetration studies give values of this size. This would be a P2 decision, because it changes the M14 output.

## Amendment: the site and the FLONA boundary (2026-12-24)
The Amazon scan left open whether TAP_A03 lies inside the Floresta Nacional do Tapajós. **It does not.**
- **Boundary:** ICMBio, *Limites das Unidades de Conservação Federais* (December 2026; WFS layer `ICMBio:limiteucsfederais_a` on the INDE GeoServer), FLONA do Tapajós, CNUC 0000.00.0123. The polygon follows the legal description (*memorial descritivo*). The unit was created by Decreto 73.684 (1974) and reduced by Lei 12.678 (2012); 525,056 ha.
- **Result, in SIRGAS 2000 / UTM 21S:** 0.0% of the 4.92 km² AOI is inside the FLONA. The nearest point of the AOI is **2.85 km** from its boundary. The Tapajós-Arapiuns extractive reserve is 29 km away.
- **What it means:**
  - The site is forest and farmland on the BR-163 side, outside the reduced FLONA: "near the Tapajós National Forest", not in it.
  - Its intact forest is not protected forest. This matches the clearings and regrowth seen in the build.
  - The ORNL name (TAP_A03, "Tapajós") stays correct as a survey name.
- **Wording to fix later:**
  - The AOI file's `note` (`aois/tapajos-tap-a03.geojson`) and the comment on `check_point` in `config/regions/br-utm21.yml` say "Tapajós National Forest". The AOI hash is taken over the file's bytes, so editing the note would change every Tapajós fingerprint. It is corrected with the next Tapajós change that rebuilds products anyway.
  - The Amazon style's description names the national forest only as the place of the Sentinel-2 scene used for colours, which is correct.
- **Licence:** the ICMBio and MMA boundary data are CC BY (dados.mma.gov.br). It was used for this check only; nothing is redistributed.

## Amendment: the Mamirauá site (2026-12-24)
The owner chose option (a) on hub #24 ("Mamirauá a"): a box of about 8 km² on INPE's EBA LiDAR transect 1012, built like Tapajós, with the strip inside it as the LiDAR comparison.
- **Placement:**
  - ESA WorldCover and Sentinel-2 show the transect following the north bank of the Rio Solimões for its first ~10 km, then running into forest. It does not cross river → várzea → lake, as the hub proposal said.
  - The box therefore sits around km 6–10, where the river, bank and sand bars, várzea forest and an oxbow lake meet: **3.6 × 2.4 km, 8.7 km²** (`aois/mamiraua-eba-1012.geojson`), with about 3.5 km of the strip.
- **Protected area** (Overture `land_use`, from OSM):
  - Two thirds of the AOI, the land and the lake, lie in the Reserva de Desenvolvimento Sustentável Mamirauá, a state reserve of Amazonas.
  - The remaining 2.89 km² is almost all (2.74 km²) the river channel, which is outside it.
  - The Amanã reserve is 24.5 km away.
- **Sources** (profile `br-mamiraua`, region `br-utm20`; no keys):
  - GLO-30 tile S03 W066;
  - the Meta/WRI canopy height, quadkey 210100033;
  - Sentinel-2 L2A 20MKB 2024-08-18 (0.01% cloud; the tile covers the whole box with no gaps);
  - Overture;
  - WorldCover.

  The licences and notices are those of Tapajós above.
- **Three fixes the site needed** (existing products unchanged):
  - **Globe-spanning Overture records.** Overture's "Pacific Islands Heritage Marine National Monument" (lon −177 to 170) is in the Amazon bbox extract. In UTM 20S its far part projects to `inf`, which GEOS refuses in `intersects`. `features.overture.to_nztm` now drops the parts that do not project; a record with no part left becomes empty, so it is skipped.
  - **A roadless AOI.** The site has no mapped road, so the transport stage writes an empty layer, as the water stage already does for an inland AOI.
  - **Water is not ground** (`modelled_terrain` algorithm 5). GLO-30 flattens water bodies to one height. The terrain fill took those cells as open ground, so the river at low water dragged the várzea floor down about 11 m. Flat areas (every 3 × 3 neighbour equal on the native grid, at least 9 cells, grown by one) are now left out of the open ground. Their GLO-30 height is taken as the water surface:
    - the terrain there is a nominal bed 1 m below it;
    - the surface model keeps the water surface;
    - the modelled points carry water returns (class 9) at it every 2 m, so the water stage takes the level from them, as from LiDAR (672,336 returns, level 33.5 m).

    Leaving the terrain at the water surface made it fight the water surface in depth from a distance (5 cm apart); with the bed, terrain within the offset of the water surface fell from 97.5% to 0.02%. Tapajós has no such cells, so its terrain is unchanged.
- **Build** (default config, `styles/amazon.json`; algorithm 5):
  - 76,369 trees (5,485 palms) and 876 canopy patches;
  - the Solimões as one water polygon of 2.74 km², level 33.5 m from the modelled water returns;
  - one modelled building;
  - empty transport and barrier layers.

  Validator 0 errors, 0 warnings; QA pass. 264 s of stage time (terrain 126 s, water 67 s, vegetation 48 s), peak RSS 1.8 GB, product 178 MB in 417 GLBs.
- **Known gaps:**
  - The oxbow lake is not mapped in Overture, so it is drawn as ground under canopy.
  - **The far river:** the water layer has content only at level 2 and a root error of 60 (plan §5.3), as at every site, so from a few kilometres only the nearer water tiles load and the rest of the river shows as the terrain's dark ground (`docs/evidence/amazon/mamiraua-first-build.jpg`, top left). It shows here because a third of the AOI is river. A longer water range would change every product, so it is a P2 question, not part of this site.
  - The ground under forest is about 5 m low (below).

### Comparison with EBA transect 1012 (reported, not gated)
- **Reference:** INPE EBA L1A, `NP_T-1012.laz` (CC BY 4.0; Zenodo record 7636454, member of `transectos amazonas p2.zip`, extracted alone by HTTP range requests). 41.5 M points in EPSG:31980, classes 0, 2 and 4; header dated day 259 of 2016.
- **Heights:** the header has no vertical CRS. Returns over open water lie about 2 m above GLO-30's water level, as ellipsoidal heights would here, so 2.26 m (the EGM2008 separation) is subtracted (`scripts/evaluate/mamiraua_lidar.py --z-shift-m 2.26`).
- **Masking:** mapped water plus 30 m is left out. 1.73 M 1 m cells are compared; 32% are under forest (LiDAR canopy at least 10 m).

| Build minus LiDAR (m) | Median | Mean | P05 | P95 | RMSE |
|---|---|---|---|---|---|
| Ground, all (algorithm 4, before the water fix) | −8.90 | −9.66 | −24.82 | 2.13 | 13.05 |
| Ground, under forest (algorithm 4) | −8.21 | −8.86 | −20.11 | −0.17 | 10.81 |
| Ground, all | −5.62 | −6.50 | −21.36 | 5.08 | 10.75 |
| Ground, under forest | −4.97 | −5.60 | −16.90 | 3.24 | 8.38 |
| Ground, open (LiDAR canopy under 2 m) | 3.00 | −1.47 | −21.67 | 6.70 | 9.64 |
| Canopy height, all | 4.41 | 4.50 | −8.84 | 17.66 | 9.70 |
| Canopy height, under forest | 0.16 | −0.73 | −13.93 | 10.95 | 8.91 |

**What it shows:**
- **Raw GLO-30** under forest is 8.5 m above the LiDAR ground (median), the same bias as at Tapajós (+8.1 m). Its phase centre is about halfway up the canopy: GLO-30 minus half the canopy height has a median error of +1.4 m under forest.
- **The modelled ground** is too low here, unlike at Tapajós. The only open ground in the AOI is the river's sand bars and the lake clearing, at low-water level, so the fill puts the raised várzea floor (about 10 m above low water) near their height.
- **Canopy heights** agree under forest. Over the whole strip the build is higher, because the Meta/WRI heights put canopy over the bars and edges.
- **Next:** a general fix for the no-LiDAR ground, for example GLO-30 minus a share of the canopy height fitted on the two comparisons. The owner deferred it (hub #24, 2026-12-23): "we will need to come back to deal with that more generally".

## Amendment: water colour from the imagery (hub #24 item 3, 2026-12-24)

The owner asked for the Mamirauá river to take its colour from Sentinel-2. The river is brown with sediment, but the default water drew it blue.

**Decision:** a style option, `water.observed_colour`, off by default and on in `styles/amazon.json` (0.2.0).
- **The colour:** for each water body, the median RGB of the build's imagery inside it, inset by `inset_m` (30 m) so the banks and sand bars are left out. Pixels that are empty (0) or brighter than `max_value` (200; glint and cloud) are skipped. A body with fewer than `min_pixels` (100) usable pixels keeps the style's colour.
- **The tint:** the water's deep, shore and far colours all move by `strength` × (target − deep colour), so the gradient and ripples keep their shape. Each body records its colour and pixel count in `style_choices`. QA reports how many bodies were tinted. The imagery's licence is added to the water's licence references.
- **The render calibration:** the viewer's transparency, ripple and sky reflection lighten the water and shift it towards blue. Set to the observed colour, the river rendered washed-out grey. `render.samples` therefore lists measured pairs of built colour and rendered colour, and each channel of the target is interpolated from them, clamped beyond the samples. The build refuses samples that are not increasing in any channel.
  - Two fitted models were tried first and dropped: straight lines in sRGB (the river came out ochre) and straight lines in linear light (pink). Blue follows neither.
  - The four samples come from the Mamirauá renders at the bank and overview views.
  - A different viewer or lighting needs new samples. Without `render`, the target is the observed colour itself.

**Result at Mamirauá:**

| | Colour |
|---|---|
| Observed (Sentinel-2, 593,151 pixels) | `#7b6d52`, (123, 109, 82) |
| Rendered before (default water) | (96, 126, 147) |
| Rendered after | (123, 107, 89) |

Validator 0 errors; QA pass. Evidence: `docs/evidence/amazon/mamiraua-water-colour.jpg`. The river now reads close to the colour of the sand bars, as it does in the imagery.

## Amendment: the ground share, algorithm 6 (hub #24, 2026-12-24)

The owner approved the follow-up above ("Ground share yes", hub #24, 2026-12-23 21:31 UTC): model the no-LiDAR ground under forest as GLO-30 minus a share of the canopy height, fitted on the two LiDAR comparisons.

**Decision:** modelled terrain algorithm 6.
- **The ground:** GLO-30 minus `canopy_share` (0.85) times the canopy height, both smoothed over `smooth_m` (15 m; GLO-30 cells are 30 m). Water cells are left out of the smoothing (normalised convolution), so rivers do not pull the banks down. Water keeps its surface and nominal bed as before.
- **The open fill** of algorithms 4 and 5 (ground from open cells, filled under the forest) stays available as `open_fill: 1`. On both comparisons it was worse: Tapajós's clearings sit above the forest floor, and Mamirauá's only open ground is the sand bars at low water.
- **Old locks:** a lock resolved before algorithm 6 has no `canopy_share` in its parameters and keeps the open fill, so it rebuilds byte for byte. To move a site to algorithm 6, re-resolve its modelled sources (`3dgeo-tiles acquire --only ...`).

> **Corrected on 30 December 2026:** the Mamirauá figures in this amendment were measured against canopy, not ground. See the last amendment.

**The fit** (`smooth(GLO-30 − k × smooth(CHM))` against the LiDAR ground, k from 0 to 1.5 in steps of 0.05):

| Under forest | Best k | Error at k = 0.85: median / RMSE (m) |
|---|---|---|
| Tapajós (TAP_A03, ORNL DAAC 1644, 2018) | 1.05 | +3.36 / 6.50 |
| Mamirauá (EBA transect 1012) | 0.65 | −2.83 / 7.67 |

The sites disagree, probably because the Meta/WRI canopy heights underestimate Tapajós's taller forest more (p99 25 m against 40 m). k = 0.85 gives the lowest RMSE under forest averaged over the two sites. A site-specific share can be set in the source parameters.

**Measured on the builds** (build ground minus LiDAR ground, m):

| | Algorithm 5: median / RMSE | Algorithm 6: median / RMSE |
|---|---|---|
| Tapajós, under forest | +8.07 / 12.92 | +3.14 / 5.40 |
| Tapajós, all | +8.45 / 13.59 | +2.78 / 6.20 |
| Tapajós, open | +4.20 / 10.33 | +2.40 / 7.28 |
| Mamirauá, under forest | −4.97 / 8.38 | −3.28 / 7.59 |
| Mamirauá, all | −5.62 / 10.75 | −4.37 / 10.18 |
| Mamirauá, open | +3.00 / 9.64 | +2.36 / 9.78 |

Canopy heights are unchanged. Both builds pass QA with 0 validator errors (products `355fb4fb92fb3724`, `9482a76173ddd5a9`). Evidence: `docs/evidence/amazon/ground-share.jpg`. The forest and its regrowth sit lower at Tapajós, with no seams at the forest edges. Within about 40 m of a forest edge the smoothing blends the two levels, which is below GLO-30's resolution.


## Amendment: water bodies and wet banks from ESA WorldCover (hub #24 item 2a, 2026-12-25)

At Mamirauá Overture draws the Solimões' north bank as a few straight lines, about 0.56 km² short of the real bank inside the AOI, and has no oxbow lake. The first attempt (draft #142, closed unmerged) traced GLO-30's flattened water (30 m) and added only parts clear of the mapped water. The owner asked for ESA WorldCover 2021 (10 m) instead, and for the coarse river to be extended out to WorldCover's bank (hub #24). WorldCover was already locked for the context layer (ADR 0057), so no new source is needed.

**Decision:** an opt-in features rule, `features.worldcover_water` in the site profile's pipeline section (`true`, or a mapping that overrides the defaults below); on in `br-mamiraua.yml`. It reads WorldCover class 80 (permanent water bodies) on a 10 m grid in the site CRS and does three things.

- **Polygons** (judgement): the class-80 cells traced, closed and opened by 10 m (one pixel) so the stair steps round off, then simplified by 1 m. #142 used 15 m for 30 m data.
- **Extension** (the owner's ask; thresholds are judgement): WorldCover water that is outside the mapped polygons and within 10 m of them joins the nearest mapped water body, so the river reaches WorldCover's bank. The feature keeps its Overture ID, and its `licence_refs` gain WorldCover. Guards against WorldCover's own errors:
  - Holes in the mapped water count as mapped (sourced: the map says land). WorldCover, a 2021 composite, has water over the mapped sand-bar island (about 0.15 km²), and the island stays land.
  - An extension stops 500 m from the mapped water. The widest gap at Mamirauá is about 300 m, so this cuts only a WorldCover arm running far inland.
  - Strips narrower than 10 m along a mapped bank that is already about right, and extension pieces under 500 m², are dropped.
- **Lakes** (thresholds are judgement): WorldCover water that stays more than 10 m from the mapped water becomes a water body (`water:worldcover:<n>`, provider `worldcover`, class `water`: WorldCover does not say lake, river or pond) when it is at least 2,500 m² (25 pixels, about 50 m across). Smaller parts are single-pixel noise at this resolution and too small to read from the viewer.
- **Wet bank** (judgement): land within 30 m of the resulting water, and WorldCover class 90 (herbaceous wetland) anywhere, less WorldCover's built-up cells, becomes `land` polygons of class `wet_bank` (`land:worldcover:wet_bank.<n>`). The terrain's procedural ground draws them with a new material, `wet_bank`, where the style has one (`styles/amazon.json` 0.3.0: a dark olive, evidence weight 0.35). Before, this strip was `auto` ground, split between pasture and bare earth by the Sentinel-2 greenness, and the August 2024 low-water imagery made it read as mud. The band is not limited to WorldCover's non-tree cells: at Mamirauá WorldCover maps trees right up to the lake, where the modelled canopy leaves gaps, and under the trees the ground is hidden anyway. There is no class 90 at Mamirauá.
- **Terrain under an extension** (needed; judgement on the height): GLO-30 has land 3-8 m above the river in the strip WorldCover adds (median 38.5 m against the river's 33.5 m), so the first build hid most of the extension under the terrain (15.7% of the river's surface, against 2% before). The features stage now also writes each body's added area (`water_extensions.parquet`), and the terrain stage lowers the DEM there to the median DEM under the body's mapped part, its bed (32.5 m at Mamirauá). The two DEM cells outside it ramp linearly back up, so the bank is not a one-cell cliff. LiDAR ground points in the lowered area and on its ramp are left out of the terrain QA, which records each lowered area and height. Only the terrain mesh changes: the prepared DEM, the points and the water level are as before.
- **Water colour:** the extended and new bodies are water features like any other, so the water stage tints each towards its own Sentinel-2 median (`water.observed_colour`, above) and sets its level from the modelled water returns. One fix was needed. The lake's observed colour, `#212f26` (33, 47, 38), is darker than every render sample in red and green but not in blue, and clamping each channel on its own made it render bright olive. An observed colour outside the rendered range is now first moved into it by the same amount on every channel, so its hue survives. That alone lifted the lake to a pale grey-blue (96, 110, 101), so two darker samples were measured the same way as the others (a build with every water body at the input colour, the median rendered pixel of the river in the bank view): (10, 15, 0) renders (37, 51, 31), and (45, 55, 2) renders (83, 99, 33). A third, (25, 35, 1), rendered the same blue as (45, 55, 2) and was left out, because the samples must increase. The lake now solves to (10, 15, 6), the darkest input measured, after the shift. Colours inside the old range, such as the river's, solve exactly as before. Only the Amazon style has render samples, and its change here gives its products new water fingerprints anyway.
- **Fingerprint:** the features stage adds the rule's version and WorldCover's lock entry only where the site opts in. Other products keep their IDs. The ground material is appended to the material list, so other materials keep their index and noise seed. Products built with the Amazon style get a new terrain fingerprint from the style change, but without the rule they draw no wet bank. The product's attribution already credits WorldCover (the buildings and vegetation layers read it), so the credits do not change.

**Result at Mamirauá** (product `67ace0ec0a223d2a`; main is `a021acd41ca32bc1`):

| | Main | WorldCover water |
|---|---|---|
| Solimões in the AOI | 2.74 km² | 3.29 km² (+0.557 km² of bank strip, up to 297 m beyond Overture's line) |
| Its level, colour | 33.5 m, `#7b6d52` (593,151 pixels) | 33.5 m, `#7b6d52` (724,934 pixels) |
| Water hidden by terrain | 2.0% | 1.8% |
| Oxbow lake | missing (ground, renders (44, 57, 44)) | 180,608 m², level 39.5 m (37,711 water returns), observed `#212f26` (33, 47, 38), renders (46, 65, 61) |
| Wet bank | none | 313,969 m² in 3 parts |

The mapped sand-bar island stays land. The river renders (121, 103, 84) against its observed (123, 109, 82); main renders (125, 109, 90). Terrain QA against the modelled ground points: RMSE 0.052 m (0.048 m within 1 m), with the 0.557 km² lowered strip and its ramp left out. Validator 0 errors, 0 warnings; QA pass. Evidence: `docs/evidence/amazon/mamiraua-worldcover-water-viewer.jpg` (main and this change in the viewer; `mamiraua-worldcover-water.jpg` is the earlier map of WorldCover against GLO-30 and Overture).

**Locks:** WorldCover is already in Mamirauá's lock, so no `acquire` is needed. A site whose lock lacks a `land_cover_grid` source and that turns the rule on gets a warning and no change.

## Amendment: water colour from the imagery in the default style (hub, 2026-12-25)

The owner asked for the water colour from the imagery (above) at every site, not only with the Amazon style.

**Decision:** `styles/default.json` 1.17.0 turns `water.observed_colour` on, with the same settings as `styles/amazon.json`: strength 1.0, inset 30 m, at least 100 usable pixels, pixels above 200 skipped, and the same six render samples. The other styles (canterbury, sonoran, switzerland, luxembourg, eastern-ontario) are opt-in and unchanged; each could turn it on the same way.

**The samples are reused, not re-measured.** The samples depend on the viewer and on the style's water settings (alpha, roughness, ripple, shore and far colours and gradients, sediment). The default style's `water` block is identical to Amazon's apart from `observed_colour`, and the viewer is the same. The remaining difference is the sun: the viewer's fixed sun (March equinox, 11:00 local solar time) stands higher at Mamirauá (2.7° S) than at Christchurch (43.5° S) or Northland rural (35.5° S). This was checked on the main builds, which draw the default deep colour (61, 95, 115). At Mamirauá that colour renders (96, 126, 147). At the NZ sites it renders (99, 126, 144) on Victoria Lake and (91, 121, 142) and (93, 123, 144) on the Hokianga Harbour. Each is within 5 of the Mamirauá value in every channel, so the response carries over and no new samples were measured. A narrow river renders lighter, (112, 137, 147) on the Avon, because its whole surface lies within the 30 m shore gradient.

**How it was measured:** the views look south (heading π, towards the sunlit side). In each view, the water is the set of pixels that change by more than 24 (sum of the RGB differences) when the viewer's water layer is hidden. The rendered colour is the median of those pixels.

**Results** (products built from each site's existing lock with the default worker count; validator 0 errors and 0 warnings, QA pass on all four):

| Site | Products (main → this change) | Bodies tinted |
|---|---|---|
| Christchurch central | `9a038d73e38cf228` → `d607ee64b4e8d6a6` | 19 of 174 polygons. The other 155 have fewer than 100 usable pixels, mostly small swimming pools; 97 channels and 9 dry beds are never tinted |
| Northland rural | `6e68a376eb51cb01` → `a2ed4b6817d1b81f` | 3 of 3 |

| Body | Observed (pixels) | Rendered, main | Rendered, this change |
|---|---|---|---|
| Avon / Ōtākaro (93,967 m²) | `#2a3529` (42, 53, 41) (93,626) | (112, 137, 147) | (76, 88, 66) |
| Victoria Lake | `#5a665c` (90, 102, 92) (3,546) | (99, 126, 144) | (93, 105, 99) |
| Hokianga Harbour (4.03 km² in the AOI), open water | `#556b55` (85, 107, 85) (3,225,965) | (91, 121, 142) | (80, 103, 89) |
| Hokianga Harbour, tidal arm | same body | (93, 123, 144) | (82, 105, 92) |

The other Christchurch bodies include the second Avon polygon, `#293528`; the Wairarapa Stream, `#32402e`; Albert Lake, `#576a4d`; Kiosk Lake, `#1b221e`; and two swimming pools, `#b0bcb4` and `#68b5bd`. Northland's tidal river is `#3e5a4f` and its small pond `#666d5b`.

Evidence: `docs/evidence/water/christchurch-observed-colour.jpg` and `docs/evidence/water/northland-rural-observed-colour.jpg`. Each row shows main, this change and the imagery of the same place, rotated to face south. Victoria Lake and the harbour come within about 10 of the observed colour in every channel. They now read grey-green, as in the imagery, where main drew them blue. The Avon reads dark olive, as in the imagery, but stays about 35 lighter than observed, for the shore-gradient reason above.

**Known limits:**
- **One colour per body.** The Hokianga Harbour is one polygon covering the open harbour and a tidal arm of channels, mud flats and mangroves. Its median is a blend of the two. The open harbour, pale and milky green in the imagery (sediment and surf), renders darker and greener than it looks; the tidal arm comes closer. No size cap was added: the result is closer to the imagery than the blue was in both parts. A per-area colour (for example, the imagery smoothed over a few hundred metres) would be the fix, and is not done here.
- **Tide and season.** The colour is whatever the imagery shows: tidal mud at low water, algae or a sediment plume on the day of capture.
- **Narrow rivers and streams.** A river narrower than the 30 m shore gradient renders lighter than its observed colour. Its inset is empty, so the median is taken over the whole outline, which can include overhanging trees and bank shadow. That is one reason the Avon's observed colour is so dark. *(Since 31 December 2026 trees are left out; see "Amendment: a fair sample of each water body" at the end.)*
- **Small bodies** (fewer than 100 usable pixels: most swimming pools and small ponds), channels drawn from lines, and dry beds keep the style's colour.
- **Christchurch AOI:** neither the Heathcote nor the estuary is inside `aois/christchurch-central.geojson`, so they were not checked.
- **Seeds:** the version bump changes the style reference `default@1.17.0`. That reference is part of every §5.10 seed, so every product built with the default style also gets new generated choices, such as facade colours and window variants. This is visible in the evidence, for example as one building's new facade.
- **Fingerprints:** the style hash changes, so the transport, water, context, buildings, vegetation and tiles stages re-run for every default-style product. Prepare, features and terrain keep their fingerprints.

## Amendment: the Mamirauá comparison was against canopy (v1.0 plan V5b, 2026-12-30)

`scripts/evaluate/score_terrain.py` scores any terrain raster at any site. It first reproduced this ADR's figures for both sites exactly. Its check of the reference then showed that the Mamirauá figures were wrong.

**The fault:** in INPE's file (`NP_T-1012.laz`, level L1A), class 2 is not ground. It holds the last return of every pulse: 19.4 million points whose average return number equals their average number of returns (1.39). Under forest, many last returns are in the canopy.
- The "ground" heights spread over 18.7 m (p95 − p5, median) within a 30 m block of this floodplain. At Tapajós the figure is 1.3 m.

**The correction:** the ground is filtered from the same last returns (PDAL's SMRF; settings in `filter_ground`). It spreads over 1.0 m within a block. As a check, its median differs from the lowest 2% of the last returns in the same blocks by 0.06 m (median of 2,335 blocks).

| Under forest, candidate minus LiDAR ground: median / RMSE (m) | Published | Corrected |
|---|---|---|
| Mamirauá, GLO-30 uncorrected | not published | +17.34 / 17.58 |
| Mamirauá, algorithm 6 (share 0.85) | −3.28 / 7.59 | **+4.89 / 6.07** |
| Tapajós, GLO-30 uncorrected | not published | +17.83 / 17.56 |
| Tapajós, algorithm 6 (share 0.85) | +3.14 / 5.40 | unchanged |

**The share, fitted again** under forest, k from 0.60 to 1.60 in steps of 0.05, over all the LiDAR (it reaches past the built area, so the figures at 0.85 differ from the table above):

| | Best k | RMSE at the best k | RMSE at 0.85 |
|---|---|---|---|
| Tapajós | 1.05 | 5.50 | 6.16 |
| Mamirauá, with the 2.26 m datum shift | 1.15 | 4.89 | 6.68 |
| Mamirauá, without the shift | 1.00 | 4.39 | 5.01 |
| Mean of the two sites, with / without the shift | 1.10 / 1.00–1.05 | 5.30 / 4.95 | 6.42 / 5.58 |

- **The sites agree.** The explanation above for their difference (canopy heights underestimated more at Tapajós) is no longer needed.
- **0.85 takes off too little** at both sites, with or without the shift. A share of 1.05 is within 0.03 m of the best mean RMSE in both cases.
- **The default stays 0.85 for now.** The share is decided in the v1.0 plan's V3 change that brings in GEDTM30, scored with this script against the filtered ground at both sites. The Amazon products then change once, not twice.
- **The datum shift is still an assumption.** Its size is that of EGM2008 above the ellipsoid here (2.1 to 2.3 m over the site). Whether the file's heights are ellipsoidal could not be settled:
  - The header gives a horizontal CRS and no height reference.
  - Over the river, 60 m inside the banks, the LiDAR is at 35.26 m and GLO-30 at 33.50 m (medians). A difference of 1.76 m would suit ellipsoidal heights, but the river's level changes by metres with the season, and the two were measured at different times.
  - No 30 m block of bare land lies more than 60 m from the water, so there is no steady surface to compare.
  - Scores at Mamirauá are therefore given with and without the shift.

**Held-out shares.** To compare the corrected model fairly with GEDTM30, each site is scored with the share fitted at the other one. The GEDTM30 brief (hub, 29 December 2026) gives 0.65 for Tapajós, which came from the wrong reference. These values replace it, on the same cells as the first table:

| Under forest | Held-out share | Median / RMSE (m) |
|---|---|---|
| Tapajós | 1.15 (Mamirauá with the datum shift) | −1.95 / 5.15 |
| Tapajós | 1.00 (Mamirauá without the shift) | +0.62 / 4.69 |
| Mamirauá, with the datum shift | 1.05 (Tapajós) | +2.15 / 4.39 |
| Mamirauá, without the shift | 1.05 (Tapajós) | −0.11 / 3.73 |

## Considered and not adopted: the lower of two models under trees (2026-12-30)

**Decision (the owner, 29 December 2026, 20:35 UTC): no.** The ground without LiDAR comes from one source, GEDTM30 ([V1-PLAN.md](../V1-PLAN.md), V3). A rule that takes the lower of two models mixes source data and makes the provenance unclear. It would amount to a new elevation product, which is outside the present scope.

**What was considered:** where the canopy height map, averaged over 30 m, is above 10 m, take the lower of GEDTM30 and the corrected model with a share of 1.05.

- **Evidence:** ten forests with LiDAR ([METHODS.md](../METHODS.md), section 12). The mean RMSE under forest would go from 9.3 m to 7.5 m. It is better at 8 sites and worse at 2: Nordmarka (6.3 to 8.3 m) and Northland (4.0 to 4.4 m).
- **Limit:** the form of the rule was chosen after seeing these sites.
- **What it means for products:** in closed forest without LiDAR, expect a ground error of 3.8 to 16.3 m RMSE, mostly too high.

## Amendment: a fair sample of each water body (register rows 58 and 61, 2026-12-31)

**The fault.** At Kaiapoi, one part of the Kaiapoi River was olive brown between blue parts, with a sharp line where the map divides the river. The photo was read 30 m inside each outline. The river is about 50 m wide, so only 591 of that part's 58,749 m² were left, all at one wide spot, and willows stand there. The other two parts had no pixels at all and kept the style's blue.

**The decision** (`water/observed.py`):
1. **A fair share.** The pixels 30 m inside the outline count only if they are at least `min_share` (10%) of the body. Otherwise 10 m is tried, then 3 m, then the whole outline. Below 10% even then, the body keeps the style's colours.
2. **No trees, boats or bridges.** Pixels where the measured surface model is more than 2 m above the ground are left out. Without a measured surface model, nothing is left out. The imagery's NDVI was considered for those sites and rejected: it would also hide water under floating plants, and no site so far has a near-infrared band without a measured surface. A colour test was considered and rejected: water with algae is green too. A modelled surface (30 m cells) can't show which pixels, so it isn't used.
3. **One river, one colour.** Parts that touch and have the same name are read together. Unnamed parts, and parts with different names, keep their own colours: the Rhine and the harbour basins at Basel really differ. Two limits: the median is over all the parts, so the widest decides it, and an estuary that turns from brown to blue under one name gets one colour.

4. **No shore colour across open water.** The shore colour followed every edge of a mapped outline, also where two water bodies meet and where the built area ends. That drew a pale line across the harbour mouth at Basel, and would where the Limmat leaves Lake Zurich. The distance is now measured to the banks of all the connected water (`banks`), so the colour also runs on without a step.

QA (`observed_colour`) names how trees were found and lists the bodies that kept the style's colours.

**The evidence**, from the same photos before and after:

| Site | Body | Before | After |
|---|---|---|---|
| Kaiapoi | Kaiapoi River, three parts | `#7a7961`, style, style | `#3d464a` for all three (10 m inside, 33% seen) |
| Kaiapoi | Cam River | `#4b5452` | `#485253` |
| Christchurch | Avon, two parts | `#2a3529`, `#293528` | `#262e28`, `#242f27` |
| Christchurch | Albert Lake | `#576a4d` | `#647456` |
| Northland rural | Hokianga Harbour | `#556b55` | `#5c6f59` |
| Basel | Wiese | `#2d3121` | `#26261a` |

At Ottawa, Burlington, Emmendingen, Mamirauá and Basel, no body's drawn colour changes by more than 3 of 255.

- **Both rules are needed.** At the Kaiapoi willows the surface model stands only 0.3 m above the ground (median): the LiDAR survey does not show most of them. The height test alone would have left the river olive.
- **The limits:** a body mostly under trees that the survey does not show still takes their colour. Two parts of one river without names can still differ.
