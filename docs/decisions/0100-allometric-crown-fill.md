# ADR 0100: Allometric crown fill for closed forest

- **Status:** proposed
- **Date:** 2026-12-21
- **Context:**
  - **The owner's review** (hub #24, 2026-12-21): individual trees look much better than a
    canopy surface (ADR 0099), but the forest needs to be closed, with no ground between
    the crowns.
  - **The problem at Tapajós** (ADR 0097): the 1 m modelled canopy has about 20
    peaks/ha. Watershed crowns are therefore far larger than real ones (P99 radius
    20.5 m), and one tree per crown leaves ground between them.

## Decision

1. **`vegetation.crown_fill`, off by default:** `{radius_per_m, spacing_m}`, set per source
   profile. Products without it are unchanged. A version marker is in the stage
   fingerprint when it is on.
2. **What it does:** a watershed crown larger than 1.5 × an allometric crown (radius
   `radius_per_m` × height) is replaced by trees on a **global lattice** of `spacing_m`.
   - Each lattice point is jittered by up to 0.3 × the spacing, by a hash of its index.
   - A point becomes a tree where it falls in such a crown, with the smoothed CHM at least
     3 m.
   - Each tree's height is the raw CHM maximum within its allometric radius, and its crown
     radius is that allometric radius.
   - No two trees are closer than 1.5 m, so the 0.5 m-rounded feature IDs never collide.
3. **Why a global lattice:**
   - **First attempt (rejected):** a greedy fill, per cell, from the highest cell down. It
     placed different trees on either side of each L2 seam, which gave duplicate feature
     IDs and overlapping trees. It also took 17 minutes.
   - **The lattice:** it is in world coordinates, so neighbouring cells agree along their
     seams, and it is vectorised (2:17 for the whole build).
4. **Tapajós:** radius 0.25 × height and an 8 m lattice, about 150 crowns/ha. The build
   has 50,555 trees (median 18.2 m, crown radius 4.5 m, at most 9.0 m), with a median of
   189 and a maximum of 290 per 128 m tile. QA pass
   (`docs/evidence/amazon/tapajos-crown-fill.jpg`).

## Consequences

- Tall forest reads as closed canopy made of individual crowns, close up and from a
  distance.
- **Low regrowth (2–5 m):** it has no tree tops of 3 m and over, so it stays as canopy
  patches, which look blocky. It needs its own treatment: shrub models, or patches with
  softened edges.
