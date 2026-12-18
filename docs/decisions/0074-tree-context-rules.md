# ADR 0074: Context-conditioned tree styles (`tree.context_rules`)

- **Status:** accepted (Phase 2 step 4, D1 part 2). It builds on ADR 0073 (vegetation contexts) and follows ADR 0072 (building `context_rules`). Styles stay opt-in (#40).

## Context
- **ADR 0073** gave every tree a vegetation context (street tree, garden, park, shelterbelt, riparian, woodland, wetland, mangrove or other), recorded but not used.
- **Plan D1** asks for vegetation contexts so that trees can look like what they are where they stand; for example, a Canterbury shelterbelt is a row of pines and macrocarpa, not a random mix of round broadleaf trees.

## Decisions
1. **`tree.context_rules` in the style schema** (optional), like the building rules of ADR 0072:
   - **Matching:** each rule has an `id`, an optional `note`, a `when` and a partial `tree` section. `when` lists vegetation contexts (ADR 0073) and/or context labels (ADR 0057); a tree must match every list given.
   - **First match wins.**
2. **What a rule may set:** `archetype_weights`, `crown_palette`, `crown_palette_by_archetype` and `shape_rules`.
   - **Replaced whole:** the archetype weights, crown palette and shape rules. A rule defines its own height bands; merging band by band would leave the base's archetypes in.
   - **Merged per archetype:** the crown palettes per archetype, so a rule can darken conifers alone.
   - **Shared, not settable:** trunk colour, canopy colour, foliage texture and roughness. They are layer-wide (one material).
3. **Validation:** the merged section must pass the schema and the palette and band checks (an `inf` band, weights that are not all zero), and rule IDs must be unique. Base crown palettes per archetype are now also checked.
4. **Determinism:** choosing the section is a lookup, not a draw. A tree draws the same random numbers as before; only the weights it draws against change. Without rules, appearance is unchanged.
5. **Recorded:** the rule ID goes into the tree's `style_choices` as `context_rule`. `vegetation_qa.json` counts trees per rule (`context_rules`).
6. **The Canterbury profile gets the first rule:** `shelterbelt-conifers`.
   - Shelterbelts are conifer 0.85 / columnar 0.15 (at least 6 m), and conifer 0.7 / columnar 0.3 below 6 m.
   - The reason is that shelterbelts on the Canterbury Plains are mostly Monterey pine and macrocarpa, with some poplar (the columnar form).
   - It is set by hand, not measured, and listed under `evidence.not_observed`.
   - Canterbury goes from 0.11.0 to 0.12.0. Its version is part of every seed (§5.10), so every Kaiapoi feature redraws, as with every earlier Canterbury change.
7. **Versions:** the vegetation stage is algorithm version 13.

## Results
Kaiapoi with `--style styles/canterbury.json` at 0.12.0 (product `ede68427c9319546`, 19 December 2026): QA pass, validator 0 errors and 0 warnings.

- **Rule matches:** all 343 shelterbelt trees; their draws give 295 conifers and 48 columnar trees.
- **Everything else is unchanged in kind:** the other 16,418 trees keep the base mix (10,223 round broadleaf, 3,598 conifer, 2,597 columnar).
- **Screenshots of the motorway belt on Kaiapoi's west edge** (in `docs/evidence/tree-context-rules/`, from a temporary viewpoint that is not committed):
  - Before (0.10.0), the belt beyond the motorway is mostly round broadleaf trees.
  - After, it is a row of conifers with a few columnar trees.
  - The garden trees in front also change, because the style version, and so every seed, changed.

## Consequences
- **What changes:** products with the Canterbury style change (version 0.12.0 and the rule); other styles' trees keep their draws but gain nothing, because they have no rules.
- **Limitations:**
  - The archetypes are generic shapes: a "conifer" is a cone, not a pine.
  - The rule is set by hand.
  - Shelterbelt corners are missed (ADR 0073), so a belt's corner trees keep the base mix.
- **Next:** C2 (building archetypes) and D3 (seasonal palettes), which can also key on the contexts.
