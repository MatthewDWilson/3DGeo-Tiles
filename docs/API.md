# Standalone API (M11, ADR 0050)

## Run
```bash
export THREEDGEO_API_TOKEN=...   # required; keep it out of shell history and logs
pixi run 3dgeo-tiles api --port 8000 [--workers 8]
```
The API binds to 127.0.0.1. Every endpoint except `GET /api/v1/health` needs `Authorization: Bearer <token>`.

## Submit a build
```bash
curl -s -H "Authorization: Bearer $THREEDGEO_API_TOKEN" -H "Content-Type: application/json" \
  -d '{"aoi": <CRS84 GeoJSON polygon>, "aoi_id": "my-site", "profile": "nz-christchurch",
       "style": "default", "options": {"mid_canopy": true}}' \
  http://127.0.0.1:8000/api/v1/environments
```
The reply (202) has `job_id` and `status_url`. Poll `GET /api/v1/jobs/<job_id>` until `status` is `succeeded`, `failed` or `cancelled`; on success, `result` has `environment_id`, `tileset_url`, the QA status, validator counts, feature counts and attribution. `POST /api/v1/jobs/<job_id>/cancel` stops a job before its next stage.

- **Profiles and styles** are registered IDs: `GET /api/v1/sources[?bbox=minlon,minlat,maxlon,maxlat]` and `GET /api/v1/styles` list them.
  - With `bbox`, you get every profile whose map projection covers the box. Any box in New Zealand gives all the New Zealand profiles. It doesn't mean that the profile's data covers your area; `3dgeo-tiles sources check` tells you that.
  - `auto` and `auto-naturalearth` are accepted as styles too, though the list leaves them out.
- **`aoi_id`:** lower-case letters, digits and `-`, up to 63 characters. Unlike the command line, it doesn't accept `_`.
- **`accept_licences`** (optional): a list of restricted licences that you accept for this product, such as `["CC-BY-NC-4.0"]`. A build that needs one you didn't list fails (ADR 0105). See the [interim advice](licences.md#adding-your-own-data) before you accept one.
- **Options:** `gpkg`, `validate_tiles`, `mid_canopy`, `unobserved_mode`, `conflict_mode` (`drop`, `flag` or `procedural`).
- **Not available through the API:** the season slider, `--detail`, `--vehicles` and the city model. Use the command line. The style `detailed` works in a request ([detail.md](detail.md)), if the server has the tree models: run `3dgeo-tiles fetch-library` there once.
- **Limits:** AOI 25 km², request body 1 MB.
- **Your own profiles and styles:** set `THREEDGEO_REGISTRY_DIR` to a folder that has `config/sources/profiles/` and `styles/`. It replaces the repository's own, so copy in any that you still need.

## Serving products
`GET /api/v1/environments/<environment_id>` describes a product: its manifest, QA status, feature counts and credits.

`GET /api/v1/environments/<environment_id>/tileset.json` (and every file under it) serves the product with HTTP Range support, behind the same token. For a viewer that cannot send the header, or for production, serve `$THREEDGEO_DATA_DIR/products` with a static server instead, for example nginx:

```nginx
location /tiles/ {
    alias /srv/3dgeo-data/products/;   # <aoi_id>/<product>/tileset.json
    add_header Access-Control-Allow-Origin *;
    types { application/json json; model/gltf-binary glb; }
}
```
nginx answers Range requests for static files by default.
