# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plugin tests (plan §7 M12, tests 1-3). They run inside the plugin image
(``docker/eddie-plugin.Dockerfile``: EDDIE at the pinned commit in ``/venv`` with the
plugin installed, the core in ``/opt/3dgeo-tiles``), from ``/app`` so that EDDIE finds
``src/pywps.cfg``: see ``scripts/eddie_plugin_tests.sh``.

Importing ``eddie.*`` needs ``DATA_DIR_GEOSERVER`` and ``POSTGRES_PASSWORD`` set; the
tests set placeholders (no database is contacted). EDDIE's catalogue is limited to the
plugins (``EDDIE_AUTOSERVE_CATALOG=false``: no GeoServer in these tests).
"""

from __future__ import annotations

import os
import tempfile

os.environ.setdefault("DATA_DIR_GEOSERVER", tempfile.mkdtemp(prefix="geoserver-"))
os.environ.setdefault("POSTGRES_PASSWORD", "placeholder-not-a-secret")
os.environ.setdefault("EDDIE_AUTOSERVE_CATALOG", "false")
os.environ.setdefault("THREEDGEO_DATA_DIR", tempfile.mkdtemp(prefix="3dgeo-data-"))

import json
from pathlib import Path
from typing import Any

import pytest


@pytest.fixture
def data_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    from eddie_3dgeo_tiles import catalog, config

    d = tmp_path / "data"
    d.mkdir()
    monkeypatch.setattr(config.EnvVariable, "THREEDGEO_DATA_DIR", d)
    monkeypatch.setattr(config.EnvVariable, "THREEDGEO_PUBLIC_URL", "")
    monkeypatch.setattr(config.EnvVariable, "EDDIE_PUBLIC_URL", "")
    monkeypatch.delenv("BACKEND_HOST", raising=False)
    monkeypatch.delenv("BACKEND_PORT", raising=False)
    catalog.clear_cache()
    return d


FP = "0123456789abcdef"
#: The core's default output version (three_dgeo_tiles.tiles.tileset.DEFAULT_TILES_VERSION).
#: The plugin does not import the core (ADR 0060); a core test checks that they agree.
TILES_VERSION = "1.1"


@pytest.fixture
def tiles_version() -> str:
    return TILES_VERSION


def make_product(data: Path, aoi_id: str = "test-aoi", fp: str = FP, latest: bool = True) -> Path:
    """A minimal published product: manifest, tileset, one tile."""
    d = data / "products" / aoi_id / fp
    (d / "layers" / "terrain" / "tiles" / "0").mkdir(parents=True)
    (d / "manifest.json").write_text(
        json.dumps({"aoi_id": aoi_id, "generator": "3dgeo-tiles 0.3.0"})
    )
    (d / "tileset.json").write_text(json.dumps({"asset": {"version": TILES_VERSION}, "root": {}}))
    (d / "layers" / "terrain" / "tiles" / "0" / "0_0.glb").write_bytes(b"glTF" + bytes(range(60)))
    (d / "ATTRIBUTION.md").write_text("# Attribution\n")
    if latest:
        (data / "products" / aoi_id / "latest.json").write_text(
            json.dumps({"aoi_id": aoi_id, "product": fp})
        )
    return d


@pytest.fixture
def flask_client() -> Any:
    from eddie.app import app

    app.config["TESTING"] = True
    return app.test_client()
