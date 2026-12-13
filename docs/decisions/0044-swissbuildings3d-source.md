# ADR 0044: swissBUILDINGS3D 3.0 as a building source for Zurich

- **Status:** accepted. The human asked for it on dev PR 48 (decision 5, review dev issue 50): "include it as an option and build with it so I can check"; then made it the Zurich default (dev PR 48, 2026-12-13).
- **Date:** 2026-12-13
- **Builds on:** ADR 0042 (building sources, the `tiles3d` adapter, official buildings in our tiles).

## Spike (2026-12-13)

| Item | Finding |
|---|---|
| Service | map.geo.admin.ch's 3D viewer: `https://3d.geo.admin.ch/ch.swisstopo.swissbuildings3d.3d/v1/tileset.json` (3D Tiles 1.1, root oriented box, ADD refinement) lists two parts, `20261116/sb2_0` and `20261116/sb3_0`; `sb3_0` is swissBUILDINGS3D 3.0. |
| Tiles | 3D Tiles 1.0 under `sb3_0`, region volumes, content only at the leaves (geometric error 0): b3dm with `RTC_CENTER`, nodes with translation and rotation, **`KHR_draco_mesh_compression`** (required), no textures (one colour per material). |
| Properties | Columnar batch table: `EGID`, `OBJEKTART`, `DACH_MAX`, `DACH_MIN`, `GELAENDEPUNKT`, `GESAMTHOEHE`, `HERKUNFT`, … `EGID` can be null. |
| Heights | Each building's top vertex, read as WGS84 ellipsoidal height, equals `DACH_MAX` (median −1 mm): the content carries **LN02 heights where 3D Tiles expects ellipsoidal ones**, as the ACT's tiles do (ADR 0042). Bases lie 3–6 m under `GELAENDEPUNKT`: walls run into the ground. |
| Licence | swisstopo OGD terms, as for the other swisstopo sources (ADR 0040). |

## Decisions

1. **Source `swisstopo.swissbuildings3d`** (`tiles3d`, role `buildings_3d`, `height_reference: orthometric`, `id_property: EGID`), pointing at the dated `sb3_0` tileset, so the path pins the release (2026-11-16).
2. **Draco:** the official-buildings decoder reads `KHR_draco_mesh_compression` primitives with **DracoPy 2.2.0** (conda-forge, Apache-2.0, AGPL-compatible; adds `draco` 1.5.9). A null `EGID` falls back to the tile and batch index.
3. **Colours:** swissBUILDINGS3D has no textures, so each building takes its roof colour from the orthophoto (the same `roof_evidence` as roofer buildings, with the style's fallback when too few pixels are usable) and its facade colour from the style's palette. Roof and wall triangles are coloured apart.
4. **The default (the human, dev PR 48, 2026-12-13):** profile `ch-zurich` puts swissBUILDINGS3D first. `ch-zurich-roofer` (Overture + roofer) is kept for comparison. Until the decision these were `ch-zurich-buildings3d` and `ch-zurich`.
5. **Later, opt-in (backlog):** procedural window textures on untextured official walls, off by default so the released dataset does not change.

## Results

Product `d1ba69b1611a91a3` (zurich-central, `switzerland@0.1.0`), all QA rows pass, validator 0 errors (first build `2e23cf0b7992741c`, before the colours, had the same geometry):

| Item | Overture + roofer (now `ch-zurich-roofer`) | swissBUILDINGS3D first (now `ch-zurich`) |
|---|---|---|
| Buildings from swissBUILDINGS3D | 0 | 4,985 |
| Overture footprints left out under them | 0 | 5,377 |
| Roofer LoD2.2 / LoD1 | (all) | 79 / 57 |
| LoD2.2 share (over 30 m²) | 94.9% (product `a806bfed6da0d0e5`) | 99.5% |
| Roof vs DSM, median | 0.062 m | roofer 0.093 m (`buildings.roof_dsm`, 0.5 m); official 0.237 m (`buildings.roof_dsm_official`, 1.0 m; ADR 0042 option A) |
| Official roofs with an orthophoto colour | – | 98.5% |

## Limitations

- swissBUILDINGS3D is untextured: walls get plain style colours, without the procedural window textures roofer buildings get at L3.
- The release is pinned by the URL path; a new swisstopo release means a new source entry.
