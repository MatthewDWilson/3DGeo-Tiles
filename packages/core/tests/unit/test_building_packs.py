# SPDX-License-Identifier: AGPL-3.0-or-later
"""The building style library (ADR 0115): the shipped files, the checks and the gallery build."""

from __future__ import annotations

import copy
import json
import shutil
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.buildings import gallery as gal
from three_dgeo_tiles.buildings import packs

REPO = Path(__file__).resolve().parents[4]
PAGE = REPO / "viewer" / "building-gallery"


def test_shipped_library_is_consistent() -> None:
    assert packs.check_library() == packs.pack_ids()
    assert (packs.LIBRARY_DIR / "library.lock").read_text(encoding="utf-8") == packs.lock_text()


def test_every_pack_loads_and_is_catalogued() -> None:
    catalogue = packs.load_catalogue()
    ids = packs.pack_ids()
    assert ids and sorted(catalogue["packs"]) == ids
    for pid in ids:
        pack = packs.load_pack(pid)
        own = {
            look["id"]
            for group in pack["looks"].values()
            for look in group
            if not look.get("shared")
        }
        used = {
            look["id"] for group in pack["looks"].values() for look in group if look.get("shared")
        }
        assert own == set(catalogue["packs"][pid]["looks"])
        assert used <= set(catalogue["shared"]) | set(catalogue["national"].get(pid[:3], {}))
        assert catalogue["packs"][pid]["licence"] in ("CC-BY-4.0", "CC0-1.0")
    assert set(catalogue["materials"]) == set(packs.load_materials())
    assert set(catalogue["shared"]) == set(packs.load_shared())


def test_shared_looks_resolve_with_overrides() -> None:
    shared = {
        "intl-x": {
            "class": "tower",
            "label": "X",
            "wall": {"material": "glass_curtain", "palette": [{"colour": "#223344", "weight": 1}]},
            "typical": {"storeys": 20, "width_m": 30, "depth_m": 30, "roof_form": "flat"},
        }
    }
    use = {"use": "intl-x", "weight": 1.0, "typical": {"storeys": 12}}
    pack = {"id": "p", "looks": {"tower": [use]}}
    look = packs.resolve_looks(pack, shared)["tower"][0]
    assert look["id"] == "intl-x" and look["shared"] is True and look["weight"] == 1.0
    assert look["typical"] == {"storeys": 12, "width_m": 30, "depth_m": 30, "roof_form": "flat"}
    with pytest.raises(packs.PackError):
        packs.resolve_looks({"id": "p", "looks": {"farm_building": [use]}}, shared)
    with pytest.raises(packs.PackError):
        packs.resolve_looks(
            {"id": "p", "looks": {"tower": [{"use": "intl-y", "weight": 1}]}}, shared
        )


def test_materials_are_openly_licensed() -> None:
    for name, m in packs.load_materials().items():
        assert m["licence"] in ("CC-BY-4.0", "CC0-1.0"), name


@pytest.fixture
def pack() -> dict[str, Any]:
    return copy.deepcopy(packs.load_pack(packs.pack_ids()[0]))


def bad(pack: dict[str, Any], match: str) -> None:
    with pytest.raises(packs.PackError, match=match):
        packs.check_pack(pack, packs.load_materials())


def test_check_pack_refuses_unknown_materials(pack: dict[str, Any]) -> None:
    group = next(iter(pack["looks"].values()))
    group[0]["wall"]["material"] = "marzipan"
    bad(pack, "marzipan")


def test_check_pack_refuses_weights_that_do_not_sum(pack: dict[str, Any]) -> None:
    group = next(iter(pack["looks"].values()))
    group[0]["weight"] += 0.2
    bad(pack, "sum")


def test_check_pack_refuses_duplicate_look_ids(pack: dict[str, Any]) -> None:
    group = next(g for g in pack["looks"].values() if len(g) > 1)
    group[1]["id"] = group[0]["id"]
    bad(pack, "unique")


def _base_errors(base: dict[str, Any]) -> list[str]:
    import jsonschema

    lib = packs.LIBRARY_DIR
    out = []
    for name in ("pack.schema.json", "shared.schema.json", "national.schema.json"):
        schema = json.loads((lib / name).read_text(encoding="utf-8"))
        (sub,) = [
            o for o in _walk(schema) if {"height_m", "lightness"} <= set(o.get("properties", {}))
        ]
        v = jsonschema.Draft202012Validator(sub)
        out += [f"{name}: {e.message}" for e in v.iter_errors(base)]
    return out


def _walk(o: Any) -> list[dict[str, Any]]:
    if isinstance(o, dict):
        return [o, *(x for v in o.values() for x in _walk(v))]
    if isinstance(o, list):
        return [x for v in o for x in _walk(v)]
    return []


def test_base_palette_in_every_look_schema() -> None:
    """``base.palette`` (painted plinth bands that vary along a street): accepted alone,
    at most six colours, and refused together with a fixed ``colour``."""
    two = [{"colour": "#235e2e", "weight": 0.5}, {"colour": "#996f69", "weight": 0.5}]
    assert _base_errors({"height_m": 0.8, "palette": two}) == []
    assert _base_errors({"height_m": 0.8, "lightness": -0.2}) == []
    assert len(_base_errors({"height_m": 0.8, "palette": two, "colour": "#704e4a"})) == 3
    seven = [{"colour": "#235e2e", "weight": 1 / 7}] * 7
    assert len(_base_errors({"height_m": 0.8, "palette": seven})) == 3


