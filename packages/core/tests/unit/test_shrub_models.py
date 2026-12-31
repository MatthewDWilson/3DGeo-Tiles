"""Garden shrubs and succulent rosettes (``vegetation.shrub_models``)."""

from __future__ import annotations

import json
from io import BytesIO
from typing import Any

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import shrub_models as sm
from three_dgeo_tiles.vegetation import taxa

NAMES = sorted(sm.SEEDS)
BOTH = sorted(sm.MODELS)  # with the low versions
ENTRIES = {m["name"]: m for m in json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]}


@pytest.fixture(scope="module")
def models() -> dict[str, inst.Model]:
    return {n: make() for n, make in sm.MODELS.items()}


def test_names_and_seeds() -> None:
    assert set(NAMES) == set(sm.SHRUBS) | set(sm.ROSETTES)
    assert (
        set(BOTH)
        == set(inst.FORM_MODULES["shrub_models"])
        == {*NAMES, *(f"{n}_low" for n in sm.LOW)}
    )
    assert len(set(sm.SEEDS.values())) == len(NAMES) and min(sm.SEEDS.values()) == 1000


@pytest.mark.parametrize("name", NAMES)
def test_shrubs_are_cheap_and_finite(models: dict[str, inst.Model], name: str) -> None:
    """Well inside the 8,000 budget: many stand in one garden. One drawn as a tree is 4 m
    tall, stands alone and has the tree budget (12,000)."""
    m = models[name]
    most = 3000 if name in sm.TREES else 1500
    assert 250 <= m.triangles <= most, (name, m.triangles)
    for p in m.parts:
        assert p.name in inst.MATERIALS, p.name
        assert np.isfinite(p.positions).all() and np.isfinite(p.uvs).all()
        assert np.allclose(np.linalg.norm(p.normals, axis=1), 1.0, atol=1e-3)
        assert p.positions[:, 1].min() > -0.35  # REF_HEIGHT_M units: about on the ground


@pytest.mark.parametrize("name", BOTH)
def test_the_model_has_its_own_name(models: dict[str, inst.Model], name: str) -> None:
    assert models[name].name == name


@pytest.mark.parametrize("name", BOTH)
def test_shrubs_are_deterministic(models: dict[str, inst.Model], name: str) -> None:
    for a, b in zip(models[name].parts, sm.MODELS[name]().parts, strict=True):
        assert a.name == b.name and np.array_equal(a.positions, b.positions)


@pytest.mark.parametrize("name", NAMES)
def test_proportions_follow_the_form(models: dict[str, inst.Model], name: str) -> None:
    """The model is 10 m tall; its width to height is near the form's."""
    m = models[name]
    leaves = max(
        (p for p in m.parts if p.name.startswith("leaves")), key=lambda p: len(p.positions)
    )
    width = float(np.percentile(np.hypot(leaves.positions[:, 0], leaves.positions[:, 2]), 95)) * 2
    ratio = width / inst.REF_HEIGHT_M
    if name in sm.SHRUBS:
        f = sm.SHRUBS[name]
        assert ratio == pytest.approx(f.width_m / f.height_m, rel=0.35)
    else:
        assert 1.0 < ratio < 3.5  # rosettes are wider than tall


@pytest.mark.parametrize("name", sorted(sm.SHRUBS))
def test_crown_normals_point_out_and_up(models: dict[str, inst.Model], name: str) -> None:
    """A shrub is lit as one rounded body, not card by card."""
    leaves = max(
        (p for p in models[name].parts if p.name.startswith("leaves")),
        key=lambda p: len(p.positions),
    )
    p, n = leaves.positions.astype(float), leaves.normals.astype(float)
    if name in sm.SHRUBS and sm.SHRUBS[name].backs:  # every other card is a back twin
        front = np.arange(len(p)) // 4 % 2 == 0
        assert (n[~front][:, 1] > 0).mean() > 0.8  # lit from above, not from inside
        p, n = p[front], n[front]
    elif name in sm.SHRUBS and sm.SHRUBS[name].back_from < 1.0:  # the twins come last
        fronts = 4 * sm.SHRUBS[name].cards
        assert len(p) > fronts and (n[fronts:][:, 1] > 0).mean() > 0.8
        p, n = p[:fronts], n[:fronts]
    far = np.hypot(p[:, 0], p[:, 2]) > 0.5 * np.hypot(p[:, 0], p[:, 2]).max()
    assert ((p[far][:, [0, 2]] * n[far][:, [0, 2]]).sum(axis=1) > 0).mean() > 0.9


def test_flowers_are_seasonal_parts_with_a_window() -> None:
    for name, f in sm.SHRUBS.items():
        if f.flowers:
            assert name in inst.FLOWER_KINDS
            b = ph.profile(f"shrub-{name.replace('_', '-')}")["blossom"]
            assert b["anchor"] == "solstice" and b["tint"] == "none"


