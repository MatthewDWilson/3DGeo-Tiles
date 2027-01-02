# ADR 0110: Close-up ground detail: baked contact shadows; lit terrain with a normal map as a style option

- **Status:** accepted. Part 1 needs no approval. Part 2 changes plan §5.4: the owner approved it on hub #41 (2026-12-22 19:26 UTC, "P2-30 A, roads too"; recorded on #23).
- **Date:** 2026-12-23
- **Related:** ADR 0109 (workstream H), ADR 0033 (generated ground texture), ADR 0021 (the M10 texture amendment to §5.4), ADR 0026 (encodings)

## Context

H1 is to give the ground close-up detail: detail textures, normal maps and contact shadows (ADR 0109). Three facts limit how:

1. **The terrain is unlit** (plan §5.4: `KHR_materials_unlit`). On an unlit material a normal map does nothing. Spike, 2026-12-23: the same render with and without the map.
2. **CesiumJS ignores `occlusionTexture`** under the viewer's lighting (same spike). Contact shadows have to be in the base colour.
3. **glTF has no slot for a tiling detail colour texture** that multiplies a per-tile base colour. A tiling map can only be a normal map, or the base colour itself.

The roads are a separate, lit layer drawn above the terrain, so they are not affected by fact 1.

## Options for close-up detail

| | A. Lit terrain + tiling normal map | B. Shader in our viewer | C. Bake into the base colour only |
|---|---|---|---|
| Works in | any glTF client | our viewer only (not Terria/EDDIE) | any client |
| Detail | fine grain under the sun, at any distance; one grain per layer | per material class, the sharpest | contact shadows only: grain does not fit the size budget (below) |
| Contract (§5.4) | terrain may be lit; `normalTexture`; `KHR_texture_transform` | a class mask in the product; the viewer loads the terrain layer separately | none |
| Size | +2.0% for normals, plus the map in each terrain tile | a small mask per tile | grain: +33% to +63%; shadows: small |
| Risk | the terrain's colours shift under lighting and need re-toning | work that other clients never show | no grain at all |

## Spike of option A (Christchurch 500 m sub-area, 0.59.0 writer, 2026-12-23)

`docs/evidence/street-realism/p2-30/unlit-lit-normal.jpg` and `near-ground.jpg`: the fixed views with the terrain unlit (today), lit, and lit with a generated 128 px normal map repeating every 2 m.

| | unlit (today) | lit | lit + normal map |
|---|---|---|---|
| Product size | 6.32 MB | 6.44 MB (+2.0%) | 6.80 MB (+7.7%) |
| Near-ground brightness, 3 views | 143.6 / 142.2 / 151.9 | 137.3 / 135.1 / 131.6 | 137.2 / 135.0 / 131.6 |
| Median frame time, 8 views (software rendering) | 217–367 ms | 250–367 ms | 233–367 ms |

- **The normal map works:** bare ground and verges gain a fine grain that holds up at 1.7 m, where today's texture is a smooth wash.
- **Lighting shifts the colour:** the lit terrain is 4–13% darker and cooler (more blue-grey). The generated texture would need its tones raised to match today's look.
- **Size is over the H1 budget (+5%) as spiked.** The map is 29 KB and sits in each of 12 terrain tiles. A 64 px map (about 8 KB) or one shared image would bring it under.
- **Roads are unchanged:** they are their own layer. They are lit already, so a normal map there needs no change from unlit to lit.
- **Frame time:** no clear change (the timer steps by 17 ms).

## Baked grain does not fit (measured 2026-12-23)

Two things the assessment expected turned out differently:

