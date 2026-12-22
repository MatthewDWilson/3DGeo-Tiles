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
