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

## Amendment, 28 December 2026: the door replaces a window, the porch is centred on it

The owner looked at the porch pictures on hub #65 three times on 28 December 2026 and
asked for corrections each time:

- **01:52 and 03:46 UTC:** doors sat on top of windows; a door could look detached
  from its building; a veranda post stood in front of a door; a first attempt at
  lowering canopies (0.3 m over the door) was too low.
- **11:52 UTC, on the first correction** (a plain panel of wall behind the door, and
  posts moved aside): "the wall now looks painted on over the windows, then the door
  added. In reality there wouldn't be a window there. As these are commercial or
  office type buildings, using a double glass door would also be appropriate";
  and "the door needs to be centred in the gap between [the posts]. That means an
  even number of poles are needed, to give an odd number of gaps."

The method changed, not its settings:

1. **The door goes on the wall.** The door of issue #31 is drawn on the mapped
   footprint's edge. A measured wall can stand up to 0.5 m from that edge, so the door
   could float in front of the wall or sink into it. In textured near tiles the door
   is now drawn on the wall face that the facade fit finds for the door's edge (the
   face rule of ADR 0139), 6 cm proud of it. Where no face with bays is found, the
   door stays on the footprint edge as before; the stage's QA counts both (`doors`).
2. **The door takes the place of a window.** It stands in the middle of the window
   bay that holds the middle of its edge, so it is never half over a window.
   - **Punched fronts** (houses, and the default): that bay's ground storey is drawn
     again as plain wall, with the wall's own texture and colour, 2 cm proud. The
     window is gone, as if it had never been there.
   - **Glazed fronts** (commercial and office): the door is a glass double door,
     1.8 m by 2.2 m, two framed leaves in the tones of the glazing beside it, with
     its meeting stiles on the bay's middle mullion.
   - **Cladding and stands:** the door stands in the bay as it is.
   - **On the wall's own shape** (the review agent's check on Kaiapoi's measured
     houses): a wall can be low, stepped or sloping at its top, so the plain bay is
     cut from the face's own triangles, and a door that would stick out of the wall
     in its own bay moves to the nearest bay of the face where it fits. Where none
     fits, the door keeps the old placement.
   - Rejected: the plain surround of the first correction (0.45 m each side of the
     door), which read as painted over the windows and cut the ones beside it.
3. **A porch is centred on its door, on an even number of posts.** A canopy, porch
   or veranda reaches equally far to each side of the door's middle, and a porch or
   veranda stands on an even number of evenly spaced posts. So the door is in the
   exact middle of the centre gap, which is at least the door and 0.3 m each side
   wide. Near an end of the face the porch is narrower, not off-centre. An arcade
   runs the whole face; its piers are spaced out from the door the same way.
   - Rejected: moving a blocking post aside, and an even row with one post more or
     fewer (the first correction). Both cleared the door but did not centre it.