@pytest.mark.parametrize("name", sorted(sm.ROSETTES))
def test_succulent_leaves_are_solid(models: dict[str, inst.Model], name: str) -> None:
    """Every leaf has an upper and a lower face, so it shows from below and from the
    side: the upper face looks up more than the lower."""
    leaves = next(p for p in models[name].parts if p.name.startswith("leaves"))
    f = sm.ROSETTES[name]
    per_face = 3 * (f.segments + 1)
    n = leaves.normals.reshape(f.leaves, 2, per_face, 3)
    assert (n[:, 0, :, 1].mean(axis=1) > n[:, 1, :, 1].mean(axis=1)).all()
    assert not inst.MATERIALS[leaves.name]["alpha"]


def test_drawn_cards() -> None:
    """Twig cards are cut out with their foot at the bottom; succulent skins are opaque."""
    for fname, make in sorted(sm.TEXTURES.items()):
        a = np.asarray(Image.open(BytesIO(make())).convert("RGBA"))[..., 3] > 127
        sp = fname.removeprefix("leaf_shrub_").removesuffix(".png")
        if sp in sm.ROSETTES or sp.startswith(("core", "stem_")):
            assert a.all(), fname
            continue
        if sp.startswith("twigs_"):  # thin, but thick enough to be seen
            assert 0.02 < a.mean() < 0.3 and a[-1, 200:312].any(), fname
            continue
        assert 0.1 < a.mean() < 0.85, fname
        if sp in sm.SHRUBS and not sm.TWIGS[sp].mosaic:
            assert a[-1, 200:312].any()  # the stem reaches the foot of the card


def test_deciduous_shrubs_have_a_winter_form() -> None:
    """A shrub whose profile drops its leaves keeps bare twigs that are no ``leaves`` part,
    in the full and the low model; an evergreen has none."""
    for name in sm.SHRUBS:
        pid = f"shrub-{name.replace('_', '-')}"
        deciduous = pid in ph.profile_ids() and ph.profile(pid)["habit"] == "deciduous"
        for n in (name, f"{name}_low") if name in sm.LOW else (name,):
            parts = {q.name for q in sm.MODELS[n]().parts}
            assert (f"twigs_shrub_{name}" in parts) == deciduous, n


# -- sizes and low versions (ADR 0132, second amendment) -----------------------------------


