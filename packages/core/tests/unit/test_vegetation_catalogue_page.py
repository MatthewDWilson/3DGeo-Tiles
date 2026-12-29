# SPDX-License-Identifier: AGPL-3.0-or-later
"""``docs/catalogue/vegetation.md`` lists every model of the tree library."""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
LIBRARY = REPO / "packages/core/src/three_dgeo_tiles/vegetation/library"
HINT = "run: pixi run python scripts/evaluate/vegetation_catalogue.py"


def test_page_lists_the_library_models() -> None:
    text = (REPO / "docs/catalogue/vegetation.md").read_text(encoding="utf-8")
    table = text.split("## The tree library's models", 1)[1].split("\n## ", 1)[0]
    listed = re.findall(r"^\| [^|]+ \| [^|]+ \| `(\w+)` \|", table, re.MULTILINE)
    models = json.loads((LIBRARY / "models.json").read_text(encoding="utf-8"))["models"]
    assert sorted(listed) == sorted(m["name"] for m in models), HINT


def test_example_pictures_exist() -> None:
    folder = REPO / "docs/catalogue/vegetation"
    ex = json.loads((folder / "examples.json").read_text(encoding="utf-8"))
    pictures = [r["image"] for g in ("archetypes", "models") for r in ex[g].values()]
    pictures += [p for r in ex["seasons"].values() for p in r.values()]
    assert [p for p in pictures if not (folder / p).is_file()] == []
