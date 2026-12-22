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

## Street-level options (workstream H, ADR 0110)

Three keys make the ground look better from eye height. **No profile in this folder sets them**, so products are unchanged unless your own style file does. To try them, copy a profile, add the keys and build with `--style`.

```json
"ground": {
  "contact_shadow": {"strength": 0.4},
  "detail": {"period_m": 2.0, "relief_m": 0.005, "self_lit": [0.39, 0.34, 0.27]}
},
"road": {
  "detail": {"period_m": 1.0, "relief_m": 0.002, "speckle": 0.06}
}
```

- **`ground.contact_shadow`:** darkens the ground texture at the foot of walls and under tree crowns.
  - `strength`: how dark, 0 to 1.
  - `radii_m` (default 0.5, 1.5 and 4) and `min_height_m` (default 2.5, so parked cars cast nothing) are optional.
- **`ground.detail`:** the terrain is written lit, with a small generated normal map that repeats every `period_m`.
  - `relief_m`: the height of the grain; larger shades more strongly.
  - `self_lit`: the share of the texture shown unshaded (red, green, blue). Lit terrain renders darker and cooler than unlit; these values bring it back to the unlit tone under the viewer's fixed sun.
  - `px` (default 64) and `seed` are optional.
- **`road.detail`:** paved roads get a normal map and a grey speckle that repeat every `period_m`.
  - `speckle`: the depth of the speckle; 0.06 darkens grains by up to 12%. The road keeps its average colour.
- **Cost, measured with all three on:** see `docs/evidence/street-realism/README.md`.
