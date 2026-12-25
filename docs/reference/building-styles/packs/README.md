# Style pack notes

One note per style pack in `packages/core/src/three_dgeo_tiles/buildings/library/packs/`, written with the pack: its looks and weights, which shares rest on statistics and which on judgement, the dark variants, what the pack format could not express, and which looks other regions could reuse. The survey pages one folder up are the evidence; these notes say how each pack used it.

Looks whose id starts with `intl-` are the same building in many countries (a curtain-wall tower, a steel portal shed). They are written once in the library's `shared.json`; looks used in several regions of one country are in `national/<iso3>.json`.

## Country-wide packs

Notes named `<iso3>-country.md` belong to country-wide packs: one pack for a whole country.

- **Version 0.2.0, surveyed (90 countries):** the pack was revised from the country's survey page (`../<ISO3>.md`, one region for the whole country). The note says what the survey changed, what is still judgement and why the confidence is low or medium. No photograph was viewed for any of them, so colours and windows are judgement throughout.
- **Version 0.1.0, not yet surveyed (38 countries):** written from general knowledge, with no sources consulted and no survey rows behind them: every weight, size and colour is judgement and confidence is low.

Every note lists the regions that would need their own pack. All are drafts for the owner's look.