def test_check_pack_refuses_a_base_palette_that_does_not_sum(pack: dict[str, Any]) -> None:
    look = next(iter(pack["looks"].values()))[0]
    look["base"] = {"height_m": 0.8, "palette": [{"colour": "#235e2e", "weight": 0.6}]}
    bad(pack, "base.palette")
    look["base"]["palette"][0]["weight"] = 1.0
    packs.check_pack(pack, packs.load_materials())


def _balcony_errors(balcony: dict[str, Any]) -> list[str]:
    import jsonschema

    out = []
    for name in ("pack.schema.json", "shared.schema.json", "national.schema.json"):
        schema = json.loads((packs.LIBRARY_DIR / name).read_text(encoding="utf-8"))
        (sub,) = [o for o in _walk(schema) if {"share", "kind"} <= set(o.get("properties", {}))]
        v = jsonschema.Draft202012Validator(sub)
        out += [f"{name}: {e.message}" for e in v.iter_errors(balcony)]
    return out


def test_balcony_form_and_palette_in_every_look_schema() -> None:
    """``balcony.form`` (open or enclosed, default open) and ``balcony.palette`` (at most
    six colours) in every look schema; ``kind`` stays free text."""
    two = [{"colour": "#2e5e3a", "weight": 0.5}, {"colour": "#7a2a2a", "weight": 0.5}]
    ok = {"share": 0.6, "kind": "timber gallarija", "form": "enclosed", "palette": two}
    assert _balcony_errors(ok) == []
    assert _balcony_errors({"share": 0.2}) == []
    assert len(_balcony_errors({"share": 0.2, "form": "glazed"})) == 3
    seven = [{"colour": "#2e5e3a", "weight": 1 / 7}] * 7
    assert len(_balcony_errors({"share": 0.2, "palette": seven})) == 3


def test_check_pack_refuses_a_balcony_palette_that_does_not_sum(pack: dict[str, Any]) -> None:
    look = next(iter(pack["looks"].values()))[0]
    look["balcony"] = {"share": 0.5, "palette": [{"colour": "#2e5e3a", "weight": 0.6}]}
    bad(pack, "balcony.palette")
    look["balcony"]["palette"][0]["weight"] = 1.0
    packs.check_pack(pack, packs.load_materials())


def test_lock_detects_a_changed_pack(tmp_path: Path) -> None:
    lib = tmp_path / "library"
    shutil.copytree(packs.LIBRARY_DIR, lib)
    assert packs.check_library(lib) == packs.pack_ids(lib)
    pid = packs.pack_ids(lib)[0]
    path = lib / "packs" / f"{pid}.json"
    path.write_text(path.read_text(encoding="utf-8").replace("\n", "\n ", 1), encoding="utf-8")
    with pytest.raises(packs.PackError, match="does not match"):
        packs.check_library(lib)


def test_gallery_build(tmp_path: Path) -> None:
    out = tmp_path / "gallery"
    doc = gal.build_gallery(out, PAGE)
    again = gal.build_gallery(tmp_path / "again", PAGE)
    assert doc == again  # deterministic
    assert doc == json.loads((out / "gallery.json").read_text(encoding="utf-8"))
    assert (out / "index.html").is_file() and (out / "gallery.js").is_file()
    for pid, rec in doc["packs"].items():
        size = 0
        for path in rec["glbs"].values():
            glb = out / path
            assert glb.read_bytes()[:4] == b"glTF"
            assert (tmp_path / "again" / path).read_bytes() == glb.read_bytes()
            size += glb.stat().st_size
        assert size == rec["bytes"]
        pack = packs.load_pack(pid)
        keys = {f"{k}/{look['id']}" for k, group in pack["looks"].items() for look in group}
        assert set(rec["looks"]) == keys == {f"{s['key']}/{s['look']}" for s in rec["slots"]}
        e0, n0, e1, n1 = rec["extent"]
        for s in rec["slots"]:
            assert e0 <= s["e"] <= e1 and n0 <= s["n"] <= n1 and s["height_m"] > 2


def test_preview_cell_is_a_square_image() -> None:
    pack = packs.load_pack(packs.pack_ids()[0])
    look = next(iter(pack["looks"].values()))[0]
    colour = look["wall"]["palette"][0]["colour"]
    cell = gal.preview_cell(look, packs.load_materials()[look["wall"]["material"]], colour)
    assert cell[:3] == b"\xff\xd8\xff"  # JPEG


def test_every_pack_follows_the_look_rules() -> None:
    """The owner's rules after the first look (hub #41, 2026-12-23): 5 to 7 looks per
    class (towers 3 to 7), and at least one house that is not a rectangle."""
    for pid in packs.pack_ids():
        pack = packs.load_pack(pid)
        ids = [look["id"] for group in pack["looks"].values() for look in group]
        assert len(ids) == len(set(ids)), pid
        for key, group in pack["looks"].items():
            low = 3 if key == "tower" else 5
            assert low <= len(group) <= 7, (pid, key)
        plans = {look["typical"].get("plan", "rect") for look in pack["looks"]["detached_house"]}
        assert plans - {"rect"}, pid
