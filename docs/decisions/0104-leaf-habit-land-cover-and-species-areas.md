# ADR 0104: Deciduous or evergreen from land cover, and user species areas

- **Status:** accepted (the owner on hub #32, 2026-12-21, P2-25)
- **Date:** 2026-12-22
- **Context:** with `--season time-slider` (ADR 0103), a style without a season block took Canterbury's deciduous share (round broadleaf 0.6, columnar 0.8). In Porirua that stripped the native hillside bush in winter, though it is mostly evergreen. The owner, verbatim: "I would prefer to take the Copernicus land cover initially, but we should provide a way for users to modify this, for example it would be good to be able to use a geojson file with species lists or groups and proportions - that way NZ's native forests can be a user-added inclusion, since it will be missing from the Copernicus land cover." National land cover (LCDB for NZ) was left out, because the setup is international first.

## Decision

### 1. The order (`vegetation/leaf_habit.py`)

Where the style has a season block, a tree's leaf habit comes from the first of these that knows it:

1. **Its drawn taxon's leaf habit** (ADR 0091 §1), as before.
2. **A user species area's `deciduous_share`**, inside the area.
3. **The Copernicus forest type** at the tree (CGLS-LC100 2019, the `forest_type_grid` role the context layer already reads, ADR 0058). Only for trees of the class's leaf type:

   | Class | Broadleaf archetypes (round broadleaf, columnar, desert broadleaf, mangrove) | Conifers |
   |---|---|---|
   | 1 evergreen needleleaf | style | evergreen |
   | 2 evergreen broadleaf | evergreen | style |
   | 3 deciduous needleleaf | style | deciduous |
   | 4 deciduous broadleaf | deciduous | style |
   | 5 mixed, 0 unknown, 255 no forest | style | style |

   "Mixed" means no leaf type dominates, so it says nothing about evergreen or deciduous. Palms, succulents and shrubs stay with the style.
4. **The style's share** for the archetype.

- **QA:** `vegetation_qa.json` counts each tree's deciduous decision by source (`leaf_habit`: taxon, species area, land cover, style). Where land cover is mostly "no forest" or "unknown", most trees fall back to the style, and the counts show it.
- **Off switch:** `vegetation.leaf_habit.land_cover: false` restores the style share.

### 2. User species areas

`vegetation.species_areas` (in the source profile's `pipeline:` block or `--config`):

```yaml
vegetation:
  species_areas:
    path: ~/my-areas.geojson
    licence: CC-BY-4.0
    attribution: "Drawn by ... over ..."
    id: user.species_areas.my-areas     # optional
    title: "Native forest, Porirua"     # optional
```

- **The file:** a GeoJSON FeatureCollection in CRS84. Each feature is a Polygon or MultiPolygon with:
  - `species_weights`: taxon or group names to weights, as in a style. Every name must resolve in the taxa table, or the build stops and names it;
  - `deciduous_share` (0 to 1);
  - or both, and an optional `name`.
- **Inside an area:** its `species_weights` replace the style's for the species draw, so they set the trees' species, models and, through the taxa table, their leaf habit. Its `deciduous_share` decides the trees whose taxon leaves it open. Where areas overlap, the first in the file wins.
- **A source of the product:**
  - its sha256 is in the vegetation fingerprint;
  - it is credited in `attribution.json` and `ATTRIBUTION.md` with its licence;
  - every tree whose species or leaf habit it decided lists its id in `licence_refs` (amended in 0.282.0: a tree that only stands inside an area, in a build without seasons and with no `species_weights`, takes nothing from it and doesn't list it). In a seasonal build the Copernicus forest type is listed in the same way, on the trees whose deciduous share it gave;
  - `vegetation_qa.json` records it with tree counts per area.
- **Species points** (a mapped tree with its own species) would still win inside an area once they exist (ADR 0091 step 3).
- **Example:** `docs/examples/porirua-native-bush.geojson`, drawn over the LINZ orthophoto around Porirua's hillside gully. It lists kānuka, māhoe, karamū, tree ferns and pittosporum, with a deciduous share of 0.02.

### 3. What re-runs

- Products with a season block get `leaf_habit` in the vegetation fingerprint.
- A named species-area file adds its sha256.
- Default products keep their fingerprints.
- Where a tree's share is unchanged it keeps its random draws, so only trees whose decision changed look different. A unit test checks this.

## Consequences

- Seasonal products follow the forest map where it is clear and the style elsewhere. Users can correct both with a polygon file and no code.
- The Copernicus map is 100 m and from 2019: urban street trees mostly fall in "no forest" cells and keep the style's share.
- Found on the way: the taxa table took every *Fuchsia* as evergreen, but tree fuchsia (*F. excorticata*) is one of the few deciduous NZ natives. A species rule may now give its own `leaf` (`tree_taxa.json` 1.1.0), and *F. excorticata* is deciduous.
