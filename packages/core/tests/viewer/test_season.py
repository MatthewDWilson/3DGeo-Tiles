# SPDX-License-Identifier: AGPL-3.0-or-later
"""The seasons time slider in the viewer (ADR 0092).

A small product of its own: one vegetation layer, one tile of procedural cabbage trees
written in seasonal mode (leaves and bark apart, the phenology feature-ID set), with
Christchurch's ERA5 normals in ``extras.phenology``. The viewer's shader must compile,
and the leaves must colour at the peak and fall away in winter, while the evergreen and
the bark never change. The third profile is a pōhutukawa's (the trees themselves are
stand-ins): at Christmas its crown turns crimson from afar, never up close (owner, hub
#47: a tint looks wrong near; near flowers are cards).
"""

from __future__ import annotations

import os
from io import BytesIO
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from three_dgeo_tiles.vegetation import phenology as ph

ViewerPage = Any  # conftest.ViewerPage (conftest modules are not importable)
#: As in conftest's season product.
CHRISTCHURCH = [16.76, 16.67, 14.83, 12.04, 9.48, 6.7, 5.94, 7.11, 9.15, 11.14, 13.05, 15.42]
LAT = -43.55


def _frame(vp: ViewerPage, day: int) -> np.ndarray:
    vp.page.evaluate(f"window.__test.setSeasonDay({day})")
    vp.wait_tiles()
    png = vp.page.locator("#cesiumContainer canvas").first.screenshot()
    shots = os.environ.get("THREEDGEO_SCREENSHOT_DIR")
    if shots:
        Path(shots).expanduser().mkdir(parents=True, exist_ok=True)
        (Path(shots).expanduser() / f"season-day{day:03d}.png").write_bytes(png)
    return np.asarray(Image.open(BytesIO(png)).convert("RGB")).astype(int)


