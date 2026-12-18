# ADR 0067: Sentinel-2 water evidence for the wet-or-dry decision

- **Status:** accepted (the agent's design; the human asked for it on PR #33 and on the hub). No output-contract change: the companion fields and their values are as in ADR 0066; `reconstruction_params` and the water QA gain Sentinel-2 evidence.
- **Date:** 19 December 2026.

## Context
ADR 0066 decides wet or dry from NIR aerial imagery (NAIP) and LiDAR. On #29 the human asked for Sentinel-2 colour where neither exists. On PR #33 they added: "build the Sentinel 2 pipeline and test it against these sites where we have aerial imagery/LiDAR, so we can better judge the impact of lower resolution data."

## Spike (2026-12-19)
Sentinel-2 L2A for 2023, with at most 30% cloud and one granule covering the whole AOI. Per scene, a pixel is clear where the scene classification (SCL) is 2, 4, 5, 6, 7 or 11. It is water where it is clear and the NDWI (B03, B08) is above 0. The water frequency is the share of a pixel's clear scenes that show water. For each feature, the evidence is the highest frequency among the 10 m pixels it touches.

**Access.** Earth Search (Element 84) serves the COGs on AWS without keys or signing. The Planetary Computer refuses unsigned reads (HTTP 409).

**Clear dates:**

| Site | Clear dates |
|---|---|
| Tucson | 53 |
| Catalina Foothills | 54 |
| Kaiapoi | 17–19 |
| Christchurch | 9–14 |

**Against the NAIP and LiDAR decisions (ADR 0066):**

| | Pools wet (NAIP) | Pools with S2 frequency ≥ 0.15 | Dry channels (NAIP+LiDAR) with S2 frequency < 0.15 |
|---|---|---|---|
| Tucson | 26 | 16 | 54 of 57 |
| Catalina Foothills | 27 | 11 | 78 of 78 |

**At two NZ sites, where every mapped feature holds water:**

| | Features | S2 sees water (≥ 0.15) |
|---|---|---|
| Kaiapoi | 30 | 8 (the main river reaches) |
| Christchurch | 303 | 10 |
| ...of which drains | 22 | 0 |
| ...of which streams | 89 | 2 |
| ...the Avon River polygon (7.2 ha, 200 whole pixels) | 1 | 0 |
| ...ponds in Hagley Park | 13 | 1 |

The modified NDWI (green and SWIR, B11) did no better on these.

**What this shows:**
- At 10 m, Sentinel-2 can **confirm** water: rivers, lakes and about half of the pools, the larger ones.
- It cannot **rule water out**. Many wet features show no water in any clear scene: narrow drains, shaded urban streams, weedy ponds, and even the Avon. A pool of 70 m² is under one pixel.
- The good desert agreement for channels comes from the base rate (most desert channels are dry), not from the data.

## Decisions
1. **Source:** `copernicus.sentinel2_l2a_2023`.
   - **Adapter:** a new `stac_series` adapter (`sources/stac_series.py`) and the role `satellite_series`. It locks one scene per date (lowest cloud, then ID) whose granule contains the AOI plus halo, and the green, NIR and SCL assets of each. It fails below `min_scenes` (10).
   - **Record-only:** there are no published checksums, so the lock pins item IDs and URLs.
   - **Licence:** the Copernicus Sentinel data legal notice (free, full and open, with attribution: "Contains modified Copernicus Sentinel data (2023)"). It is data, not a dependency.
   - **Profiles:** optional, and opted into by the two US profiles, for the comparison.
2. **Water frequency:** computed in the water stage, not in prepare (`water/satellite.py`), so that no other site's prepare fingerprint changes. There is one resumable step per scene, reading AOI windows onto a 10 m grid in the region CRS.
3. **Rule** (`water/dryness.py`; thresholds in `water.dry`). It applies only where there is no imagery evidence:
   - **Wet** if the frequency is ≥ `s2_wet_freq` (0.15), unless the LiDAR says dry. A 10 m pixel at the edge of a wash can hold part of a pool.
   - **Dry** only if the frequency is ≤ `s2_dry_freq` (0.05) **and** the source tags the feature intermittent, and the returns are not sparse. This is the analogue of ADR 0066 rule 4. "No water seen" alone is never dry.
   - **Otherwise:** the ADR 0066 rules.

   Where NAIP exists it still decides, so the US products keep their states unless the LiDAR-only rules change.
4. **Comparison, built in.** Where Sentinel-2 is locked, each decision in `water_qa.json` also records:
   - `s2_only`: what Sentinel-2 alone would decide;
   - `s2_lidar`: what Sentinel-2 with the LiDAR would decide.

   `sentinel2_check` tabulates agreement with the build's decisions. This is the test the human asked for, repeatable on any site that has NAIP.
5. **Attribution:** the water layer now credits the imagery (which ADR 0066's dry beds already use) and the satellite series.

## Results (19 December 2026)
Builds: 59 locked scenes per AOI. Water stage: 66 s at Tucson. Both builds pass QA, with 0 validator errors and 0 warnings. Every feature had Sentinel-2 evidence.

The build's own decisions (NAIP and LiDAR, ADR 0066) are the reference. The table shows what Sentinel-2 would decide without NAIP:

| | Features | S2 only: agree | S2 + LiDAR: agree | Wet called dry | Dry called wet |
|---|---|---|---|---|---|
| Tucson | 96 | 81 (84%) | 85 (89%) | 0 | 15 (S2 only), 11 (S2 + LiDAR) |
| Catalina Foothills | 107 | 98 (92%) | 99 (93%) | 1 | 8, 7 |

- **Errors fall almost all on the safe side.** A dry channel stays wet when the map does not tag it intermittent, or when a 10 m pixel catches a nearby pool.
- **The one wet feature called dry** (Catalina) is a small intermittent stream. There, NAIP was ambiguous (NDWI water share between 0.1 and 0.3), so the build kept the default.
- **Pools stay wet** because of the default, not because Sentinel-2 sees them. It sees water in about half of them.
- **Product changes:** one Tucson feature, too small for the NAIP evidence (fewer than 20 pixels), changes from wet (default) to dry (`sentinel2+intermittent`). Tucson now has 67 dry beds and 29 wet features. Catalina's states are unchanged.
- **Without NAIP or LiDAR:** at a site like Tucson, Sentinel-2 would get about 85–90% of the features right. The errors would be dry washes shown as water, not pools shown dry.

## Consequences
- **Where there is no NIR imagery or LiDAR,** Sentinel-2 can keep a river or pond wet, and can dry a channel only where the map already says intermittent. Narrow features remain the map's call.
- **Bed colour:** Sentinel-2 colour for dry beds where there is no ortho is not done here. At 10 m it would be a wash of the surroundings.
- **Other sites:** water algorithm version 10 changes every site's product ID. Without a locked series the decisions are unchanged.
