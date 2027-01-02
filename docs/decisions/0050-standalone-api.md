# ADR 0050: The standalone service API (M11)

- **Status:** accepted (plan §7 M11; the human approved M11 on dev issue 62, 2026-12-14).

## Decisions
1. **One entry point:** `three_dgeo_tiles.jobs.run_build(request, job_dir, check=...)` returns a `BuildResult`; the API and the EDDIE plugin (M12) both call it. `Pipeline.run` gains `before_stage`, which the job uses for progress and cancellation.
2. **Requests** (`BuildRequest`, pydantic, extra fields refused):
   - the AOI inline as CRS84 GeoJSON, with an `aoi_id` slug;
   - the source profile and style by **registered ID** (files under `config/sources/profiles/` and `styles/`, or `$THREEDGEO_REGISTRY_DIR`), never a path;
   - `options`: a fixed list of pipeline settings: `gpkg`, `validate_tiles`, `mid_canopy` (ADR 0049), `unobserved_mode`, `conflict_mode`. The human asked for a flexible API with options (dev issue 50); building sources and parcels are chosen by profile.
   - Limits: AOI area 25 km² (geodesic) by default; bodies over 1 MB get 413.
3. **Sources:** a job reuses the AOI's lock when it was made for the same AOI (sha256 of the job's canonical AOI file) and profile, and every asset is cached with its checksum; otherwise it resolves and acquires (network).
4. **Jobs:** one at a time in a spawn-context `ProcessPoolExecutor(max_workers=1)`. State is on disk (`$THREEDGEO_DATA_DIR/jobs/<job_id>/`: `request.json`, `status.json`, `result.json`, `cancel`), written atomically. Cancel sets the flag (a queued job is cancelled at once; a running one stops before its next stage). On start-up, jobs left queued or running are marked failed ("interrupted by a restart").
5. **Security:** binds to 127.0.0.1 (`3dgeo-tiles api`); every endpoint except `health` needs `Authorization: Bearer $THREEDGEO_API_TOKEN` (constant-time compare); without a token the app does not start. Responses carry no server paths.
6. **Endpoints** (design §13.1): `POST /environments`, `GET /jobs/{id}`, `POST /jobs/{id}/cancel`, `GET /environments/{id}`, `GET /environments/{id}/{path}` (products with Range support), `GET /sources?bbox=` (registered profiles whose region covers the box; source coverage is resolved by a job), `GET /styles`, `GET /health`. `GET /features/{id}` (optional) is not implemented: the companion GeoParquet is served with each product. Environment IDs are `<aoi_id>.<product>`.
7. **Products** are published to `$THREEDGEO_DATA_DIR/products/<aoi_id>/<product>/`. The API serves them for development; production puts a static server in front (`docs/API.md`).
8. **Dependencies:** FastAPI 0.168 (MIT), Starlette 1.10 (BSD-3), uvicorn 0.56 (BSD-3), pinned in `pixi.lock`.

## Tests
`tests/unit/test_api.py` (auth failures, validation, submit, status, cancel, body limit, ranged assets, path traversal, styles, sources, cancellation between steps) and `tests/integration/test_api_fixture.py` (the fixture build through the API with a real process pool: QA pass, validator 0 errors, tileset served).
