# SPDX-License-Identifier: AGPL-3.0-or-later
"""The season slider's flower windows against :func:`phenology.blossom_weight`.

``viewer/season.js`` packs every profile's blossom window into a texture that its shader
unpacks. This runs the real packing in Node, unpacks it as the shader's ``blossomDays``
does, and compares every profile with Python on every day of the year. The shader itself is
checked in ``tests/viewer/test_season.py``.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.vegetation import phenology as ph

SEASON_JS = Path(__file__).resolve().parents[4] / "viewer" / "season.js"
#: ERA5 1991-2020 monthly means, Christchurch (as in test_phenology).
CHRISTCHURCH = [16.76, 16.67, 14.83, 12.04, 9.48, 6.7, 5.94, 7.11, 9.15, 11.14, 13.05, 15.42]
SITES = {
    "south": (CHRISTCHURCH, -43.55),
    "north": (CHRISTCHURCH[6:] + CHRISTCHURCH[:6], 43.55),
}
NODE = """
globalThis.window = {};
require(process.argv[1]);
const table = JSON.parse(require("fs").readFileSync(0, "utf8"));
const t = window.ThreeDGeoSeason.profileTexture(table);
console.log(JSON.stringify({ width: t.width, data: Array.from(t.typedArray) }));
"""


def _rows(table: dict[str, Any]) -> list[tuple[list[int], list[int], list[int]]]:
    """Each profile's texture rows 6 (blossom colour, strength), 7 (its window) and 5 (flags)."""
    node = shutil.which("node")
    assert node, "node is part of the pixi environment"
    run = subprocess.run(
        [node, "-e", NODE, str(SEASON_JS)],
        input=json.dumps(table), capture_output=True, text=True, check=True,
    )  # fmt: skip
    got = json.loads(run.stdout)
    n, data = got["width"], got["data"]
    assert n == len(table["profiles"])

    def texel(x: int, y: int) -> list[int]:
        at = (y * n + x) * 4
        return list(data[at : at + 4])

    return [(texel(i, 6), texel(i, 7), texel(i, 5)) for i in range(n)]


def _drawn(day: int, site: ph.Site, colour: list[int], w: list[int]) -> float:
    """The flower node's weight, as the shader computes it from the texture's bytes."""
    base = ph.solstice_day(site.lat) if w[3] < 200 else site.bloom
    if w[2] == 0 or base is None:
        return 0.0
    hi = w[3] % 4
    start, end = w[0] + 256 * (hi % 2), w[1] + 256 * (hi // 2)
    span = max(1, (end - start) % ph.YEAR)
    t = (day - (base + start)) % ph.YEAR
    if t > span:
        return 0.0
    ramp = max(1.0, ph.BLOOM_RAMP * span)
    return max(0.0, colour[3] / 255 * min(1.0, t / ramp, (span - t) / ramp))


@pytest.mark.parametrize("where", sorted(SITES))
def test_every_window_is_drawn_as_python_computes_it(where: str) -> None:
    monthly, lat = SITES[where]
    site = ph.site({"monthly_c": monthly}, lat)
    rows = _rows(ph.viewer_table(site, flowers=True))
    wrong = {
        pid: day
        for pid, (colour, window, _) in zip(ph.profile_ids(), rows, strict=True)
        for day in range(ph.YEAR)
        # the texture rounds the strength to a byte
        if abs(_drawn(day, site, colour, window) - ph.blossom_weight(day, site, pid)) > 0.5 / 255
    }
    assert not wrong, f"profile: last wrong day {wrong}"


def test_long_windows_are_covered() -> None:
    """The case the slider got wrong: windows over 127 days from their base."""
    long = [
        pid
        for pid in ph.profile_ids()
        if (b := ph.profile(pid).get("blossom")) and max(abs(b["start"]), abs(b["end"])) > 127
    ]
    assert "grass-pampas" in long and "grass-marram" in long


def test_leaves_fall_in_pieces_of_the_profile_s_size() -> None:
    """Row 5's blue holds the pieces per metre where a profile says, and 0 for a tree."""
    monthly, lat = SITES[sorted(SITES)[0]]
    rows = _rows(ph.viewer_table(ph.site({"monthly_c": monthly}, lat)))
    fine = {pid: r[2][2] for pid, r in zip(ph.profile_ids(), rows, strict=True) if r[2][2]}
    assert fine == {
        pid: round(1 / size)
        for pid in ph.profile_ids()
        if (size := ph.profile(pid).get("leaf_piece_m"))
    }
    # every shrub that drops its leaves is seen from close by
    assert set(fine) == {
        pid
        for pid in ph.profile_ids()
        if pid.startswith("shrub-") and ph.profile(pid)["habit"] == "deciduous"
    }
    assert all(4 < k < 256 for k in fine.values())
