#!/usr/bin/env bash
# SPDX-License-Identifier: AGPL-3.0-or-later
# EDDIE plugin tests (plan §7 M12, ADR 0053). Heavy: run under 3dgeo-heavy.
#
#   scripts/eddie_plugin_tests.sh build                # build the plugin images (overlay)
#   scripts/eddie_plugin_tests.sh unit [EDDIE_REF]     # tests 1-3 inside the plugin image
#   scripts/eddie_plugin_tests.sh absent               # EDDIE without the plugin (plain image)
#   scripts/eddie_plugin_tests.sh live                 # test 4 against the running stack
#
# The plugin is reinstalled from the working tree first, so the tests need no image
# rebuild for plugin changes (the core environment comes from the image).
# EDDIE_REF (optional): reinstall EDDIE in a throwaway container from that commit or
# tag of GeospatialResearch/Digital-Twins before the tests (e.g. v5.0.0-rc1). Without
# it the image's EDDIE is tested (the pinned commit, ac5fd0b).
#
# EDDIE_DIR (default ~/src/eddie) is the EDDIE checkout whose compose project runs.
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
eddie_dir="${EDDIE_DIR:-$HOME/src/eddie}"
tests="${repo}/packages/eddie-plugin/tests"
image="eddie-backend-3dgeo-tiles:latest"
compose=(docker compose -f "${eddie_dir}/docker-compose.yml" -f "${repo}/docker/compose.eddie.yml"
         --project-directory "${eddie_dir}")
export THREEDGEO_REPO="${repo}"

case "${1:-}" in
  build)
    "${compose[@]}" build backend celery_worker
    ;;
  unit)
    ref="${2:-}"
    reinstall=""
    if [[ -n "${ref}" ]]; then
      # pip needs no git: the GitHub archive of the ref. setuptools-scm is told a
      # version naming the ref (the image sets one for its own build).
      reinstall="/venv/bin/python -m pip install -q --no-deps --no-cache-dir --force-reinstall \
        https://github.com/GeospatialResearch/Digital-Twins/archive/${ref}.tar.gz && "
    fi
    docker run --rm --user root -w /app --entrypoint bash \
      -e SETUPTOOLS_SCM_PRETEND_VERSION_FOR_EDDIE="${ref:+0+ref.${ref//[^a-zA-Z0-9]/.}}" \
      -e PYTHONDONTWRITEBYTECODE=1 \
      -v "${tests}:/plugin-tests:ro" \
      -v "${repo}/packages/eddie-plugin:/plugin-src:ro" \
      "${image}" -c "${reinstall} \
        cp -r /plugin-src /tmp/plugin-src && \
        /venv/bin/python -m pip install -q --no-deps --no-cache-dir --force-reinstall /tmp/plugin-src && \
        /venv/bin/python -c 'import eddie, importlib.util as u; print(\"EDDIE\", eddie.__version__, \"(eddie.package_files present:\", u.find_spec(\"eddie.package_files\") is not None, \")\")' && \
        setpriv --reuid=nonroot --regid=nonroot --init-groups \
        /venv/bin/python -m pytest /plugin-tests -p no:cacheprovider -q -rA ${PYTEST_ARGS:-}"
    ;;
  absent)
    # Design §15.4: EDDIE works with the plugin absent (the plain image).
    docker run --rm -w /app --entrypoint /venv/bin/python \
      -e DATA_DIR_GEOSERVER=/tmp -e POSTGRES_PASSWORD=placeholder-not-a-secret \
      -e EDDIE_AUTOSERVE_CATALOG=false eddie-backend:latest -c '
from eddie.app import app, wps_service
import eddie.tasks
c = app.test_client()
assert not [p for p in eddie.tasks.eddie_plugins if p == "eddie_3dgeo_tiles"]
assert c.get("/").status_code == 200
assert c.get("/wps?service=WPS&request=GetCapabilities").status_code == 200
assert c.get("/terria-catalog.json").get_json() == {"catalog": []}
assert not [r.rule for r in app.url_map.iter_rules() if r.rule.startswith("/3dgeo-tiles")]
print("EDDIE without the plugin: OK; plugins:", sorted(eddie.tasks.eddie_plugins),
      "; WPS processes:", sorted(wps_service.processes))'
    ;;
  live)
    cd "${repo}" && exec pixi run python scripts/eddie_live_test.py
    ;;
  *)
    sed -n '3,14p' "${BASH_SOURCE[0]}"
    exit 2
    ;;
esac