def _changed(a: np.ndarray, b: np.ndarray) -> list[dict[str, Any]]:
    """Per third of the frame (one tree each): how many pixels differ between two frames,
    and the mean red-minus-green shift there (b against a)."""
    _, w, _ = a.shape
    out = []
    for k in range(3):
        pa, pb = a[:, k * w // 3 : (k + 1) * w // 3], b[:, k * w // 3 : (k + 1) * w // 3]
        diff = np.abs(pa - pb).sum(axis=-1) > 40
        n = int(diff.sum())
        shift = 0.0
        if n:
            ra, rb = pa[diff], pb[diff]
            shift = float(((rb[:, 0] - rb[:, 1]) - (ra[:, 0] - ra[:, 1])).mean())
        out.append({"n": n, "red_shift": shift})
    return out


def test_season_slider(season_page: ViewerPage) -> None:
    vp = season_page
    t = vp.page.evaluate("window.__test.season")
    site = ph.site({"monthly_c": CHRISTCHURCH}, LAT)
    assert t["peak"] == site.peak and t["profiles"] == len(ph.profile_ids())
    assert vp.page.is_visible("#season")
    vp.page.evaluate("document.getElementById('panel').style.display = 'none'")

    summer = _frame(vp, 45)  # mid-February: summer in Christchurch, pōhutukawa over
    autumn = _frame(vp, site.peak + 3)  # just after the peak
    winter = _frame(vp, 200)  # mid-July: bare
    christmas = _frame(vp, 357)  # 24 December: the pōhutukawa in flower
    # the same day as if seen from afar: the tint fades in from 0 to 1 m
    vp.page.evaluate(
        "ThreeDGeoSeason.shader.setUniform('u_bloomNear', 0.0);"
        "ThreeDGeoSeason.shader.setUniform('u_bloomFar', 1.0)"
    )
    christmas_far = _frame(vp, 357)
    errors = vp.page.evaluate("window.__test.errors")
    assert not errors and not [e for e in vp.console_errors if "shader" in e.lower()]

    a, w = _changed(summer, autumn), _changed(summer, winter)
    for k in range(2):  # deciduous: red at the peak, bare in winter
        assert a[k]["n"] > 500 and a[k]["red_shift"] > 25, f"tree {k} autumn: {a[k]}"
        assert w[k]["n"] > 500, f"tree {k} kept its leaves in winter: {w[k]}"
    # the evergreen and the bark never change in autumn or winter
    assert a[2]["n"] < 50 and w[2]["n"] < 50, (a[2], w[2])
    # blossom (hub #47): up close (the camera is within 300 m) no tint at Christmas;
    # from afar, the pōhutukawa's crown turns red
    near = _changed(summer, christmas)[2]
    assert near["n"] < 50, f"pōhutukawa tinted up close: {near}"
    x = _changed(summer, christmas_far)[2]
    assert x["n"] > 500 and x["red_shift"] > 25, f"pōhutukawa from afar at Christmas: {x}"


def test_season_far_surfaces(season_far_page: ViewerPage) -> None:
    """ADR 0095: a merged canopy surface carrying the season set per vertex: the shader
    runs on a primitive without instancing (Cesium needs the set's property table), and
    the surface colours and thins as the instanced trees do."""
    vp = season_far_page
    site = ph.site({"monthly_c": CHRISTCHURCH}, LAT)
    vp.page.evaluate("document.getElementById('panel').style.display = 'none'")
    summer = _frame(vp, 45)  # mid-February (the pōhutukawa flowers to late January)
    autumn = _frame(vp, site.peak + 3)
    winter = _frame(vp, 200)
    errors = vp.page.evaluate("window.__test.errors")
    assert not errors and not [e for e in vp.console_errors if "shader" in e.lower()]
    a, w = _changed(summer, autumn), _changed(summer, winter)
    for k in range(2):
        assert a[k]["n"] > 500 and a[k]["red_shift"] > 25, f"square {k} autumn: {a[k]}"
        assert w[k]["n"] > 500, f"square {k} kept its leaves in winter: {w[k]}"
    assert a[2]["n"] < 50 and w[2]["n"] < 50, (a[2], w[2])  # the pōhutukawa: no autumn


def _magenta(frame: np.ndarray) -> list[int]:
    """Per third of the frame: pixels of the magenta test card (red and blue high, green
    low), which neither the leaves nor the level 1 colours give."""
    _, w, _ = frame.shape
    out = []
    for k in range(3):
        p = frame[:, k * w // 3 : (k + 1) * w // 3]
        r, g, b = p[..., 0], p[..., 1], p[..., 2]
        out.append(int(((r > 110) & (b > 110) & (g < 0.6 * np.minimum(r, b))).sum()))
    return out


def test_season_blossom_cards(season_cards_page: ViewerPage) -> None:
    """Blossom level 2 (owner's §5.4 approval, hub #47): the card node shows its own
    (magenta) colour, untinted, in the cherry's window only; the carded tree keeps its
    leaves outside the window (its leaf codes carry the larger flag); the cherry without a
    card does not tint up close (the tint is distant-only)."""
    vp = season_cards_page
    site = ph.site({"monthly_c": CHRISTCHURCH}, LAT)
    vp.page.evaluate("document.getElementById('panel').style.display = 'none'")
    b = ph.profile("prunus")["blossom"]
    assert site.bloom is not None
    bloom = (site.bloom + (b["start"] + b["end"]) // 2) % ph.YEAR
    summer, flower = _frame(vp, 45), _frame(vp, bloom)
    errors = vp.page.evaluate("window.__test.errors")
    assert not errors and not [e for e in vp.console_errors if "shader" in e.lower()]
    assert max(_magenta(summer)) < 20, _magenta(summer)
    m = _magenta(flower)
    assert m[0] > 300, f"no card on the first cherry: {m}"
    assert m[1] < 20 and m[2] < 20, m  # the other cherry and the pōhutukawa: no card
    # the carded tree and the plain cherry look alike in summer: leaves on both
    w = summer.shape[1]
    dark = [int((p.sum(axis=-1) < 300).sum())  # the trees, darker than ground and sky
            for p in (summer[:, : w // 3], summer[:, w // 3 : 2 * w // 3])]  # fmt: skip
    assert dark[0] > 0.7 * dark[1], f"carded tree lost its leaves in summer: {dark}"
    plain = _changed(summer, flower)[1]
    assert plain["red_shift"] < 10, f"the plain cherry tinted up close: {plain}"


#: As in conftest's dry product: a tropical site in the south, no autumn peak.
DRY_MONTHLY = [26.0, 26.0, 25.0, 24.0, 21.0, 18.5, 18.5, 21.0, 24.0, 26.0, 26.0, 26.0]
DRY_LAT = -20.0


def test_season_dry_leaf_off(season_dry_page: ViewerPage) -> None:
    """Dry-season leaf-off (ADR 0092 amendment) at a site with no autumn peak: the
    baobab is bare and the kapok mostly bare on 1 August (the southern dry season) and
    both in leaf in mid-January; the evergreen never changes. The shader's cover agrees
    with ``tree_state``."""
    vp = season_dry_page
    site = ph.site({"monthly_c": DRY_MONTHLY}, DRY_LAT)
    assert site.peak is None
    assert vp.page.evaluate("window.__test.season")["peak"] == -1
    jan, aug = 14, 212  # 15 January, 1 August
    assert ph.tree_state(jan, site, "adansonia-digitata") == (None, 1.0)
    assert ph.tree_state(aug, site, "adansonia-digitata") == (None, 0.0)
    assert ph.tree_state(jan, site, "ceiba")[1] == 1.0
    assert abs(ph.tree_state(aug, site, "ceiba")[1] - 0.15) < 1e-9
    vp.page.evaluate("document.getElementById('panel').style.display = 'none'")
    wet, dry = _frame(vp, jan), _frame(vp, aug)
    wet2 = _frame(vp, 30)  # end of January: still in leaf
    errors = vp.page.evaluate("window.__test.errors")
    assert not errors and not [e for e in vp.console_errors if "shader" in e.lower()]
    leaf = [_leaves(wet), _leaves(dry)]
    c = _changed(wet, dry)
    # the baobab bare (cover 0), the kapok at about its cover (0.15), the evergreen as is
    assert c[0]["n"] > 500 and leaf[1][0] <= 0.05 * leaf[0][0], ("baobab", c, leaf)
    assert c[1]["n"] > 300 and 0.05 * leaf[0][1] < leaf[1][1] < 0.4 * leaf[0][1], ("kapok", leaf)
    assert c[2]["n"] < 50, f"the evergreen changed: {c[2]}"
    assert max(x["n"] for x in _changed(wet, wet2)) < 50, "changed in the wet season"


def _leaves(frame: np.ndarray) -> list[int]:
    """Per third of the frame: leaf pixels of the stand-in trees (pale blue-grey in this
    light; the ground is green, the bark dark), below the horizon and above the logo."""
    h, w, _ = frame.shape
    g = frame[2 * h // 5 : h - 50]
    m = (g[..., 2] > 140) & (g[..., 1] < g[..., 2] + 25)
    return [int(m[:, k * w // 3 : (k + 1) * w // 3].sum()) for k in range(3)]


def _cyan(frame: np.ndarray) -> list[int]:
    """Per third of the frame: pixels of the cyan stand-in test fruit (blue and green
    high, red low), which no leaf, bark, ground or sky colour gives."""
    _, w, _ = frame.shape
    out = []
    for k in range(3):
        p = frame[:, k * w // 3 : (k + 1) * w // 3]
        r, g, b = p[..., 0], p[..., 1], p[..., 2]
        out.append(int(((b > 90) & (g > 70) & (r < 0.35 * np.minimum(g, b))).sum()))
    return out


def test_season_fruit_node(season_fruit_page: ViewerPage) -> None:
    """Fruit (§5.4 amendment, 0.118.0), with a STAND-IN test fruit on a test tree: the
    fruit node shows in its own colour inside the profile's window only (here from the
    solstice); the same model on a tree with no seasons and a model without fruit never
    show it; the tree's leaves are the same in and out of the window."""
    vp = season_fruit_page
    vp.page.evaluate("document.getElementById('panel').style.display = 'none'")
    sol = ph.solstice_day(LAT)
    inside, before, after = (sol + 90) % ph.YEAR, (sol + 40) % ph.YEAR, (sol + 160) % ph.YEAR
    f_in, f_before, f_after = _frame(vp, inside), _frame(vp, before), _frame(vp, after)
    errors = vp.page.evaluate("window.__test.errors")
    assert not errors and not [e for e in vp.console_errors if "shader" in e.lower()]
    c_in = _cyan(f_in)
    assert c_in[0] > 150, f"no fruit on the fruiting tree in its window: {c_in}"
    assert c_in[1] < 10 and c_in[2] < 10, c_in  # no seasons; no fruit part
    for f in (f_before, f_after):
        assert max(_cyan(f)) < 10, _cyan(f)
    # only the fruit changed: the other trees are identical in and out of the window
    ch = _changed(f_before, f_in)
    assert ch[1]["n"] < 20 and ch[2]["n"] < 20, ch


def _magenta(frame: np.ndarray) -> list[int]:
    """Per third of the frame: pixels of the magenta stand-in test flowers (red and blue
    high, green low), which no leaf, bark, ground or sky colour gives."""
    _, w, _ = frame.shape
    out = []
    for k in range(3):
        p = frame[:, k * w // 3 : (k + 1) * w // 3]
        r, g, b = p[..., 0], p[..., 1], p[..., 2]
        out.append(int(((r > 110) & (b > 110) & (g < 0.45 * np.minimum(r, b))).sum()))
    return out


def _flower_check(vp: ViewerPage, inside: int, before: int, after: int) -> None:
    vp.page.evaluate("document.getElementById('panel').style.display = 'none'")
    f_in, f_before, f_after = _frame(vp, inside), _frame(vp, before), _frame(vp, after)
    errors = vp.page.evaluate("window.__test.errors")
    assert not errors and not [e for e in vp.console_errors if "shader" in e.lower()]
    m_in = _magenta(f_in)
    assert m_in[0] > 150, f"no flowers on the flowering tree in its window: {m_in}"
    assert m_in[1] < 10 and m_in[2] < 10, m_in  # no seasons; no flower part
    for f in (f_before, f_after):
        assert max(_magenta(f)) < 10, _magenta(f)
    # only the flowers changed: the other trees are identical in and out of the window
    ch = _changed(f_before, f_in)
    assert ch[1]["n"] < 20 and ch[2]["n"] < 20, ch


def test_season_flower_node(season_flower_page: ViewerPage) -> None:
    """Flowers (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026), with a
    STAND-IN test flower part on a test tree: the flower node shows, alpha-cut in its own
    colour, inside the profile's blossom window only (the pōhutukawa's, from the
    solstice, at Christchurch); the same model on a tree with no seasons and a model
    without flowers never show it."""
    sol = ph.solstice_day(LAT)
    # the window is solstice -23 .. +37: its middle, then 30 days before and after
    _flower_check(season_flower_page, (sol + 7) % ph.YEAR, (sol - 60) % ph.YEAR,
                  (sol + 75) % ph.YEAR)  # fmt: skip


def test_season_flower_node_tropical(season_flower_tropical_page: ViewerPage) -> None:
    """The same at a peakless tropical site with no blossom base (13.7° N): Cassia
    fistula's solstice window (-75 .. -10) still opens."""
    sol = ph.solstice_day(13.7)
    _flower_check(season_flower_tropical_page, (sol - 42) % ph.YEAR, (sol - 120) % ph.YEAR,
                  (sol + 30) % ph.YEAR)  # fmt: skip


def test_season_flower_node_long_window(season_flower_long_page: ViewerPage) -> None:
    """A window that ends more than 127 days from the solstice: pampas plumes (71 to 254
    days after it) still stand in January in the north. The slider used to end them in
    late October."""
    _flower_check(season_flower_long_page, 14, (171 + 30) % ph.YEAR, 90)  # 15 Jan, 20 Jul, 1 Apr


def test_season_beside_street_furniture(season_furniture_page: ViewerPage) -> None:
    """Street furniture is instanced too, but has no phenology code: the season shader must
    leave it alone. Where the shader does not compile, Cesium stops drawing for good and the
    tiles never report as loaded."""
    vp = season_furniture_page
    assert vp.page.evaluate("window.__test.season")["profiles"] > 0
    vp.page.evaluate("window.__test.setSeasonDay(200)")
    assert vp.wait_tiles(60_000), "tiles never loaded"
    assert not vp.stopped()
    # as in the other season tests: the test product has no attribution.json or
    # manifest.json, so the 404s for them are expected; a shader or render error is not
    bad = [e for e in vp.console_errors if "404" not in e]
    assert not bad