- **The aliasing octaves are already left out.** `ground.fbm` skips every noise octave finer than two pixels. At the finest level (12.5 cm per pixel) that removes the 0.08–0.2 m octaves, so the finest grain in the texture today is 0.25–1 m, depending on the material. The close-up ground is smooth because it has no fine grain, not because the grain aliases.
- **Adding grain to the JPEG costs far too much.** The six finest Christchurch textures (2048 px, quality 85) total 1.72 MB. Re-encoded with grain added:

  | Grain added | Size | Whole product |
  |---|---|---|
  | none | 1.72 MB | 6.32 MB |
  | per texel, 3% | 3.77 MB | +33% |
  | per texel, 5% | 5.67 MB | +63% |
  | 0.3 m blobs, 4% | 3.96 MB | +36% |
  | 0.3 m blobs, 6% | 4.76 MB | +48% |

  The H1 budget is +5%. Noise is what JPEG compresses worst, and the terrain textures are most of a product.

So grain has to come from a small tiling map that every tile shares or repeats, which in glTF means a normal map (option A). Only smooth shading, such as contact shadows, can be baked.

## Decision

1. **Now, with no contract change (H1 step 5):** bake contact shadows at walls and under trees into the generated ground texture, behind a style switch. No grain is baked.
2. **Option A as a style option (approved, P2-30):** when the style's ground detail is on, the terrain is written lit, with a small tiling normal map through `KHR_texture_transform`; the roads, which are lit already, get a tiling normal map and may get a tiling base-colour texture (asphalt). §5.4 gains: "terrain may be lit when ground detail is on; lit layers and lit terrain may carry a tiling `normalTexture`, scaled with `KHR_texture_transform` (in `extensionsUsed` only); the transport layer may carry a tiling base-colour texture, as buildings and trees do (ADR 0021)". Off by default until the H1 review shows the re-toned result.
3. **Option B is not pursued.** It serves one client, and EDDIE's Terria would not show it.

## As built (PR #94)

Measuring the first build changed four details. The Christchurch 500 m sub-area is the hardest site for the size budget, because it is small and dense with roads; the first build was 18.6% larger than the before set.

| What cost bytes (Christchurch) | First build | As built | How |
|---|---|---|---|
| Terrain normals and tangents | 248 KB | 7 KB | Normals point straight up and every tangent is east. Constant attributes compress to almost nothing. Slopes are then not shaded, as on unlit terrain. |
| Brighter ground JPEG (a tone gain) | 265 KB | 0 | Lit terrain renders darker and cooler than unlit. Instead of brightening the texture, the material shows a share of it unshaded (`emissiveFactor`, with the base-colour texture reused as the emissive texture). |
| Road tangents | 325 KB | 9 KB | The same east tangent at every vertex. On a sloping road it is off the surface by the slope, a few degrees. |
| Road UVs | 157 KB | 101 KB | Rounded to 1/64 of the map's period (1.6 cm), which leaves the low bytes of each float zero. |
| Normal maps and speckle (PNG, 64 px) | 79 KB | 83 KB | One copy per tile. |

- **Tone:** `self_lit` of 0.39, 0.34 and 0.27 (red, green, blue) brings ground patches in the renders to 0.998–0.999 of their unlit brightness. The value depends on the viewer's light, so it belongs in the style.
- **Road colour:** the speckle only darkens, so the road's vertex colour is raised by the speckle's mean. Road patches render at 0.999–1.003 of their plain brightness.
- **Where it applies:** every terrain level is written lit, so levels of detail do not differ in tone. Unpaved roads, road markings, bridge structures and rails keep their plain material.
- **Fingerprints:** `DETAIL_VERSION` and `CONTACT_SHADOW_VERSION` enter the terrain and transport fingerprints only where the style switches the feature on.
- **Writer:** `MaterialSpec.self_lit` is the one addition. With it unset the writer's output is byte-identical (the pinned hashes of PR 2 still hold).

## Consequences

- Part 1 can merge through the normal gate. It changes default products only if the style switch is on by default, which the H1 review decides.
- Part 2 is built in its own PR, within the +5% size budget. That PR amends the text of plan §5.4 and waits for the owner's merge approval, as every contract PR does.
