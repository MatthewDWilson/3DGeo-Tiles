# SPDX-License-Identifier: AGPL-3.0-or-later
"""Palette sheets of building style packs (scripts/catalogue/building_palettes.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[4]


def _module() -> ModuleType:
    path = ROOT / "scripts" / "catalogue" / "building_palettes.py"
    spec = importlib.util.spec_from_file_location("building_palettes", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["building_palettes"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_segments_fill_the_width_heaviest_first() -> None:
    m = _module()
    pal = [
        {"colour": "#222222", "weight": 0.2},
        {"colour": "#AAAAAA", "weight": 0.5},
        {"colour": "#111111", "weight": 0.3},
    ]
    seg = m.segments(pal, 101)
    assert [c for c, _ in seg] == ["#aaaaaa", "#111111", "#222222"]
    assert sum(p for _, p in seg) == 101
    assert seg[0][1] in (50, 51)


def test_rows_list_every_look_and_the_landmark_looks() -> None:
    m = _module()
    look = {"label": "A", "weight": 1.0, "wall": {"palette": [{"colour": "#123456", "weight": 1}]}}
    pack = {
        "looks": {"detached_house": [look], "tower": [dict(look, label="B")]},
        "landmark_looks": [{"id": "fort", "look": dict(look, label="Castle")}],
    }
    rows = m.rows_of(pack)
    assert [k for k, _, _ in rows] == ["head", "look", "head", "look", "head", "look"]
    assert rows[-1][1].endswith("[fort]")
    assert m.look_bars(look)["roof"] == []


def test_a_real_pack_draws(tmp_path: Path) -> None:
    from three_dgeo_tiles.buildings import packs

    m = _module()
    path = m.draw(packs.load_pack("gbr-northern-england"), tmp_path)
    assert path.name == "gbr-northern-england-palettes.png"
    assert path.stat().st_size > 1000
