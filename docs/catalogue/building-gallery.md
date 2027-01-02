# Building style gallery

A static page that shows every look of every building style pack on a grid, for review (workstream I; ADR 0115 section 8). The owner looks at a pack here before it merges. It reads the library's own files (`packages/core/src/three_dgeo_tiles/buildings/library/`), so a new pack or look appears with no code change.

## What it shows
- **One row per building class** (detached houses, terraces and row houses, apartment blocks, shops, offices, towers, industrial sheds, farm buildings), in the order of the archetypes (ADR 0075).
- **Every look of the class,** each drawn as its typical building (`typical` in the pack: storeys, width, depth, roof form and pitch) in its **three commonest wall colours**, with a roof material and colour and a door colour taken in turn from the look's lists.
- **A 1.8 m figure** beside each building.
- **Region switch:** one entry per pack.
- **Look list:** choosing a look, or clicking a building, zooms to it.
- **Side panel** for the chosen look: its description, the evidence behind it and a link to the survey page, its weight, the wall material and colours, the window proportions, the roof materials and colours, the pack's values for sites without LiDAR, and the licence.

## What it does not show yet
**The walls are a preview drawing, not the product's facade.** The gallery draws one bay by one storey itself: the wall material's joint pattern, the window with frame and panes, and shutters, in flat colours. The facade renderer that products will use (relief, sills, normal maps) is a later step of ADR 0115; the gallery will switch to it and its `renderer` field says which is in use. Roofs use the four existing roof patterns. Since library 0.2.0 the gallery also draws, as plain blocks: eaves (the roof carried out past the walls), the door with its frame and step, what stands at it (stoop, porch, veranda, canopy, arcade or a recessed entry), balconies, and wings for L, T and U plans. The wings overlap the main block; the shapes are for looking at, not yet closed solids for a build. The base course is recorded in the pack and not drawn. Each look shows its two heaviest wall colours.

So the gallery answers "are these the right kinds of building, in the right proportions and colours, for this region?". It does not yet answer "is the facade good enough close up?".

## Building it
```
pixi run python scripts/catalogue/building_gallery.py --out <dir> [--serve <port>]
```
- The output folder is static (`index.html`, `gallery.json`, `models/<pack>-<class>.glb`) and can be hosted anywhere.
- EDDIE uses ports 3001, 5000, 5001, 5431, 6379 and 8088; choose another.
- URL options: `pack=<id>`, `look=<class>/<look id>`, `shadows=0`, `labels=0`, `panels=0` (no side panels, for screenshots).

Screenshots of every look, for review on a phone (a heavy job):
```
3dgeo-heavy pixi run python scripts/catalogue/building_gallery_shots.py --gallery <dir> --out <dir>
```

## Tests
- `packages/core/tests/unit/test_building_packs.py`: the shipped library is consistent with its lock and catalogue; the gallery build is deterministic.
- `packages/core/tests/unit/test_building_templates.py`: template shapes are closed and have the right volume.
- `packages/core/tests/viewer/test_building_gallery.py`: the page loads the shipped library without errors and zooms to a look.
