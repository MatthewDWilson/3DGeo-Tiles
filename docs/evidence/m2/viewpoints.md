# M2 viewpoint candidates (plan §11 item 5)

**Status:** candidates for the human to confirm, change or replace at R2.

## Data used
- **Overture release `2026-11-18.0`** (the STAC `latest` on 2026-12-09), read anonymously from
  `s3://overturemaps-us-west-2/release/2026-11-18.0/` with DuckDB (`httpfs`, `spatial`), filtered on
  the `bbox` columns to the AOI plus about 300 m.
- Types and record counts in that box: `places/place` 413, `base/land_use` 401,
  `base/water` 54, `base/land` 344, `transportation/segment` 1,640.
- The extract is runtime data (`~/3dgeo-data/scratch/overture-viewpoints/`) and is not committed.
  Licence: ODbL-1.0, "© OpenStreetMap contributors, Overture Maps Foundation".

## Method
- **Residential / commercial / park:** `base/land_use` polygons clipped to the AOI, ranked by
  clipped area (NZTM). Commercial candidates were also ranked by the number of Overture places
  within 150 m. The target is the polygon's point on surface.
- **River:** `base/water` (`subtype = river`). The Kaiapoi River is present both as polygons and as a
  named centreline (3.2 km inside the AOI), and the Cam River / Ruataniwha joins it inside the AOI.
  **This settles plan §3's [verify] item: Overture `base/water` covers the Kaiapoi River in the AOI.**
- Names come from the polygon or, if it has none, the nearest named `transportation/segment`.
- `scripts/propose_viewpoints.py` turns each target into a camera pose: slant range 250–450 m,
  pitch −20° to −35°, heading chosen to look across the feature. Heights are ellipsoidal; target
  ground is taken as H = 5 m NZVD2016 (+12.17 m geoid), to be refined from the DEM in M5.

## Candidates

| id | type | target (lon, lat) | why | Overture id |
|---|---|---|---|---|
| `res-mansfield` | residential | 172.64901, −43.38915 | Largest residential polygon (12.8 ha), Mansfield Drive | `95fe1dd9-…` |
| `res-forrest` | residential | 172.66411, −43.37389 | Residential north of the river (6.9 ha), Forrest Lane | `94d53784-…` |
| `com-williams` | commercial | 172.65645, −43.38331 | Williams Street town centre: 74 places within 150 m, the densest in the AOI. Lower, more street-like view (pitch −20°, 250 m) | `894a2262-…` |
| `com-hakarau` | commercial | 172.64863, −43.37633 | Largest retail polygon (7.5 ha), Hakarau Road | `a7f621a5-…` |
| `river-raven-quay` | river | 172.65636, −43.38163 | Kaiapoi River at Raven Quay (town centre), looking downstream | `103fdfc4-…` |
| `river-cam` | river | 172.65285, −43.37752 | Cam River / Ruataniwha confluence, near Smith Street | `6e47e9ec-…` |
| `park-norman-kirk` | park | 172.66500, −43.38387 | Norman Kirk Park, the largest park in the AOI (11.9 ha) | `6112bbdd-…` |
| `park-domain` | park | 172.65851, −43.37417 | Kaiapoi Domain (5.6 ha), beside Kaiapoi Park | `efb22cb8-…` |

There is also an `overview` from the south, covering the whole AOI. The full ids and the camera poses
are in `viewer/viewpoints.json`.

Alternatives considered: Kaiapoi Park (7.5 ha), Murphy Park, Trousselot Park, and the Blue Skies
Centre (commercial, south).
