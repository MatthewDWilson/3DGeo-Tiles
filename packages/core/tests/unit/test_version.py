# SPDX-License-Identifier: AGPL-3.0-or-later
"""VERSIONING.md: VERSION, __version__, pyproject.toml, the README badge and the
CHANGELOG agree."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import three_dgeo_tiles

ROOT = Path(__file__).resolve().parents[4]


def test_versions_agree() -> None:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    assert re.fullmatch(r"\d+\.\d+\.\d+", version), version
    assert three_dgeo_tiles.__version__ == version
    py = tomllib.loads((ROOT / "packages/core/pyproject.toml").read_text(encoding="utf-8"))
    assert py["project"]["version"] == version
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"version-{version}-" in readme and f"version {version}" in readme
    plugin = tomllib.loads(
        (ROOT / "packages/eddie-plugin/pyproject.toml").read_text(encoding="utf-8")
    )
    assert plugin["project"]["version"] == version  # the EDDIE plugin (ADR 0060)
    init = (ROOT / "packages/eddie-plugin/src/eddie_3dgeo_tiles/__init__.py").read_text()
    assert f'__version__ = "{version}"' in init
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert re.search(rf"^## \[{re.escape(version)}\] — \d{{4}}-\d{{2}}-\d{{2}}$", changelog, re.M)
