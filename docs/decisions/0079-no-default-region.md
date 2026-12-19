# ADR 0079: No default region; `--aoi-id` in the CLI; a guide to adding a location

- **Status:** accepted. The owner asked for the "quick win" of the generalisation review on 19 December 2026: "NZ should not be a silent default, so the guide will be useful".

## Context
The generalisation review (open3d-geo, 19 December 2026) found these New Zealand defaults:
- **In the code:**
  - `crs.DEFAULT_REGION = "nz"`;
  - the profile model's default `region: "nz"`;
  - the registry left `region` out of NZ locks;
  - `fetch-geoid` downloaded the NZ grid unless told otherwise.

  A profile that forgot `region:` was silently built in NZTM2000 with NZ heights.
- **In the CLI:** `acquire` and `build` defaulted to the Kaiapoi AOI and the `nz-poc` profile.
- **In `config/pipeline.yml`:** `aoi_id: kaiapoi-poc` was the fallback AOI name.
- **The AOI name** came only from the profile. Two AOIs built with one profile shared `work/<aoi_id>` and `build/<aoi_id>/latest.json`, so the second replaced the first's "latest".
- **No guide** explained how to build for a new place. The knowledge was spread across ADRs 0039, 0042 and 0065.

## Decisions
1. **The region is required.**
   - **Profiles:** a source profile without `region:` is refused, with a message naming the known regions. The five NZ profiles now say `region: nz`.
   - **No default:** `crs.region()` raises `RegionNotSetError` when no region has been set. Only these set one:
     - the profile (`acquire`, `sources`);
     - the lock (`build`, `analyze-context`, `style-calibrate`);
     - the product's lock (`qa`);
     - the synthetic `skeleton` command, which is NZ by design.
2. **Locks:** `resolve` now writes `region` for every region, NZ included. Locks written before 0.16.0 leave it out for NZ. `build_context` reads those as `nz` and logs a warning, so existing locks and products still build. That is the one remaining implicit NZ (`crs.LEGACY_LOCK_REGION`), and it covers only files that predate this ADR.
3. **`fetch-geoid --region` is required.** When no region is set, `doctor` checks every region whose grid has been fetched. It fails, with the command to run, when none has.
4. **The CLI no longer assumes the POC.**
   - `--aoi` and `--profile` are required on `acquire` and `sources check|resolve|add`.
   - `--aoi` is required on `build`, `analyze-context` and `style-calibrate`.
   - `build --request` (the EDDIE plugin's worker) is unchanged: the request carries the AOI, its ID and the profile.
   - `aoi_id` is gone from `config/pipeline.yml`. A build needs `--lock`, `--aoi-id` or `--profile` to find its lock.
5. **`--aoi-id`** on `acquire`, `sources check|resolve`, `build`, `analyze-context` and `style-calibrate` replaces the profile's `aoi_id`. It names the work folder, the lock and the product folder. It must be a lower-case slug, as in the service API. `build` refuses an `--aoi-id` that differs from the lock's.
6. **`docs/ADD-A-LOCATION.md`** covers cases A to D of the review:
   - A: inside an existing profile;
   - B: a new area in a supported region;
   - C: a new country with open LiDAR;
   - D: no LiDAR, which is not supported until plan M14.

   The README points to it and no longer presents NZ as the default.

## Consequences
- **Outputs:** no geometry or tile changes, and no stage fingerprint changes. Fingerprints use the lock's entries, not its `region` field, and every shipped NZ profile still resolves to `nz`. A new NZ lock, and the `source_lock.json` copied into a product built from it, now has `"region": "nz"`, a one-line difference from an old one.
- **Breaking for scripts:**
  - a script that ran `acquire` or `build` without `--aoi` and `--profile` now gets a usage error;
  - `pixi run fetch-geoid` without `--region` also fails.

  CI, the EDDIE image (`docker/eddie-plugin.Dockerfile`), the README and `docs/CITYMODEL.md` are updated; the pixi `build-poc` task already passed both.
- **Tests:** the test session sets `THREEDGEO_REGION=nz` in `packages/core/tests/conftest.py`, because the fixtures are in Kaiapoi. Tests of other regions set their own.
- **Not done here** (later steps of the review):
  - discovery adapters, so that a profile can ask for "the newest LINZ survey covering the AOI";
  - choosing the region from the AOI automatically;
  - layered style profiles.
