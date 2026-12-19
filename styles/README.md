# styles

Style profile schema and profiles (plan §5.10).

- `default.json`: the generic default (M9). It makes no regional claims.
- `canterbury.json`: a **provisional** Canterbury profile (M10 item 8, ADR 0027).
  - **Measured:** roof fallback, road surface, tree crown and water colours, taken from the open LINZ ortho and LiDAR over the Kaiapoi AOI.
  - **Kept from the default:** everything that cannot be observed from above. Its `evidence` block lists the sources, sample counts and limits.
  - **To regenerate:** `pixi run 3dgeo-tiles style-calibrate --out styles/canterbury.json --report docs/evidence/m10/style/calibration-report.json --sheet docs/evidence/m10/style/sample-sheet.jpg`.
  - **To use it:** `3dgeo-tiles build --style styles/canterbury.json`.
  - **Set by hand (not from calibration):** `tree.context_rules` (ADR 0074) and `tree.season` (ADR 0081: deciduous shares and the leaf-off palette). `style-calibrate` starts from `--base`, so copy them back after a regeneration.
- `luxembourg.json`: a **provisional** Luxembourg profile (ADR 0048), based on `switzerland.json`.
  - **Measured:** roof fallback, road surface and tree crown colours, from the ACT 2025 orthophoto (leaf-on) and 2024 LiDAR over `aois/luxembourg-central.geojson`.
  - **Kept from the Swiss profile:** facades, tree forms, road widths and water (the water fit was near-black: narrow shaded streams).
  - **To regenerate:** `THREEDGEO_REGION=lu pixi run 3dgeo-tiles style-calibrate --aoi aois/luxembourg-central.geojson --lock <the Luxembourg lock> --base styles/switzerland.json --id luxembourg --scope LU --out styles/luxembourg.json --report docs/evidence/luxembourg/style/calibration-report.json --sheet docs/evidence/luxembourg/style/sample-sheet.jpg`, then restore the Swiss water section.
