# SPDX-License-Identifier: AGPL-3.0-or-later
"""The building-style survey tables (workstream I, ADR 0114) follow the survey's rules."""

from __future__ import annotations

import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]


def test_survey_tables_are_sound_and_joined() -> None:
    path = REPO / "scripts" / "catalogue" / "building_styles_join.py"
    spec = importlib.util.spec_from_file_location("building_styles_join", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert len(module.countries()) >= 10
    assert module.problems() == []
