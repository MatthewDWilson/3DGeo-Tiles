# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plan §7 M12 test 3: the fixture build through the plugin's Celery task in eager
mode, on EDDIE's own Celery app, with the core in its own environment (subprocess).
Then the product is served through the plugin's routes and listed in the catalogue."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

CORE_ACTIVATE = Path("/opt/3dgeo-tiles/activate.sh")
SEED = Path(__file__).parent / "seed_fixture.py"

pytestmark = [
    pytest.mark.build,
    pytest.mark.skipif(not CORE_ACTIVATE.is_file(), reason="needs the plugin image's core"),
]


def seed(data: Path, registry: Path) -> dict[str, Any]:
    out = subprocess.run(
        [
            "bash",
            "-c",
            f'source {CORE_ACTIVATE} && python "$0" "$1" "$2"',
            str(SEED),
            str(data),
            str(registry),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_fixture_build_eager(
    data_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    flask_client: Any,
    tiles_version: str,
) -> None:
    import eddie.tasks
    from eddie_3dgeo_tiles import catalog, tasks

    registry = tmp_path / "registry"
    request = seed(data_dir, registry)
    monkeypatch.setenv("THREEDGEO_REGISTRY_DIR", str(registry))
    monkeypatch.setitem(eddie.tasks.app.conf, "task_always_eager", True)
    monkeypatch.setitem(eddie.tasks.app.conf, "task_store_eager_result", False)

    res = tasks.build.apply(args=[request])
    assert res.successful(), res.traceback
    result = res.result
    job = data_dir / "eddie-jobs" / res.id
    assert (job / "request.json").is_file() and (job / "build.log").is_file()
    assert result["qa_status"] == "pass", (job / "build.log").read_text()[-4000:]
    assert result["validator"]["errors"] == 0
    assert result["feature_counts"]["building"] > 0
    assert "product_dir" not in result
    pid = result["environment_id"]
    assert pid.startswith("kaiapoi-small.")

    path = result["tileset_url"].split("localhost:5000", 1)[1]
    ts = flask_client.get(path)
    assert ts.status_code == 200 and ts.get_json()["asset"]["version"] == tiles_version
    child = ts.get_json()["root"]["children"][0]["content"]["uri"]
    sub = flask_client.get(path.rsplit("/", 1)[0] + "/" + child)
    assert sub.status_code == 200
    layer = sub.get_json()
    uri = _first_content(layer["root"])
    glb = flask_client.get(path.rsplit("/", 1)[0] + "/" + child.rsplit("/", 1)[0] + "/" + uri)
    assert (
        glb.status_code == 200 and glb.mimetype == "model/gltf-binary" and glb.data[:4] == b"glTF"
    )
    # The job alias serves the same product.
    assert flask_client.get(f"/3dgeo-tiles/jobs/{res.id}/tileset.json").status_code == 200
    catalog.clear_cache()
    (group,) = catalog.catalog()
    assert [m["url"] for m in group["members"]] == [result["tileset_url"]]


def _first_content(node: dict[str, Any]) -> str:
    if "content" in node:
        return str(node["content"]["uri"])
    for child in node.get("children", []):
        return _first_content(child)
    raise AssertionError("no content")