- **Budget:** 290 trees × about 550 triangles is about 0.16 M triangles per 128 m tile,
  far below the 2 M limit. The distance at which the trees switch to the far form
  (about 1 km, the owner on #24 and #32) is the next budget question.
- The lattice spacing is a regional choice. Where LiDAR resolves single crowns, the
  setting stays off.

## Amendment: jitter without rows (2026-12-24)

**Why:** the owner saw "striping effects in the tree positions, like they are in jittered rows" in the wide Mamirauá view (hub #24, 2026-12-23).

**The cause:** the x and y jitters came from one multiplicative hash with salts 1 and 2, which only flipped low bits. The two jitters were tied, and (y − x) took four values per cell, so every filled tree lay on one of four diagonal lines. Together with the ±0.3 × spacing jitter, the lattice showed from a distance.

**The change** (`CROWN_FILL_ALGORITHM` 4, `PATCH_SHRUBS_ALGORITHM` 4):
- **The hash:** SplitMix64 over the packed lattice index, with the salt mixed in, so the x and y jitters are independent.
- **The jitter:** each point lies anywhere in the middle 70% of its cell (`JITTER_MARGIN` 0.15), so neighbours stay at least 2.4 m apart.
- **Seams still agree:** the lattice stays global, so neighbouring cells place the same points along their seam. The shrub lattice of ADR 0107 uses the same function.

**Seam duplicates:** the claim above that "the 0.5 m-rounded feature IDs never collide" held only within one cell.
- **How they arise:** cells segment their own windows, so one cell can keep a crown as a watershed tree while its neighbour fills the same crown from the lattice. Two trees on raster centres 0.5 m apart across the seam then round to one ID.
- **Measured:** the first Tapajós rebuild with the new jitter failed on 37 such duplicates.
- **The fix:** when the cells' results are combined, a tree whose ID an earlier cell (in step order) already gave is dropped. The drops are counted as `seam_duplicates_dropped` in the stage stats. Builds without duplicates are unchanged.

**Tapajós, measured on the full builds:**

| | Before | After |
|---|---|---|
| Trees | 50,555 | 50,439 (37 seam duplicates dropped) |
| Nearest neighbour, median | 6.02 m | 5.02 m |
| Nearest neighbour, 5th percentile | 4.00 m | 2.24 m |
| Density across the cell along (y − x), 16 bins: peak / trough, relative to the mean | 2.07 / 0.04 | 1.02 / 0.96 |
| Density along (y + x): peak / trough | 2.17 / 0.36 | 1.03 / 0.97 |
| Validator | 0 errors | 0 errors |
| QA | pass | pass |
| Size | 112 MB | 112 MB |

Renders: `docs/evidence/amazon/tapajos-lattice-jitter.jpg`.

## Amendment: every site without LiDAR (31 December 2026)

**Why:** register row 60, found by review in the full-detail views of Emmendingen, a town with no LiDAR whose trees come from the Meta/WRI canopy raster (ADR 0097, 0153). The median crown was 1.49 × as wide as tall, against 0.67 at Kaiapoi and 0.33 at Burlington; 14% were over twice as wide as tall, and the widest was 39.7 m. The raster is smooth, so one watershed crown spans a row of street trees or a block of gardens: the problem this ADR solved for closed forest at Tapajós, in town.

**The change:**
1. **Crown fill is on for every shipped profile whose trees may come from a modelled point cloud**: Emmendingen, Basel tripoint and the global-sources Zurich join Tapajós and Mamirauá. A test checks that no such profile is without it.
2. **`radius_spread`** (new, default 0): each filled crown's radius is the allometric radius times a factor in [1 − spread, 1 + spread], drawn by a hash of the lattice point. Without it every filled tree has one crown ratio, and so one library model, since models are chosen by crown ratio. Positions and heights don't depend on it, and with 0 the output is unchanged, so Tapajós and Mamirauá keep their trees.
3. **No fill where survey LiDAR has data:** a crown whose top lies inside the observed footprint (ADR 0145) is never refilled. At Basel, swissSURFACE3D covers the Swiss part, where single crowns are resolved.
4. **The town setting:** `{radius_per_m: 0.3, spacing_m: 5.0, radius_spread: 0.3}`.
5. **Filled trees say so:** their `reconstruction_method` starts `rule: crown-fill lattice`, so their evidence (ADR 0150 §3) is an invented position and shape and a modelled height. They were labelled as CHM peaks before, which made their position modelled. Tapajós and Mamirauá change in these two fields only (`CROWN_FILL_ALGORITHM` 5).

**Calibration (Basel tripoint):** the trees of the swissSURFACE3D build, on the 95 ha where it has vegetation points, against the same steps (watershed crowns, then the fill) run on the cached canopy raster of the same area.

| | Trees/ha | Median radius | Radius / height, P25 / P50 / P75 | Crown cover |
|---|---|---|---|---|
| LiDAR | 55 | 2.8 m | 0.22 / 0.29 / 0.38 | 0.21 |
| Canopy raster, no fill (as before) | 12 | 5.5 m | 0.54 / 0.67 / 0.82 | 0.17 |
| Fill 0.30, 5 m, no spread | 59 | 2.8 m | 0.30 / 0.30 / 0.30 | 0.19 |
| **Fill 0.30, 5 m, spread 0.3** | **59** | **2.8 m** | **0.25 / 0.30 / 0.34** | **0.20** |
| Fill 0.30, 4 m, spread 0.3 | 93 | 2.8 m | 0.25 / 0.30 / 0.34 | 0.31 |
| Fill 0.30, 5.5 m, spread 0.3 | 49 | 2.7 m | 0.25 / 0.30 / 0.34 | 0.16 |
| Fill 0.25, 5 m (no spread) | 60 | 2.2 m | 0.25 | 0.13 |
| Fill 0.40, 5 m (no spread) | 56 | 3.9 m | 0.40 | 0.33 |

The 5 m lattice gives the LiDAR density, and 0.3 × height its median radius and crown cover. The radius spread of ±30% gives a quartile range close to the LiDAR's.

**Positions are not observed.** Only about 22% of LiDAR trees of 6 m and over have a filled tree within 3 m (7% before), so filled trees stand where the canopy is, not where single trees stand. From this amendment their position is `invented` (point 5).

**Emmendingen** (the same steps on its canopy raster, 38 ha):

| | Trees/ha | Width / height, median | Over 2 × as wide as tall | Widest |
|---|---|---|---|---|
| Before | 8.0 | 1.43 | 10.7% | 44.4 m |
| After | 44.8 | 0.60 | 0% | 20.6 m |

The widest crown left is a tall watershed crown within 1.5 × its allometric size, which is kept as before.

