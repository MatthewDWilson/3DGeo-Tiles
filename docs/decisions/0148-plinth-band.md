# ADR 0148: the plinth band, a look's `base` at the foot of the walls

- **Status:** proposed (workstream H, facade detail; asked for by the workstream I agent on 26 December 2026 for eight country packs; the merge waits for the owner's look, because it changes builds with a style pack)
- **Date:** 28 December 2026
- **Workstream:** H (street-level realism)
- **Related:** ADR 0115 (style packs: `base` in a look, and `base.palette`), ADR 0078 (the facade fit), ADR 0139 and 0143 (balconies and porches, drawn the same way)

## Context

A look in a style pack may give a `base`: a band along the foot of the wall in another
colour, with a height, and a fixed colour, a palette or a lightness relative to the
wall. 657 looks in the library have one. Nothing drew it. The workstream I agent's
notes name the contrasting lower-wall band as typical of houses in Uruguay, Guatemala,
the Dominican Republic, Honduras, El Salvador, Nicaragua, Cuba and Costa Rica.

## Decision

1. **Recorded per building.** A building whose look has a `base` records
   `style_choices["base"]`: `height_m` and `colour`. The colour is the look's fixed
   `colour`, else one of its `palette`, else the wall colour with its lightness shifted
   by `lightness` (−0.12 where the look gives none).
2. **Its own stream.** The palette draw uses `<feature id>/pack-base`, which nothing
   else uses, and only a look with a `base.palette` draws from it. No other choice of
   any building moves.
3. **Drawn as a thin slab** 3 cm proud of each wall face, from the building's base up
   to the band's height: the outer face, the top and the two ends. In the wall
   primitive, plain, at the facade texture's blank spot, in the recorded colour.
4. **Under the windows.** The band is at most a quarter of the fitted storey high
   (0.75 m on a 3 m storey), just under the facade texture's window sill.
5. **Where:** every fitted wall face that reaches the ground and is at least 0.6 m
   long. Not on a party wall. On the door's face the band stops 0.5 m each side of
   the door.
6. **Cap:** 480 triangles a building (60 stretches); beyond it the longest are kept.
7. **Drawing only**, in textured near tiles. The mesh and the city model are
   unchanged. The table changes only in `style_choices`.
8. **Fingerprint:** builds with a style pack gain `plinth` (version, cap, default
   lightness) and rebuild the buildings stage once. No shipped style names a pack, so
   default products are unchanged.

## Alternatives considered

- **Painting the band into the facade texture.** One texture serves every building
  of a group, so the band could not have a colour per building, nor stop at a door.
- **Recolouring the wall's own triangles below the band height.** Needs every wall
  triangle cut at that height, and the vertex colour would still be multiplied by the
  window texture.
- **The full height of a tall base** (up to 3 m in the schema: a ground floor in
  another colour). It would cover the ground-floor windows. Left for a later step
  that tints the ground storey instead of covering it.

## Cost

Eight triangles per stretch of wall; a simple house has four to six stretches.

## Results

Central Christchurch (500 m), built on the development workstation on 28 December 2026
from main (0.229.0) and from this branch. Christchurch stands in for the geometry; the
packs supply the looks. Validator: 0 errors, 0 warnings in every build.

| Pack | Buildings | With a band | Band length | Triangles (most on one building) |
|---|---|---|---|---|
| Uruguay (`ury-country`) | 142 | 24 | 988 m | 1,000 (176) |
| Canterbury (`nzl-canterbury`) | 142 | 3 | 136 m | 184 (120) |

- **Buildings layer, Uruguay pack:** 1.586 MB to 1.604 MB (about +1.1%; approximate,
  because the two builds reconstructed the roofs separately, ADR 0016).
- **Picture:** `docs/evidence/street-realism/plinth/pairs.jpg`, Uruguay pack, through
  the real viewer. Left main, right with the band. The band runs along the foot of
  the wall under the windows, in its own colour per building, and stops each side of
  the door (rows 2 and 4).
- **Few buildings here have one** because the centre of Christchurch is mostly
  commercial and the packs give a base mainly to house looks.

## Limits

- **A base taller than a quarter storey is drawn a quarter storey high.** About 80
  looks give 2 m or more and mean a whole ground floor.
- **`base.material` is not drawn:** the band is a flat colour.
- **The building's base is its lowest point,** so on sloping ground the band is
  partly buried on the uphill side.
- **Templates and measured buildings alike** get the band, wherever the look has one.
- **Near tiles only.**
