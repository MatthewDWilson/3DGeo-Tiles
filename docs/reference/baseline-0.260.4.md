# The v1.0 baseline (V0)

Two builds of the frozen state, tag `v0.260.4`, made on 30 December 2026. They are the reference the v1.0 plan's later items are measured against: the defaults review and the `detailed` preset (V1), and the single rebuild before v1.0. Builds from later versions are compared with these numbers.

Both used the default style, the sites' own profiles and the development workstation's usual worker counts. The products themselves are kept outside the repository, in the data folder.

| | Kaiapoi (`kaiapoi-poc`) | Emmendingen (`emmendingen`) |
|---|---|---|
| What it tests | A LiDAR site | A site without LiDAR |
| Code | 0.260.4 | 0.260.4 (built as 0.260.5, which changed only documents) |
| Product ID | `539b43edcb79570a` | `09cd5bd61fa70a1e` |
| QA | pass | pass |
| Validator | 0 errors, 0 warnings | 0 errors |
| Product size | 144.2 MB (137.5 MiB) | 17.4 MB |
| Tiles (glTF files) | 505 | 93 |
| Features | 27,746 | 3,001 |
| Buildings | 4,642: 4,403 LoD2.2 from roofer, 238 LoD1, 1 LoD1.2 | 801, all procedural LoD1 |
| Building heights | all observed (roofer 4,404, LiDAR percentile 111, DSM 127) | all inferred |
| Trees | 16,760, and 342 canopy patches | 394, and 28 canopy patches |
| Build time (sum of stages) | 412 s | 96 s |
| Peak memory | 3.2 GB | 0.86 GB |

## Size by layer (MB of glTF)

| Layer | Kaiapoi | Emmendingen |
|---|---:|---:|
| Barriers | 45.2 | 6.2 |
| Terrain | 38.4 | 5.2 |
| Vegetation | 25.5 | 1.3 |
| Buildings | 20.9 | 2.2 |
| Transport | 5.8 | 1.0 |
| Water | 1.1 | 0.2 |

## Time by stage (s)

| Stage | Kaiapoi | Emmendingen |
|---|---:|---:|
| prepare | 70 | 2 |
| features | 1 | 1 |
| terrain | 140 | 33 |
| transport | 12 | 4 |
| water | 17 | 4 |
| context | 57 | 18 |
| buildings | 76 | 9 |
| vegetation | 16 | 5 |
| barriers | 22 | 20 |
| tiles | 1 | 0 |

Furniture, ground cover and the city model are off by default and took no time.

## Known changes since the baseline

Default products have changed since 0.260.4, so a later build differs from these numbers for known reasons. These include:
- roofer 1.1.0-beta.2 and its crane rule (0.276.0): buildings from LiDAR are rebuilt;
- the roof-area rounding fix (0.270.0);
- the route flags (0.262.0), which leave out abandoned and unbuilt roads.

The CHANGELOG lists every change.
