# ADR 0118: Roof relief by normal maps: tried, not adopted (H3)

- **Status:** accepted; amended 2026-12-25: roof relief is kept as an optional style key, off in every shipped style (see "Amendment").
- **Date:** 2026-12-23
- **Related:** ADR 0031 (procedural roof textures), ADR 0110 (normal maps on the ground and roads), ADR 0117 (water waves), ADR 0109 (workstream H), ADR 0115 (building style packs)

## Context

The owner's backlog (hub #41, 23 December 2026) lists "normal maps on roofs and facades". Roofs came first, because facades wait for the style-pack format (ADR 0115).

Roofs already carry a tiling colour texture per pattern (corrugated, tile, membrane, gravel; ADR 0031), which paints the ribs, courses, seams and stones. The question was whether a normal map of the same relief makes roofs look better at the distances people see them.

## What was built (branch `h3-roof-normals`, not merged)

- **Style key:** `building.roof_texture.relief`, a height in metres per pattern. Agreed with the Phase 2 agent, who owns the buildings stage and the style schema.
- **Normal maps:** a generated PNG per listed pattern (128 px; gravel 64 px), from a height field laid out as the colour texture.
- **Tangents:** per vertex on the roof primitives of those patterns, derived from the roof texture coordinates.
- **Trial setting:** corrugated 0.03 m, tile 0.04 m, membrane 0.01 m, gravel 0.012 m.

## Results (2026-12-23)

| | Porirua | Christchurch, 500 m |
|---|---|---|
| Buildings layer | 12.50 → 14.06 MB | 1.53 → 1.74 MB |
| Product | 120.85 → 122.41 MB (+1.29%) | 6.97 → 7.18 MB (+2.99%) |
| Mean frame time (software) | 738 → 735 ms | 315 → 319 ms |
| Validator | 0 errors, 0 warnings | 0 errors, 0 warnings |

- **The 16 fixed street views (1.7 m and 20 m):** no visible change. The mean pixel difference is about 0.2 of 255 at most.
- **Eight extra views at 9 m, turned towards houses 20 to 40 m away:** no visible change (at most 0.2 of 255).
- **Two close-ups from 16 m up, looking down on roofs 15 to 20 m away:** a slight change (about 1.6 of 255). Tile courses are a little crisper. Corrugated roofs look the same. See `docs/evidence/street-realism/roofs/close-up.jpg`.
- **Why so little:** a rib is 0.2 m wide and a tile course 0.3 m. Beyond about 15 m each is under two pixels, and the viewer's texture filtering averages the normal map flat. The colour texture already shows the pattern.
- **Where the bytes go (Porirua):** about half is the tangents (0.83 MB) and half the maps (0.72 MB, about 10 KB a building tile with all four patterns).

### Leaving the tangents out

glTF lets a viewer derive the tangent frame when a primitive has none. A build without tangents rendered the same in CesiumJS (difference 0.1 of 255). But the 3D Tiles validator then warns on every such primitive ("runtime-generated tangent space may be non-portable across implementations"). Products must stay free of warnings, so tangents have to be written wherever a normal map is used.

## Decision

Roof relief is **not adopted**. It costs 1.3% to 3.0% of a product and changes nothing a person at street level can see. The code stays on its branch as a record; nothing is merged and no style key is added.

## What carries over to facades

- **Scale decides:** relief finer than about 0.5 m is invisible from the street. Facade relief worth a normal map is at the scale of a window reveal, a sill or a bay, not of bricks or weatherboards.
- **Tangents are required** (validator), and at 16 bytes a vertex they cost as much as the maps. Before the facade renderer uses normal maps, a compact tangent encoding (normalised bytes, as normals already use) will be proposed to the Phase 2 agent, who owns the core of the glTF writer.
- **Reusable:** the tangent derivation from texture coordinates (`detail.uv_tangents` on the branch) works for walls as it stands.
- **Measure first:** the facade renderer gets the same before/after views and size table before any normal map is proposed to the owner.

## Amendment (2026-12-25): kept as an optional, tunable style key

The owner looked at the result and at the views from about 10 m (hub #41, 25 December 2026, 04:48 UTC): not worth the cost for the small gain, but keep it as an optional addition that can be tuned to have more effect, for a view very close to a roof or on it.

- **Key:** `building.roof_texture.relief`, the relief height in metres for each roof pattern listed (above 0, at most 0.2). A pattern left out is unchanged.
- **Tuning:** the heights set the strength. `building.roof_texture.relief_px` (64, 128, 256 or 512; default 128, gravel at half) sets how sharp the relief is from very close.
- **Off in every shipped style.** A test checks it. With the key off, the buildings stage's fingerprint and output are as before.
- **Contract:** plan §5.4 gains one bullet: where the key is set, the listed roof materials carry a tiling `normalTexture` and their primitives `TANGENT`.

Measured at 0.130.0 with the street style: no relief, "default" (corrugated 0.03, tile 0.04, membrane 0.01, gravel 0.012 m; 128 px) and "strong" (0.08, 0.10, 0.03, 0.04 m; 256 px). All nine builds pass the validator with 0 errors and 0 warnings.

| Site | Buildings layer, MB: none → default → strong | Product size: default, strong | Largest buildings tile, KB | Mean frame, ms |
|---|---|---|---|---|
| Porirua | 12.50 → 14.06 → 17.08 | +1.3%, +3.8% | 365 → 422 → 469 | 766 → 771 → 737 |
| Christchurch, 500 m | 1.53 → 1.76 → 2.01 | +3.4%, +7.0% | 389 → 449 → 496 | 335 → 321 → 325 |
| Kaiapoi | 20.35 → 22.88 → 26.24 | +1.5%, +3.5% | 1,008 → 1,009 → 1,009 | 1,381 → 1,440 → 1,385 |

- **Where the bytes go:** a float tangent on every roof vertex (16 bytes) and one PNG per pattern in each tile that uses it. Byte tangents would cut the first part to a quarter; that writer change is planned with the facade work.
- **Frame time:** no difference beyond the spread between runs.
- **Seen from 16 m, looking down at 40 degrees** (`docs/evidence/street-realism/roofs/option-strong.jpg`): at the strong setting the tile courses and the ribs of corrugated iron read clearly as relief. At the default setting the change is faint, as found before.
