# ADR 0161: A glass roof for glasshouses

**Status:** accepted (1 January 2027). **Owner's request:** hub #65, 1 January 2027, 06:58Z ("get the glass material"), on the glasshouse look of PR #464.

## Context

The generic `glasshouse` look (greenhouses, glasshouses and conservatories, ADR 0136) has glass walls, but the library had only opaque roof materials. Auckland's Wintergardens were drawn with a dark tile roof: the pattern came from the style's weights, and the colour from the aerial photo, which sees the plants and shade under the glass.

A look's `roof.materials` were not used by the build at all (ADR 0115, amendment for step 2): the roof pattern is the style's.

## Decision

1. **A roof material `glass`** in the building style library (`materials.json`, kind `roof`, `legacy_pattern: glass`; library 0.50.0). It is drawn by `textures.roof("glass")`: four panes 0.6 m wide along the eave between glazing bars that run down the slope, a lap every 1.2 m, each pane a little brighter towards its top. Roughness is 0.2, so it catches the sun more than any other roof. It is opaque: the material has no alpha blending and no transmission, and no glTF extension is added, so the output contract (plan §5.4 to §5.6) does not change. It has no reflection map.
2. **Only a look gives it.** `glass` is not one of the style's weighted roof patterns (`textures.LOOK_ROOF_PATTERNS`, apart from `ROOF_PATTERNS`). A building gets it when the largest share of its look's `roof.materials` is `glass` (`stage.look_roof_pattern`). It then records `roof_material: glass`, and its `roof_pattern` is `glass`.
3. **The look's colour, not the photo's.** Such a building takes its roof colour from the look's `fallback_palette` even where the photo gave a colour, and records it as `roof_fallback_colour`. Its `roof_colour_observed` is false, so the aerial photo is not credited as a source of that building.
4. **Laid out per roof face**, with the same texture coordinates as every other roof pattern (`roofs.roof_uv`), so it serves pitched faces and the few planes that stand in for a curved roof.
5. **Nothing else changes.** The style's pattern draw is still made before it is replaced, so no other draw moves. A tile without such a building is written byte for byte as before: the material is only written where it is used. Styles are opt-in (`--style`), so a default build has no looks and cannot change.

## Evidence

Auckland Domain, `--style auto`, main 0.314.1 against this change: the two Wintergardens houses take `roof_pattern: glass` (tile before) and the look's colours (`#c4ceca`, `#dfe6e4`); the other 180 buildings keep their pattern; 11 of 117 product files differ: the two building tiles that hold the houses (`tiles/1/1716_5780.glb`, `tiles/3/6867_23121.glb`), the buildings QA file, and the metadata and QA files that list them. The other 14 files of the buildings layer are byte for byte the same (for example `tiles/3/6864_23120.glb`, sha256 `0692742ddcb0beda…` in both). Validator: 0 errors, 0 warnings. Picture: `docs/evidence/street-realism/roofs/glass-roof-wintergardens.jpg` (Temperate House, before and after, from two sides).

## Limits

- The walls of a `glasshouse` still carry the group's window texture: a look glazed from side to side (`curtain`) keeps it (ADR 0157). Glass walls are a separate piece of work.
- The Tropical House is reconstructed as a few thin slivers at this site, before and after; that is a fault of its shape, not of the roof material.
- On a nearly flat roof face (under 8°) the glazing bars follow the footprint's long side, as every flat roof pattern does; where the building's plan is not a plain rectangle they can run at an angle to the walls (the flat top of the Temperate House).
- No transparency: what stands inside is not seen.
