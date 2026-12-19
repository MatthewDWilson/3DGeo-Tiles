# ADR 0077: Facade groups from the archetype (opt-in per style)

- **Status:** accepted (Phase 2 step 4, the C2 follow-up named in ADR 0075). It builds on ADR 0075 (archetypes) and ADR 0076 (the Swiss register).

## Context
- **The facade group** (residential, commercial, industrial, stadium, other) picks a building's facade palette, facade texture and roof-pattern weights. It comes only from the mapped class (METHODS §5.1).
- **Most buildings have no class,** so they are `other`: in Kaiapoi 4,625 of 4,642 footprints have no mapped class, and in Zurich the official buildings (swissBUILDINGS3D) have none at all. Their facades come from the `other` palette, even where the archetype says house, office block or shed.
- **ADR 0075 kept the group unchanged** because deriving it from the archetype recolours most buildings, and the human asked for style changes to be opt-in (#40).

## Decisions
1. **A style option, `building.facade_group_from_archetype`:**
   - `map`: archetype → facade group, validated against both lists;
   - `min_confidence` (optional, default 0): the archetype's confidence must reach it.
2. **Only for buildings without a group:** a building in `other` takes the mapped group. A mapped class keeps its group, as it is direct evidence about that footprint.
3. **The group used is the group recorded** (`style_choices.facade_group`): the facade palette, the facade texture variants and the roof-pattern weights all use it.
4. **Base section only:** context rules match on the facade group (ADR 0072), so a rule cannot set the option. The schema allows it only in the base `building` section.
5. **Enabled in the Swiss (0.4.0) and Canterbury (0.13.0) styles,** where the archetypes rest on the register (Zurich) or on land use (Kaiapoi):
   - houses and apartment blocks → residential;
   - shop/office, mid-rise commercial and towers → commercial;
   - industrial sheds and farm buildings → industrial;
   - civic buildings, outbuildings and `unknown` stay `other`;
   - `min_confidence` 0.5, so `unknown` (0.2) never maps.
   The default style does not use it: products built without `--style` keep their facades.
6. **Fix on the way:** the roof-pattern section is now matched with the archetype too, as the facade section already was (it had matched on context and group only). No shipped rule matches on the archetype, so no product changed through this.
7. **Versions:** the buildings stage is algorithm version 25. The style versions are part of every seed (§5.10), so every feature in products built with these two styles redraws.

## Results
Full builds on 19 December 2026. Both pass QA, with validator 0 errors and 0 warnings. Screenshots are in `docs/evidence/archetype-facades/` (left before, right after).

| Facade group | Kaiapoi before | Kaiapoi after | Zurich before | Zurich after |
|---|---|---|---|---|
| residential | 6 | 76.1% | 4 | 52.8% |
| commercial | 2 | 1.0% | 5 | 30.5% |
| industrial | – | 2.7% | – | 3.1% |
| other | 4,634 (99.8%) | 20.2% | 5,112 (99.8%) | 13.6% |

- **Kaiapoi** (Canterbury 0.13.0, `a6f330f07dcc2ae8`; before: 0.12.0, `329bcf8a709a9730`): houses draw from the 12-colour residential palette instead of the 5-colour `other` palette, and town-centre shops take the commercial palette and the glazed texture. The streets look much the same in character; the mix of colours changes. The `other` group is now outbuildings, civic buildings and the few `unknown`.
- **Zurich** (Swiss 0.4.0, `623a585cd80677c6`; before: 0.13.0, `d6aace85cc22ce01`): the change is small on screen. The Swiss palettes per group overlap (pale creams and greys), and the glazed commercial texture is hard to see at viewpoint distances. Recolouring is clearest on single landmarks (Bellevue).
- **Trees and other features redraw** in both products, because the style version is part of every seed.

## Consequences
- **Opt-in:** a style without the option is unchanged.
- **Limitations:** civic buildings have no facade group of their own; a style that wants one can map `civic` to an existing group. Mixed-use buildings take one group.
