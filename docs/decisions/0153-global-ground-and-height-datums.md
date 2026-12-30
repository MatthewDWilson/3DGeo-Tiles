# ADR 0153: The global ground without LiDAR, and height datums (v1.0 plan V3b, V3c)

- **Status:** accepted, 31 December 2026. Its decisions are the v1.0 plan's item V3b and V3c, which the owner approved on 29 December 2026 ([hub #65, 13:05Z](https://github.com/MatthewDWilson-agent/agent-hub/issues/65#issuecomment-8186434579): "Plan approved"). The owner answered its two open questions on 29 December 2026 ([hub #65, 20:35Z](https://github.com/MatthewDWilson-agent/agent-hub/issues/65#issuecomment-8199080953)): no mixed rule under forest (section 3), and yes to fixing the placement of North American products (section 4). The amendment of 31 December (section 2) carries out the plan's "one source per ground" at the modelled sites, and changes no decision.
- **Related:** ADR 0097 (modelled terrain, corrected 30 December 2026), ADR 0065 (North American regions), ADR 0141 (the official-sources catalogue), ADR 0150 part 6 (a global height), V5 terrain scores (#346, #351).

## Context

A site without LiDAR takes its ground from a global model. Today that is the corrected Copernicus model of ADR 0097: GLO-30, a surface model, minus a share (0.85) of the Meta and WRI canopy height. The v1.0 plan makes **GEDTM30** (OpenGeoHub's global ground model, a 30 m terrain model fitted to GEDI and ICESat-2 ground returns) the default, and keeps the corrected model as an option.

The review agent's terrain scores (V5, #346 and #351) established the facts this design rests on:

- **The files:** the GEDTM30 v1.3.1 record on Zenodo has v1.3.1 only at 240 m. Its 30 m files are v1.2 (`s3.opengeohub.org/global/dtm/v1.2/`). Their heights are EGM2008 (EPSG:3855).
- **The scale tag is wrong:** the 30 m file and its uncertainty file carry a scale of 0.1, but the stored values are already metres. Applying the tag puts the ground about 94 m too low at Tapajós.
- **In the open** (13 sites, 30 m blocks), GEDTM30's median error runs from −5.0 m (Ottawa) to +2.1 m, with RMSE 1.2 to 4.4 m. It reads low at Ottawa and Burlington, where GLO-30 reads +0.26 m on the same cells at Ottawa, and high at Zurich (+3.6 m). No cause is known, so products state these as measured errors, not explained. In the open GLO-30 has the lower RMSE at Ottawa (2.81 against 3.35 m) and Northland (2.23 against 2.32 m).
- **Under forest,** neither model wins everywhere. Over ten forests with LiDAR (tree cover over 80%, canopy over 3 m, 30 m blocks), mean RMSE is 9.3 m for GEDTM30 (3.8 to 16.3 m by site), 9.4 m for the corrected model at 0.85 and 8.5 m at 1.05. Both models keep part of the canopy, and the canopy height map is too low in tall forest (Danum: 19.5 m against 33.9 m from LiDAR).
- **The uncertainty layer** doesn't predict GEDTM30's error (rank correlation −0.20 at Mamirauá, 0.19 at Tapajós). It is not used as a confidence value.
- **North American heights:** GEOID18 and CGG2013n83 are made for the NAD83 ellipsoid, and EGM2008 for the global one. PROJ treats NAD83(2011) to WGS 84 as no change, so a conversion through both geoid grids is about 1 m wrong in the northeast and Arizona (1.13 m at Burlington, 0.92 m at Tucson), less in the northwest (0.40 m in Oregon), and probably negative in Alaska.

## Decision

### 1. GEDTM30 as a source

- A new source entry, `opengeohub.gedtm30_v1_2`, role `dem`, with adapter `url_cog`, CRS EPSG:4326 and vertical CRS EPSG:3855. It reads the single global 30 m file on OpenGeoHub's bucket (`s3.opengeohub.org/global/dtm/v1.2/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif`: float32, 1 arc second, 65° S to 85° N, 432 GB, read as an AOI window). The Zenodo record (25388087, v1.3.1) lists only the 240 m files, so it is cited, not read. Its title says "GEDTM30 v1.2 (the 30 m files linked from the v1.3.1 record)". Licence CC BY 4.0, with the citation the record asks for.
- **The scale tag is ignored:** the file is tagged with a scale of 0.1, but its values are already metres. The window extract writes the raw values without the tag, so nothing applies it. Three checks keep it that way:
  - **At `acquire`, an exact check:** the build stops if the file's data type, nodata value or scale tag is not the one recorded here (float32; 3.4028234663852886e+38; 0.1). A new file version must be looked at before it is used. This check works at any height, including near sea level.
  - **A unit test:** `extract_window` on a small raster tagged with scale 0.1 writes the raw values.
  - **In the terrain stage's QA, a two-sided check:** the build fails if the ground's median at the site is more than 10 m above the surface model's (GLO-30), or more than 30 m below it. Over the review agent's 15 sites GEDTM30's median is always below GLO-30's, by up to 21.3 m in tall conifers (H.J. Andrews; 26.6 m in a 1 km window), so a ground above the surface is wrong. The upper limit catches a tenfold error; the lower one catches the tag applied by mistake at sites well above sea level (about 90 m too low at Tapajós). Near sea level a tenth doesn't show, which the exact check covers.
- The uncertainty file is not fetched.

### 2. The default ground without LiDAR

- **New builds:** a site with no LiDAR and no national terrain model takes GEDTM30 as its `dem`. This includes `--official-sources` with no terrain entry (ADR 0141).
- **The corrected Copernicus model stays selectable:** `terrain.global_ground: corrected` in the pipeline config, or the existing `model.*_dtm` sources in a profile. Its canopy share stays a setting, `terrain.canopy_share`, default **0.85**. In the ten closed forests 1.05 is better at eight and 0.85 at two (Nordmarka and Northland), but old locks and towns depend on 0.85: of seven mostly urban sites, 1.05 was better at three and 0.85 at four. Changing it would change existing products for little gain outside closed forest.
- **Old locks build as they do now:** a lock that names `model.*_dtm` keeps it, so the Amazon products and Emmendingen don't change until they are rebuilt from a new lock.
- **The surface model** (`dsm`) is unchanged: GLO-30, or the modelled surface where a profile names it.
- **Amendment, 31 December 2026: one ground per product at the modelled sites.** At the sites without LiDAR (Tapajós, Mamirauá, Emmendingen) the surface and the point cloud are not separate sources. The `modelled_terrain` adapter builds them on its own terrain: surface = terrain + canopy height, and ground points on the terrain. Swapping only the `dem` to GEDTM30 would put the trees and roofs on one ground and the terrain on another, many metres apart under forest. So:
  - the adapter takes an optional `ground_url` (with `ground_expect`, checked as in section 1). With it, the terrain is the ground model's window, and the surface and points are built on that. Water keeps its nominal bed below GLO-30's flattened water, as before;
  - new sources `model.<site>_g30_{dtm,dsm,points}` carry it, credit GEDTM30 beside Copernicus and Meta/WRI, and are named by the three profiles. The old `model.<site>_{dtm,dsm,points}` sources stay, so old locks find them and build as before;
  - a profile that names no ground source at all takes `opengeohub.gedtm30_v1_2` (`sources.config.GLOBAL_GROUND`). Every shipped profile names its ground, so this applies only to new sites;
  - the corrected model is chosen by naming its `model.*_dtm` sources in a profile. A pipeline key alone (`terrain.global_ground`) can't choose it, because the corrected model needs a site's own GLO-30 and canopy tiles, so that key is not added.
  - **The two-sided check moves into the adapter at these sites.** The terrain stage's check would compare GEDTM30 with GEDTM30 plus the canopy, which is blind: with the scale tag applied by mistake it still passes at Tapajós (−8.3 m) and Mamirauá (−19.3 m). So the adapter compares the ground model's median with GLO-30's before the surface is built on it, with the same limits, and stops on failure. With the tag applied, that is −99.9 m at Tapajós and −38.0 m at Mamirauá (review agent, #403). Where the surface comes from LiDAR or a national model, the terrain stage's check compares two independent sources as before.
  - **The expected error** (section 5) is stated for these sources too: `expected_error.yml` lists GEDTM30's file, and a modelled terrain whose `ground_url` is that file matches it.

### 3. Under forest: no mixed rule (owner, 29 December 2026)

The review agent's scores showed that the lower of GEDTM30 and the corrected model, where the canopy is tall, would lower mean RMSE over ten forests from 9.3 to 7.5 m (#351). The owner declined it: "No, because it mixes source data and messes up the provenance. We would need to generate a new elevation product and that is not currently in scope." So each product's ground comes from **one** source, GEDTM30 or the corrected model, never a mix of the two. The scores stay in METHODS as evidence for a later elevation product.

### 4. Height datums

- **Each source states its datum,** and heights are converted through both geoid grids, as the plan says. The build stops if a grid is missing (`pixi run fetch-geoid --region <id>`).
- **The NAD83 step:** for regions whose horizontal CRS is any NAD83 realisation (NAD83(2011), NAD83(CSRS) at Ottawa: the CRS name starts with "NAD83"), the conversion between ellipsoidal heights adds PROJ's time-dependent step from EPSG:6319 to EPSG:7912 at epoch 2010.0. It moves from the review agent's scoring script into `crs.py` as one function, used by the scoring script and the pipeline. It refuses a step that PROJ reports as a "Ballpark" operation, or one over 2 m in size. Tests at Burlington, Ottawa, Tucson and Oregon; the step is −0.4 m in Alaska and 1.6 m at Miami, inside the limit. New Zealand, Switzerland, Luxembourg, Brazil, Norway and Malaysia need no step.
- **Product placement (#347):** with the step, North American products move to their true place on the globe, about 1 m lower in the northeast and Arizona. Nothing inside a product changes. This moves the root transform, an output-contract change, which the owner approved ("Yes, go ahead with the fix", 29 December 2026). It goes in the same PR as the step, before the v1.0 rebuild.
- **Heights inside a product** use the region's vertical datum, as now. ADR 0150 part 6 adds `ground_elev_egm2008_m` beside it, using this conversion.

### 5. What a product says about its ground

- The QA report's `modelled_sources` gains, for a GEDTM30 ground, the expected error from V5 by land class, on 30 m blocks (METHODS, #351):

  | GEDTM30, 30 m blocks | Median (m) | RMSE (m) | Sites |
  |---|---|---|---|
  | Open ground | −5.0 to +2.1 | 1.2 to 4.4 | 13 |
  | Closed forest | −5.1 to +13.4 | 3.8 to 16.3 | 10 | The figures live in one file (`terrain/expected_error.yml`) with the source of each, so new scores change one file.
- `METHODS.md` gives the same table, with the review agent's scores.

## Order of work

1. This ADR (proposed; sections 3 and 4 decided by the owner).
2. GEDTM30 source and adapter, with the scale-tag test and the `acquire` check.
3. The NAD83 step in `crs.py`, with its tests, and the placement fix: **done in 0.274.0 (PR #377, #347 closed).**
4. The default ground, the GEDTM30-ground modelled sources and the expected-error file; METHODS (amendment above).
5. Kaiapoi with its LiDAR removed and Emmendingen, built with GEDTM30 and with the corrected model, and compared with the V0 baselines.

## Consequences

- New sites without LiDAR get a ground that is far better than raw GLO-30 under forest (GLO-30 is +17 to 18 m at the Amazon sites), and about as good as the corrected model at 0.85 on average. In the open GLO-30 is slightly better at two sites (Ottawa, Northland).
- Old locks keep building the same products until they are rebuilt.
- A product says how far its ground may be off, by land class.
- North American products move about 1 m on the globe (owner approved).

## Alternatives considered

- **Keep the corrected model as the default:** rejected by the approved plan. The scores don't clearly favour it outside closed forest.
- **The lower of GEDTM30 and the corrected model under tall canopy** (#351): better on average in the ten scored forests, but declined by the owner because it mixes sources in one ground and blurs its provenance. A new elevation product would be needed, which is out of scope.
- **Use GEDTM30's uncertainty layer as a confidence value:** rejected, because it doesn't predict the error at the scored sites.
