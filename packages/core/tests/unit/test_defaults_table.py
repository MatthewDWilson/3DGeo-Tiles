# SPDX-License-Identifier: AGPL-3.0-or-later
"""The settings page (v1.0 plan, V1): every setting in config/pipeline.yml is on
docs/reference/defaults.md with its default, and the page is up to date."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import yaml

ROOT = Path(__file__).resolve().parents[4]


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "defaults_table", ROOT / "scripts" / "defaults_table.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _leaves(d: dict, rows: set[str], prefix: str = "") -> set[str]:
    """The settings of ``d``: a mapping written on one line (a row) is one setting."""
    out = set()
    for k, v in d.items():
        key = f"{prefix}{k}"
        nested = isinstance(v, dict) and key not in rows
        out |= _leaves(v, rows, key + ".") if nested else {key}
    return out


def test_every_setting_is_on_the_page() -> None:
    m = _script()
    rows = m.rows((ROOT / "config" / "pipeline.yml").read_text(encoding="utf-8").splitlines())
    keys = {k for k, v, _ in rows if v}
    sections = {k for k, v, _ in rows if not v}
    doc = yaml.safe_load((ROOT / "config" / "pipeline.yml").read_text(encoding="utf-8"))
    assert _leaves(doc, keys) == keys
    assert sections.isdisjoint(keys)


def test_a_flow_value_over_two_lines_is_one_row() -> None:
    rows = _script().rows(["a:  # section", "  b: {x: 1,", "      y: 2}  # note", "  c: 3"])
    assert rows == [("a", "", "section"), ("a.b", "{x: 1, y: 2}", "note"), ("a.c", "3", "")]


def test_the_page_is_up_to_date() -> None:
    m = _script()
    assert m.PAGE.read_text(encoding="utf-8") == m.page(), "run python scripts/defaults_table.py"
