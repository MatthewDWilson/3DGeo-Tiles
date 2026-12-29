# ADR 0153: The global ground without LiDAR, and height datums (v1.0 plan V3b, V3c)

- **Status:** proposed, 30 December 2026. The design follows the plan the owner approved on 29 December 2026 (V1-PLAN V3). Two parts need the owner's decision: section 3, the rule under forest (#351), and section 4, the placement of North American products (#347).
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

- A new source entry, `opengeohub.gedtm30_v1_2`, role `dem`, with adapter `url_cog`, CRS EPSG:4326 and vertical CRS EPSG:3855. Its title says "GEDTM30 v1.2 (the 30 m files linked from the v1.3.1 record)". Licence CC BY 4.0, with the citation the record asks for.
- **The scale tag is ignored:** the adapter reads the stored values as metres, whatever the tag says. A unit test pins this with a small raster that carries the wrong tag, and a check at `acquire` computes the median at the AOI with and without the tag and refuses the file if the version *with* the tag is nearer to GLO-30's median. Near sea level the two can't be told apart, so the pinned v1.2 address and the unit test cover that case.
- The uncertainty file is not fetched.

### 2. The default ground without LiDAR

- **New builds:** a site with no LiDAR and no national terrain model takes GEDTM30 as its `dem`. This includes `--official-sources` with no terrain entry (ADR 0141).
- **The corrected Copernicus model stays selectable:** `terrain.global_ground: corrected` in the pipeline config, or the existing `model.*_dtm` sources in a profile. Its canopy share stays a setting, `terrain.canopy_share`, default **0.85**. In the ten closed forests 1.05 is better at eight and 0.85 at two (Nordmarka and Northland), but old locks and towns depend on 0.85: of seven mostly urban sites, 1.05 was better at three and 0.85 at four. Changing it would change existing products for little gain outside closed forest.
- **Old locks build as they do now:** a lock that names `model.*_dtm` keeps it, so the Amazon products and Emmendingen don't change until they are rebuilt from a new lock.
- **The surface model** (`dsm`) is unchanged: GLO-30, or the modelled surface where a profile names it.

### 3. Under forest: a setting, off until the owner decides (#351)

- `terrain.under_canopy: lower` takes, where the mapped canopy **averaged over 30 m** is over `terrain.under_canopy_min_m` (default **10 m**; a per-cell test would be a different rule from the one scored), the lower of GEDTM30 and the corrected model at `terrain.under_canopy_share` (default **1.05**). Elsewhere it is GEDTM30. The default is `terrain.under_canopy: off`.
- Over the ten forests the rule lowers mean RMSE from 9.3 to 7.5 m. It is better at eight and worse at Nordmarka and Northland. In towns and on open ground it changes little (#351), except at Nordmarka, where open-ground RMSE goes from 3.3 to 4.1 m. A threshold of 10 m gives the same forest gain as 3 m (7.51 against 7.50 m); in towns it does less harm at Burlington and Ottawa and gives less gain at Zurich and Christchurch, all by under 0.2 m.
- **Limit:** the rule's form was chosen after seeing these sites, so it is not independently tested.
- If the owner says yes on #351, the default becomes `lower` in its own small PR, and the affected products are rebuilt once.

### 4. Height datums

- **Each source states its datum,** and heights are converted through both geoid grids, as the plan says. The build stops if a grid is missing (`pixi run fetch-geoid --region <id>`).
- **The NAD83 step:** for regions whose horizontal CRS is any NAD83 realisation (NAD83(2011), NAD83(CSRS) at Ottawa: the CRS name starts with "NAD83"), the conversion between ellipsoidal heights adds PROJ's time-dependent step from EPSG:6319 to EPSG:7912 at epoch 2010.0. It moves from the review agent's scoring script into `crs.py` as one function, used by the scoring script and the pipeline. It refuses a step that PROJ reports as a "Ballpark" operation, or one over 2 m in size. Tests at Burlington, Ottawa, Tucson and Oregon; the step is −0.4 m in Alaska and 1.6 m at Miami, inside the limit. New Zealand, Switzerland, Luxembourg, Brazil, Norway and Malaysia need no step.
- **Product placement (#347):** with the step, North American products move to their true place on the globe, about 1 m lower in the northeast and Arizona. Nothing inside a product changes. This moves the root transform, so it is an output-contract change, and the owner decides. Proposed: in the same PR, before the v1.0 rebuild.
- **Heights inside a product** use the region's vertical datum, as now. ADR 0150 part 6 adds `ground_elev_egm2008_m` beside it, using this conversion.

### 5. What a product says about its ground

- The QA report's `modelled_sources` gains, for a GEDTM30 ground, the expected error from V5 by land class, on 30 m blocks (METHODS, #351):

  | GEDTM30, 30 m blocks | Median (m) | RMSE (m) | Sites |
  |---|---|---|---|
  | Open ground | −5.0 to +2.1 | 1.2 to 4.4 | 13 |
  | Closed forest | −5.1 to +13.4 | 3.8 to 16.3 | 10 |

  With the forest rule on, closed-forest RMSE is 4 to 12 m. The figures live in one file (`terrain/expected_error.yml`) with the source of each, so new scores change one file.
- `METHODS.md` gives the same table, with the review agent's scores.

## Order of work

1. This ADR (proposed). The owner decides sections 3 and 4 in the daily list.
2. GEDTM30 source and adapter, with the scale-tag test and the `acquire` check.
3. The NAD83 step in `crs.py`, with its tests. The placement part waits for the owner's answer on #347.
4. `terrain.global_ground`, `terrain.under_canopy` (off) and the expected-error file; METHODS.
5. Kaiapoi with its LiDAR removed and Emmendingen, built with GEDTM30 and with the corrected model, and compared with the V0 baselines.

## Consequences

- New sites without LiDAR get a ground that is far better than raw GLO-30 under forest (GLO-30 is +17 to 18 m at the Amazon sites), and about as good as the corrected model at 0.85 on average. In the open GLO-30 is slightly better at two sites (Ottawa, Northland).
- Old locks keep building the same products until they are rebuilt.
- A product says how far its ground may be off, by land class.
- North American products move about 1 m on the globe if the owner agrees.

## Alternatives considered

- **Keep the corrected model as the default:** rejected by the approved plan. The scores don't clearly favour it outside closed forest.
- **A forest exception by default now:** left to the owner (#351). The rule is built, but off.
- **Use GEDTM30's uncertainty layer as a confidence value:** rejected, because it doesn't predict the error at the scored sites.
