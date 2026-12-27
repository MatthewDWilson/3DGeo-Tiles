# ADR 0139: Balconies on the street front

- **Status:** proposed (the second part of facade detail, ADR 0115 step 4; the fields were agreed in the ADR 0115 amendment of 27 December 2026; the merge waits for the owner's look, because it adds visible detail to the buildings of every product that names a style pack).
- **Date:** 27 December 2026
- **Workstream:** H (street-level realism)

## Context

Almost every look in the building style packs gives a `balcony` (2,782 looks with a share above 0), and four Maltese looks give the closed timber form. Nothing drew them. The gallery shows them in its own way, as an illustration.

Three things were settled with the other agents before this was written:

- **`balcony.share` is the share of buildings** of the look that have balconies, for every class (the workstream I agent, who wrote the packs). How many balconies such a building has is described in the free text `kind`, which no code reads.
- **The stage side** (the Phase 2 agent): the draw is recorded in `style_choices`, the facade fit exposes its faces and bays (`walls.fitted_wall_spans`, a refactor that left every texture coordinate as it was), and the street front is the door's edge.
- **The sizes** below are the workstream I agent's judgement from photographs read by eye. Nothing was measured.

## Decision

### Which buildings

- When a building takes a look with a `balcony.share` above 0, one draw from its own stream `<feature id>/pack-balcony` decides whether it has balconies. The stream is used only for such a look, so no other draw of any building moves.
- A building that has them records `style_choices.balcony = {form, colour}`.
  - `form` is the look's (`open` when absent).
  - `colour` is drawn from `balcony.palette` on the same stream. Without a palette it is the wall colour times 0.72.

### Where on the building

- **The street front only:** the fitted wall face that the door's edge lies on. A building without a door edge gets none.
- **Upper storeys only,** at the floors of the facade fit (ADR 0078), and centred on its window bays.
- **A house** (a front of at most 3 bays with at most 2 upper storeys) gets one balcony, in the bay over the door, on the first floor.
- **Any other building** gets one in each bay of each upper storey.
- **Dropped:** a balcony whose outline would touch another footprint within 2 m.

### What is drawn

| | Open | Enclosed |
|---|---|---|
| Shape | a slab 0.12 m thick with a rail 1.0 m high on three sides | a closed box |
| Depth | 0.9 m on a house, 1.2 m otherwise | 0.7 m |
| Width | 0.8 of a bay | one bay, at most 3.5 m |
| Height | the rail | from 0.3 m above the floor to 0.1 m below the next |
| Triangles | 28 | 10 |

- One flat colour, the recorded one. Under a facade texture the triangles sample the texture's plain spot, as party walls do.
- No new material, texture or primitive.

### Limits and costs

- **Cap:** at most 2,000 extra triangles a building. Above it, each upper storey gets one balcony across the whole front (0.3 m short of each end). Many blocks with full-width balconies look like this.
- **Near tiles only, and only where facades are textured,** because the bays and floors come from the facade fit.
- **Drawing only.** The mesh, the companion table, the city model and the building's height and `lod` are unchanged. A balcony adds nothing at the roof edge, so the roof check against the surface model is not affected.
- **Official 3D buildings** are left as published.

### Wiring and fingerprint

- `buildings/balcony.py` holds the geometry as pure functions. `buildings/stage.py` records the draw in `_pack_look`, calls the geometry from the textured tile writer, and reports counts in the stage's QA file (`balconies`: buildings that drew one, drawn, balconies, continuous storeys, dropped, why none, triangles, and the largest building).
- The buildings fingerprint gains `balcony` (the renderer's version, the cap and the fallback shade) only when a look that could apply has a share above 0. That is nearly every pack, so every product that names a pack rebuilds once. No shipped style names one.

## Alternatives considered

- **Share of bays** (the gallery's reading). Rejected by the packs' author: the survey counted buildings, and it would put a balcony on every house.
- **Balconies on every street-facing face.** Rejected for now: only the door's face is known to face the street, and corner buildings would need a second front.
- **Adding them to the mesh.** Rejected, as for parapets (ADR 0137): it would change the measured geometry and the city model.
- **Road polygons as a second "keep clear".** Not done: the buildings stage does not read the transport stage's polygons. See the limitations.

## Limitations

- **One rule for how many.** `kind` says "a balcony to every flat", "over the door" or "full-width", and nothing reads it. Many Mediterranean and Latin American terraces have one per window bay, and get one over the door here.
- **A balcony may hang over a road or footpath,** up to 1.2 m. Only other footprints are kept clear.
- **The door's face is not always the main front.** Where the door sits on a narrow end wall, the balconies are on that end and the long street side has none (seen on two of the four buildings pictured).
- **A neighbour within reach removes them.** A balcony is dropped where another footprint, shrunk by 0.3 m, lies in its outline. Small units enclosed by other footprints therefore get none.
- **Buildings without a door get none:** the style must draw doors, and the building must have found a street side.
- **Untextured styles draw none.**
- **Not drawn:** balusters, glass, arches, columns, corbels, loggias cut into the wall, verandas over the footpath, and balconies on side or rear walls.
- **Real balconies are not measured.** Where the real building has none, or has them elsewhere, the drawing is the look's rule, as its colours are.

## Results

Christchurch, the 500 m central square (142 buildings), built twice with the same style: without the renderer (the parapet branch) and with it. Pictures: `docs/evidence/street-realism/balconies/pairs.jpg`, from the real viewer.

**The Malta pack, as a stress test.** Christchurch's buildings in Maltese looks are not a real place. The pack was chosen because its looks have high shares.

| | Without | With |
|---|---|---|
| Buildings that drew balconies | | 43 |
| Buildings that got them | | 18 |
| Single balconies | | 280 |
| Full-width storeys (the cap) | | 17 |
| Balconies dropped for a neighbour | | 36 |
| Buildings with none: not clear | | 16 |
| Buildings with none: one storey | | 9 |
| Extra triangles (largest building) | | 7,650 (1,344) |
| Buildings layer, bytes | 1,527,080 | 1,651,720 (+8.2%) |
| Buildings stage, seconds | 76.8 | 77.7 |
| Validator | 0 errors, 0 warnings | 0 errors, 0 warnings |

**The Canterbury pack** on the same square: 3 buildings drew balconies, 1 got them (27 balconies, 756 triangles), and 2 had one storey. Central Christchurch's commercial looks rarely have them.

**What the pictures show:**

- The balconies sit on the window bays, one to a bay on each upper storey, and line up with the floors of the facade texture.
- The rail is a solid panel in the darkened wall colour. From the street it reads as a row of boxes, which is right for rendered concrete balconies and wrong for iron or glass ones.
- On two buildings the balconies are on a narrow end wall, because the door is there.

**The cap, on a dense site.** A 500 m square of Auckland's central city (136 buildings, many apartment and office towers), again in the Malta pack as a stress test, without and with the renderer:

| | Without | With |
|---|---|---|
| Buildings that drew / got balconies | | 32 / 23 |
| Single balconies | | 313 |
| Full-width storeys (the cap) | | 56 |
| Balconies dropped for a neighbour | | 45 |
| Extra triangles (largest building) | | 10,008 (1,820) |
| Buildings layer, bytes | 1,518,252 | 1,707,524 (+12.5%) |
| Largest buildings tile, bytes | 407,736 | 439,824 (+7.9%) |
| Buildings stage, seconds | 71.0 | 70.9 |
| Validator | 0 errors, 0 warnings | 0 errors, 0 warnings |

**A caveat on the sizes (added 28 December 2026):** the two builds compared here ran the building reconstruction separately, and roofer is not bit-reproducible (ADR 0016). Two runs of the same inputs differed by about 18 kB in one tile when measured later. So the byte figures are approximate to a few per cent of the difference; the counts of buildings and triangles, and the validator results, are exact.

- The cap holds: no building is over 2,000 triangles, and towers fall back to one full-width balcony a storey.
- The largest tile grows by 32 KB, so the cap of 2,000 stays as it is.
- This run has no pictures; the views are from Christchurch.