@pytest.mark.parametrize("name", BOTH)
def test_size_m_is_the_built_plant(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """``size_m.height`` is the height as built, before the model is scaled to 10 m, within
    8% (the outline is noisy); ``radius`` is the crown's at that height, within 1 cm."""
    built: dict[str, float] = {}
    model = sm.Builder.model

    def spy(self: sm.Builder, n: str, source: str) -> inst.Model:
        y = np.concatenate(
            [np.asarray(p)[:, 1] for k, v in self.parts.items() if k[:7] != "flower_" for p in v[0]]
        )
        built["height"] = float(y.max() - y.min())
        return model(self, n, source)

    monkeypatch.setattr(sm.Builder, "model", spy)
    m = sm.MODELS[name]()
    if name in sm.TREES:  # scaled to its record's height, so it states none
        assert "size_m" not in ENTRIES[name]
        return
    size = ENTRIES[name]["size_m"]
    assert built["height"] == pytest.approx(size["height"], rel=0.08)
    want = m.crown_radius_m * size["height"] / inst.REF_HEIGHT_M
    assert size["radius"] == pytest.approx(want, abs=0.01)
    assert (ENTRIES[name].get("size") == "tall") == (size["height"] > 1.0)


@pytest.mark.parametrize("name", sorted(sm.LOW))
def test_low_versions_stand_in_for_the_full_ones(models: dict[str, inst.Model], name: str) -> None:
    full, low = models[name], models[f"{name}_low"]
    assert low.triangles <= inst.LOW_MODEL_TRIANGLES < full.triangles
    assert {p.name for p in low.parts} == {p.name for p in full.parts}  # the same textures
    a, b = ENTRIES[name]["size_m"], ENTRIES[f"{name}_low"]["size_m"]
    assert a["height"] == b["height"]
    assert b["radius"] == pytest.approx(a["radius"], rel=0.2)


def test_the_library_passes_the_small_plant_check(models: dict[str, inst.Model]) -> None:
    tris = {n: m.triangles for n, m in models.items()}
    assert inst.check_small_plants(list(ENTRIES.values()), tris) == []


def test_the_small_plant_check_finds_each_fault() -> None:
    size = {"height": 1.0, "radius": 0.5}
    a: dict[str, Any] = {"name": "a", "kind": "shrub", "species": ["A b"], "size_m": size}
    low: dict[str, Any] = {"name": "a_low", "kind": "shrub", "size_m": size, "low_of": "a"}
    assert inst.check_small_plants([a, low], {"a_low": 300}) == []

    def faults(*models: dict[str, Any], **tris: int) -> str:
        return " | ".join(inst.check_small_plants(models, tris))

    assert "301 triangles" in faults(a, low, a_low=301)
    assert "is not a shrub model" in faults(low)
    assert "is not a shrub model" in faults({**a, "kind": "grass"}, low)
    assert "itself a low version" in faults(a, low, {**low, "name": "c", "low_of": "a_low"})
    assert "no species" in faults(a, {**low, "species": ["A c"]})
    assert "no species" in faults(a, {**low, "group": "g"})
    assert "already has the low version" in faults(a, low, {**low, "name": "c"})
    assert "size_m needs" in faults({**a, "size_m": {"height": 1.0}})
    assert "for small plants" in faults({**a, "kind": "tree"})


# -- evergreen garden and hedge shrubs -----------------------------------------------------


@pytest.mark.parametrize("name", ["buxus_ball", "pittosporum_ball"])
def test_a_clipped_ball_is_smooth(models: dict[str, inst.Model], name: str) -> None:
    """The cards lie along the surface: their middles keep to the outline, and each is
    within 40 degrees of flat on it. A ball needs no low version."""
    f, m = sm.SHRUBS[name], models[name]
    leaves = next(p for p in m.parts if p.name == f"leaves_shrub_{name}")
    k = f.height_m / inst.REF_HEIGHT_M
    quads = leaves.positions.reshape(-1, 4, 3).astype(np.float64) * k
    outer = quads[: round(len(quads) * (1 - f.inner))]
    mid = outer.mean(axis=1)
    y0 = f.height_m * f.foot
    crown = f.height_m - y0 - 0.4 * f.card_m[0]
    want = [sm._radius(f, (y - y0) / crown) for y in mid[:, 1]]
    high = mid[:, 1] > 0.15 * f.height_m  # the lowest cards lie on the ground
    off = np.abs(np.hypot(mid[:, 0], mid[:, 2]) - want)[high]
    assert np.percentile(off, 90) < 0.12 * f.width_m
    assert name not in sm.LOW and m.triangles <= inst.LOW_MODEL_TRIANGLES


def test_photinia_red_shoots_stand_up_in_spring_only(models: dict[str, inst.Model]) -> None:
    """The red is a seasonal part of its own, not a tint: red and green show together."""
    m = models["photinia"]
    red = next(p for p in m.parts if p.name == "flower_photinia")
    quads = red.positions.reshape(-1, 4, 3)
    up = quads[:, 2:].mean(axis=1)[:, 1] - quads[:, :2].mean(axis=1)[:, 1]
    assert (up > 0).all()
    entry = ENTRIES["photinia"]
    assert entry["evergreen"] and entry["flower"]["profile"] == "shrub-photinia"
    tex = np.asarray(Image.open(BytesIO(sm.TEXTURES["flower_photinia.png"]())).convert("RGBA"))
    r, g, b = tex[tex[..., 3] > 0][:, :3].astype(float).mean(axis=0)
    assert r > 1.8 * g and r > 1.8 * b


def test_the_hedge_shrubs_leave_the_tree_models_their_species() -> None:
    """A *Pittosporum* record in a tree inventory is still drawn as ``pittosporum_small``:
    the shrubs list the species, but taxa.json ``plants`` does not name them (a record has
    no reliable height to tell the two apart). A style names them."""
    trees = taxa.model_index(list(ENTRIES.values()))
    for name in ("pittosporum_kohuhu", "pittosporum_tobira"):
        (species,) = ENTRIES[name]["species"]
        assert trees[species] == "pittosporum_small"
    # desert shrubs are named: none of their genera is a street tree (ADR 0132, 31 Dec 2026)
    desert = {"brittlebush", "calotropis", "ruschia", "sagebrush"}
    # so are the town shrubs whose genus is never a street tree; a camellia or a rhododendron
    # in an inventory keeps its genus's tree model
    town = {"croton", "ixora", "lantana", "rosemary"}
    table = taxa.load_table()
    assert set(table.plants.values()) & set(sm.MODELS) == desert | town
    assert not {"Camellia", "Camellia japonica", "Rhododendron"} & set(table.plants)


def test_leaf_cards_are_single_sided(models: dict[str, inst.Model]) -> None:
    """The viewer lights the back of a double-sided card nearly black, which showed as
    blue-black patches on every shrub (29 Dec 2026). Only a bush one can see through has
    back twins."""
    for name, f in sm.SHRUBS.items():
        if name not in sm.LEAF_OF:
            assert inst.MATERIALS[f"leaves_shrub_{name}"]["double_sided"] is False, name
        assert f.backs == (f.core == 0), name


def test_the_core_is_closed(models: dict[str, inst.Model]) -> None:
    for name, f in sm.SHRUBS.items():
        if f.core:
            core = next(p for p in models[name].parts if "core" in p.name).positions
            top = core[core[:, 1] > core[:, 1].max() - 1e-4]
            wide = float(np.hypot(core[:, 0], core[:, 2]).max())
            assert float(np.hypot(top[:, 0], top[:, 2]).max()) < 0.05 * wide, name
