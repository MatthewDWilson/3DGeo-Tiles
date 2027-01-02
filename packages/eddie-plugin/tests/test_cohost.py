# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plan §7 M12 test 2: co-hosting with a second (mock) plugin that reuses the same
local names. EDDIE discovers plugins once per process, so each case runs in a fresh
interpreter with the mock plugin's directory on ``sys.path``."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

MOCK = Path(__file__).parent / "mockplugin"

PROBE = r"""
import json
from eddie.app import app, wps_service
import eddie.tasks
from eddie.geoserver.terria_catalogs import get_terria_catalog

rules = sorted(r.rule for r in app.url_map.iter_rules())
client = app.test_client()
caps = client.get("/wps?service=WPS&request=GetCapabilities").data.decode()
print(json.dumps({
    "plugins": sorted(eddie.tasks.eddie_plugins),
    "rules": rules,
    "tasks": sorted(t for t in eddie.tasks.app.tasks if not t.startswith("celery.")),
    "wps": sorted(p for p in wps_service.processes),
    "caps_has": [i for i in ("3dgeo_tiles.build", "mockplugin.build") if i in caps],
    "mock_route": client.get("/mock/products").get_json(),
    "plugin_route": client.get("/3dgeo-tiles/products").status_code,
    "catalog": [g["name"]
                for g in get_terria_catalog(eddie.tasks.eddie_plugins.values())["catalog"]],
}))
"""


def _probe(with_mock: bool) -> dict:
    env = dict(os.environ)
    if with_mock:
        env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(MOCK), env.get("PYTHONPATH")]))
    out = subprocess.run(
        [sys.executable, "-c", PROBE], env=env, capture_output=True, text=True, check=True
    )
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_cohosts_with_a_mock_plugin() -> None:
    d = _probe(with_mock=True)
    assert d["plugins"] == ["eddie_3dgeo_tiles", "eddie_mockplugin"]
    assert len(d["rules"]) == len(set(d["rules"]))
    assert "/mock/products" in d["rules"] and "/3dgeo-tiles/products" in d["rules"]
    assert {"eddie_3dgeo_tiles.build", "eddie_mockplugin.build"} <= set(d["tasks"])
    assert {"3dgeo_tiles.build", "mockplugin.build"} <= set(d["wps"])
    assert d["caps_has"] == ["3dgeo_tiles.build", "mockplugin.build"]
    assert d["mock_route"] == {"mock": True} and d["plugin_route"] == 200
    assert "Mock" in d["catalog"]


def test_alone_without_the_mock() -> None:
    d = _probe(with_mock=False)
    assert d["plugins"] == ["eddie_3dgeo_tiles"]
    assert d["wps"] == ["3dgeo_tiles.build"]
