# SPDX-License-Identifier: AGPL-3.0-or-later
"""Runtime locations and environment handling.

Secrets are never read here; see :mod:`three_dgeo_tiles.secrets`.
"""

from __future__ import annotations

import os
from pathlib import Path

DATA_DIR_ENV = "THREEDGEO_DATA_DIR"
DEFAULT_DATA_DIR = Path("~/3dgeo-data")


def _env_path(name: str) -> Path | None:
    value = os.environ.get(name, "").strip()
    return Path(value).expanduser() if value else None


def data_dir() -> Path:
    """Root for raw sources, work and build data (outside the repository).

    ``THREEDGEO_DATA_DIR`` wins when set and non-empty; otherwise ``~/3dgeo-data``.
    """
    return _env_path(DATA_DIR_ENV) or DEFAULT_DATA_DIR.expanduser()


def proj_grid_dir() -> Path:
    """Directory holding PROJ grids we provision (the NZGeoid2016 grid)."""
    return _env_path("THREEDGEO_PROJ_DIR") or data_dir() / "proj"


def repo_root() -> Path | None:
    """The repository root when running from a checkout, else ``None``."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "pixi.toml").is_file() and (parent / "aoi.geojson").is_file():
            return parent
    return None
