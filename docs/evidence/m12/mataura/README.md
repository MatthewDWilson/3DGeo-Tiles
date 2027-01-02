# R5 check: a user-supplied AOI at Mataura (#21, PR #31)

A 5 km × 5 km AOI centred on Mataura, Southland (−46.1927, 168.8643), built on demand through EDDIE, 17 December 2026.

| File | What |
|---|---|
| `aoi.geojson` | The AOI as submitted: a 5 km square in NZTM (centre 1280886 E, 4876219 N), densified, in CRS84; 24.96 km² geodesic |
| `run.json` | `scripts/eddie_user_aoi.py`: the first run (943 s; QA pass, validator 0 errors; feature counts; stage times), the second run of the same request (40 s, lock reused, all stages cached), cache sizes, the catalogue item. `first_attempt` is the earlier run that failed on Overture's CA bundle, fixed in this PR |
| `terria-product.png` | EDDIE's Terria, "Ideal zoom" on the product: the town on both banks of the Mataura River, SH1 and the railway, farmland |
| `terria-closeup.png` | Wheel-zoomed to the middle: the industrial site by the river, houses with LoD2 roofs, trees, roads |
| `terria-pick.png` | Feature Information for an industrial building (Overture ID, height 10.98 m from roofer). At that distance it is the L1 tile's LoD1.2 block |
| `terria-summary.json` | 401 plugin requests, 394 of them GLBs, all 2xx. Console: Cesium ion terrain 401 (no token on this instance) |

Screenshots are palette-quantised (256 colours) to keep the repository small.
