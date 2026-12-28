# ADR 0137: Crenellated parapets on flat roof parts

- **Status:** proposed (the first part of facade detail, ADR 0115 step 4; the field and its limits were agreed in ADR 0133; the merge waits for the owner's look, because it adds geometry to the buildings of products that match a landmark look with a parapet).
- **Date:** 27 December 2026
- **Workstream:** H (street-level realism)

## Context

A landmark look may carry a `parapet` (ADR 0133). The buildings stage records it in `style_choices.parapet` for a matched building, and nothing drew it. The Carlisle Castle look in `gbr-northern-england` is the first to use it. The workstream I agent's survey lists parapets that "cannot be given" for many other looks, which later forms could serve.

## Decision

Draw the parapet as extra wall triangles when the near building tile is written.

### Where it goes

- **Flat roof parts only:** roof triangles no steeper than `max_roof_slope_deg` (default 10).
- **Outer, level edges only:** an edge on the rim of a flat part, on the building's own outline (within 0.3 m), that rises less than 5 cm a metre.
  - The outline is the mesh's plan outline, courtyards included, because roofer's walls do not always follow the mapped footprint.
  - Steps between two roof parts inside the outline get none.
  - Edges within 0.75 m of a party wall get none.
- **Runs:** edges that continue one another (the same direction within 3 degrees, the same height within 5 cm) are joined, so merlons are fitted to a whole wall and not to each roof triangle.

### What is drawn

- **An upstand** to half the parapet's height, flush with the wall's outer face and `thickness_m` deep on the roof side.
- **Merlons** on top of it to the full `height_m`, one at each end of a run with gaps between. `merlon_m` and `gap_m` are scaled together so that whole merlons fill the run.
- **A plain upstand** at the full height where a run is shorter than one merlon and one gap. Runs shorter than the thickness are skipped.
- **Colour:** the building's wall colour. Under a facade texture the triangles sample the texture's plain spot (the one party walls use), so no window is drawn on a merlon.
- **No new material, texture or primitive.**

### Limits and costs

- **Cap:** at most 4,000 extra triangles a building (ADR 0133). A run costs 8 triangles, plus 10 a merlon and 2 a gap. Above the cap every run is a plain upstand (10 triangles), longest first.
- **Near tiles only.** The far tiles are unchanged, as for doors.
- **Drawing only.** The mesh, the companion table, the city model, the building's height and its `lod` are unchanged. The parapet is not measured: it is the look's rule, and `style_choices.parapet` already records it.
- **Official 3D buildings** are left as published.

### Wiring and fingerprint

- `buildings/parapet.py` holds the geometry as pure functions. `buildings/stage.py` calls it from the two tile writers and reports counts in the stage's QA file (`parapets`: buildings asked, drawn, length, merlons, plain runs, capped, triangles, and one row per building).
- The buildings fingerprint gains `parapet` (the renderer's version and the cap) only when the style's pack has a landmark look with a parapet. Every other product keeps its fingerprint.

## Alternatives considered

- **Add the parapet to the building's mesh.** Rejected: it would change the measured geometry, the wall fitting of ADR 0078 (the eaves height sets the storeys) and the city model's solids.
- **A texture with battlements painted on.** Rejected: from the street the skyline is the point, and a texture cannot change it.
- **Merlons per roof triangle edge.** Rejected: real roof meshes split a wall top into many short edges, which would give ragged merlons.

## Consequences

- Buildings that match a landmark look with a parapet gain a battlemented skyline in near tiles. No shipped style names a pack, so default products are unchanged.
- The same merlon helper can serve a crenellated city wall in `barriers/` later (ADR 0133).

## Limitations

- **A measured roof may already include the parapet.** On a roof measured from LiDAR, the height at the edge is often the top of the real parapet. Battlements drawn above it then stand up to `height_m` too tall at the wall line. For a crenellated castle roof the effect is mild (half the edge is gap, and the upstand is half the height), and it is accepted here. It is the reason plain parapets (ADR 0138, proposed) are drawn only on buildings without a measured roof. Drawing downwards from the measured height (the parapet's top at the measured edge, the roof face lowered inside it) is a later option, in its own ADR.
- **Party walls are known only where facades are fitted** (ADR 0078, textured styles). In an untextured style a shared wall gets a parapet.
- **Sloping wall tops get none,** so a flat part that tilts along its outer edge is left bare on that edge.
- **Corners:** the two runs at a corner overlap in a square the thickness wide. Nothing is mitred.
- **Not drawn:** arrow slits, machicolations, turrets, and stepped or plain decorative parapets. Other forms need a new `form` value in the pack schema, which is the Phase 2 agent's.

## Results

**How it was tried.** No site with a castle is built yet, so the renderer was tried on real roof meshes at Christchurch 500 m. A temporary landmark entry, never committed, gave the castle look of `gbr-northern-england` (with its parapet: 1.2 m high, 0.6 m thick, merlons 1.5 m, gaps 0.8 m) to mapped offices, hotels, civic buildings and churches. The lock had the OpenStreetMap tags source. "Before" is the same style and pack without the entry. Validator: 0 errors, 0 warnings on both.

| | |
|---|---|
| Buildings that matched | 39 of 142 |
| With a parapet drawn | 37 (2 have no flat roof part with a level outer edge) |
| Wall top with a parapet | 3,627 m |
| Merlons | 1,600 |
| Plain upstands (short runs) | 172 |
| Buildings over the cap | 0 (the largest drew 2,032 triangles on 302 m of wall top) |
| Extra triangles | 22,654 |
| Buildings layer | 1,527 KB to 1,908 KB (+381 KB, which also holds the change of look) |
| Buildings stage time | 77.5 s to 78.2 s |

**A caveat on the sizes (added 28 December 2026):** the two builds compared here ran the building reconstruction separately, and roofer is not bit-reproducible (ADR 0016). Two runs of the same inputs differed by about 18 kB in one tile when measured later. So the byte figures are approximate to a few per cent of the difference; the counts of buildings and triangles, and the validator results, are exact.

- **Cost:** about 17 KB per 1,000 triangles in the compressed tiles, so a building at the cap costs under 70 KB.
- **Close views inspected** (5 buildings, from the street and from 34 m; `docs/evidence/street-realism/parapets/pairs.jpg`):
  - Merlons are whole and evenly spaced along each wall top, flush with the wall face and in the wall colour. None carries a window.
  - Corners close, and a building whose roof parts stand at many heights gets a parapet at each level on its outer walls only.
  - Small roof parts give short runs, which read as plain blocks. On the most broken roof this looks busy.
  - From the street the battlements change the skyline of a four-storey building clearly.
- **Not seen:** a real castle, a building over the cap (covered by a unit test), and an untextured style.
- **Tests:** 11 unit tests (`test_parapet.py`); 335 related unit tests pass.
