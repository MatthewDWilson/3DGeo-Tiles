#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# Import a product's city model into a throw-away 3DCityDB 5 and export it again
# (ADR 0054, Phase 2 plan A3). Opt-in: needs Docker; not part of the pipeline or CI.
#
#   scripts/citydb_roundtrip.sh <product dir> [out dir]
#
# Starts 3dcitydb-pg (PostgreSQL 17, PostGIS 3.4, 3DCityDB 5.1.4) on 127.0.0.1:5439
# (EDDIE uses 5431) with the product's CRS, imports every citymodel/*/*.city.json with
# citydb-tool 1.4.1, exports one CityJSON file, prints the object counts both ways,
# and removes the container. The database password is random and never written down.
set -euo pipefail
product="$(cd "$1" && pwd)"
out="${2:-${THREEDGEO_DATA_DIR:-$HOME/3dgeo-data}/citydb-roundtrip/$(basename "${product}")}"
mkdir -p "${out}" && out="$(cd "${out}" && pwd)"
PG_IMAGE="3dcitydb/3dcitydb-pg:17-3.4-5.1.4"
TOOL_IMAGE="3dcitydb/citydb-tool:1.4.1"
PORT="${CITYDB_PORT:-5439}"
name="citydb-roundtrip-$$"
net="citydb-roundtrip-$$"
read -r srid vepsg < <(python3 -I -c "import json,sys; a=json.load(open(sys.argv[1]))['anchor']; print(a['projected_crs'].split(':')[1], a['vertical_crs'].split(':')[1])" "${product}/manifest.json")
pw="$(python3 -I -c 'import secrets; print(secrets.token_hex(16))')"
cleanup() { docker rm -fv "${name}" >/dev/null 2>&1 || true; docker network rm "${net}" >/dev/null 2>&1 || true; }
trap cleanup EXIT
docker network create "${net}" >/dev/null
docker run -d --name "${name}" --network "${net}" -p "127.0.0.1:${PORT}:5432" \
  -e POSTGRES_PASSWORD="${pw}" -e SRID="${srid}" -e HEIGHT_EPSG="${vepsg}" "${PG_IMAGE}" >/dev/null
for _ in $(seq 1 100); do
  if docker logs "${name}" 2>&1 | grep -q "PostgreSQL init process complete" \
     && docker exec "${name}" pg_isready -q -U postgres; then break; fi
  sleep 3
done
files=()
while IFS= read -r f; do files+=("/data/${f}"); done < <(cd "${product}" && ls citymodel/*/*.city.json)
tool() { docker run --rm --network "${net}" -v "${product}:/data:ro" -v "${out}:/out" \
  -e CITYDB_PASSWORD="${pw}" "${TOOL_IMAGE}" "$@"; }
t0=$(date +%s)
tool import cityjson -H "${name}" -d postgres -u postgres "${files[@]}" > "${out}/import.log" 2>&1
t1=$(date +%s)
tool export cityjson -H "${name}" -d postgres -u postgres -o /out/roundtrip.city.json > "${out}/export.log" 2>&1
t2=$(date +%s)
echo "files imported: ${#files[@]} (SRID ${srid}, height EPSG ${vepsg})"
echo "import: $((t1 - t0)) s; export: $((t2 - t1)) s"
grep -E "INFO\] [a-z]+:[A-Za-z]+: [0-9]+" "${out}/import.log" | sed 's/^.*INFO\] /imported /'
grep -E "INFO\] [a-z]+:[A-Za-z]+: [0-9]+" "${out}/export.log" | sed 's/^.*INFO\] /exported /'
grep -q "citydb successfully completed" "${out}/import.log"
grep -q "citydb successfully completed" "${out}/export.log"
echo "round trip ok: ${out}/roundtrip.city.json"
