# ADR 0117: Water waves, a normal map of the ripple pattern, as a style option (H3)

- **Status:** accepted (P2-39, approved by the owner on hub #57, 25 December 2026). The option is off in every shipped style. It amends plan §5.4.
- **Date:** 2026-12-23
- **Related:** ADR 0109 (workstream H), ADR 0110 (normal maps and east tangents on the ground and the roads), issue #13 (the ripple texture), plan §5.4 (water)

## Context

Water is a level, alpha-blended surface with a shore-to-deep colour and a tiling ripple texture. The ripples are a colour pattern only, so the surface is lit as a flat sheet: no relief, and no glints. At street level a river reads as painted.

The owner's backlog (hub #41, 23 December 2026) asks for "the water surface: a normal map and a view-angle tint".

## Decision

### 1. A style key, `water.waves`

| Key | Meaning | Limits |
|---|---|---|
| `relief_m` | Height from trough to crest of the waves the normal map describes | above 0, at most 1 |
| `roughness` | The water material's roughness when waves are on. Left out, `water.roughness` applies | 0 to 1 |

- **Needs `water.ripple`:** the waves are the ripple pattern's own slopes, with its seed and its repeat distance (`tile_m`). Without a ripple the key does nothing.
- **Off by default:** no shipped style sets the key. Styles stay opt-in through `--style`.

### 2. What is written

- **Normal map:** the water material gains a `normalTexture`. It is a generated PNG, 128 px a side, embedded once in each water tile, on the same `TEXCOORD_0` as the ripple texture. So crests in the lighting sit on the light bands of the colour.
- **Source field:** the 256 px field behind the ripple texture (`textures.water_waves`), averaged to 128 px. The ripple texture's bytes are unchanged.
- **Tangents:** water primitives gain `TANGENT`, constant (east, handedness +1), as on the ground and the roads (ADR 0110).
- **Roughness:** `roughnessFactor` takes `water.waves.roughness` when given. A smoother surface gives the glints, and stronger sky reflection at low view angles.
- **Unchanged:** geometry, feature IDs, metadata, vertex colours, alpha and the colour texture.

### 3. The view-angle tint

glTF has no material term for a colour that changes with the view angle, and the product must not depend on a custom shader. The viewer's standard lighting already reflects more of the sky at grazing angles, the more so the smoother the surface. So the lower roughness is the view-angle effect, and no separate tint is written.

### 4. Fingerprint

The water stage's fingerprint gains the map's pixel size only when the style has `water.waves` (with a ripple). With the key off every fingerprint is as before.

## Results (2026-12-23)

Before: the same code, style without the key. After: `"waves": {"relief_m": 0.12, "roughness": 0.1}`. Software rendering (headless Chromium, SwiftShader), eight fixed views a site.

| Site | Water tiles | Water layer | Largest water tile | Product | Mean frame time | Validator |
|---|---|---|---|---|---|---|
| Porirua | 22 | 1.57 → 2.07 MB | 404 → 435 KB | 120.85 → 121.45 MB (+0.49%) | 723 → 715 ms | 0 errors, 0 warnings |
| Christchurch, 500 m | 1 | 0.04 → 0.07 MB | 44 → 66 KB | 6.97 → 6.99 MB (+0.31%) | 319 → 323 ms | 0 errors, 0 warnings |
| Kaiapoi | 15 | 1.06 → 1.40 MB | 128 → 152 KB | 166.07 → 166.41 MB (+0.21%) | 1,392 → 1,381 ms | 0 errors, 0 warnings |

- **Cost:** about 23 KB a water tile (the PNG is 21 KB; the rest is tangents). Frame time is unchanged within the noise of the measurement.
- **Seen:** on the Porirua stream and the Kaiapoi River the surface shows wave relief that follows the colour bands, with small glints towards the light. From 20 m the water no longer reads as a flat sheet. On the narrow Avon in Christchurch the change is slight.
- **Default output:** a fixture build with this branch against one with main 0.93.0: every stage fingerprint before the tiles stage is equal, and the water tile differs only in its generator version string. The default water tiles have no normal texture and no tangents (fixture test).
- **Evidence:** `docs/evidence/street-realism/water/`.

### Settings tried

| Relief | Roughness | Map | Seen | Product, Porirua |
|---|---|---|---|---|
| 0.06 m | 0.15 | 256 px | barely visible | +0.9% |
| 0.15 m | 0.08 | 256 px | clear relief and glints | +1.4% |
| 0.12 m | 0.10 | 128 px | clear relief and glints | +0.5% |

## Limits

- **Still water:** the pattern does not move. Animation needs a custom shader or the viewer's own water material, both outside the product contract.
- **One pattern:** rivers, ponds and the sea share one wave pattern and one relief. Waves do not follow the flow or the wind.
- **No reflections of the scene:** only the sky and the sun's light are reflected, as the viewer's standard lighting gives them.
- **GPU frame rate:** measured in software only. The owner's GPU check (about 5 January) should include a water view.
- **Other viewers:** checked in CesiumJS only. A viewer that ignores `normalTexture` shows the water as before.

## Alternatives

- **A 256 px map:** looks the same and costs three times the bytes.
- **One shared image file a product:** would save about 20 KB a water tile, but tiles would need references to an external image, which no layer uses today.
- **A separate, finer wave pattern:** more sparkle, but the lighting would no longer match the colour bands.
