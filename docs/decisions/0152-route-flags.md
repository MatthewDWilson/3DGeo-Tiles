# ADR 0152: route flags, leaving out abandoned, unbuilt and indoor routes

- **Status:** proposed (v1.0 plan, gap 4; the merge waits for the owner's look, because default products change)
- **Date:** 30 December 2026
- **Workstream:** procedural (`procgen`); the features stage is the Phase 2 agent's, who reviews
- **Related:** ADR 0024 (railways), ADR 0033 (land and infrastructure from Overture), plan §5.5 (feature IDs), `docs/reference/osm-coverage.md`

## Context

Overture marks stretches of roads, paths and railways with flags: `is_abandoned`, `is_disused`, `is_under_construction` and `is_indoor`, each on a fraction of a segment. The features stage kept the flags in `linear_ranges` but nothing read them, so these stretches were drawn as if outdoors and in use: a street of a subdivision that is not built yet, a corridor inside a shopping centre drawn as a footpath across its roof, a path that no longer exists.

## Decision

1. **Left out:** a stretch whose range carries `is_abandoned`, `is_under_construction` or `is_indoor` is taken out in the features stage. Every later stage (terrain, transport, kerbs, markings, street objects, ground cover) therefore sees the same roads.
2. **Whole or part:** a segment flagged along its whole length is dropped, with the reason `route flag` in `drops.json`. A segment flagged at one end keeps the rest: the geometry is cut, and its `linear_ranges`, `is_bridge` and `is_tunnel` are those of the part kept. The `feature_id` does not change.
3. **Flagged in the middle:** such a segment would become two rows, which needs a new form of feature ID. It is kept whole and counted (`kept_mid_flag`).
4. **Disused railways are drawn.** The track is usually still there, and what is drawn on a railway (bed, sleepers and rails) implies no traffic. They are counted.
5. **Setting:** `features.leave_out_route_flags` in `config/pipeline.yml`, by default the three flags. An empty list draws everything, as before. The key is in the features stage's section of the config, and so in the stage's fingerprint: changing it rebuilds from the features stage.
6. **QA:** the features stage result has `route_flags`: for each feature type and flag the segments touched and the metres left out, the segments kept whole because they are flagged in the middle, and the disused railway drawn.
7. **Rebuild:** the features stage's algorithm version goes from 7 to 8, so every site rebuilds from the features stage once.

## Output contract

No change to plan §5.4 to §5.6. Dropping a feature changes which feature IDs exist in a product, not their form, and no column is added: the flags were already in `linear_ranges`.

## Results

Counted by applying the rule to the transport tables of two built sites (Overture release 2026-12-16.0):

| Site | Segments touched | Left out | Of all roads, paths and railways | What |
|---|---|---|---|---|
| Kaiapoi | 13 of 1,196 | 833 m | 206.9 km | 12 residential streets and a cycleway under construction (685 m), 1 abandoned track (148 m) |
| Porirua | 69 of 1,682 | 1,672 m | 188.4 km | 61 indoor footways (901 m), 6 abandoned paths and steps (240 m), 2 streets under construction (531 m) |

Porirua also has 590 m of disused railway on 4 segments, which stays drawn.

Kaiapoi was built twice from this branch with the default style, with the rule off (product `e19c5388c3ae450e`) and on (`3b90a0e49c24b913`). Both pass the validator with 0 errors and 0 warnings. The stage's own count with the rule on matches the table above: 1 abandoned and 12 under construction, 147.6 m and 685.0 m. The road network has the same two connected parts in both builds, so no kept piece of a cut road is left on its own.

![Kaiapoi from above, the rule off and on](../evidence/street-realism/route-flags/kaiapoi-above.jpg)

Top: the streets of a subdivision that is not built, and an abandoned track across it, are gone, and the earthworks in the aerial photograph show through. Trees stand in slightly different places, because trees keep off roads. Bottom: the unbuilt half of a cycleway is gone and its built half stays.

## Limits

- **The flags are only as good as the map.** A street that has opened since the map was last edited is left out until the map catches up. The setting turns the rule off for such a site.
- **A segment flagged in the middle is still drawn whole** (4 at Porirua).
- **No least length for a kept piece.** The built part of a partly flagged road is kept however short it is. None is too short at Kaiapoi (the review agent's check on #341).
- **A building can return.** A footprint that was dropped because it lay mostly on a street (ADR 0035) is drawn again when that street is left out: one at Kaiapoi, of 263 m². Whether that building still stands was not checked.
- **Street objects beside a left-out street were not tested,** because the default style has none.
- **Only Overture's flags are read.** OpenStreetMap's `proposed` roads do not reach Overture's segments, so there is nothing to leave out.
- **The coverage list's counts** are still those measured at 0.140.0; this change updates its entries for these tags, not the counts.
