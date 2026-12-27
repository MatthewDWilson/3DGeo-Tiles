# ADR 0143: porches, verandas, canopies and arcades at the door

- **Status:** proposed (workstream H, facade detail, third part; stacked on ADR 0139)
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
   along to stay on the face. Width is the look's share of the face, at least 2.2 m.
   Depth is the look's or the kind's default, at most 4 m (porch, veranda) or 6 m
   (canopy, arcade). The top is 0.15 m under the ground storey's head; the slab is
   0.14 m thick; posts are 0.12 m, piers 0.4 m, about every 3.2 m, at most 16.
4. **Colours:** the slab takes the roof colour for a porch or veranda and the trim
   colour otherwise; posts take the trim colour and arcade piers the wall colour. Trim
   follows the gallery's rule (ADR 0115), now shared in `buildings/looks_colour.py`.
5. **Neighbours:** footprints within 6.5 m are kept clear. A porch that would touch one
   is tried at half its width, then at the least width, then at 60% and 35% of its
   depth (at least 0.8 m). It is dropped only if the smallest still touches.
6. **Only with a pack that has a porch:** `style.pack_has_porch` gates the work and the
   fingerprint entry (`porch`: version, reach, overlap, trim default). No shipped
   default style changes.

## Results

Christchurch 500 m (`aois/christchurch-square.geojson`), the Canterbury pack, built on
the development workstation on 28 December 2026 from `h12-balconies` (without) and this
branch (with). Validator: 0 errors, 0 warnings in both.

| | |
|---|---|
| Buildings whose look has a drawn kind | 105 |
| Drawn | 49 (46 canopies, 3 verandas; 3 made smaller to fit) |
| Not drawn | 50 not clear, 5 too low, 1 too narrow |
| Triangles added | 626 in all, at most 74 on one building |
| Posts | 17 |

- **The 50 "not clear":** every one touches a neighbouring footprint, and 42 have under
  a quarter of their outline free. They are units inside a row or block whose door
  edge lies on a shared wall. Making the porch smaller rescued 3; before that rule 46
  were drawn.
- **Sizes are not quoted.** The two builds differ slightly in the buildings themselves
  (roofer is not bit-reproducible, ADR 0016), by more than the porches add.
- **Picture:** `docs/evidence/street-realism/porches/pairs.jpg`, through the real
  viewer from sampled ground heights. Rows 1 to 3 are verandas on posts, rows 4 and 5
  canopies. The views were rendered before the fit rule of point 5 was added; none of
  the buildings shown was affected by it.

## Limits

- **Half the buildings get nothing** in a dense centre, for the reason above. A door
  on a free wall would fix it, and door placement is not part of this work.
- **A canopy can sit well above the door** where the ground storey is tall (row 4 of
  the picture): it hangs under the storey head, not over the door head.
- A veranda can run up to a neighbour's wall at its end (row 3).
- No balustrade, steps or roof pitch: the slab is flat.
- `stoop` and `recessed` are recorded but not drawn.
- Textured near tiles only, as balconies.
