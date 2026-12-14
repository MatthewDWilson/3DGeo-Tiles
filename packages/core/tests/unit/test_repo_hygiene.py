# SPDX-License-Identifier: AGPL-3.0-or-later
"""Repository rules that tests can enforce (CLAUDE.md, plan §8.1)."""

from __future__ import annotations

import hashlib
import re
import subprocess
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[4]
FIXTURES = REPO / "packages" / "core" / "tests" / "fixtures"
AOI_SHA256 = "4044bccaaf63341336fece6c66781c6259a28299635f7e54a6f87d49271ac2ef"
FIXTURE_BUDGET = 15 * 1024 * 1024


def test_aoi_unchanged() -> None:
    digest = hashlib.sha256((REPO / "aoi.geojson").read_bytes()).hexdigest()
    assert digest == AOI_SHA256
    assert AOI_SHA256 in (REPO / "docs" / "STATUS.md").read_text(encoding="utf-8")


def test_fixture_budget() -> None:
    total = sum(p.stat().st_size for p in FIXTURES.rglob("*") if p.is_file())
    assert total <= FIXTURE_BUDGET, f"fixtures are {total / 1e6:.1f} MB (budget 15 MB)"


def test_no_forbidden_packages_in_lock() -> None:
    """C13-C16: never `triangle`, `py3dtiles` or gltfpack in the environment."""
    lock = (REPO / "pixi.lock").read_text(encoding="utf-8")
    # ADR 0026 (pending the human's approval): the meshoptimizer *library* (MIT) is
    # used only through our own writer; the gltfpack tool stays forbidden (C14).
    for name in ("triangle", "py3dtiles", "gltfpack"):
        # Package entries look like `- conda: https://.../triangle-1.0-...conda`
        # or `- pypi: https://.../triangle-1.0-...whl`, or `name: triangle`.
        pat = re.compile(rf"(/|name: ){re.escape(name)}(-\d|$)", re.MULTILINE)
        assert not pat.search(lock), f"forbidden package {name} in pixi.lock"


def test_no_gltfpack_binary() -> None:
    """C14: whatever provides meshoptimizer must not bring the gltfpack tool."""
    import shutil

    assert shutil.which("gltfpack") is None


def test_licence_metadata() -> None:
    py = tomllib.loads((REPO / "packages/core/pyproject.toml").read_text(encoding="utf-8"))
    assert py["project"]["license"] == "AGPL-3.0-or-later"
    pixi = tomllib.loads((REPO / "pixi.toml").read_text(encoding="utf-8"))
    assert pixi["workspace"]["license"] == "AGPL-3.0-or-later"
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in (REPO / "LICENSE").read_text(encoding="utf-8")


def test_node_tools_pinned_exactly() -> None:
    import json

    pkg = json.loads((REPO / "tools/node/package.json").read_text(encoding="utf-8"))
    assert pkg["dependencies"] == {"3d-tiles-validator": "0.6.1", "@gltf-transform/cli": "4.5.1"}
    lock = json.loads((REPO / "tools/node/package-lock.json").read_text(encoding="utf-8"))
    assert lock["packages"]["node_modules/3d-tiles-validator"]["version"] == "0.6.1"
    assert lock["packages"]["node_modules/@gltf-transform/cli"]["version"] == "4.5.1"


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO, capture_output=True, text=True, check=True
    ).stdout


@pytest.mark.skipif(not (REPO / ".git").exists(), reason="not a git checkout")
def test_no_secrets_or_data_tracked() -> None:
    tracked = _git("ls-files").splitlines()
    assert ".env" not in tracked
    assert "config/sources/user.yml" not in tracked
    bad = [
        t
        for t in tracked
        if t.split("/")[0] in {"data", "work", "build"} or t.startswith("tools/bin/")
    ]
    assert not bad, bad
    big = [
        t
        for t in tracked
        if (REPO / t).is_file()
        and (REPO / t).stat().st_size > 2 * 1024 * 1024
        and not t.startswith("packages/core/tests/fixtures/")
    ]
    assert not big, f"large files tracked outside fixtures: {big}"
