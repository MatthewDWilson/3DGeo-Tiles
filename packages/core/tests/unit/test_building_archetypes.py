# SPDX-License-Identifier: AGPL-3.0-or-later
"""Building archetypes (ADR 0075) on synthetic buildings."""

from __future__ import annotations

import json
from typing import Any

import pytest
import shapely

from three_dgeo_tiles.buildings import archetypes as ba

CFG: dict[str, Any] = {
    "storey_m": 3.0,
    "outbuilding_max_m2": 40.0,
    "outbuilding_max_h_m": 4.5,
    "house_max_m2": 450.0,
    "apartment_min_floors": 3.5,
    "attached_min_share": 0.1,
    "midrise_min_floors": 4,
    "tower_min_h_m": 40.0,
    "label_max_m2": 3000.0,
}


def _one(
    area: float,
    h: float,
    *,
    adj: float = 0.0,
    floors: int | None = None,
    cls: tuple[str | None, str | None] = (None, None),
    land: str | None = None,
    label: str | None = None,
) -> tuple[str, float, str]:
    return ba.classify([ba.Form(area, h, adj, floors)], [cls], [land], [label], CFG)[0]


@pytest.mark.parametrize(
    ("kwargs", "want"),
    [
        ({"area": 180, "h": 6, "land": "residential"}, ("detached_house", 0.7, "land")),
        ({"area": 120, "h": 7, "adj": 0.3, "land": "residential"}, ("attached_house", 0.7, "land")),
        ({"area": 600, "h": 15, "land": "residential"}, ("apartment_block", 0.7, "land")),
        ({"area": 200, "h": 7, "floors": 5, "land": "residential"},
         ("apartment_block", 0.7, "land")),
        ({"area": 30, "h": 3, "land": "residential"}, ("outbuilding", 0.5, "form")),
        ({"area": 30, "h": 3, "label": "open_lowrise"}, ("outbuilding", 0.5, "form")),
        ({"area": 30, "h": 3, "cls": ("school", None)}, ("civic", 0.9, "class")),
        ({"area": 800, "h": 8, "land": "commercial"}, ("shop_office_lowrise", 0.7, "land")),
        ({"area": 800, "h": 20, "land": "retail"}, ("commercial_midrise", 0.7, "land")),
        ({"area": 900, "h": 85, "land": "commercial"}, ("tower", 0.7, "land")),
        ({"area": 5000, "h": 12, "land": "industrial"}, ("industrial_shed", 0.7, "land")),
        ({"area": 300, "h": 8, "label": "agricultural"}, ("farm_building", 0.5, "label")),
        ({"area": 300, "h": 8, "cls": (None, "house"), "land": "industrial"},
         ("detached_house", 0.9, "class")),
        ({"area": 300, "h": 8, "label": "water"}, ("unknown", 0.2, "none")),
        ({"area": 300, "h": 8}, ("unknown", 0.2, "none")),
    ],
)  # fmt: skip
def test_classify(kwargs: dict[str, Any], want: tuple[str, float, str]) -> None:
    assert _one(**kwargs) == want


def test_a_label_does_not_decide_a_large_footprint() -> None:
    assert _one(30000, 11, label="compact_lowrise") == ("unknown", 0.2, "none")
    assert _one(30000, 11, land="commercial")[0] == "shop_office_lowrise"


def test_class_beats_land_beats_label() -> None:
    assert _one(200, 6, cls=("warehouse", None), land="residential")[0] == "industrial_shed"
    assert _one(200, 6, land="commercial", label="open_lowrise")[0] == "shop_office_lowrise"
    assert _one(200, 6, label="large_lowrise")[0] == "industrial_shed"


def test_adjacency_shares() -> None:
    a = shapely.box(0, 0, 10, 10)
    b = shapely.box(10, 0, 20, 10)  # shares one of a's four sides
    c = shapely.box(50, 50, 60, 60)
    shares = ba.adjacency_shares([a, b, c])
    assert shares[0] == pytest.approx(0.25, abs=0.06)
    assert shares[1] == pytest.approx(0.25, abs=0.06)
    assert shares[2] == 0.0
    assert ba.adjacency_shares([]) == []


