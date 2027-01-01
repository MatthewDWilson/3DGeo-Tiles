# ADR 0157: a landmark look's own windows on the walls

- **Status:** accepted, 1 January 2027: the owner approved round-headed windows for old churches, the follow-up this ADR promised ([hub #65, 11:41Z](https://github.com/MatthewDWilson-agent/agent-hub/issues/65#issuecomment-8280194072): "Yes, that it fine."; #543)
- **Date:** 31 December 2026
- **Workstream:** procedural (`procgen`) for the drawing; the buildings stage and the style schema are the Phase 2 agent's, who reviews; the looks are the styles agent's
- **Related:** ADR 0115 (looks and their `windows` block), ADR 0133 and 0136 (landmark looks), ADR 0029 (a facade texture per group), ADR 0078 (walls fitted in whole bays), register #361 row 45

## Context

The owner saw the Grossmünster in Zurich drawn with office windows (hub #65, 30 December 2026: churches need their own look). Three things caused it:

1. No shipped profile listed `osm.way_tags`, which the landmark looks are matched by. Fixed in ADR 0155: a style with packs now fetches it.
2. The stage did not find a landmark look again when drawing. Fixed in #399.
3. **The walls never read a look's `windows` block.** Window and storey sizes came only from the style's facade texture for the building's facade group. A church falls in the group "other": a 3 m bay and a 3 m storey. Only the gallery drew a look's windows. This ADR is about this third cause.

## Decision

1. **A facade texture per landmark look's windows.** For each building with a landmark look, the look's `windows` block becomes a facade texture of its own: one bay by one storey, repeated over the walls like the group textures (`buildings/lookwin.py`, drawn by `textures.opening`). Looks with the same windows share one texture.
2. **What is read from the block:** `shape`, `bay_m`, `storey_m`, `width`, `height`, `sill_m`, `frame_m`, `panes`, and `shutters` (drawn where at least half of a look's buildings have them, as in the gallery). The window's top stays 0.05 m below the next storey.
3. **What is not:** `frame` colour. A wall texture is a grey tone that multiplies the building's wall colour, so the frame is a light tone of the wall.
4. **Shapes:** `portrait`, `landscape`, `square` and `ribbon` are one rectangle in each bay; `none` is plain wall; `curtain` keeps its group's glazed texture.
5. **Two new shapes** in the library's schema (`windows.shape`, library 0.48.0; the schema owner approved both):
   - `lancet`: a pointed head, two arcs rising 0.87 of the window's width;
   - `arched`: a round head, half a circle rising half the width.
   The head takes at most half the window's height.
6. **Landmark looks only.** Class looks (houses, apartments, shops) keep their group's texture. Giving all of them their own windows would change every styled building; that is a separate decision.
7. **The rest of the facade follows.** Doors, porches, the plinth band, plain shared walls and the gable rule read the bay, the storey and the window's place from the wall texture, so they use the look's. A door's bay is redrawn as plain wall for the whole storey, as on other walls.
8. **In the stage** (`buildings/stage.py`): `look_walls` makes the textures for the site's landmark buildings, and `wall_for(group, variant, look)` returns a building's own before its group's. No change to the glTF writer or the output contract: one more material and one small image for each distinct set of windows in use.
9. **Fingerprint:** `look_windows` (the drawing's version) joins the buildings stage's inputs only with a pack and a facade texture. Default products keep theirs.

## Why `arched` as well as `lancet`

The styles agent re-read the church photographs of its landmark check (Wikimedia Commons, several continents) for the window heads. All the windows were tall and narrow, so the generic church look's sizes hold (a window 0.25 of a 4.5 m bay wide and 0.6 of an 8 m storey high).

- **First count, 28 photographs with readable windows:** round heads about 16, pointed 7 or 8, flat about 4. Most of these photographs are share-alike, which the owner has since excluded as evidence.
- **Open photographs only (CC BY, CC0, public domain), so far 13:** round heads still lead, 7 of 13. The count continues.

So the styles agent switches the generic church to `arched` in its own release, after this change. `lancet` goes to a region's packs only where open photographs support it. Until that release the church looks say `portrait`: tall windows with flat heads.

## Checked

- Unit tests (`test_look_windows.py`): a lancet is tall, narrow and pointed where the look says; an arched head is round; the window box and the plain spot that the wall fitting uses match the drawing, for four kinds of block; `none` is plain wall; equal windows share a texture; the drawing is repeatable.
- The fingerprint test for a pack carries `look_windows`.
- **Zurich** (the styles agent's build of this branch, with the Swiss building register and OpenStreetMap's tags, and the generic church set to `arched` in its own copy; product `762221f49192547e`, QA pass): the Grossmünster has tall, narrow, round-headed windows in place of the office grid, and so has a second church in the view. The ordinary buildings in the Limmat and Niederdorf views are unchanged. The eight glasshouses, Zurich's only other landmarks, keep their glass walls. Pictures: hub #65, 31 December 2026.
- **Christchurch, the central square** (500 m, `--style auto`, 142 buildings, one landmark: a former church, tagged `building=church`, 13.7 m tall; products `f892a266c9d8cdce` on main 0.284.0 and `e32fe4eff10a16dc` with this change, both QA pass). Before: two rows of wide windows on 3 m storeys. With the change: one row of tall, narrow windows with glazing bars, flat-headed because the look still says `portrait`. The glazed building beside it is unchanged. Picture: `docs/evidence/street-realism/look-windows/christchurch-church.jpg`.
- Not built: a look with `lancet`, with shutters, or with `none` on a real site; those are covered by the unit tests only.

## Limits

- **Tall storeys.** A wall is fitted in whole storeys, and always gets at least one: a church wall lower than its look's 8 m storey has one window row, squeezed to the wall's height, and one of 12 m has one row stretched over it. All 24 churches in the Zurich build have a row (the review agent's count).
- **One window for every bay.** A church with a tower, a rose window or a porch is still a block with rows of equal windows.
- **Frame colours and stained glass** are not drawn.
- **Class looks** still take their windows from the facade group.
