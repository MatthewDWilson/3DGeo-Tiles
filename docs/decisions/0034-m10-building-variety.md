# ADR 0034: Building variety from the style, with per-building random variation

- **Status:** accepted for the code; the default palettes and variants are first proposals for the human's review (dev issue 31).
- **Date:** 2026-12-12
- **Context:** dev issue 31, item 2. The human wrote: "the buildings generally look good, but they need more variety: colours of houses, window sizes etc. The styling should come from the JSON style file, but be generated procedurally, with random variations."

## Decisions

1. **Colour jitter.** Each building's facade colour is still a weighted draw from its group's palette (§5.10). It is then varied in HLS by uniform offsets of up to `building.facade_jitter`: lightness 0.08, saturation 0.06 and hue 10° in the default style.
   - **Seed:** the same per-feature generator as the palette draw, so a building keeps its colour between builds.
   - **Record:** `style_choices.facade_palette_colour` (the palette entry) and `style_choices.facade_colour` (the colour used).
2. **Wider palettes.** In the default style, residential grows from 5 to 14 colours, half of the weight on coloured entries, and commercial from 3 to 8. The new entries are muted creams, sage, pale blue, brick, brown and charcoal. They remain generic, as §5.10 requires; a regional profile replaces them.
3. **Window variants.** `facade_texture.variants` (shared) and `facade_texture.by_group.<group>.variants` are lists of weighted overrides of the group's texture keys:
   - window width (`window`) and the new window height (`window_h`, punched windows only: the share of the storey from 0.30 up);
   - bay and storey size;
   - contrast;
   - the pattern.

   Each building draws one variant (`style_choices.facade_variant`), and its walls use that variant's texture.
   - **Default style:**
     - residential and other: 5 variants, from small tall windows on 2.6 m bays to wide low ones on 4 m bays;
     - commercial: 4 variants, one of them punched rather than glazed;
     - industrial: 3 variants, one of them without windows.
4. **Rendering cost.** Each variant is one shared texture and one primitive per tile (`walls-<group>-v<k>`). An L3 tile now has up to 24 primitives, not 8. A tile embeds each variant texture it uses once, so it grows by one small facade JPEG per variant in use. The measured sizes are in `docs/STATUS.md`.
5. **Canterbury profile 0.2.0.** It copies the default's building keys apart from its measured roof fallback palette (ADR 0027): the new keys, and `roof_texture` from ADR 0031, which it had been missing.
6. **Algorithm.** Buildings algorithm 4. The `test-variant` and default style versions move to 1.7.0.

## Evidence

- **Top of the dev PR 33–dev PR 36 stack:** in Christchurch (22,209 buildings) the five variants are used 35/20/20/15/9%, with 12,003 distinct facade colours from 29 palette entries; Auckland (52,510) 35/20/20/15/10% and 18,453 colours.
- **Size:** the buildings layer grows by about 10% (Christchurch 95 → 106 MB, Auckland 254 → 278 MB).
- **Screenshots** (fixed sun, dev PR 37): streets mix white, cream, grey-blue, brick and dark houses; city blocks show brick, beige and pale facades. The variety is clear at street and neighbourhood scale and subtle from far away. Details in `docs/STATUS.md` (item 12).

## Limitations

- **Shared textures:** the variants are drawn from a few textures, not one per building, to keep tiles small. Two neighbours can share a variant, but their colour still differs.
- **Doors and storeys:** front doors, ground-floor shopfronts and storey heights per building are not modelled.
