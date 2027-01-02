# eddie-3dgeo-tiles

EDDIE v5 plugin for 3DGeo-Tiles (plan §7 M12, ADR 0060). It lets an EDDIE instance build OGC 3D Tiles 1.1 products (terrain, LOD2 buildings, transport, water and vegetation, with feature metadata) on its own Celery worker, serves them, and lists them in the Terria catalogue.

Licence: AGPL-3.0-or-later.

## What it adds to EDDIE

| Contribution | What |
|---|---|
| Entry point | `[project.entry-points."eddie.plugins"] three_dgeo_tiles = "eddie_3dgeo_tiles"` |
| `tasks` | Celery task `eddie_3dgeo_tiles.build(request)` on EDDIE's app; runs the core as a subprocess in its own environment |
| `blueprint` | Routes under `/3dgeo-tiles` (behind an ingress: `/api/3dgeo-tiles`) |
| `processes` | WPS process `3dgeo_tiles.build` on EDDIE's single `/wps` |
| `catalog` | A Terria group "3D Tiles (3DGeo-Tiles)" with one `3d-tiles` item per published product |
| `config` | `EnvVariable(eddie.config.EnvVariable)` with the settings below |

No Redis, PostGIS, `/wps`, Celery configuration or `worker_ready` hooks of its own.

### Routes

| Route | |
|---|---|
| `GET /3dgeo-tiles/products` | Published products (the latest per AOI) |
| `GET /3dgeo-tiles/products/<id>` | Manifest and URLs (`<id>` is `<aoi_id>.<fp16>`) |
| `GET /3dgeo-tiles/products/<id>/<path>` | Product files, with explicit MIME types, ETag and Range |
| `POST /3dgeo-tiles/jobs` | Queue a build request (JSON as for the standalone API: `aoi`, `aoi_id`, `profile`, `style`, `options`, `accept_licences`); 202 with the job ID. A build that needs a restricted licence not listed in `accept_licences` fails with "licence not accepted: ..." (ADR 0105) |
| `GET /3dgeo-tiles/jobs/<job_id>` | State (`PENDING`, `PROGRESS` with the stage, `SUCCESS`, `FAILURE`) and result |
| `POST /3dgeo-tiles/jobs/<job_id>/cancel` | Stop before the next stage |
| `GET /3dgeo-tiles/jobs/<job_id>/<path>` | The files of the product the job published (the WPS tileset output) |

### WPS

`3dgeo_tiles.build`: inputs `aoi` (GeoJSON, CRS84), `aoi_id` (slug), `profile` (registered source profile, default `nz-poc`), `style` (registered style, default `default`), and `accept_licences` (optional, up to 16; a restricted licence ID such as `CC-BY-NC-4.0` accepted for this product, repeated for several). It returns at once with `job_id` and, by reference, the job status URL and the tileset URL (served once the job has succeeded).

## Settings

| Variable | Default | |
|---|---|---|
| `THREEDGEO_DATA_DIR` | `/stored_data/3dgeo-tiles` | Products, jobs, source cache (shared by backend and worker) |
| `THREEDGEO_CLI` | `/opt/3dgeo-tiles/bin/3dgeo-tiles` | The core's command in its own environment |
| `THREEDGEO_PUBLIC_URL` | (derived) | The backend's URL as browsers see it; else `EDDIE_PUBLIC_URL` + `/api`, else `BACKEND_HOST:BACKEND_PORT`, else `http://localhost:5000` |
| `THREEDGEO_DEFAULT_PROFILE` | `nz-poc` | Source profile when a request names none |
| `THREEDGEO_BUILD_WORKERS` | (core default) | Parallel workers inside one build |
| `THREEDGEO_BUILD_TIMEOUT` | `14400` | Seconds before a build is stopped |
| `THREEDGEO_CATALOG_TTL` | `30` | Seconds the catalogue group is cached |
| `THREEDGEO_REGISTRY_DIR` | (the core's checkout) | Registered profiles and styles (tests only) |

Builds run one at a time per data directory. The subprocess gets only `PATH`, locale, `TMPDIR`, `THREEDGEO_*` and `LINZ_*` from the worker's environment, and `HOME=<data>/home`.

## Install (Docker compose overlay)

The core needs its own GDAL/PDAL/PROJ stack (`pixi.lock`), so it is not installed into EDDIE's `/venv`; the image overlay builds both (ADR 0060). From the 3DGeo-Tiles checkout, with the EDDIE images already built (`docker compose build` in the EDDIE checkout):

```bash
export THREEDGEO_REPO="$PWD"          # absolute path of this repository
docker compose -f ~/src/eddie/docker-compose.yml -f "$THREEDGEO_REPO/docker/compose.eddie.yml" \
  --project-directory ~/src/eddie up -d --build backend celery_worker
```

Leaving the overlay out runs EDDIE without the plugin.

## Tests

Inside the plugin image (heavy; on the development workstation run them under `3dgeo-heavy`):

```bash
scripts/eddie_plugin_tests.sh build             # the plugin images
scripts/eddie_plugin_tests.sh unit              # tests 1-3 (EDDIE as in the image)
scripts/eddie_plugin_tests.sh unit v5.0.0-rc1   # test 1-3 against another EDDIE ref
scripts/eddie_plugin_tests.sh absent            # EDDIE with the plugin absent
scripts/eddie_plugin_tests.sh live              # test 4 on the running stack
```

**Restricted licences (ADR 0105).** When a product was built under an accepted restricted licence, the job result carries the core's `output_licence` (`restricted`, `licences`, `reasons`, `sources`, `notice`), and the product's Terria catalogue item shows the notice in its description and a **Licence** entry above **Attribution**. Products without one are listed as before.
