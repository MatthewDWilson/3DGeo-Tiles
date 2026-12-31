# SPDX-License-Identifier: AGPL-3.0-or-later
"""The input-removal experiment's variants and table (v1.0 plan, V5e)."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
import yaml

from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.sources.config import load_descriptors, resolve_profile

ROOT = repo_root() or Path.cwd()
SCRIPT = ROOT / "scripts" / "evaluate" / "input_removal.py"
spec = importlib.util.spec_from_file_location("input_removal", SCRIPT)
assert spec is not None and spec.loader is not None
ir = importlib.util.module_from_spec(spec)
sys.modules["input_removal"] = ir
spec.loader.exec_module(ir)


def _lock() -> dict[str, Any]:
    ids = [*ir.NATIONAL, *ir.GLOBAL, "overture.buildings", "proj.chgeo2004_ln02"]
    return {"aoi_id": "zurich-central", "profile": "x", "entries": [{"source_id": i} for i in ids]}


def _ids(name: str) -> set[str]:
    return {e["source_id"] for e in ir.variant_lock(_lock(), name)["entries"]}


def test_each_variant_changes_only_its_own_input() -> None:
    full = _ids("full")
    assert not full & ir.STAND_INS
    for name, v in ir.VARIANTS.items():
        assert full - _ids(name) == set(v.without), name
        assert _ids(name) - full == set(v.stand_ins), name


def test_every_variant_keeps_exactly_one_source_for_each_height_role() -> None:
    raw = load_descriptors()
    for name in ir.VARIANTS:
        roles = [raw[s]["role"] for s in _ids(name)]
        for role in ("dem", "dsm", "lidar"):
            assert roles.count(role) == 1, (name, role)
        assert roles.count("imagery") == (0 if name == "no-imagery" else 1), name


def test_the_global_variant_is_the_global_profile() -> None:
    profile, _ = resolve_profile(ROOT / "config/sources/profiles/ch-zurich-global.yml")
    assert _ids("global") <= set(profile.sources)
    assert not set(profile.sources) & set(ir.NATIONAL)
    config = yaml.safe_load((ROOT / "config" / "pipeline.yml").read_text(encoding="utf-8"))
    got = ir.variant_config(config, "global")
    for stage, blocks in profile.pipeline.items():
        for block, values in blocks.items():
            for key, value in values.items():
                assert got[stage][block][key] == value


def test_no_shipped_profile_names_the_experiments_sources() -> None:
    """They are in the one registry so anyone can re-run the experiment, and nowhere else."""
    marked = {i for i, d in load_descriptors().items() if "(V5e experiment)" in d["title"]}
    assert marked == set(ir.STAND_INS) - {"proj.egm2008"}
    using = {
        path.stem
        for path in (ROOT / "config/sources/profiles").glob("*.yml")
        if marked & {d.id for d in resolve_profile(path)[1]}
    }
    assert using == {"ch-zurich-global"}


def test_other_variants_keep_the_default_settings() -> None:
    config = yaml.safe_load((ROOT / "config" / "pipeline.yml").read_text(encoding="utf-8"))
    for name in ("full", "no-terrain", "no-imagery", "no-register", "no-style"):
        assert ir.variant_config(config, name) == config
    assert ir.variant_config(config, "no-lidar")["prepare"] == config["prepare"]


def test_a_lock_without_the_stand_ins_is_refused() -> None:
    doc = _lock()
    doc["entries"] = [e for e in doc["entries"] if e["source_id"] != "proj.egm2008"]
    with pytest.raises(SystemExit, match=r"proj\.egm2008"):
        ir.variant_lock(doc, "full")


def test_the_table_has_a_row_per_build() -> None:
    row = {
        "title": "Everything",
        "buildings": {"found_share": 0.968, "height_m": {"median": -0.1, "rmse": 1.3}},
        "terrain_m": {"median": 0.0, "rmse": 0.1},
        "trees": {"count": 14768, "on_canopy_share": 0.9, "canopy_drawn_share": 0.8},
        "against_full": {"height_above_ground_m": {"median": -5.91, "rmse": 6.8},
                         "roof_colour_share": 0.79, "same_archetype_share": None},
    }  # fmt: skip
    text = ir.table({"full": row})
    assert text.splitlines()[2] == (
        "| Everything | 96.8% | −0.10 / 1.30 | −5.91 / 6.80 | +0.00 / 0.10 | "
        "90.0% of 14,768 | 80.0% | 79.0% | – |"
    )


def _buildings(rows: list[tuple[str, float, bool, dict[str, Any]]]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"feature_id": f, "height_m": h, "roof_colour_observed": o,
             "style_choices": json.dumps(c)}
            for f, h, o, c in rows
        ]
    )  # fmt: skip


def test_against_full_sees_what_the_roof_level_hides() -> None:
    """Zurich without the national terrain: roofs at the right level, buildings 6 m short.
    Zurich without LiDAR: a tall building made low keeps a colour the full build rejects."""
    rejected = {"archetype": "office", "roof_colour_rejected": "tall building"}
    full = _buildings(
        [("a", 18.0, True, {"archetype": "villa"}), ("b", 24.0, False, rejected),
         ("c", 10.0, True, {"archetype": "villa"}), ("gone", 9.0, True, {})]
    )  # fmt: skip
    own = _buildings(
        [("new", 5.0, True, {}), ("c", 4.0, False, {"archetype": "shed"}),
         ("b", 12.0, True, {"archetype": "office"}), ("a", 12.0, True, {"archetype": "villa"})]
    )  # fmt: skip
    out = ir.against_full(own, full)
    assert out["compared"] == 3
    assert out["height_above_ground_m"]["median"] == pytest.approx(-6.0)
    assert out["roof_colour_share"] == 0.5  # "a" and "c" count; "b" doesn't
    assert out["same_archetype_share"] == pytest.approx(0.6667)
    itself = ir.against_full(full, full)
    assert itself["roof_colour_share"] == itself["same_archetype_share"] == 1.0
    assert itself["height_above_ground_m"]["rmse"] == 0.0
