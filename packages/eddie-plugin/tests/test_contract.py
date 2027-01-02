# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plan §7 M12 test 1: against EDDIE at the pinned commit, discovery finds the plugin,
the WPS process is ``3dgeo_tiles.build``, the routes are under ``/3dgeo-tiles`` and the
Celery task is registered."""

from __future__ import annotations

from importlib.metadata import entry_points
from typing import Any
from xml.etree import ElementTree

WPS_NS = {"wps": "http://www.opengis.net/wps/1.0.0", "ows": "http://www.opengis.net/ows/1.1"}


def test_one_entry_point_naming_the_top_level_module() -> None:
    eps = [ep for ep in entry_points(group="eddie.plugins") if ep.module == "eddie_3dgeo_tiles"]
    assert len(eps) == 1
    assert eps[0].name == "three_dgeo_tiles" and eps[0].value == "eddie_3dgeo_tiles"


def test_discovery_finds_the_plugin() -> None:
    from eddie.discover_plugins import discover_plugins

    assert "eddie_3dgeo_tiles" in discover_plugins()


def test_task_registered_on_eddie_celery_app() -> None:
    import eddie.tasks

    assert "eddie_3dgeo_tiles.build" in eddie.tasks.app.tasks
    assert "eddie_3dgeo_tiles" in eddie.tasks.eddie_plugins


def test_routes_under_the_prefix() -> None:
    from eddie.app import app

    rules = {
        r.rule for r in app.url_map.iter_rules() if r.endpoint.startswith("eddie_3dgeo_tiles.")
    }
    assert rules == {
        "/3dgeo-tiles/products",
        "/3dgeo-tiles/products/<product_id>",
        "/3dgeo-tiles/products/<product_id>/<path:path>",
        "/3dgeo-tiles/jobs",
        "/3dgeo-tiles/jobs/<job_id>",
        "/3dgeo-tiles/jobs/<job_id>/cancel",
        "/3dgeo-tiles/jobs/<job_id>/<path:path>",
    }


def test_wps_process_namespaced(flask_client: Any) -> None:
    r = flask_client.get("/wps?service=WPS&request=GetCapabilities")
    assert r.status_code == 200
    root = ElementTree.fromstring(r.data)
    ids = [e.text for e in root.iterfind(".//wps:Process/ows:Identifier", WPS_NS)]
    assert "3dgeo_tiles.build" in ids
    r = flask_client.get(
        "/wps?service=WPS&version=1.0.0&request=DescribeProcess&identifier=3dgeo_tiles.build"
    )
    assert r.status_code == 200
    root = ElementTree.fromstring(r.data)
    inputs = [e.text for e in root.iterfind(".//Input/ows:Identifier", WPS_NS)]
    outputs = [e.text for e in root.iterfind(".//Output/ows:Identifier", WPS_NS)]
    assert inputs == ["aoi", "aoi_id", "profile", "style", "accept_licences"]
    assert outputs == ["job_id", "status", "tileset"]


def test_no_spatial_containment_registered() -> None:
    from eddie_3dgeo_tiles.processes import processes

    assert not any(getattr(p, "supports_spatial_containment", False) for p in processes)
