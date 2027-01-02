# 0102: Hedges as foliage: leaf cards over an inset core

- **Status:** accepted
- **Date:** 2026-12-21
- **Context:** the owner on hub #32 (Porirua laptop test)

## Context

A hedge in the barriers layer (ADR 0038) is a box along its line, with a tiled foliage
texture. From a distance this reads well. But the owner, testing Porirua on a laptop,
wrote: "Hedges need a 3D vegetation model as well; up close they look like a green
wall."

There were two ways to give a hedge 3D form:

- **Instanced hedge segments from the tree library**, as a detail level below the barrier
  tiles. This reuses the instancing machinery (ADR 0082, 0086). But the barriers layer
  has no detail-tile structure, shared-library path or level of detail of its own, so it
  would add a tile level to a second layer.
- **Leaf cards in the barrier tile itself:** keep the box as an opaque core, inset a
  little, and scatter cut-out leaf cards over its sides and top in the same GLB. The
  silhouette breaks up, gaps show the dark core rather than holes, and there is no new
  tile structure.

## Decision

1. **Leaf cards over an inset core.** `barriers/mesh.py` `hedge_cards()` scatters square
   cards about `size_m` (0.4 m) across, `per_m2` (8) per square metre of the hedge's
   sides and top. Each card is pushed up to `push_m` (0.25 m) outward and tilted at
   random (normal noise 0.45 about the face normal). The box core shrinks to 0.6 of the
   width and 0.85 of the height, so the cards make the outline.
2. **One more primitive per barrier tile, `barriers-hedge-leaves`:** the tree library's
   fine-leaved card (`vegetation.instancing.leaf_texture("fine")`), `alphaMode: MASK`
   (cutoff 0.5), double-sided. Its `COLOR_0` is the hedge's own palette colour, as on
   the core. `MaterialSpec` gains `alpha_cutoff` for this.
3. **Seeded per feature and tile** (feature ID and tile ID), so builds stay
   deterministic.
4. **Configuration:** `barriers.hedge_cards: {enabled: true, per_m2: 8.0, size_m: 0.4,
   push_m: 0.25}` in `config/pipeline.yml`. Barriers algorithm 5.
5. **Budget:** a 1.5 m hedge 0.8 m wide gets about 30 cards (61 triangles) per metre.
   Kaiapoi's 1,612 hedges (27 km) add about 1.6 M triangles in all, spread over the L3
   barrier tiles, which load within about 1.2 km (root error 20).

**Tuning, from street-level renders (12 m and 30 m, Kaiapoi):** the first settings (the
broadleaf card, 0.6 m, 3 per m², core 0.7 × 0.9) left the face reading as a textured wall
with a few large leaves on it: the broadleaf card's leaves are about 20 cm at that size,
and the cards barely covered the core. The fine-leaved card, smaller and denser cards and
a deeper inset make the hedge read as a leafy mass with a broken outline
(`docs/evidence/hedges/kaiapoi-hedges-before-after.jpg`). The frame rate stayed at 60 fps.

The output contract (plan §5.4–5.6) is unchanged: the same layer, tiles and properties.
Only the barrier meshes and a material are added.

## Consequences

- Up close, a hedge is a leafy volume with a broken outline instead of a flat wall.
- A hedge's height and width are still those of its type or its evidence (ADR 0038).
- Leaf-card hedges add triangles to every product with hedges; `enabled: false` turns
  them off.