def test_land_use_at_prefers_the_smallest_polygon() -> None:
    land = [
        {"class": "residential", "subtype": "residential", "geometry": shapely.box(0, 0, 100, 100)},
        {"class": "school", "subtype": "education", "geometry": shapely.box(10, 10, 20, 20)},
        {"class": "grass", "subtype": "managed", "geometry": shapely.box(30, 30, 40, 40)},
        {"class": "park", "subtype": "park", "geometry": shapely.Point(5, 5)},
    ]
    pts = [shapely.Point(15, 15), shapely.Point(35, 35), shapely.Point(200, 200)]
    assert ba.land_use_at(pts, land) == ["school", "residential", None]
    assert ba.land_use_at([], land) == []


def test_floors_of() -> None:
    assert ba.floors_of(json.dumps({"num_floors": 4})) == 4
    assert ba.floors_of(json.dumps({"num_floors": None})) is None
    assert ba.floors_of(json.dumps({"num_floors": 0})) is None
    assert ba.floors_of("not json") is None
    assert ba.floors_of(None) is None


def test_archetypes_and_schema_agree() -> None:
    from three_dgeo_tiles.style import default_style_path

    schema = json.loads((default_style_path().parent / "schema.json").read_text("utf-8"))
    when = schema["properties"]["context_rules"]["items"]["properties"]["when"]["properties"]
    assert when["archetype"]["items"]["enum"] == list(ba.ARCHETYPES)
    assert set(ba.USE_OF_CLASS.values()) <= {
        "residential", "commercial", "industrial", "farm", "civic", "outbuilding"
    }  # fmt: skip


# --- the building register (ADR 0076) -------------------------------------------


def _reg(area: float, h: float, gklas: int | None, storeys: int | None = None, **kw: Any) -> Any:
    form = ba.Form(area, h, kw.get("adj", 0.0), None)
    reg = {"gklas": gklas, "storeys": storeys}
    return ba.classify([form], [(None, None)], [kw.get("land")], [kw.get("label")], CFG, [reg])[0]


def test_register_class_ranks_first() -> None:
    # Mapped as retail land, but the register says offices: the register wins.
    assert _reg(800, 20, 1220, 6, land="retail") == ("commercial_midrise", 0.95, "register")
    assert _reg(800, 9, 1251) == ("industrial_shed", 0.95, "register")
    assert _reg(30, 3, 1242) == ("outbuilding", 0.95, "register")
    assert _reg(1500, 15, 1263)[0] == "civic"


def test_register_dwellings_decide_house_or_flats() -> None:
    # A large single-dwelling villa stays a house; a small block of three flats is flats.
    assert _reg(600, 8, 1110) == ("detached_house", 0.95, "register")
    assert _reg(200, 9, 1121, adj=0.3)[0] == "attached_house"
    assert _reg(150, 9, 1122) == ("apartment_block", 0.95, "register")


def test_register_storeys_override_the_height_estimate() -> None:
    # 12 m tall offices: 4 storeys by height; the register's 2 storeys make it low-rise.
    assert _reg(800, 12, 1220, 2)[0] == "shop_office_lowrise"


def test_register_without_a_use_falls_back() -> None:
    # 1274 (other) gives no use: the land use decides, as without a register.
    assert _reg(800, 9, 1274, land="industrial")[0:3:2] == ("industrial_shed", "land")
    assert _reg(150, 6, None) == ("unknown", 0.2, "none")
    assert _reg(30, 3, None)[2] == "form"


def test_register_records_join_points_to_footprints() -> None:
    import pandas as pd

    fps = [shapely.box(0, 0, 10, 10), shapely.box(20, 0, 30, 10), shapely.box(40, 0, 50, 10)]
    table = pd.DataFrame(
        {
            "EGID": [1, 2, 3, 4],
            "GSTAT": [1004, 1004, 1004, 1007],
            "GKLAS": [1110, 1242, 1122, 1220],
            "GASTW": [2, 1, 5, 9],
            "GBAUP": [8011, 8023, 8015, 8015],
            "GBAUJ": [None, 2019, None, None],
            "GAREA": [90, 15, 100, 500],
            "x": [5.0, 6.0, 25.0, 45.0],
            "y": [5.0, 6.0, 5.0, 5.0],
        }
    )
    recs = ba.register_records(fps, table)
    # Two points in the first footprint: the larger GAREA wins; a demolished one is ignored.
    assert recs[0] == {
        "egid": 1, "gklas": 1110, "gkat": None, "storeys": 2, "period": "before 1919", "year": None,
    }  # fmt: skip
    assert recs[1] is not None and recs[1]["gklas"] == 1122 and recs[1]["period"] == "1971-1980"
    assert recs[2] is None
    assert ba.register_records(fps, None) == [None, None, None]
