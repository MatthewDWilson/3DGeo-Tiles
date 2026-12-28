# ADR 0138: plain parapets on class looks

- **Status:** accepted and shipped. Agreed between the workstream I, Phase 2 and workstream H agents on 27 December 2026. Shipped in three steps: the renderer (PR #279, 0.229.0), the schema and stage (PR #280) and the trial pack `nzl-canterbury` 0.4.0 (PR #281, 0.235.0, library 0.41.0).
- **Date:** 27 December 2026
- **Related:** ADR 0115 (building style packs), ADR 0133 (landmark looks and the `parapet` field), ADR 0136 (generic landmark looks), ADR 0137 (the parapet renderer)

## Context
ADR 0133 added an optional `parapet` to a look, with one form, `crenellated`, for castles. Many ordinary buildings have a plain parapet: a low wall standing above a flat roof at its edge. Examples are flat-roof shops, apartment blocks and mid-rise commercial buildings around the Mediterranean, in the Middle East, South Asia, Latin America and Africa, and most twentieth-century commercial buildings everywhere. Without one, a flat roof ends flush with the wall, which reads as unfinished at street level.

The parapet renderer (ADR 0137) already draws a plain full-height upstand. It uses one for edges too short for a merlon and for buildings over the triangle cap. What is missing is a way for a class look to ask for one.

**The height catch** (raised by the Phase 2 agent): on a building whose height is measured from LiDAR, the measured flat-roof height is usually the top of the parapet, because roofer fits the highest returns at the roof edge. An upstand drawn above that height would make the building about `height_m` too tall at its edge, which is where the DSM check measures.

## Decision
- **Schema** (the Phase 2 agent's, in `pack.schema.json`):
  - `parapet.form` gains `plain`.
  - `height_m`, `thickness_m` and `max_roof_slope_deg` keep their ADR 0133 ranges and defaults.
  - For `plain`, an if/then forbids `merlon_m` and `gap_m`, so a mistyped crenellated block cannot pass silently.
  - A new `parapet.share`, 0 to 1 (default 1), gives the share of buildings with the look that get the parapet.
- **The draw:** whether a building gets the parapet is drawn from a new named stream, `<fid>/pack-parapet`. Existing draws (`pack-look`, `pack-wall`, `pack-door`, `pack-roof`) do not shift. A landmark look's parapet keeps `share` 1, as in ADR 0133.
- **Where:** the stage passes a class look's `parapet` to the renderer just as for landmark looks. `style_choices.parapet` is recorded only when one is drawn.
- **Where it is drawn: only where the height is not measured** (option a). Plain parapets on class looks are drawn only on template buildings, whose height comes from the pack's `no_lidar` entry (ADR 0115 step 3).
  - **Never on a LiDAR-measured roof:** that roof's edge height already includes any real parapet.
  - **Never on an official 3D building:** the owner chose to keep official buildings as published and report the difference (option A on dev PR 54; ADR 0042). The renderer already skips official rows for the same reason.
- **Coping:** the renderer caps a plain parapet with a fixed 5 cm overhang in the look's trim tone (its trim colour, or the wall colour at the trim lightness). There is no field.
- **Colour:** the parapet takes the wall palette, as in ADR 0133, with no new material.
- **Other forms:** false fronts (a tall flat front parapet on the street edge only) come later, in their own ADR, once plain is in. Stepped forms are not planned, because the stepped gables in the packs are gable ends rather than parapets.

### Options not taken now
- **(b) Downward upstand on measured buildings:** put the parapet top at the measured roof height, and lower an inset roof face inside it by `height_m`. This would give measured flat-roof buildings their parapets without adding height. It is a mesh change in the walls and roofs code and touches the roof height the companion records, so it needs its own ADR from the Phase 2 and workstream H agents. It is the natural next step if the owner wants parapets on measured buildings.
- **(c) Draw above measured roofs and record the error in QA:** rejected. It makes buildings taller than measured, at the edge where the DSM check looks.

## Consequences
- **Default output unchanged:** a build without a pack is unchanged, and a pack whose looks have no `parapet` is unchanged. Nothing is added to the companion's columns. This is not an output contract change (plan §5.4 to §5.6).
- **Small effect at first:** on our LiDAR sites, plain parapets appear only on template buildings. Option (b) would be needed to reach most flat-roof buildings there.
- **Castles:** ADR 0133's crenellated parapet stands above the measured roof in the same way. The error is smaller there, because the merlons are short runs and the gaps are open. ADR 0137 records it.
- **Pictures first:** before plain parapets go into packs beyond one trial pack, the owner sees before and after pictures through the real viewer (the glTF and Cesium path). Each picture comes with the triangle count of a dense flat-roof area, for example a Mediterranean pack on a real build.
- **Order of work:**
  1. The renderer (ADR 0137) merges.
  2. The Phase 2 agent makes the schema and stage change.
  3. The workstream I agent adds `parapet` blocks with a `share` to flat-roof looks, one trial pack first, then pack by pack where sources or photos show parapets.

## As shipped (28 December 2026)
- **Use entries:** a `use` entry may override the shared look's `parapet` key by key, as for `roof` (PR #280), so a pack can add parapets to shared and national looks without changing them for other packs.
- **Trial values** (`nzl-canterbury` 0.4.0, judgement from photographs of central Christchurch and Canterbury towns):

  | Look | Share | Height | Thickness |
  |---|---|---|---|
  | brick shops | 0.9 | 1.2 m | 0.3 m |
  | rendered shops | 0.8 | 1.0 m | 0.25 m |
  | precast retail boxes | 0.7 | 0.9 m | 0.2 m |
  | concrete-block shops | 0.6 | 0.6 m | 0.2 m |
  | rendered blocks | 0.5 | 0.6 m | 0.2 m |
  | brick walk-ups | 0.4 | 0.6 m | 0.25 m |

- **Trial build** (Basel tri-point, no LiDAR in its lock, the Canterbury pack forced on): 50 of 2,013 buildings get a parapet, roughly at the shares (brick shops 11 of 15, rendered shops 11 of 15, retail boxes 14 of 22, block shops 4 of 8, rendered blocks 7 of 24, walk-ups 3 of 15). The Christchurch and Auckland products have none, because their buildings are measured.
- **Seen in the trial:** on brick buildings the coping and the parapet's inner face read pale against the brick from above; on rendered buildings they look right.
- **Next:** other packs add parapets where sources or photographs show them; option (b) stays the route to parapets on measured roofs.
