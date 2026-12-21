# ADR 0095: Seasons for the far trees

- **Status:** accepted (the owner on hub #32, 2026-12-21: "#72, seasons for distant trees: also approved"). It adds to the output contract (plan §5.4–5.6; P2-20).
- **Date:** 2026-12-21
- **Context:** ADR 0049 (mid-canopy surfaces at L1 and L2), ADR 0082/0086 (instanced detail trees), ADR 0092 (the seasons time slider; P2-19, option A).

## Context

In 0.31.0 and 0.32.0 only the instanced detail trees change with the season. The far view is drawn by the mid-canopy height fields (L1 at 8 m, L2 at 4 m) and by merged trees, and stays in summer, so a seasonal scene turns green again as the camera pulls back. The owner asked for this to be fixed (hub #24, 2026-12-20 21:35 UTC): the far trees should change colour with the season in the same way as the close-up trees. The relay added:
- colour and phase should match across the switch from merged to instanced;
- leaf-off thinning;
- evergreens unchanged;
- byte stability when seasons are off;
- a far-view seasonal exemplar (Ottawa) for the catalogue.

The merged tiles' property table has no species (`taxon_drawn` is only in the companion layer), and a mid-canopy vertex belongs to no single tree. So the season has to be written per vertex.

## Decision (proposed)

### 1. A season code on every vegetation vertex, in seasonal products only

When a product is seasonal (`tree.season.mode: time_slider` with instanced detail trees, ADR 0092), `surface_glb` gives every vegetation primitive it writes a second feature-ID set, `_FEATURE_ID_1`, labelled `phenology`. The values use ADR 0092's code layout (`(profile index + 1) × 64 + jitter + 32`; 0 never changes):
- **Merged trees:** the tree's own code on crown vertices, 0 on the trunk (bark does not change, as in the instanced bark node).
- **Mid-canopy surfaces (L1, L2):** each vertex takes the code of the nearest tree whose crown, widened by half the level's grid step, reaches it; otherwise 0. It is the same code (profile and jitter) as that tree's instanced model, so colour and phase hold across the switch from far to near.
- **Canopy patches** (no tree): 0.

Instanced trees are unchanged: their set stays instance-level, as in 0.31.0.

### 2. The set has a small property table

Cesium 1.148 reads `propertyTables[id].class` for every primitive-level feature-ID set once a custom shader is set (`CustomShaderPipelineStage.getAllPropertyIds`). A per-vertex set without a property table, as P2-19 specified for instances, fails to load. So the per-vertex set points to property table 1, class `phenology`:
- row `c` decodes code `c`: `profile` (UINT8; 0 never changes, else 1 + the index into the layer's `extras.phenology.profiles`) and `jitter_days` (INT8);
- the table has `max code + 1` rows (at most about 1,200 rows, 2 bytes each);
- the class is declared in schema version 1.3.0 (1.2.0 plus the `phenology` class), written only in seasonal tiles. All other tiles keep schema 1.2.0.

The table also makes the code readable from the metadata alone. `_FEATURE_ID_0` and property table 0 stay the feature identity, as before.

### 3. The viewer

The season code in `viewer/season.js` runs where `HAS_INSTANCING` or `HAS_FEATURE_ID_1` is defined. Cesium defines `HAS_FEATURE_ID_1` on exactly the primitives that carry the second set, so buildings, terrain and products from before this change still skip it. The colour mix and the hashed leaf-off discard are the same code for near and far, so the far canopy thins as the instanced crowns do.

### 4. Softer autumn colours (owner, hub #24, 2026-12-20 23:25 UTC)

The owner found the far autumn colours very bright, and suggested a combination of higher surface roughness and lower brightness on the yellow and orange tones, but not the greens. Both are in the style, not the code:
- **Roughness:** the instanced leaves and bark now take the style's `tree.roughness`, as the merged crowns already did. Before, it was fixed at 0.9, so near and far always match now. Every style had 0.9, so other products are unchanged. `eastern-ontario` 0.2.0 sets 1.0.
- **`tree.season.autumn_value`** (time_slider only, default 1.0): the viewer multiplies the autumn colours by it before blending with the summer colour, so greens are unchanged. It reaches the viewer as `extras.phenology.autumn_value`, written only when it is not 1.0. `eastern-ontario` 0.2.0 sets 0.7. The URL parameter `autumn=` overrides it, alongside `peak=` and `spring=` (ADR 0092).

### 5. What does not change

- Products without seasons are byte-identical: the new arguments default to off, and unit tests check that the writer's and `surface_glb`'s output is unchanged without them.
- 0.31.0 and 0.32.0 products still work in the new viewer (their non-instanced primitives have no `_FEATURE_ID_1`).

## Alternatives considered

- **A vertex attribute (`_PHENOLOGY`) instead of a feature-ID set.** Cesium skips a custom shader on any primitive that lacks an attribute the shader names, and the instanced library meshes cannot carry per-instance codes per vertex. One shader could not serve both.
- **Point the set at property table 0.** Codes are not row indices; the validator rejects IDs beyond the table.
- **Colour the far surfaces at build time for one season.** It would not follow the slider.
- **Patch Cesium.** We pin Cesium from npm; a local patch would be lost on every upgrade.

## Consequences

- Seasonal tiles grow by one `<u2` attribute per vertex and a table of a few kilobytes.
- The plan needs amendments to §5.4 (the per-vertex set and table 1), §5.5 (schema 1.3.0, the `phenology` class) and §5.6 (`extras.phenology.autumn_value`) once approved.
