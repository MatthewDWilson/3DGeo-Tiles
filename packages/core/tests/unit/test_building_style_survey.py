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


def _module():  # type: ignore[no-untyped-def]
    path = REPO / "scripts" / "catalogue" / "building_styles_join.py"
    spec = importlib.util.spec_from_file_location("building_styles_join", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_adr_0130_columns_are_checked(tmp_path: Path) -> None:
    """stock_basis, evidence_detail and wall_basis keep to their vocabularies."""
    import csv
    import shutil

    mod = _module()
    src = REPO / "docs" / "reference" / "building-styles" / "tables"
    for kind in ("regions", "classes", "sources"):
        shutil.copy(src / f"NZL-{kind}.csv", tmp_path / f"NZL-{kind}.csv")
    path = tmp_path / "NZL-classes.csv"
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        header, rows = list(reader.fieldnames or []), list(reader)
    assert header[-3:] == ["stock_basis", "evidence_detail", "wall_basis"]
    rows[0].update(evidence_detail="storeys=statistics;colours=photos", wall_basis="finish")
    rows[1].update(evidence_detail="roofs=guess", wall_basis="look")
    rows[2].update(stock_basis="dwellings", stock_share="")
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, header, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for kind in ("regions", "classes", "sources"):
        (tmp_path / f"{kind}.csv").write_text(mod.joined_text(kind, tmp_path), encoding="utf-8")
    bad = mod.problems(tmp_path)
    r0 = f"{rows[0]['region_id']}/{rows[0]['class']}"
    assert not any(b.startswith(r0) for b in bad)
    assert any("evidence_detail 'roofs=guess'" in b for b in bad)
    assert any("stock_basis or wall_basis outside" in b for b in bad)
    assert any("stock_basis without a stock_share" in b for b in bad)
