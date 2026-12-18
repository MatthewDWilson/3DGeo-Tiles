# ADR 0072: Context-conditioned building styles (`context_rules`)

- **Status:** accepted (Phase 2 step 4, C1 part 2). It builds on ADR 0071, which put the context layer before buildings. Styles stay opt-in (#40).

## Context
- **Plan C1:** "style schema 2.x with optional `context_rules`: region × context × archetype → named, validated parameters. It falls back to today's profile when no context is present, and records the chosen rule and seed per feature. Backward compatible."
- **Before this ADR,** a building's appearance depended only on its facade group (from its class) and its seeded draws. Context labels existed, but only as analysis (ADR 0055).

## Decisions
1. **The context stage is part of every build.**
   - It runs after water and before buildings, and buildings has `context` upstream.
   - It reads the transport and water companions, so a style change that re-runs those also re-runs context.
   - It adds about 40–320 s per build (ADR 0071).
2. **Each building's context label:**
   - The building takes the label of the street block holding its representative point; if no block holds it, the label of its 100 m cell; if neither, none (`context/lookup.py:labels_at`). Blocks follow the street network, so a building takes the character of its own block.
   - Official 3D buildings (ADR 0042) are looked up the same way.
3. **`context_rules` in the style schema** (optional; a list):
   - **The `when` clause:** each rule has an `id`, an optional `note`, `when` (a `context` list of labels, including `unknown`, and/or a `facade_group` list), and `building`.
   - **What a rule may override:** `facade_palette` (any groups), `facade_jitter`, `door`, `roof_fallback_palette`, `roof_tone`, and the roof-pattern weights (`roof_texture.flat`, `.pitched`, `.by_group`).
   - **Merging:** the first matching rule wins. Its `building` merges over the base section, objects key by key; anything else replaces.
   - **Facade textures are not overridable.** They are built once per style as shared textures for each tile (ADR 0029). Per-context textures would need more texture variants; that is left for later.
4. **Validation:**
   - Every rule's merged building section must pass the same schema and §5.10 checks as the base, with errors named `context_rules.<id>`.
   - Rule IDs are unique.
   - The schema's label list must equal `LABELS` plus `unknown`; a test enforces this.
5. **Recording:**
   - `style_choices` gains `context` (the label) whenever the building has one, and `context_rule` when a rule matched.
   - The random draws are the same with or without a context, so a style with no rules gives the same colours as before. Only `style_choices` gains the label.
   - `style_choices` is a free JSON column (§5.6), so this is not a contract change.
6. **Attribution:** the context stage reads WorldCover (`land_cover_grid`), the LCZ map (`lcz_grid`) and CGLS forest type (`forest_type_grid`), all CC BY 4.0 and approved in #16.
   - The labels use only WorldCover; LCZ and forest type are a check.
   - Because the stage reads all three and its labels now affect the buildings, the buildings layer credits all three. This supersedes ADR 0058's "no product credits them".
7. **The Sonoran profile** gets the first rule, `compact-adobe`: in `compact_lowrise` blocks, homes and outbuildings take an adobe-heavy palette with more painted colour. It is set by hand and listed under `evidence.not_observed`.
8. **The buildings stage** is algorithm version 22.

## Results
Tucson with `--style styles/sonoran.json` (product `23aef00adbe75b1a`, 19 December 2026): QA pass, validator 0 errors and 0 warnings, viewer screenshots pass.

- **Labels:** all 3,976 buildings have a context label.

  | Label | Buildings |
  |---|---|
  | `open_lowrise` | 3,116 |
  | `sparse_built` | 293 |
  | `compact_lowrise` | 256 |
  | `compact_midrise` | 105 |
  | `open_midrise` | 80 |
  | `large_lowrise` | 79 |
  | `scrub_bare` | 33 |
  | `compact_highrise` | 6 |
  | `green_open` | 5 |

- **Rule matches:** 222 buildings match `compact-adobe`. The plan-view map (`docs/evidence/context-rules/tucson-facade-map.png`) shows them in scattered compact clusters, with adobe and painted colours.
- **The fixed viewpoints barely change.** Most of Barrio Viejo is `open_lowrise` (377 of 474 buildings in an approximate box around it; 62 `compact_lowrise`). Block coverage counts the yards, so few blocks reach the compact threshold (0.28–0.42).
  - A rule aimed at Barrio Viejo itself would need a finer unit or a register attribute (C2, C4).
- **The fixture build** (integration test): at least 90% of buildings carry a label, and none carries a rule, because the default style has none.
- **Bug found and fixed while testing:** the context stage's QA summary overwrote the `cells` and `blocks` output names with unit counts, so the first build looked up no labels. The summary keys are now `cells_units` and `blocks_units` (context algorithm version 9), and an integration test checks real building rows.

## Consequences
- **Every product changes:** the buildings layer has a new fingerprint and `style_choices` gains the label.
  - Colours change only where a rule matches. Today that is only the Sonoran profile.
- **Attribution:** products whose lock has WorldCover, LCZ or forest type now credit them.
- **Next steps:**
  - vegetation contexts (D1) can use the same lookup;
  - C2 (building archetypes from form and context) can add rules keyed on more than the label.
