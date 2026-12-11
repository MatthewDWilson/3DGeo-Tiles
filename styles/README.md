# styles

Style profile schema and profiles (plan §5.10).

- `default.json`: the generic default (M9). It makes no regional claims.
- `canterbury.json`: a **provisional** Canterbury profile (M10 item 8, ADR 0027).
  - **Measured:** roof fallback, road surface, tree crown and water colours, taken from the open LINZ ortho and LiDAR over the Kaiapoi AOI.
  - **Kept from the default:** everything that cannot be observed from above. Its `evidence` block lists the sources, sample counts and limits.
  - **To regenerate:** `pixi run 3dgeo-tiles style-calibrate --out styles/canterbury.json --report docs/evidence/m10/style/calibration-report.json --sheet docs/evidence/m10/style/sample-sheet.jpg`.
  - **To use it:** `3dgeo-tiles build --style styles/canterbury.json`.
