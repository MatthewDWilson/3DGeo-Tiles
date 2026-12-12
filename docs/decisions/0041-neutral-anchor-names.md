# ADR 0041: Neutral names for the manifest anchor

- **Status:** accepted. The human approved it on dev PR 48 (review dev issue 50, 2026-12-12) as a §5.4 output-contract change.
- **Date:** 2026-12-13

## Context
`manifest.json` described the anchor with NZ names: `nztm` (the projected coordinates) and `H_nzvd2016` (the height in the vertical datum). Since region profiles (ADR 0039), a Zurich product carried LV95 coordinates and LN02 heights under those names (ADR 0040).

## Decision
The manifest `anchor` becomes:

```json
"anchor": {
  "projected": [x, y],
  "projected_crs": "EPSG:2193",
  "H": 0.0,
  "vertical_crs": "EPSG:7839",
  "lon": ..., "lat": ..., "h_ellipsoidal": ...
}
```

The CRS codes come from the product's region profile. `terrain_qa.json` uses `projected` for its anchor too.

## Consequences
- Readers of `anchor.nztm` or `anchor.H_nzvd2016` must switch to `projected` and `H`. The viewer never read them; the viewer test did and was updated.
- The tiles stage (algorithm 5) and the terrain stage (algorithm 6) are rebuilt once; the geometry is unchanged.
- Older published products keep the old names. Nothing reads them across products.
