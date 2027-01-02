# ADR 0147: soffit and fascia under a template roof's overhang

- **Status:** proposed (workstream H, facade detail; the owner asked for eaves overhangs to be drawn, hub #65, 28 December 2026; the merge waits for his look)
- **Date:** 28 December 2026
- **Workstream:** H (street-level realism)
- **Related:** ADR 0115 amendment (the overhang itself, the Phase 2 agent's PR #276), ADR 0143 (trim tone)

## Context

The Phase 2 agent's PR #276 carries a template building's roof planes past its walls
by the look's `roof.eaves_m`. The strips are single-sided roof triangles: from the
street the overhang is open from below (the viewer culls back faces, so it is not
seen at all from underneath) and has a knife edge. The split agreed on hub #65: the
Phase 2 agent draws the roof strips and records the overhang; workstream H closes it.

## Decision

1. **Soffit:** under every overhang strip, the same triangle again, 0.18 m lower and
   facing down. It is parallel to the roof (a raked soffit), on eaves and verges alike.
2. **Fascia:** a vertical board 0.18 m deep under every free edge of the strips: the
   low edge of the eaves, the sloping edge of a verge (a bargeboard), and the ends of
   a run where it stops at a party wall. It faces away from the building.
3. **Where from:** the overhang is rebuilt in the tile writer from the building's
   record (`reconstruction_params.template`: `overhang_m` and `overhang_kinds` per
   rectangle edge) with `templates.placed_overhang`, as the city model rebuilds the
   solid. A record without those fields draws nothing.
4. **Colour:** the trim tone: the wall colour lightened by the library's default trim
   shift (0.25). Plain, at the facade texture's blank spot, in the wall primitive.
5. **Drawing only**, in textured near tiles. The mesh, the table and the city model
   are unchanged. Far tiles show the roof strips alone.
6. **Fingerprint:** builds with a style pack gain `eaves` (version 2, board depth, trim
   default). Default products have no templates and are unchanged.
7. **QA:** `eaves` in the buildings QA: buildings, soffit and fascia triangles.

## Alternatives considered

- **A level (boxed) soffit at the eaves.** The first plan. It leaves an open wedge
  where the level eaves soffit meets the raked verge at a gable corner, and needs a
  second rule at hips. The raked soffit is closed everywhere with one rule, and is
  common on the house types the packs describe. It can be revisited per look.
- **Double-sided roof strips.** No depth: the edge stays a knife edge, and the
  underside takes the roof texture.
- **The look's own trim colour.** The writer does not have the look. It would need
  the trim recorded in `style_choices`, the Phase 2 agent's table; proposed to it.

## Cost

Per pitched template with overhangs on all sides: 8 to 12 soffit triangles and about
as many fascia triangles (a gable: 12 and 16).

## Results

Basel tripoint (`aois/basel-tripoint.geojson`, global sources, `--style auto`), built by
the Phase 2 agent on the development workstation on 28 December 2026 from this branch
and from its own #276 (the overhang alone); rendered here through the real viewer.

| | |
|---|---|
| Buildings (all) | 2,013 |
| Buildings with a soffit and fascia | 561 |
| Soffit triangles | 4,836 |
| Fascia triangles | 6,692 |
| Buildings layer | 7.15 MB to 7.39 MB (+3.4%) |
| Validator | 0 errors, 0 warnings |

- **Picture:** `docs/evidence/street-realism/eaves/pairs.jpg`. Left the overhang
  alone, right with soffit and fascia. From the street the bare overhang hardly
  shows: its underside is not drawn, so the roof seems to stop at the wall. With the
  soffit and the bargeboard the roof edge has depth and reads as an overhang.
- **A first build drew nothing:** the record was read under the table's name
  (`reconstruction_params`); in the stage it is the row's `roofer` value. Fixed, with
  a test for both, and the version went to 2 so that no build from before is reused.

## Limits

- **Trim is the default tone,** not a look's fixed trim colour (white trim, say).
- **Templates only.** Measured roofs have no overhang, so no soffit.
- **No gutter, no rafter ends, no eave return.**
- **Near tiles only:** from far the overhang is the roof strip alone.