4. **Canopy height.** A canopy or porch has its underside at most 0.9 m above the
   door's head and never above the ground storey's head, the first version's rule.
   The height is measured from the door's own foot, not the wall's lowest point
   (the review agent's reading). Tried and rejected: 0.3 m (the owner: too low) and
   0.6 m (still read as low in the pictures). Verandas and arcades keep to the
   storey head.

**This changes every product, not only those with a style pack.** Points 1 and 2 are
in the door drawing, and every shipped style, the default included, draws doors on a
facade texture. The buildings fingerprint gains `door` (the renderer's version) for
such styles, so every product's buildings stage rebuilds once and its near building
tiles change. The owner asked for the fix in general terms, and it was put to him as
a change to all products before the merge. Points 3 and 4 are `PORCH_VERSION` "6" and
reach only builds with a style pack that has porches.

**Not changed:** the far tiles, the untextured writer, which edge the door is on, and
the building's mesh, table and city model.

**Results** (central Christchurch, 500 m, Canterbury pack, built on the development
workstation on 28 December 2026; `docs/evidence/street-realism/porches/doors-corrected.jpg`,
through the real viewer from in front of each door, left 0.224.0, right corrected):

- **Doors:** 135 of 136 buildings with a door have it in a bay of their wall; one has
  no bay at its door edge and keeps the old placement.
- **Porches:** 48 drawn (45 canopies, 3 verandas), 10 posts, 560 triangles. One
  fewer than before: a porch that cannot be centred on its door with room for the
  door between two posts is not drawn.
- **Validator:** 0 errors, 0 warnings. Buildings layer 1.585 MB to 1.595 MB
  (approximate, ADR 0016).
- **Seen in the pictures:** at Christchurch 500 m (five doors seen head-on, 0.224.0 against this branch): the veranda has four posts and the glass double door is in the middle of its middle gap; each canopy sits just above its door and is centred on it; on glazed fronts the door is a glass double door in the glazing's tones; on the punched front the door stands in plain wall where a window was, and no door lies over a window. At Kaiapoi 4,129 of 4,253 doors are drawn on their wall; the other 124 (3%) have no bay where the door is and stay on the mapped footprint edge, as before.

## Limits

- **Half the buildings get nothing** in a dense centre, for the reason above. A door
  on a free wall would fix it, and door placement is not part of this work.
- **The door's height is the style's,** one value for every building, so a canopy can
  be a little high or low over a door that would really be taller or shorter.
- **A glass door's head does not line up with the glazing's transom,** and its size
  is one value everywhere.
- **Which buildings count as commercial** follows the facade texture (a glazed
  pattern), not the building's use.
- **A door on a wall the facade fit calls plain or cannot find** stays on the footprint
  edge, over whatever the texture shows there.
- **A veranda is no longer than twice the distance from its door to the nearer end of
  the face,** so on a door away from the middle it is shorter than before.
- A veranda can run up to a neighbour's wall at its end (row 3).
- No balustrade, steps or roof pitch: the slab is flat.
- `stoop` and `recessed` are recorded but not drawn.
- Textured near tiles only, as balconies.

## Amendment, 30 December 2026: roads, fences and the door's colour

From the review agent's check of the merged work (#327): at Kaiapoi in the Canterbury pack, 76 of 711 porches had a fence through them, 4 stood in a road, and about 280 of 4,253 doors were almost the colour of their wall.

1. **A porch keeps out of the carriageway.** The carriageways within the porch's reach join the shape it must keep clear of, less the building's own footprint (a mapped footprint can lap a few centimetres onto a street). The porch is made narrower or shallower as beside a neighbour, and left out when even the least does not fit. `PORCH_VERSION` 7.
2. **No fence runs through a porch.** The buildings stage writes the footprint of each porch it draws to `_porches.parquet` (not part of the product), and only when it draws at least one. The barriers stage reads the table through `optional_upstream_outputs` and leaves out the piece of each fence, hedge or wall line inside a footprint (`barriers/porches.py`). Its QA has `porch_gaps`: the porches, the lines cut and the metres removed. Without the table the barriers stage's fingerprint and output are as before, so a product without porches does not change. The buildings stage reads nothing from the barriers stage.
3. **A door is told from its wall.** A door whose colour is less than 15 (the CIE76 difference) from its wall as drawn takes the next colour of its own palette that is at least 15 away, in the palette's order after its own, and when none is, the furthest. No random number is drawn, so nothing else about the building moves. `style_choices["door_colour"]` records the colour drawn. `DOOR_VERSION` 6. This applies to the default style too.

### Results

Kaiapoi, Canterbury pack, built from main (0.260.8, product `3c9844decb862358`) and from this change (`103e7161215e7a9a`); both pass the validator with 0 errors and 0 warnings.

| | main | this change |
|---|---|---|
| Doors closer than 15 to their wall, of 4,642 | 573 | 2 (no colour of the palette is clear; they take the furthest) |
| Fence lines cut under a porch | none | 96 lines, 213.2 m, at 798 porches |
| Porches drawn, of 964 buildings that ask | 801 | 798 |
| Porches left out as not clear | 13 | 16 |

Nine porches differ between the two builds. Four go from drawn to not clear, which is the review agent's count of porches in a road; whether each of the four is a road case was not checked one by one. The other five differ in small ways (one newly drawn, one wider, one narrower, two with another reason), which I take to be the roof reconstruction's variation from run to run; that was not confirmed.

![Fences and doors, before and after](../evidence/street-realism/porches/fences-doors.jpg)

Rows 1 and 2: a fence stood between the porch's posts and the door; the piece under the porch is gone, which also opens the way to the door. Row 3: a black door on a black wall is now white. Rows 4 and 5: a white door on an off-white wall, both in shade, is now brown.

### Default style

The door rule applies without a style pack too. Kaiapoi with the default style, built from this change (product `b3656fae1a56c79f`, validator 0 errors, 0 warnings): 636 of 4,642 doors were closer than 15 to their wall and none is now; exactly those 636 doors change colour (14%), and no other style choice of any building changes. The picture's left side is a default-style product whose buildings code is main's (0.260.2).

![Door colours in the default style, before and after](../evidence/street-realism/porches/doors-default.jpg)

A dark door on a dark wall is now white, and a brown door on a brown wall is now red.

### Limits

- **The gap is as wide as the porch,** not as wide as a path to the street: a front fence beyond the porch stays whole.
- **A porch in a road is left out,** not moved to another wall.
- **Service lanes are not counted as road** for the porch. At Kaiapoi five porches still stand on a drawn road surface: four on service roads (1.5 to 8.5 m²) and one on a road of unknown class that also crosses its own building's footprint (the review agent's check on #348).
- **Trees are not moved.** Seven tree trunks stand 0.1 to 0.5 m inside a porch at Kaiapoi.
- **The colour difference is CIE76,** which is simple and overstates differences between saturated colours. 15 is a judgement, from the pictures.
