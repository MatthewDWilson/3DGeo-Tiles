# M12 evidence: the EDDIE v5 plugin (PR #17, ADR 0060)

All from the disposable EDDIE test stack on the development workstation (`v5-integration` `ac5fd0b` plus local commit `bd0366fe`), 17 December 2026, plugin 0.3.0.

| File | What |
|---|---|
| `live-test.json` | Test 4 (`scripts/eddie_plugin_tests.sh live`): 9/9 checks, the fixture build through EDDIE's `/wps` on the existing worker, serving, catalogue, failed build, worker restart, credentials scan, no duplicate Redis or PostGIS |
| `terria-product.png` | EDDIE's Terria frontend, 3D view, with the product added from EDDIE's catalogue (`3dgeo-tiles-kaiapoi-small.73b23d068846f2e8`) and zoomed with "Ideal zoom". Shows the terrain with the orthophoto, LOD2 buildings with roof and facade textures, trees and the road with markings, over the OpenStreetMap basemap |
| `terria-pick.png` | The same view after a click on the ground: Terria's Feature Information panel shows the feature's `EXT_structural_metadata` properties (`feature_id`, `feature_type`, `source_provider`, `source_record_id`, `reconstruction_method`, `synthetic_appearance`), and Terria highlights the picked terrain tile |
| `terria-summary.json` | `scripts/eddie_terria_screenshot.py`: 17 requests to the plugin's routes, 11 of them GLBs, all 2xx. The console errors are the Cesium ion terrain (no token on this instance, so Terria uses the ellipsoid) and OpenStreetMap tiles at zoom 20, which Terria requests without CORS |

The screenshots are palette-quantised (256 colours) to keep the repository small.
