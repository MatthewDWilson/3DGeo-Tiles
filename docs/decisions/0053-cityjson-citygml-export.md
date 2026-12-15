# ADR 0053: CityJSON and CityGML export (spike, issue 12)

- **Status:** proposed: a design note for review (issue 12). Nothing here changes the default products or the output contract (plan §5.4–5.6) until the human has reviewed it.

> Work in progress: the trial on Kaiapoi is running. The results and recommendations below are filled in as each step finishes.

## Context
Issue 12 asks for a CityGML/CityJSON product ahead of M12. Buildings, terrain and water should export with the same feature IDs as the tiles, before tiling and from polygons rather than triangles.

## Trial (Kaiapoi, product `b8bca13b1aa5af0c`)
Script: `scripts/spike_cityjson.py` (not part of the pipeline). It reads the stage outputs the product was built from:
- roofer's CityJSONSeq with its semantic surfaces, floor moved to the stage's wall base;
- our LoD1 extrusions as closed solids;
- the water companion as flat `WaterSurface`s;
- the level-3 terrain meshes as one `TINRelief`.

| Step | Result |
|---|---|
| Export (CityJSON 2.0) | 4,642 buildings (4,403 roofer LoD2.2, 1 roofer LoD1.2, 238 LoD1 extrusions), 24 water bodies, 436,012 terrain triangles; 33.6 MB; 11.9 s |
| cjval | pending |
| val3dity | pending |
| 3DCityDB v5 import | pending |
| CityGML 3.0 XML (citygml-tools) | pending |

## Decisions (recommendations pending)
1. CityJSON main with XML by conversion, or native XML.
2. Procedural content: included and flagged, optional, or excluded.
3. Official 3D buildings: passed through, or our own version.
4. Terrain: a full TIN, or a reference to the raster.
5. First-release scope.

## Stage design
Pending.

## Effort
Pending: phase 1 (buildings, terrain, water) and phase 2.
