# SPDX-License-Identifier: AGPL-3.0-or-later
"""Every shipped land cover mapping, reviewed or draft, loads and is well formed (ADR 0151 §2)."""

import pytest

from three_dgeo_tiles.landcover import mapping as lcm

FILES = sorted(lcm.MAPPINGS_DIR.glob("*.yml"))


@pytest.mark.parametrize("path", FILES, ids=[p.stem for p in FILES])
def test_mapping_file_loads(path):
    m = lcm.load(path)
    assert m.classes
    for c in m.classes.values():
        assert c.name.strip()


def test_drafts_are_not_used_by_default():
    reviewed = lcm.shipped()
    assert all(m.status == "reviewed" for m in reviewed.values())
    assert set(reviewed) <= set(lcm.shipped(drafts=True))


def test_nlcd_origin_follows_the_class_definitions():
    m = lcm.shipped(drafts=True)["usgs.nlcd_2021"]
    assert m.classes[71].origin == "native"
    assert m.classes[72].origin == "native"
    assert m.classes[81].origin == "planted"
    assert m.classes[82].origin is None
    assert all(m.classes[k].origin is None for k in (41, 42, 43))
