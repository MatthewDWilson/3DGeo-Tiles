# SPDX-License-Identifier: AGPL-3.0-or-later
"""Seed a 3DGeo-Tiles data directory with the kaiapoi_small fixture, as if a first job
had resolved and acquired its sources (as in the core's API integration test).

Runs in the *core* environment (``/opt/3dgeo-tiles``), not EDDIE's:

    seed_fixture.py <data_dir> <registry_dir>

Writes ``<data_dir>/sources/...`` and ``<data_dir>/work/kaiapoi-small/resolve/
source_lock.json``, and a registry (``THREEDGEO_REGISTRY_DIR``) holding the shipped
profiles and styles plus a ``fixture`` profile. Prints the build request (JSON).
"""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

from three_dgeo_tiles.config import repo_root


def main(data: Path, registry: Path) -> None:
    root = repo_root()
    assert root is not None
    sys.path.insert(0, str(root / "packages" / "core" / "tests" / "integration"))
    from fixture_ctx import FIX, fixture_lock

    from three_dgeo_tiles import crs

    # The core has no default region (ADR 0079): its test conftest sets nz, and this
    # script runs outside it. The fixture profile below names nz as well.
    crs.set_region("nz")

    (registry / "config" / "sources").mkdir(parents=True, exist_ok=True)
    shutil.copytree(
        root / "config" / "sources" / "profiles",
        registry / "config" / "sources" / "profiles",
        dirs_exist_ok=True,
    )
    shutil.copytree(root / "styles", registry / "styles", dirs_exist_ok=True)
    (registry / "config" / "sources" / "profiles" / "fixture.yml").write_text(
        "id: fixture\naoi_id: kaiapoi-small\nregion: nz\nsources: []\n", encoding="utf-8"
    )
    aoi = json.loads((FIX / "window.geojson").read_text(encoding="utf-8"))
    canonical = json.dumps(aoi, sort_keys=True).encode()
    lock = fixture_lock(data / "sources").model_copy(
        update={"aoi_sha256": hashlib.sha256(canonical).hexdigest()}
    )
    lock.write(data / "work" / "kaiapoi-small" / "resolve" / "source_lock.json")
    sys.stdout.write(
        json.dumps({"aoi": aoi, "aoi_id": "kaiapoi-small", "profile": "fixture"}) + "\n"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
