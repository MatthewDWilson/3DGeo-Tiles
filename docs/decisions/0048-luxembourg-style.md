# ADR 0048: A provisional Luxembourg style profile

- **Status:** accepted (plan item 15, the clean-ups deferred from dev issue 51 and dev issue 50).
- **Context:** Luxembourg was built with the Swiss style (ADR 0042). Like Canterbury (ADR 0027) and Zurich (ADR 0040), it gets its own profile, measured from the open orthophoto where colours can be seen from above.

## Decision
`styles/luxembourg.json` 0.1.0, made by `style-calibrate` over `aois/luxembourg-central.geojson` (6,226 features) with `styles/switzerland.json` as the base.

| Layer | Held-out median ΔE, Swiss → measured | Source |
|---|---|---|
| Roof fallback | 9.4 → 4.1 (p90 16.4 → 8.4; 1,009 roofs) | measured |
| Tree crowns | 13.3 → 4.6 (p90 23.0 → 7.9; 801 trees) | measured; the 2025 photo is leaf-on |
| Roads | primary 18.4 → 2.4, residential 30.8 → 2.9, secondary 22.7 → 3.1, footway 32.9 → 6.2 | measured |
| Water | 31.4 → 15.5 over all 17 bodies (too few to hold out) | **kept from the Swiss profile**: the fit is near-black (`#3b3a3b`), as the streams are narrow and shaded and some mapped basins are dry grass |
| Facades, tree forms, road widths | — | kept from the Swiss profile (not visible from above) |

- Road p90 values stay high (42–63) for footways, paths and residential streets: crops under trees, beside buildings, or on stairs. The medians are what the palette uses.
- Evidence: `docs/evidence/luxembourg/style/sample-sheet.jpg` and `calibration-report.json`.
- **Use:** `--style styles/luxembourg.json`; the Luxembourg products from now on are built with it.
