# ADR 0143: porches, verandas, canopies and arcades at the door

- **Status:** accepted (workstream H, facade detail, third part; the owner approved the merge on hub #65, 28 December 2026, with porches held to the entrance area)
- **Date:** 28 December 2026

## Context

A look in a style pack can name a `porch` (ADR 0115): `canopy`, `porch`, `veranda`,
`arcade`, `stoop` or `recessed`, with an optional depth and width share. The gallery
draws it; the product did not. At street level it is the part of a facade nearest the
eye.

## Decision

1. **Kinds drawn:** `canopy` (a slab), `porch` and `veranda` (a slab on posts),
   `arcade` (a slab on piers). `stoop` and `recessed` are not drawn: they need the
   wall or the ground cut.
2. **Every building of such a look gets one.** There is no share and no random draw;
   the look's record in `style_choices["porch"]` is `{kind, slab, post}` and the
   optional `depth_m` and `width_share`.
3. **Where:** on the door's face (the rule of ADR 0139), centred on the door and moved
   along to stay on the face. Width is the look's share of the face, at least 2.2 m,
   within the entrance limits of point 6.
   Depth is the look's or the kind's default, at most 4 m (porch, veranda) or 6 m
   (canopy, arcade). The top is 0.15 m under the ground storey's head; the slab is
   0.14 m thick; posts are 0.12 m, piers 0.4 m, about every 3.2 m, at most 16.
4. **Colours:** the slab takes the roof colour for a porch or veranda and the trim
   colour otherwise; posts take the trim colour and arcade piers the wall colour. Trim
   follows the gallery's rule (ADR 0115), now shared in `buildings/looks_colour.py`.
5. **Neighbours:** footprints within 6.5 m are kept clear. A porch that would touch one
   is tried at half its width, then at the least width, then at 60% and 35% of its
   depth (at least 0.8 m). It is dropped only if the smallest still touches.
6. **Around the entrance, not across the building** (the owner's direction, hub #65,
   28 December 2026: "the porches should not usually cover the full width of the
   building, usually only around the entrance area"). Whatever share the look asks
   for, a canopy or porch is at most 4.5 m wide and at most 60% of its face; a veranda
   is at most 12 m, a house front; only an arcade runs the whole face. The style
   packs keep their `width_share` values. Before this rule the packs' share of 1.0
   gave canopies of 15 to 38 m at central Christchurch (PORCH_VERSION "3").
7. **Only with a pack that has a porch:** `style.pack_has_porch` gates the work and the
   fingerprint entry (`porch`: version, reach, overlap, trim default). No shipped
   default style changes.

## Results

Christchurch 500 m (`aois/christchurch-square.geojson`), the Canterbury pack, built on
the development workstation on 28 December 2026 from `h12-balconies` (without) and this
branch (with, the entrance limits of point 6 included). Validator: 0 errors, 0 warnings in both.

| | |
|---|---|
| Buildings whose look has a drawn kind | 105 |
| Drawn | 49 (46 canopies, 3 verandas; 3 made smaller to fit) |
| Not drawn | 50 not clear, 5 too low, 1 too narrow |
| Triangles added | 586 in all, at most 50 on one building |
| Posts | 12 |
| Widths | all 46 canopies 2.2 to 4.5 m (30 at the 4.5 m limit); verandas 12 m, 12 m and 2.2 m |

- **The 50 "not clear":** every one touches a neighbouring footprint, and 42 have under
  a quarter of their outline free. They are units inside a row or block whose door
  edge lies on a shared wall. Making the porch smaller rescued 3; before that rule 46
  were drawn.
- **Sizes are not quoted.** The two builds differ slightly in the buildings themselves
  (roofer is not bit-reproducible, ADR 0016), by more than the porches add.
- **Picture:** `docs/evidence/street-realism/porches/pairs.jpg`, through the real
  viewer from sampled ground heights. Row 1 is a veranda on posts, held to 12 m; rows 2 to 4
  are canopies over the door.

## Amendment, 28 December 2026: a canopy or porch sits over the door

The first version hung every kind 0.15 m under the ground storey's head. On a tall
ground storey the canopy then sat well above the door (row 4 of the first picture;
the workstream I agent suggested the rule below, and the owner was told of the weak
point on hub #65).

- **Rule:** a canopy or porch has its underside 0.3 m above the door's head, and is
  never higher than before (the storey head still limits it). The door's height is
  the style's `door.height_m`, or 2.1 m where the style draws no door.
- **Verandas and arcades are unchanged:** they keep to the storey head.
- **PORCH_VERSION "4".** Builds with a pack whose looks have a porch rebuild the
  buildings stage once.
- **Result (Christchurch 500 m, Canterbury pack):** the same 49 porches, 586
  triangles; validator 0 errors, 0 warnings. Picture:
  `docs/evidence/street-realism/porches/canopy-height.jpg` (left 0.224.0, right this
  rule; rows 1 to 3 canopies, row 4 a veranda, unchanged).

## Limits

- **Half the buildings get nothing** in a dense centre, for the reason above. A door
  on a free wall would fix it, and door placement is not part of this work.
- **The door's height is the style's,** one value for every building, so a canopy can
  be a little high or low over a door that would really be taller or shorter.
- A veranda can run up to a neighbour's wall at its end (row 3).
- No balustrade, steps or roof pitch: the slab is flat.
- `stoop` and `recessed` are recorded but not drawn.
- Textured near tiles only, as balconies.
