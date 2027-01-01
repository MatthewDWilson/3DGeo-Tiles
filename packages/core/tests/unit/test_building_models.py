# SPDX-License-Identifier: AGPL-3.0-or-later
"""The models of single buildings (ADR 0156): every model and its record."""

from __future__ import annotations

import itertools

import numpy as np
import pytest

from three_dgeo_tiles.buildings import models
from three_dgeo_tiles.buildings.models import mesh, walls

OPEN = ("CC0-1.0", "CC-BY-4.0", "CC-BY-3.0", "CC-BY-2.5", "CC-BY-2.0", "public domain")
#: A changed shape must be a decision: update this with the model.
DIGESTS = {
    "auckland_chief_post_office": "0f5cc14648999441",
    "auckland_customhouse": "5868be3ad004a411",
    "auckland_town_hall": "0f95c8337c8dff10",
    "beehive": "d1600c600a60801e",
    "christchurch_cathedral_2024": "9c01a4d69b2e90fe",
    "christchurch_cathedral_before_2011": "781f161de755ad12",
    "dunedin_law_courts": "9a5e806bcd14e2a2",
    "dunedin_station": "807a1ef02f83cd0c",
    "ferry_building_auckland": "4c0eee1c9b58366c",
    "first_church_otago": "3eab375a58bb2599",
    "good_shepherd_tekapo": "91c5eef6d5968ac2",
    "invercargill_water_tower": "d2cf5c06a84797d1",
    "hokitika_clock_tower": "9124decc38808683",
    "knox_church_dunedin": "4fb06b225aa50125",
    "larnach_castle": "68e3e99d33470830",
    "lyttelton_timeball": "bebabc19fb8fd924",
    "mona_vale": "c32cdde530ffba97",
    "national_tobacco_napier": "fb2d23fbcd5cbf1a",
    "old_bank_arcade_wellington": "3cbc65825f48a391",
    "old_government_buildings": "2c7f3bf70f81729b",
    "old_st_pauls_wellington": "f9edbf99f5b2ada4",
    "olveston": "906882966f6bc8ab",
    "otago_boys_high": "fc2833ce63a41cd6",
    "otago_clocktower": "e28429a273804df6",
    "parliament_house_wellington": "9a979480bb2b56a9",
    "parliamentary_library_wellington": "7eb16c1086c74ec5",
    "public_trust_wellington": "37b85b5ec9cc8811",
    "st_mary_of_the_angels_wellington": "4ed7b313a0a87d93",
    "st_marys_parnell": "e0a113db87419eb9",
    "old_government_house_auckland": "40cca29311979194",
    "highwic": "dd457281116e5ee2",
    "pah_homestead": "d567fcc4abb8ea61",
    "riccarton_house": "0f28b7d325e43448",
    "rotorua_bath_house": "bd26e648f1781016",
    "sacred_heart_timaru": "13b4e4e599e1af83",
    "sky_tower": "dd53224ae8aba9a2",
    "st_josephs_dunedin": "a75de9d304a0051c",
    "st_matthews_auckland": "2d104bf534ae923e",
    "st_patricks_auckland": "29d05a2c73f5728b",
    "st_patricks_oamaru": "e3da2bc73fc614e7",
    "stone_store_kerikeri": "3d98693b0496cafc",
    "victoria_clock_tower": "dfac15a2c7e4c39c",
    "wharf_office_wellington": "327fcd6017b3aa8b",
    "bond_store_wellington": "a2af573704b9a284",
    "our_city_christchurch": "2e830df922b52ee8",
    "hokitika_government_buildings": "34f086fe537755f4",
    "old_government_building_christchurch": "152a810e40393293",
    "alberton": "66834e8d138dc89a",
    "st_pauls_auckland": "8c588ac36d74c8f6",
    "st_marys_invercargill": "f6a5145f8c2fa7f4",
    "antigua_boat_sheds": "c477c6420924173b",
    "criterion_hotel_oamaru": "8f954e4158ab0f05",
    "landing_service_building_timaru": "e037b0b8229fa878",
    "st_gerards_wellington": "d88f871cef8f2389",
    "mansion_house_kawau": "fefcb4f08a8cd8ba",
    "mcleans_mansion": "eb1e521a17352dfc",
    "chief_post_office_christchurch": "f40bcc61a15f6700",
    "kemp_house_kerikeri": "c583070e0b109a23",
    "bank_of_otago_oamaru": "c08f498bb231e74e",
    "sign_of_the_kiwi": "9b0aa5d853c0d69d",
    "broadgreen_house": "f3714e9c717a239c",
    "melanesian_mission": "39ee7ab226b96b7b",
    "ophir_post_office": "2ff5e6130f8921a2",
    "puhoi_church": "7360c2bab4fd2b18",
    "reefton_courthouse": "bd534f6f689af422",
    "hokitika_customhouse": "d15ff70c09d431ff",
    "st_james_franz_josef": "487f9d391f22955a",
    "ewelme_cottage": "5b3cd047aebb68dc",
    "st_john_parnell": "cd454a4276dcdd8f",
    "minniesdale_chapel": "2b1fc69127af34a4",
    "ponsonby_post_office": "b2fef33ee6688004",
    "st_marys_hokitika": "b4c6c3b6793ea996",
    "esplanade_hotel": "b0aa031b2e35d92c",
    "moana_station": "8c460bdae3c9751d",
}


def test_every_model_has_a_digest_here() -> None:
    assert sorted(DIGESTS) == models.names()


@pytest.mark.parametrize("name", models.names())
def test_model_is_watertight_and_within_budget(name: str) -> None:
    m = models.build(name)
    assert 0 < m.triangles <= models.MAX_TRIANGLES
    for i, s in enumerate(m.solids):
        assert mesh.open_edges(s) == 0, (i, s.material)
        assert mesh.volume(s) > 0, (i, s.material)
        p = s.vertices[s.triangles]
        area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
        assert area.min() > 1e-6, (i, s.material, "a triangle without a surface has no normal")


@pytest.mark.parametrize("name", models.names())
def test_model_is_the_same_every_time(name: str) -> None:
    assert models.build(name).digest().startswith(DIGESTS[name])
    assert models.glb(name) == models.glb(name)


@pytest.mark.parametrize("name", models.names())
def test_record_matches_the_model(name: str) -> None:
    r, m = models.record(name), models.build(name)
    assert r.name == name == m.name
    lo, hi = m.bounds
    assert hi[2] == pytest.approx(r.height_m, abs=0.05)
    assert lo[2] < 0, "the foot goes below the anchor"
    from pyproj import Transformer

    a = r.anchor
    x, y = Transformer.from_crs("EPSG:4326", a.horizontal_crs, always_xy=True).transform(
        a.lon, a.lat
    )
    assert (x, y) == pytest.approx((a.easting, a.northing), abs=0.05)


@pytest.mark.parametrize("name", models.names())
def test_inputs_are_openly_licensed_and_traceable(name: str) -> None:
    r = models.record(name)
    assert r.ids.osm or r.ids.overture  # OpenStreetMap doesn't have every building
    assert r.ids.wikidata.startswith("Q")
    assert any(i.kind in ("lidar", "footprint") for i in r.inputs), "a measured input"
    for i in r.inputs:
        assert i.licence.startswith(OPEN), (i.title, i.licence)
        assert i.url.startswith("https://") and i.author and i.used_for
        assert i.kind != "photograph" or i.sha1
    assert r.decision.outcome != "do not use"
    assert r.decision.second_check or r.decision.open_points, "an unchecked record says so"


def test_sky_tower_matches_its_measurements() -> None:
    """The shaft is 12 m across, and the ring is the widest part, about 192 m up."""
    m = models.build("sky_tower")
    v = np.concatenate([s.vertices for s in m.solids])
    r, z = np.hypot(v[:, 0], v[:, 1]), v[:, 2]
    assert r.max() == pytest.approx(20.05, abs=0.01)
    assert z[r.argmax()] == pytest.approx(191.7, abs=0.5)
    tall = [s.vertices for s in m.solids if np.ptp(s.vertices[:, 2]) > 130]
    assert len(tall) == 1
    assert np.hypot(tall[0][:, 0], tall[0][:, 1]).max() == pytest.approx(6.02, abs=0.001)


def test_st_patricks_matches_its_measurements() -> None:
    """The spire stands on the anchor. The ridge is 17.1 m up, and runs east-south-east to
    44 m from the spire."""
    m = models.build("st_patricks_auckland")
    top = np.concatenate([s.vertices for s in m.solids if s.material == "cross"])
    assert np.hypot(*top[:, :2].mean(axis=0)) == pytest.approx(0, abs=0.01)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    assert slate[:, 2].max() == pytest.approx(17.12, abs=0.001)
    ridge = slate[slate[:, 2] > 17.119]
    end = ridge[np.hypot(ridge[:, 0], ridge[:, 1]).argmax()]
    assert np.hypot(end[0], end[1]) == pytest.approx(43.85, abs=0.01)
    assert np.degrees(np.arctan2(end[1], end[0])) == pytest.approx(158 - 180, abs=0.5)


def test_st_matthews_matches_its_measurements() -> None:
    """The tower's four pinnacles stand evenly around the anchor and end 42.95 m up; the
    nave's ridge is 24.5 m up."""
    m = models.build("st_matthews_auckland")
    v = np.concatenate([s.vertices for s in m.solids])
    tips = v[v[:, 2] > 42.9]
    assert np.hypot(*tips[:, :2].mean(axis=0)) == pytest.approx(0, abs=0.01)
    assert np.hypot(tips[:, 0], tips[:, 1]) == pytest.approx(3.24 * 2**0.5, abs=0.08)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    assert slate[:, 2].max() == pytest.approx(24.5, abs=0.001)


def test_dunedin_station_matches_its_measurements() -> None:
    """The flagpole stands on the anchor, the main roof's ridge is 15.8 m up, and the
    building is 125 m long."""
    m = models.build("dunedin_station")
    v = np.concatenate([s.vertices for s in m.solids])
    top = v[v[:, 2] > 41.3]
    assert np.hypot(*top[:, :2].mean(axis=0)) == pytest.approx(0, abs=0.01)
    a = np.radians(48.2)
    along = v[:, 0] * np.cos(a) + v[:, 1] * np.sin(a)
    assert np.ptp(along) == pytest.approx(124.75, abs=0.01)
    tile = np.concatenate([s.vertices for s in m.solids if s.material == "tile"])
    behind = tile[tile[:, 0] * np.cos(a) + tile[:, 1] * np.sin(a) < 1.0]
    assert behind[:, 2].max() == pytest.approx(18.08 - 2.3, abs=0.001)


def test_the_beehive_matches_its_measurements() -> None:
    """The top floor edge is 18.5 m from the axis, the terrace 27.6 m, and the roof ends
    49.26 m up."""
    m = models.build("beehive")
    v = np.concatenate([s.vertices for s in m.solids])
    r = np.hypot(v[:, 0], v[:, 1])
    assert r[np.isclose(v[:, 2], 45.56 - 10.6)].max() == pytest.approx(18.5, abs=0.001)
    assert r[np.isclose(v[:, 2], 16.54 - 10.6)].max() == pytest.approx(27.6, abs=0.001)
    assert v[(r > 8.5) & (r < 9.5), 2].max() == pytest.approx(59.86 - 10.6, abs=0.001)


def test_larnach_castle_matches_its_measurements() -> None:
    """The flagpole stands on the anchor, the turret ends 20.25 m up, and the front of the
    verandah is 26.25 m long."""
    m = models.build("larnach_castle")
    v = np.concatenate([s.vertices for s in m.solids])
    top = v[v[:, 2] > 24.1]
    assert np.hypot(*top[:, :2].mean(axis=0)) == pytest.approx(0, abs=0.01)
    basalt = np.concatenate([s.vertices for s in m.solids if s.material == "basalt"])
    assert basalt[:, 2].max() == pytest.approx(319.75 - 299.5, abs=0.001)
    a = np.radians(17.2)
    roof = next(s for s in m.solids if np.isclose(s.vertices[:, 2].min(), 306.7 - 299.5))
    assert np.ptp(roof.vertices @ [-np.sin(a), np.cos(a), 0]) == pytest.approx(26.25, abs=0.01)


def test_the_good_shepherd_matches_its_measurements() -> None:
    """The ridge is 6.03 m above the anchor, right over it, and the roof slopes 46 degrees."""
    m = models.build("good_shepherd_tekapo")
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    ridge = slate[np.isclose(slate[:, 2], 720.93 - 714.9)]
    assert np.hypot(*ridge[:, :2].mean(axis=0)) == pytest.approx(0, abs=0.03)
    a = np.radians(74.75)
    across = np.abs(slate @ [-np.sin(a), np.cos(a), 0])
    assert across.max() == pytest.approx(3.32, abs=0.001)
    low = slate[np.isclose(across, 3.32, atol=0.001), 2].max()
    assert (6.03 - low) / 3.32 == pytest.approx(1.042, abs=0.001)


def test_first_church_matches_its_measurements() -> None:
    """The spire stands on the anchor, and the ridge is 17.4 m up and ends 28.7 m from it,
    where the nave's rear gable stands."""
    m = models.build("first_church_otago")
    v = np.concatenate([s.vertices for s in m.solids])
    assert np.hypot(*v[v[:, 2] > 54.1][:, :2].mean(axis=0)) == pytest.approx(0, abs=0.01)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    assert slate[:, 2].max() == pytest.approx(32.2 - 14.8, abs=0.001)
    a = np.radians(24.6)
    along = slate[slate[:, 2] > 17.39] @ [-np.sin(a), np.cos(a), 0]
    assert along.min() == pytest.approx(-8.5 - 20.25, abs=0.01)


def test_the_ferry_building_matches_its_measurements() -> None:
    """The mast stands on the anchor, the roof's edge is 63.3 m long, and its flat middle is
    24.5 m up."""
    m = models.build("ferry_building_auckland")
    v = np.concatenate([s.vertices for s in m.solids])
    assert np.hypot(*v[v[:, 2] > 51.2][:, :2].mean(axis=0)) == pytest.approx(0, abs=0.01)
    tile = np.concatenate([s.vertices for s in m.solids if s.material == "tile"])
    assert tile[:, 2].max() == pytest.approx(24.48, abs=0.001)
    a = np.radians(-19.3)
    assert np.ptp(tile @ [np.cos(a), np.sin(a), 0]) == pytest.approx(63.3, abs=0.01)


def test_the_old_government_buildings_match_their_measurements() -> None:
    """The mast's foot is over the front, all 22 chimneys are 20.3 m high, and the eaves of
    the two long sides are 80.3 m apart."""
    m = models.build("old_government_buildings")
    a = np.radians(34.23)
    x = [np.cos(a), np.sin(a), 0.0]
    stacks = [s for s in m.solids if s.material == "chimney" and s.vertices[:, 2].max() > 20]
    assert len(stacks) == 22
    assert {round(float(s.vertices[:, 2].max()), 2) for s in stacks} == {20.3}
    roof = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    assert np.ptp(roof @ x) == pytest.approx(80.34, abs=0.01)
    top = np.concatenate([s.vertices for s in m.solids if s.material == "trim"])
    assert np.abs(top[top[:, 2] > 26.5] @ x).max() < 0.06


def test_old_st_pauls_matches_its_measurements() -> None:
    """The spire's axis from LiDAR and photographs, the ridges that cross at the anchor, and
    no roof where the vestry of 1944 stands, which is left out for its rights."""
    m = models.build("old_st_pauls_wellington")
    a = np.radians(-3.6)
    x, y = [np.cos(a), np.sin(a), 0.0], [-np.sin(a), np.cos(a), 0.0]
    metal = np.concatenate([s.vertices for s in m.solids if s.material == "metal"])
    assert metal[:, 2].max() == pytest.approx(21.33)
    assert (metal @ x).mean() == pytest.approx(-18.0, abs=0.05)
    assert (metal @ y).mean() == pytest.approx(5.28, abs=0.05)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    ridge = slate[np.isclose(slate[:, 2], 11.82, atol=0.001)]
    assert np.abs(ridge @ y).max() < 0.001
    room = np.concatenate([s.vertices for s in m.solids])
    u, v = room @ x + 1.55, room @ y - 0.88
    assert not ((u > 17.45) & (v > 2.0) & (v < 5.9)).any()


def test_st_mary_of_the_angels_matches_its_measurements() -> None:
    """The turrets at the height that LiDAR and photographs agree on, the ridge over the
    anchor, and the pinnacles 4.07 m apart."""
    m = models.build("st_mary_of_the_angels_wellington")
    a = np.radians(-7.887)
    x, y = [np.cos(a), np.sin(a), 0.0], [-np.sin(a), np.cos(a), 0.0]
    trim = np.concatenate([s.vertices for s in m.solids if s.material == "trim"])
    tips = trim[trim[:, 2] > 29.9]
    assert m.bounds[1][2] == pytest.approx(29.97)
    assert sorted({round(float(v)) for v in np.sign(tips @ y)}) == [-1, 1]
    assert np.abs(tips @ y).mean() == pytest.approx(8.7, abs=0.01)
    assert (tips @ x).mean() == pytest.approx(21.75, abs=0.01)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    ridge = slate[np.isclose(slate[:, 2], 18.85, atol=0.001)]
    assert np.abs(ridge @ y).max() < 0.001
    spikes = trim[np.isclose(trim[:, 2], 15.7, atol=0.001) & (np.abs(trim @ y) < 5.95)] @ x
    places = sorted({round(float(v) / 0.1) for v in spikes})
    middles = [v for i, v in enumerate(places) if i == 0 or v - places[i - 1] > 5]
    assert np.diff(middles) * 0.1 == pytest.approx([4.07] * 6, abs=0.15)


def test_parliamentary_library_matches_its_measurements() -> None:
    """The tops of the two entrance gables, their distance, the porch's front, and the
    tallest chimney, as LiDAR and photographs give them."""
    m = models.build("parliamentary_library_wellington")
    a = np.radians(-4.527)
    x, y = [np.cos(a), np.sin(a), 0.0], [-np.sin(a), np.cos(a), 0.0]
    points = np.concatenate([s.vertices for s in m.solids])
    assert m.bounds[1][2] == pytest.approx(39.2 - 16.6)
    tips = points[np.isclose(points[:, 2], 36.85 - 16.6, atol=0.001) & (points @ x > 20)]
    south, north = tips[tips @ y < 0], tips[tips @ x > 30]
    assert (south @ y).mean() == pytest.approx(-8.15, abs=0.01)
    assert (north @ y).mean() == pytest.approx(8.65, abs=0.01)
    assert (north @ x).mean() - (south @ x).mean() == pytest.approx(11.4, abs=0.01)
    dark = np.concatenate([s.vertices for s in m.solids if s.material == "dark"])
    assert (dark @ x).max() == pytest.approx(26.8, abs=0.01)


def test_parliament_house_matches_its_measurements() -> None:
    """The main cornice's outline and height, the eight columns north of the porch, and the
    four in the porch, evenly about the door."""
    m = models.build("parliament_house_wellington")
    a = np.radians(-3.0)
    x, y = [np.cos(a), np.sin(a), 0.0], [-np.sin(a), np.cos(a), 0.0]
    marble = np.concatenate([s.vertices for s in m.solids if s.material == "marble"])
    cornice = marble[np.isclose(marble[:, 2], 27.32 - 12.1, atol=0.001)]
    assert (cornice @ x).min() == pytest.approx(-38.2, abs=0.05)
    assert (cornice @ x).max() == pytest.approx(39.5, abs=0.05)
    assert (cornice @ y).max() == pytest.approx(37.2, abs=0.05)
    shafts = [s.vertices for s in m.solids if s.material == "column" and len(s.vertices) == 50]
    middles = np.array([v.mean(axis=0) for v in shafts])
    front = middles[middles @ x > 36]
    row = np.sort(front[(front @ y > -8) & (front @ y < 22)] @ y)
    assert len(row) == 8
    assert np.diff(row) == pytest.approx([4.07] * 7, abs=0.001)
    porch = np.sort(front[front @ y < -8] @ y)
    assert porch == pytest.approx([-26.9, -22.92, -17.92, -13.94], abs=0.001)


def test_public_trust_matches_its_measurements() -> None:
    """The dome over the corner, the three round gables, equally high, and the tower's
    windows, evenly about the entrance."""
    m = models.build("public_trust_wellington")
    a = np.radians(34.3)
    x, y = [np.cos(a), np.sin(a), 0.0], [-np.sin(a), np.cos(a), 0.0]
    dome = next(s.vertices for s in m.solids if s.material == "copper" and len(s.vertices) > 200)
    assert dome.mean(axis=0) @ x == pytest.approx(-20.62, abs=0.01)
    assert dome.mean(axis=0) @ y == pytest.approx(-3.55, abs=0.01)
    assert dome[:, 2].max() == pytest.approx(30.0 - 1.9, abs=0.001)
    glass = [s.vertices.mean(axis=0) for s in m.solids if s.material == "glass"]
    round_windows = [c for c in glass if abs(c[2] - (22.9 - 1.9)) < 0.001]
    assert len(round_windows) == 3
    street = sorted(float(c @ x) for c in round_windows)[1:]
    assert street == pytest.approx([-14.03, 9.46], abs=0.01)


def test_old_bank_arcade_matches_its_measurements() -> None:
    """The corner where LiDAR has it, the flagpole's top, and eleven pairs of chimney pots
    in two straight rows."""
    m = models.build("old_bank_arcade_wellington")
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(-43.2, abs=0.05)
    assert hi[2] == pytest.approx(28.35 - 2.6, abs=0.001)
    pots = np.array([s.vertices.mean(axis=0) for s in m.solids if s.material == "pots"])
    assert len(pots) == 22
    for deg, start, count in ((-68.7, (-19.39, -0.58), 12), (66.0, (4.21, -35.05), 10)):
        a = np.radians(deg)
        behind = -(pots[:, :2] - start) @ [np.sin(a), -np.cos(a)]
        assert np.sum(np.abs(behind - 0.8) < 0.01) == count / 2
        assert np.sum(np.abs(behind - 1.4) < 0.01) == count / 2


def test_auckland_town_hall_matches_its_measurements() -> None:
    """The flagpole over the tower where LiDAR has it, the great hall's ridge, and the four
    clock faces round the tower at one height."""
    m = models.build("auckland_town_hall")
    top = max(m.solids, key=lambda s: float(s.vertices[:, 2].max())).vertices
    assert top[:, 2].max() == pytest.approx(68.57 - 21.85, abs=0.001)
    assert top[:, :2].mean(axis=0) == pytest.approx([30.32, 44.07], abs=0.02)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    assert slate[:, 2].max() == pytest.approx(42.2 - 21.85, abs=0.001)
    dials = np.array([s.vertices.mean(axis=0) for s in m.solids if s.material == "dial"])
    assert len(dials) == 4
    assert np.ptp(dials[:, 2]) < 1e-6
    assert dials[:, :2].mean(axis=0) == pytest.approx([30.32, 44.07], abs=0.02)


def test_otago_clocktower_matches_its_measurements() -> None:
    """Four pinnacles and four clock faces round the tower, and the green roof's ridge at the
    height that LiDAR gives."""
    m = models.build("otago_clocktower")
    copper = np.concatenate([s.vertices for s in m.solids if s.material == "copper"])
    assert copper[:, 2].max() == pytest.approx(42.5 - 12.1, abs=0.001)
    dials = np.array([s.vertices.mean(axis=0) for s in m.solids if s.material == "dial"])
    assert len(dials) == 4
    assert np.ptp(dials[:, 2]) < 1e-6
    tips = [s.vertices for s in m.solids if s.material == "trim"]
    tips = [v for v in tips if v[:, 2].max() == pytest.approx(40.65 - 12.1, abs=0.001)]
    assert len(tips) == 4
    middle = np.mean([v.mean(axis=0)[:2] for v in tips], axis=0)
    assert middle == pytest.approx(dials[:, :2].mean(axis=0), abs=0.02)


def test_knox_church_dunedin_matches_its_measurements() -> None:
    """The spire over the anchor, four pinnacles round it at the height that LiDAR gives, and
    the ridge of the nave."""
    m = models.build("knox_church_dunedin")
    metal = np.concatenate([s.vertices for s in m.solids if s.material == "metal"])
    assert metal[:, :2].mean(axis=0) == pytest.approx([0.0, 0.0], abs=0.01)
    trim = [s.vertices for s in m.solids if s.material == "trim"]
    tips = [v for v in trim if v[:, 2].max() == pytest.approx(40.1 - 13.0, abs=0.001)]
    assert len(tips) == 4
    assert np.mean([v.mean(axis=0)[:2] for v in tips], axis=0) == pytest.approx([0, 0], abs=0.01)
    slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
    assert slate[:, 2].max() == pytest.approx(32.84 - 13.0, abs=0.001)


def test_victoria_clock_tower_matches_its_measurements() -> None:
    """Four clocks at one height round the axis, the gallery and the spire's top at the heights
    that LiDAR gives, and the way through the arches open on both axes."""
    m = models.build("victoria_clock_tower")
    ink = [s.vertices for s in m.solids if s.material == "ink"]
    clocks = np.concatenate([v for v in ink if v[:, 2].min() > 9.0])
    assert clocks[:, 2].mean() == pytest.approx(11.53 - 0.4, abs=0.1)
    assert clocks[:, :2].mean(axis=0) == pytest.approx([0.0, 0.0], abs=0.01)
    iron = [s.vertices for s in m.solids if s.material == "iron"]
    assert any(v[:, 2].max() == pytest.approx(12.93 - 0.4, abs=0.001) for v in iron)
    roof = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    assert roof[:, 2].max() == pytest.approx(19.68 - 0.4, abs=0.001)
    turn = np.radians(2.5)
    low = np.concatenate([s.vertices for s in m.solids if s.vertices[:, 2].max() < 2.0])
    across = np.abs(low[:, 0] * np.cos(turn) + low[:, 1] * np.sin(turn))
    assert across.min() > 0.9


def test_dunedin_law_courts_matches_its_measurements() -> None:
    """The tower's roof and pole, the crosses on the five gables and the ridges, at the heights
    that LiDAR gives, and the tower's middle where LiDAR has it."""
    m = models.build("dunedin_law_courts")
    pole = np.concatenate([s.vertices for s in m.solids if s.material == "white"])
    assert pole[:, 2].max() == pytest.approx(34.85 - 2.8, abs=0.001)
    turn = np.radians(160.76)
    middle = pole[:, :2].mean(axis=0)
    along = middle[0] * np.cos(turn) + middle[1] * np.sin(turn)
    back = -middle[0] * np.sin(turn) + middle[1] * np.cos(turn)
    assert (along, back) == pytest.approx((-1.54, -12.57), abs=0.02)
    slate = [s.vertices[:, 2].max() for s in m.solids if s.material == "slate"]
    assert max(slate) == pytest.approx(29.15 - 2.8, abs=0.001)
    assert sum(z == pytest.approx(17.8 - 2.8, abs=0.001) for z in slate) == 3
    stone = [s.vertices[:, 2].max() for s in m.solids if s.material == "stone"]
    assert sum(z == pytest.approx(19.05 - 2.8, abs=0.001) for z in stone) == 5


def test_otago_boys_high_matches_its_measurements() -> None:
    """The turrets of both towers, the ridges and the later roof at the heights that LiDAR gives,
    the pole in the middle of the front tower, and two sides that mirror each other."""
    m = models.build("otago_boys_high")
    turn = np.radians(71.07)
    pole = np.concatenate([s.vertices for s in m.solids if s.material == "white"])
    assert pole[:, 2].max() == pytest.approx(115.05 - 87.3, abs=0.001)
    x, y = pole[:, :2].mean(axis=0)
    assert x * np.cos(turn) + y * np.sin(turn) == pytest.approx(0.0, abs=0.01)
    assert -x * np.sin(turn) + y * np.cos(turn) == pytest.approx(-20.585, abs=0.01)
    tips = [s.vertices[:, 2].max() for s in m.solids if s.material == "ledge"]
    assert sum(z == pytest.approx(113.1 - 87.3, abs=0.001) for z in tips) == 4
    assert sum(z == pytest.approx(108.5 - 87.3, abs=0.001) for z in tips) == 4
    slate = [s.vertices[:, 2].max() for s in m.solids if s.material == "slate"]
    assert sum(z == pytest.approx(100.7 - 87.3, abs=0.001) for z in slate) == 2
    assert sum(z == pytest.approx(99.7 - 87.3, abs=0.001) for z in slate) == 1
    v = np.concatenate([s.vertices for s in m.solids if s.material == "wall"])
    across = v[:, 0] * np.cos(turn) + v[:, 1] * np.sin(turn)
    assert across.max() == pytest.approx(-across.min(), abs=0.001)


def test_auckland_customhouse_matches_its_measurements() -> None:
    """The dome, the three steep roofs and the main cornice at the heights that LiDAR gives,
    the pole in the middle of the tower, and the width between the ends of the front's cornice."""
    m = models.build("auckland_customhouse")
    assert m.bounds[1][2] == pytest.approx(41.75 - 6.5, abs=0.001)
    turn = np.radians(160.34)
    pole = next(s.vertices for s in m.solids if s.vertices[:, 2].max() == m.bounds[1][2])
    x, y = pole[:, :2].mean(axis=0)
    assert x * np.cos(turn) + y * np.sin(turn) == pytest.approx(0.0, abs=0.01)
    assert -x * np.sin(turn) + y * np.cos(turn) == pytest.approx(3.5 - 13.0, abs=0.01)
    slate = [s.vertices[:, 2].max() for s in m.solids if s.material == "slate"]
    assert sorted(slate) == pytest.approx([30.1 - 6.5] * 3 + [35.05 - 6.5], abs=0.001)
    cornice = [s.vertices for s in m.solids if s.material == "stone"
               and s.vertices[:, 2].max() == pytest.approx(23.1 - 6.5, abs=0.001)
               and s.vertices[:, 2].min() == pytest.approx(22.9 - 6.5, abs=0.001)]  # fmt: skip
    v = np.concatenate(cornice)
    along = v[:, 0] * np.cos(turn) + v[:, 1] * np.sin(turn)
    assert along.max() == pytest.approx(23.3, abs=0.05)
    assert along.min() == pytest.approx(-23.3, abs=0.05)


def test_auckland_chief_post_office_matches_its_measurements() -> None:
    """The domes and the flagpole at the heights that LiDAR gives, the distance between the
    towers, and the width and depth between the edges of the main cornice."""
    m = models.build("auckland_chief_post_office")
    assert m.bounds[1][2] == pytest.approx(34.1 - 3.2, abs=0.001)
    turn = np.radians(250.6)
    domes = [s.vertices for s in m.solids
             if s.vertices[:, 2].max() == pytest.approx(33.72 - 3.2, abs=0.001)]  # fmt: skip
    assert len(domes) == 2
    a, b = (v[v[:, 2].argmax(), :2] for v in domes)
    assert np.hypot(*(a - b)) == pytest.approx(2 * 22.25, abs=0.01)
    along = [float(p[0] * np.cos(turn) + p[1] * np.sin(turn)) for p in (a, b)]
    assert sorted(along) == pytest.approx([-22.25, 22.25], abs=0.01)
    edge = 20.1 - 3.2
    v = np.concatenate([s.vertices for s in m.solids
                        if np.isclose(s.vertices[:, 2], edge, atol=1e-3).any()])  # fmt: skip
    x = v[:, 0] * np.cos(turn) + v[:, 1] * np.sin(turn)
    y = -v[:, 0] * np.sin(turn) + v[:, 1] * np.cos(turn) + 21.0
    assert (x.min(), x.max()) == pytest.approx((-28.0, 28.0), abs=0.05)
    assert (y.min(), y.max()) == pytest.approx((-0.8, 43.2), abs=0.05)


def test_olveston_matches_its_measurements() -> None:
    """The heights of the chimneys and the tower, the ridge that LiDAR gives, and the
    distance between the entrance front's wall and the back of the wing."""
    m = models.build("olveston")
    turn = np.radians(69.97)
    c, s = np.cos(turn), np.sin(turn)
    tops = {round(float(v.vertices[:, 2].max()) + 71.25, 2) for v in m.solids}
    # the flagpole, the tower's chimney and its gables, and the west chimney
    assert {87.34, 84.93, 84.22, 84.47} <= tops
    tiles = np.concatenate([v.vertices for v in m.solids
                            if v.material == "tile" and len(v.triangles) == 16])  # fmt: skip
    ridge = tiles[np.isclose(tiles[:, 2] + 71.25, 82.43, atol=1e-3)]
    across = ridge[:, 0] * c + ridge[:, 1] * s
    assert (across.min(), across.max()) == pytest.approx((-4.14, 2.3), abs=0.01)
    walls = np.concatenate([v.vertices for v in m.solids if v.material == "wall"])
    along = -walls[:, 0] * s + walls[:, 1] * c
    # the front of the bays, and the west wall of the wing with its thin gable wall
    assert (along.min(), along.max()) == pytest.approx((-8.9 - 1.95, 23.35 + 0.04), abs=0.05)


def test_invercargill_water_tower_matches_its_measurements() -> None:
    """The heights of the ledges that LiDAR gives, the square foot and the round tank, and
    the door, which is on one side only."""
    m = models.build("invercargill_water_tower")
    turn = np.radians(-87.3)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 12.85], 1)

    stone, eaves, iron = points("stone"), points("eaves"), points("iron")
    for z in (17.7, 28.96, 30.72):  # both cornices and the ledge under the shaft
        assert np.isclose(stone[:, 2], z, atol=2e-3).any()
    lower = stone[np.isclose(stone[:, 2], 17.7, atol=2e-3)]
    assert np.abs(lower[:, :2]).max() == pytest.approx(6.22, abs=0.01)
    rim = eaves[np.isclose(eaves[:, 2], 44.84, atol=2e-3)]
    assert np.hypot(rim[:, 0], rim[:, 1]) == pytest.approx(5.0 / np.cos(np.pi / 16), abs=0.01)
    assert iron[:, 2].max() == pytest.approx(40.36, abs=0.01)
    door = points("door")
    assert door[:, 1].max() < -5.4 and np.abs(door[:, 0]).max() == pytest.approx(0.5, abs=0.01)


def test_stone_store_kerikeri_matches_its_measurements() -> None:
    """The eaves and the ridge that LiDAR gives, the chimney at the north end, and the three
    dormers, which are on the front only."""
    m = models.build("stone_store_kerikeri")
    turn = np.radians(93.86)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 3.5], 1)

    shingle, brick, board = points("shingle"), points("brick"), points("board")
    ridge = shingle[np.isclose(shingle[:, 2], 14.12, atol=2e-3)]
    assert (ridge[:, 0].min(), ridge[:, 0].max()) == pytest.approx((-4.19, 2.0), abs=0.01)
    assert (shingle[:, 0].min(), shingle[:, 0].max()) == pytest.approx((-9.35, 7.35), abs=0.01)
    assert (shingle[:, 1].min(), shingle[:, 1].max()) == pytest.approx((-5.02, 5.7), abs=0.01)
    assert brick[:, 0].min() > 5.7 and brick[:, 2].max() == pytest.approx(14.34, abs=0.01)
    assert board[:, 1].max() < -1.0  # nothing of a dormer on the back slope


def test_national_tobacco_napier_matches_its_measurements() -> None:
    """The parapets that LiDAR gives, the three steps of the right side, the flagpoles, and
    the arch in the middle of the entrance front."""
    m = models.build("national_tobacco_napier")
    turn = np.radians(145.5)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 3.3], 1)

    cream, white, flower = points("cream"), points("white"), points("flower")
    top = cream[np.isclose(cream[:, 2], 9.48, atol=2e-3)]
    corners = ((-3.9, -0.18), (3.7, -0.18), (4.68, 1.66), (6.6, 6.7), (9.28, 10.02), (-8.72, 1.66))
    for x, y in corners:
        assert np.hypot(top[:, 0] - x, top[:, 1] - y).min() < 0.01
    assert white[:, 2].max() == pytest.approx(15.32, abs=0.01)
    assert (flower[:, 0].min() + flower[:, 0].max()) / 2 == pytest.approx(-0.1, abs=0.02)


def test_hokitika_clock_tower_matches_its_measurements() -> None:
    """The four like sides, the heights that LiDAR gives, and the sizes from the photographs."""
    m = models.build("hokitika_clock_tower")
    turn = np.radians(-34.2)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2]], 1)

    red, olive, wall, copper = (points(k) for k in ("red", "olive", "wall", "copper"))
    cornice = red[red[:, 2] > 6.9]
    assert cornice[:, 2].max() == pytest.approx(7.46, abs=2e-3)
    arches = red[(red[:, 2] > 4.3) & (red[:, 2] < 5.2)]
    assert arches[:, 2].max() == pytest.approx(5.10, abs=0.01)
    assert copper[:, 2].min() == pytest.approx(9.19, abs=2e-3)
    for axis in (0, 1):  # like sides: the same reach each way
        for v, reach in ((cornice, 1.055), (arches, 1.29), (olive, 1.717), (wall, 1.85)):
            assert v[:, axis].max() == pytest.approx(reach, abs=0.003)
            assert v[:, axis].min() == pytest.approx(-reach, abs=0.003)


def test_sacred_heart_timaru_matches_its_measurements() -> None:
    """The heights that LiDAR gives, the widths from the photographs, and the like sides."""
    m = models.build("sacred_heart_timaru")
    turn = np.radians(90.9)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2]], 1)

    stone, copper, tile = (points(k) for k in ("stone", "copper", "tile"))
    ground = 20.6
    top = stone[np.abs(stone[:, 2] - (39.38 - ground)) < 1e-3]  # the towers' cornices
    assert np.abs(top[:, 0]).max() == pytest.approx(9.2 + 3.46, abs=2e-3)
    assert np.abs(top[:, 0]).min() == pytest.approx(9.2 - 3.46, abs=2e-3)
    assert (top[:, 1].min() + top[:, 1].max()) / 2 == pytest.approx(-20.83, abs=2e-3)
    assert tile[:, 2].max() == pytest.approx(38.82 - ground, abs=1e-3)
    dome = copper[np.hypot(copper[:, 0], copper[:, 1] - 4.0) < 7]
    assert dome[:, 2].max() == pytest.approx(49.3 - ground, abs=0.05)
    assert dome[:, 0].max() == pytest.approx(6.3, abs=0.05)
    front = stone[stone[:, 1] < 10]
    for z0, z1 in ((0.0, 14.0), (18.0, 27.0)):  # the south side mirrors the north side
        part = front[(front[:, 2] > z0) & (front[:, 2] < z1)]
        assert part[:, 0].max() == pytest.approx(-part[:, 0].min(), abs=2e-3)


def test_rotorua_bath_house_matches_its_measurements() -> None:
    """The heights that LiDAR gives, and what the two halves of the building share."""
    m = models.build("rotorua_bath_house")
    turn = np.radians(-91.67)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 284.75], 1)

    tile, render = points("tile"), points("render")
    hall = tile[(np.abs(tile[:, 0]) < 0.01) & (np.abs(tile[:, 1]) > 12)]
    assert hall[:, 2].max() == pytest.approx(305.8, abs=1e-3)
    for side, top in ((1, 296.37), (-1, 296.12)):
        end = tile[(tile[:, 0] * side > 50) & (tile[:, 0] * side < 53)]
        assert end[:, 2].max() == pytest.approx(top, abs=1e-3)
        for x in (27.1, 36.2):  # the ridges of the paired gables
            ridge = tile[np.abs(tile[:, 0] - side * x) < 1e-3]
            assert ridge[ridge[:, 1] < -19][:, 2].max() == pytest.approx(295.0, abs=1e-3)
    assert render[:, 0].max() == pytest.approx(-render[:, 0].min(), abs=2e-3)
    assert render[:, 2].min() == pytest.approx(280.9, abs=1e-3)


def _groups() -> dict[str, list[models.Record]]:
    out: dict[str, list[models.Record]] = {}
    for r in map(models.record, models.names()):
        if r.state:
            out.setdefault(r.state.group, []).append(r)
    return out


def test_the_states_of_a_building_can_take_each_others_place() -> None:
    """One default, one anchor and one set of ids for a building, and no two at one time."""
    groups = _groups()
    assert "christchurch-cathedral" in groups
    for name, records in groups.items():
        assert len(records) > 1, name
        states = [r.state for r in records if r.state]
        assert sum(s.default for s in states) == 1, name
        assert len({s.label for s in states}) == len(states), name
        first = records[0]
        for r in records[1:]:
            a, b = r.anchor, first.anchor
            for key in ("easting", "northing", "horizontal_crs", "vertical_crs", "height_m",
                        "height_reference"):  # fmt: skip
                assert getattr(a, key) == getattr(b, key), (name, key)
            assert r.ids == first.ids, name
        order = sorted(states, key=lambda s: s.from_)
        for old, new in itertools.pairwise(order):
            assert old.to is not None and old.to <= new.from_, name


@pytest.mark.parametrize(
    "change", [{"from": "1904-2"}, {"from": "2012", "to": "2011"}, {"to": "today"}, {"era": "x"}]
)
def test_a_state_needs_real_dates(change: dict[str, str]) -> None:
    good = {"group": "g", "label": "l", "from": "1904", "to": "2011-02-22", "default": True}
    assert models.State.model_validate(good).from_ == "1904"
    assert models.State.model_validate({**good, "to": None}).to is None
    with pytest.raises(ValueError, match=r"for State|before it begins"):
        models.State.model_validate({**good, **change})


def test_the_cathedral_matches_its_measurements() -> None:
    """The nave's ridge is 22.38 m up and runs over the anchor. The spire is 63 m high, 37.6 m
    west and 15.4 m north of it. The model of 2024 has the same roofs, but no spire."""
    whole = models.build("christchurch_cathedral_before_2011")
    now = models.build("christchurch_cathedral_2024")
    v = np.concatenate([s.vertices for s in whole.solids])
    assert v[v[:, 2] > 62.9][:, :2].mean(axis=0) == pytest.approx((-37.65, 15.42), abs=0.02)
    north = np.array([-np.sin(np.radians(0.2)), np.cos(np.radians(0.2)), 0])
    for m in (whole, now):
        slate = np.concatenate([s.vertices for s in m.solids if s.material == "slate"])
        ridge = slate[np.isclose(slate[:, 2], 22.38, atol=0.001)]
        assert np.abs(ridge @ north).min() == pytest.approx(0, abs=0.001)
        assert np.hypot(ridge[:, 0], ridge[:, 1]).max() == pytest.approx(38.7, abs=0.5)
    assert now.bounds[1][2] == pytest.approx(25.25, abs=0.001)
    assert now.bounds[0][0] > whole.bounds[0][0] + 6, "the tower and west porch are gone"


def test_a_prism_with_a_hollow_corner_has_flat_ends_of_the_right_size() -> None:
    """The first corner of this step can't see all of it, so the triangles of its ends must
    start from another corner."""
    step = [(3.0, 0.0), (3.0, 1.0), (1.0, 1.0), (1.0, 3.0), (0.0, 3.0), (0.0, 0.0)]
    for section in (step, step[::-1]):
        for axis in ("x", "y"):
            m = mesh.Model("step")
            m.prism("a", section, axis, 0.0, 2.0)
            (solid,) = m.solids
            corners = solid.vertices[solid.triangles]
            twice = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
            along = 0 if axis == "x" else 1
            assert np.abs(twice[:, along]).sum() / 2 == pytest.approx(2 * 5.0)
            assert mesh.volume(solid) == pytest.approx(10.0)
            assert mesh.open_edges(solid) == 0


def test_a_section_that_no_corner_sees_all_of_is_refused() -> None:
    comb = [(0.0, 0.0), (7.0, 0.0), (7.0, 3.0), (6.0, 3.0), (6.0, 1.0), (4.0, 1.0), (4.0, 3.0),
            (3.0, 3.0), (3.0, 1.0), (1.0, 1.0), (1.0, 3.0), (0.0, 3.0)]  # fmt: skip
    with pytest.raises(ValueError, match="no corner"):
        mesh.Model("comb").prism("a", comb, "x", 0.0, 1.0)


def test_a_prism_faces_outwards_either_way_round() -> None:
    """The section's direction, the axis and the order of the ends don't matter."""
    square = [(0.0, 0.0), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)]
    for axis in ("x", "y"):
        for section in (square, square[::-1]):
            for lo, hi in ((0.0, 3.0), (3.0, 0.0)):
                m = mesh.Model("p")
                m.prism("a", section, axis, lo, hi)
                assert mesh.open_edges(m.solids[0]) == 0
                assert mesh.volume(m.solids[0]) == pytest.approx(6.0)


def test_a_tapered_shaft_has_the_width_between_its_faces() -> None:
    m = mesh.Model("t")
    m.tapered("a", (5.0, 1.0), [(1.0, 0.0), (1.0, 2.0)])
    lo, hi = m.bounds
    assert (hi - lo) == pytest.approx((2.0, 2.0, 2.0))
    assert mesh.volume(m.solids[0]) == pytest.approx(8.0)
    m.tapered("a", (0.0, 0.0), [(1.0, 0.0), (0.5, 2.0)], 8)
    assert mesh.open_edges(m.solids[1]) == 0
    assert np.ptp(m.solids[1].vertices[:, 0]) == pytest.approx(2.0)


def test_a_placed_model_turns_about_its_new_origin() -> None:
    m = mesh.Model("t")
    m.tapered("a", (5.0, 1.0), [(1.0, 0.0), (1.0, 2.0)])
    m.tapered("a", (7.0, 1.0), [(0.1, 0.0), (0.1, 1.0)])
    p = m.placed(90.0, (5.0, 1.0))
    assert p.solids[0].vertices.mean(axis=0) == pytest.approx((0, 0, 1))
    assert p.solids[1].vertices.mean(axis=0) == pytest.approx((0, 2, 0.5))
    assert all(mesh.volume(s) > 0 for s in p.solids)
    low = m.placed(90.0, (5.0, 1.0), datum=2.0)
    for lowered, whole in zip(low.solids, p.solids, strict=True):
        np.testing.assert_allclose(lowered.vertices, whole.vertices - [0, 0, 2.0])


def test_open_edges_finds_a_hole_and_a_flipped_triangle() -> None:
    m = mesh.Model("x")
    m.turned("a", [(1.0, 0.0), (1.0, 2.0)], 8)
    s = m.solids[0]
    assert mesh.open_edges(s) == 0
    assert mesh.volume(s) == pytest.approx(2 * 8 * 0.5 * np.sin(np.pi / 4), abs=1e-3)
    assert mesh.open_edges(mesh.Solid("a", s.vertices, s.triangles[1:])) == 3
    flipped = s.triangles.copy()
    flipped[0] = flipped[0][::-1]
    assert mesh.open_edges(mesh.Solid("a", s.vertices, flipped)) > 0


def test_unknown_model_is_named_in_the_error() -> None:
    with pytest.raises(KeyError, match="sky_tower"):
        models.build("no_such_building")


@pytest.mark.parametrize(
    "change", [{"opt_in": False}, {"remove_on_request": False}, {"release_alone": "yes"}]
)
def test_a_design_in_copyright_keeps_the_owners_conditions(change: dict[str, object]) -> None:
    doc = models.record("sky_tower").decision.model_dump()
    models.Decision.model_validate(doc)
    with pytest.raises(ValueError, match="owner's conditions"):
        models.Decision.model_validate({**doc, **change})


def test_riccarton_house_matches_its_measurements() -> None:
    """The heights that LiDAR gives for the ridges and the chimneys."""
    m = models.build("riccarton_house")
    turn = np.radians(179.54)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 11.35], 1)

    roof, brick, pot = points("shingle"), points("brick"), points("pot")
    assert roof[:, 2].max() == pytest.approx(22.62, abs=1e-3)
    for x in (-4.6, 4.6):  # the two front gables
        ridge = roof[(np.abs(roof[:, 0] - x) < 0.01) & (roof[:, 1] < -6)]
        assert ridge[:, 2].max() == pytest.approx(21.63, abs=1e-3)
    for x, y, top in ((-9.78, -1.02, 22.35), (-13.85, 9.2, 22.4), (2.76, 12.26, 23.95)):
        near = pot[np.hypot(pot[:, 0] - x, pot[:, 1] - y) < 0.7]
        assert near[:, 2].max() == pytest.approx(top, abs=1e-3)
    low = brick[np.hypot(brick[:, 0] - 17.3, brick[:, 1] - 18.95) < 0.8]
    assert low[:, 2].max() == pytest.approx(17.7, abs=1e-3)


def test_old_government_house_matches_its_measurements() -> None:
    """The heights and distances that LiDAR gives for the cornice, the roofs and the arch."""
    m = models.build("old_government_house_auckland")
    turn = np.radians(125.95)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 38.1], 1)

    roof, trim = points("roof"), points("trim")
    assert roof[:, 2].max() == pytest.approx(50.35, abs=1e-2)  # the arched gable
    main = roof[np.abs(np.abs(roof[:, 0]) - 11.1) < 0.01]
    assert main[:, 2].max() == pytest.approx(50.21, abs=1e-3)
    assert np.abs(roof[:, 0]).max() == pytest.approx(23.6, abs=1e-3)  # both wings
    cornice = trim[np.abs(trim[:, 2] - 48.25) < 1e-3]
    assert cornice[:, 0].min() == pytest.approx(-16.41, abs=1e-3)
    assert cornice[:, 0].max() == pytest.approx(16.41, abs=1e-3)
    assert cornice[:, 1].min() == pytest.approx(-0.74, abs=1e-3)


def test_pah_homestead_matches_its_measurements() -> None:
    """The heights and distances that LiDAR gives for the roofs, the tower and the verandah."""
    m = models.build("pah_homestead")
    turn = np.radians(-73.1)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 85.75], 1)

    slate, iron = points("slate"), points("iron")
    assert slate[:, 2].max() == pytest.approx(104.34, abs=1e-3)  # under the tower's lantern
    house = slate[(np.abs(slate[:, 2] - 95.10) < 1e-3) & (slate[:, 0] > -12)]
    assert house[:, 0].min() == pytest.approx(-10.77, abs=1e-3)
    assert house[:, 0].max() == pytest.approx(11.6, abs=1e-3)
    assert house[:, 1].min() == pytest.approx(0.55, abs=1e-3)
    verandah = iron[(iron[:, 0] > -14) & (iron[:, 2] < 92)]
    assert verandah[:, 0].max() == pytest.approx(9.9 + 6.28, abs=0.05)  # the bow of the south end
    assert verandah[:, 1].max() == pytest.approx(22.26 + 6.28, abs=0.05)  # the bow of the garden
    assert verandah[:, 2].min() == pytest.approx(89.82, abs=0.03)


def test_highwic_matches_its_measurements() -> None:
    """The heights and distances that LiDAR gives for the slate roofs."""
    m = models.build("highwic")
    turn = np.radians(176.4)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 74.35], 1)

    slate, old = points("slate"), points("old slate")
    east = slate[slate[:, 2] > 83.3]
    assert east[:, 2].max() == pytest.approx(83.38, abs=1e-3)  # the ridge of the east block
    assert np.unique(east[:, 0].round(3)).tolist() == [-6.6]
    assert east[:, 1].min() == pytest.approx(-0.38, abs=1e-3)
    assert old[:, 2].max() == pytest.approx(83.07, abs=1e-3)  # the ridge of the south block
    ridge = old[old[:, 2] > 83.0]
    assert ridge[:, 1].mean() == pytest.approx(20.45, abs=1e-3)
    brick = points("brick")
    assert brick[:, 0].max() == pytest.approx(17.66, abs=1e-3)  # the chimney on the west wall


def test_st_marys_parnell_matches_its_measurements() -> None:
    """The heights and distances that LiDAR gives for the roofs and the walls."""
    m = models.build("st_marys_parnell")
    turn = np.radians(181.96)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 67.15], 1)

    slate, wall = points("slate"), points("wall")
    ridge = slate[slate[:, 2] > 81.97]
    assert ridge[:, 2].max() == pytest.approx(81.98, abs=1e-3)  # the ridge of the nave
    assert np.unique(ridge[:, 0].round(3)).tolist() == [0.53]
    assert ridge[:, 1].max() == pytest.approx(39.9, abs=1e-3)  # where the chancel's end begins
    assert wall[:, 1].max() == pytest.approx(43.73, abs=0.05)  # the south wall
    assert wall[:, 1].min() == pytest.approx(-4.75, abs=1e-3)  # the porch
    assert wall[:, 0].min() == pytest.approx(-8.42, abs=1e-3)  # the east aisle
    assert wall[:, 0].max() == pytest.approx(12.95, abs=1e-3)  # the north-west wing


def test_st_patricks_oamaru_matches_its_measurements() -> None:
    """The heights and distances that LiDAR gives for the roofs and the domes."""
    m = models.build("st_patricks_oamaru")
    turn = np.radians(71.71)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 16.1], 1)

    roof, dome = points("iron"), points("dome")
    ridge = roof[roof[:, 2] > 30.98]
    assert ridge[:, 2].max() == pytest.approx(30.985, abs=1e-3)  # the ridge of the nave
    assert abs(ridge[:, 0]).max() < 1e-3
    assert abs(roof[:, 0]).max() == pytest.approx(8.73, abs=1e-3)  # the eaves of the aisles
    large = dome[dome[:, 2] > 38.5]
    assert large[:, 2].max() == pytest.approx(43.05, abs=1e-3)
    assert large[:, 1].mean() == pytest.approx(32.03, abs=1e-2)  # the middle of the main dome
    small = dome[(dome[:, 2] < 36) & (dome[:, 0] > 0)]
    assert (small[:, 0].min() + small[:, 0].max()) / 2 == pytest.approx(9.30, abs=1e-3)
    assert m.bounds[1][2] + 16.1 == pytest.approx(47.53, abs=0.02)  # the copper cross


def test_st_josephs_dunedin_matches_its_measurements() -> None:
    """The heights and distances that LiDAR gives for the roofs, the towers and the gables."""
    m = models.build("st_josephs_dunedin")
    turn = np.radians(69.6)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 51.8], 1)

    slate, cement, cross = points("slate"), points("cement"), points("cross")
    ridge = slate[slate[:, 2] > 71]
    assert ridge[:, 2].max() == pytest.approx(71.14, abs=1e-3)  # the ridge of the nave
    assert abs(ridge[:, 0]).max() < 1e-3
    tips = cement[cement[:, 2] > 76.57]
    assert tips[:, 2].max() == pytest.approx(76.58, abs=1e-3)  # the eight pinnacles
    for x in (-9.87, -5.84, 5.84, 9.87):
        assert abs(tips[:, 0] - x).min() < 0.05
    assert tips[:, 1].min() == pytest.approx(0.54, abs=0.05)
    assert tips[:, 1].max() == pytest.approx(4.57, abs=0.05)
    front, back = cross[cross[:, 1] < 5], cross[cross[:, 1] > 36]
    assert front[:, 2].max() == pytest.approx(74.05, abs=1e-3)
    assert back[:, 2].max() == pytest.approx(73.42, abs=1e-3)
    assert m.bounds[1][2] + 51.8 == pytest.approx(76.58, abs=0.02)


def test_mona_vale_matches_its_measurements() -> None:
    """The heights and places that LiDAR gives for the ridges, the porch and the chimneys."""
    m = models.build("mona_vale")
    turn = np.radians(155.0)
    c, s = np.cos(turn), np.sin(turn)

    def points(material: str) -> np.ndarray:
        v = np.concatenate([q.vertices for q in m.solids if q.material == material])
        return np.stack([v[:, 0] * c + v[:, 1] * s, v[:, 1] * c - v[:, 0] * s, v[:, 2] + 9.8], 1)

    tile, brick, roofing = points("tile"), points("brick"), points("roofing")
    assert tile[:, 2].max() == pytest.approx(20.66, abs=1e-3)  # the cross ridge
    for x, z in ((-5.65, 19.62), (5.45, 19.64), (0.0, 17.84)):  # the three garden gables
        front = tile[(abs(tile[:, 0] - x) < 0.01) & (tile[:, 1] < 0)]
        assert front[:, 2].max() == pytest.approx(z, abs=1e-3)
    assert tile[:, 1].min() == pytest.approx(-0.62, abs=1e-3)
    wing = tile[abs(tile[:, 0] + 5.8) < 0.01]
    assert wing[:, 1].max() == pytest.approx(23.68, abs=1e-3)  # the end of the south wing
    assert brick[:, 2].max() == pytest.approx(23.15, abs=1e-3)  # the middle chimney
    west = brick[(brick[:, 0] > 8.5) & (brick[:, 2] > 20)]
    assert west[:, 2].max() == pytest.approx(21.6, abs=1e-3)
    porch = roofing[roofing[:, 0] > 9]
    assert porch[:, 2].max() == pytest.approx(13.92, abs=1e-3)
    assert m.bounds[1][2] + 9.8 == pytest.approx(23.15, abs=0.02)


def test_lyttelton_timeball_matches_its_measurements() -> None:
    """The heights that LiDAR gives, and the widths from the photographs."""
    m = models.build("lyttelton_timeball")
    v = np.concatenate([q.vertices for q in m.solids])
    z, r = v[:, 2] + 86.2, np.hypot(v[:, 0], v[:, 1])
    ball = np.concatenate([q.vertices for q in m.solids if q.material in ("ball", "yellow")])
    assert (ball[:, 2].max() + ball[:, 2].min()) / 2 + 86.2 == pytest.approx(100.37, abs=0.01)
    middle = (ball[:, :2].max(0) + ball[:, :2].min(0)) / 2
    wide = np.hypot(*(ball[:, :2] - middle).T).max()
    assert wide == pytest.approx(0.756 * np.cos(np.radians(9)), abs=0.01)  # its widest ring
    coping = np.concatenate([q.vertices for q in m.solids if q.material == "stone"])
    assert coping[:, 2].max() + 86.2 == pytest.approx(99.3, abs=0.01)
    corner = 1 / np.cos(np.pi / 8)
    assert np.hypot(coping[:, 0], coping[:, 1]).max() == pytest.approx(1.943 * corner, abs=0.01)
    shaft = r[(z > 89) & (z < 95)]  # with the concrete, which stands proud of the stone
    assert 1.65 < shaft.max() < 2.1
    assert m.bounds[1][2] + 86.2 == pytest.approx(105.88, abs=0.02)


def test_wharf_office_matches_its_measurements() -> None:
    """The corners of the cornice from LiDAR, and the heights of the bands and the domes."""
    m = models.build("wharf_office_wellington")
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("stucco", "copper", "plinth")}  # noqa: E501  # fmt: skip
    lip = v["stucco"][np.isclose(v["stucco"][:, 2] + 2.0, 18.1, atol=1e-3)][:, :2]
    corners = [(-9.67, -22.42), (-10.36, -4.82), (-10.25, -8.1), (-9.92, -2.51), (-9.33, 14.71), (-6.77, 34.53)]  # noqa: E501  # fmt: skip
    for x, y in corners:
        assert np.hypot(lip[:, 0] - x, lip[:, 1] - y).min() < 0.03
    parapet = v["stucco"][v["stucco"][:, 0] < 10, 2].max() + 2.0
    assert parapet == pytest.approx(19.45, abs=0.01)
    assert v["plinth"][:, 2].max() + 2.0 == pytest.approx(2.82, abs=0.01)
    south, north = (v["copper"][s * v["copper"][:, 1] > 0] for s in (-1, 1))
    for dome, x, y, top in ((south, 13.555, -30.634, 21.55), (north, -1.65, 43.6, 22.2)):
        assert (dome[:, :2].max(0) + dome[:, :2].min(0)) / 2 == pytest.approx([x, y], abs=0.03)
        wide = dome[np.hypot(dome[:, 0] - x, dome[:, 1] - y) > 0.025]  # without the rod on top
        assert wide[:, 2].max() + 2.0 == pytest.approx(top, abs=0.01)
    assert m.bounds[1][2] + 2.0 == pytest.approx(23.6, abs=0.01)


def test_bond_store_matches_its_measurements() -> None:
    """The cornice, the roof's edge, the dormers and the flagpoles from LiDAR, in the building's
    own axes: x to the south along the west front, y to the back."""
    m = models.build("bond_store_wellington").placed(-277.33, (0, 0), -1.85)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("trim", "kerb", "iron_roof", "pole", "red")}  # noqa: E501  # fmt: skip
    lip = v["trim"][np.isclose(v["trim"][:, 2], 12.72, atol=1e-3)][:, :2] + [-1.57, -0.43]
    assert lip.min(0) == pytest.approx([-30.25, -8.24], abs=0.01)
    assert lip.max(0) == pytest.approx([27.1, 7.38], abs=0.01)
    length = lip[:, 0].max() - lip[:, 0].min()
    assert length == pytest.approx(57, abs=0.5), "Heritage New Zealand gives 57 m"
    assert v["kerb"][:, 2].max() == pytest.approx(19.05, abs=0.01)
    peaks = {round(float(z), 2) for z in v["iron_roof"][:, 2]}
    assert {16.25, 16.42, 16.8} <= peaks
    tops = v["pole"][v["pole"][:, 2] > 22][:, 2]
    assert {round(float(z), 1) for z in tops} == {22.2, 22.3, 22.4, 23.7}
    assert v["red"][:, 0].max() - 1.57 < -29.5, "the red arch is on the north side"
    assert m.bounds[1][2] == pytest.approx(23.7, abs=0.01)


def test_our_city_matches_its_measurements() -> None:
    """The ridges and the gutter from LiDAR, and the turret and the porch from the photographs,
    in the building's own axes: x to the east along the south front, y to the back."""
    m = models.build("our_city_christchurch").placed(-0.5, (0, -1), -3.75)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("tile", "gutter", "paving", "mould", "stone")}  # noqa: E501  # fmt: skip
    west = v["tile"][v["tile"][:, 0] < -4.9]
    ridge = west[west[:, 2] > 18.5]
    assert ridge[:, 0] == pytest.approx(-5.05, abs=0.02)
    assert ridge[:, 2] == pytest.approx(18.85, abs=0.01)
    ranges = {round(float(z), 2) for z in v["tile"][:, 2]}
    assert {16.05, 16.08} <= ranges, "the ridges of the other three ranges"
    east = v["gutter"][(v["gutter"][:, 0] > 10.4) & (v["gutter"][:, 1] > 0)]
    assert east[:, 2].max() == pytest.approx(12.30, abs=0.06), "the gutter's edge in LiDAR"
    porch = v["paving"][(abs(v["paving"][:, 0] - 4.6) < 2.4) & (v["paving"][:, 1] < -6.2)]
    assert porch[porch[:, 2] < 7][:, 2].max() == pytest.approx(4.57, abs=0.05)
    top = v["mould"][v["mould"][:, 2].argmax()]
    assert top == pytest.approx([8.43, -7.11, 22.14], abs=0.03), "the tip of the spire"
    urn = v["stone"][(v["stone"][:, 0] > 9.9) & (v["stone"][:, 2] > 17)]
    assert urn[:, 1].mean() == pytest.approx(8.24, abs=0.05), "the east gable's middle"


def test_hokitika_government_buildings_match_their_measurements() -> None:
    """The ridge, the eaves and the parapets from LiDAR, and the ledge, the glass and the door
    from the photographs, in the building's own axes: x along the front, y to the back."""
    m = models.build("hokitika_government_buildings").placed(124.0, (0, 0), 0)
    m = m.placed(0, (1.25, 0), -2.35)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("stone", "iron_roof", "glass", "door", "sash")}  # noqa: E501  # fmt: skip
    roof = v["iron_roof"]
    assert roof[:, 2].max() == pytest.approx(14.15, abs=0.02), "the ridges"
    long = roof[(roof[:, 2] > 14) & (roof[:, 1] < -1) & (roof[:, 1] > -2)]
    assert long[:, 1] == pytest.approx(-1.44, abs=0.05), "the long ridge"
    parapet = v["stone"][v["stone"][:, 2] > 12.85]
    assert parapet[:, 2].max() == pytest.approx(13.16, abs=0.03)
    ends = parapet[parapet[:, 1] > -6]
    assert ends[:, 1].max() == pytest.approx(-3.8, abs=0.05), "where the ends' parapets stop"
    middle = (parapet[:, 0].min() + parapet[:, 0].max()) / 2
    assert middle == pytest.approx(-1.25, abs=0.03)
    door = v["door"]
    assert [door[:, 0].min(), door[:, 0].max()] == pytest.approx([-2.05, -0.45], abs=0.02)
    assert door[:, 2].max() == pytest.approx(4.7, abs=0.03)
    assert v["sash"][:, 2].max() == pytest.approx(18.5, abs=0.01), "the flagpole"


def test_old_government_building_christchurch_matches_its_measurements() -> None:
    """The roofs, the parapets and the back walls from LiDAR, and the windows and the brick from
    the photographs, in the building's own axes: x along the front, y to the back."""
    m = models.build("old_government_building_christchurch").placed(-180.40, (0, 0), 0)
    m = m.placed(0, (0, 0), -5.35)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("cream", "roof", "brick", "glass", "render")}  # noqa: E501  # fmt: skip
    cream, roof, brick = v["cream"], v["roof"], v["brick"]
    assert cream[:, 2].max() == pytest.approx(27.78, abs=0.03), "the block behind the pediment"
    ends = cream[np.abs(cream[:, 0]) > 30]
    assert ends[:, 2].max() == pytest.approx(26.33, abs=0.02), "the parapets of the ends"
    assert [ends[:, 0].min(), ends[:, 0].max()] == pytest.approx([-40.05, 40.05], abs=0.02)
    assert roof[:, 2].max() == pytest.approx(27.23, abs=0.02), "the storey on the roof"
    assert [brick[:, 0].min(), brick[:, 0].max()] == pytest.approx([-39.25, 39.25], abs=0.02)
    assert [brick[:, 1].min(), brick[:, 1].max()] == pytest.approx([-12.76, 12.15], abs=0.02)
    assert brick[:, 2].max() == pytest.approx(21.65, abs=0.02)
    assert v["render"][:, 2].max() == pytest.approx(30.12, abs=0.02), "the chimneys"
    # the end roofs lie open behind their parapets, 0.5 m below the top of the cornice
    for x in (-34.0, 34.0):
        over = [q for q in m.solids if q.vertices[:, 0].min() < x < q.vertices[:, 0].max() and q.vertices[:, 1].min() < -9.0 < q.vertices[:, 1].max()]  # noqa: E501  # fmt: skip
        assert max(q.vertices[:, 2].max() for q in over) == pytest.approx(23.06, abs=0.03)


def test_alberton_matches_its_measurements() -> None:
    """The roofs, towers and chimneys from LiDAR, and the verandahs from the photographs, in the
    house's own axes: x along the front, y to the back."""
    m = models.build("alberton").placed(-131.4, (0, 0), 0).placed(0, (0, 0), -57.9)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("roof", "tower roof", "iron", "brick", "ledge")}  # noqa: E501  # fmt: skip
    assert v["roof"][:, 2].max() == pytest.approx(67.68, abs=0.02), "the main ridge"
    assert [v["roof"][:, 0].min(), v["roof"][:, 0].max()] == pytest.approx([-12.62, 8.8], abs=0.02)
    assert v["roof"][:, 1].min() == pytest.approx(-12.0, abs=0.02), "the edge of the front verandah"
    towers = [q.vertices for q in m.solids if q.material == "tower roof"]
    middles = sorted((float(t[:, 0].mean()), float(t[:, 1].mean())) for t in towers)
    want = [(-6.86, -10.62), (7.4, -1.65), (7.44, -10.62)]
    assert np.array(middles) == pytest.approx(np.array(want), abs=0.02)
    for t in towers:
        assert t[:, 2].max() == pytest.approx(67.08, abs=0.02)
    assert v["iron"][:, 2].max() == pytest.approx(68.24, abs=0.02)
    assert v["brick"][:, 2].max() == pytest.approx(68.55, abs=0.02)
    assert v["ledge"][:, 2].max() == pytest.approx(61.43, abs=0.02), "the edge of the upper floor"


def test_st_pauls_auckland_matches_its_measurements() -> None:
    """The roofs, gables, crosses and pinnacles from LiDAR, and the rose window and the doors from
    the photographs, in the church's own axes: x along the front, y to the back."""
    m = models.build("st_pauls_auckland").placed(-230.96, (0, 0), 0).placed(0, (0, 0), -47.4)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("tile", "weathered", "glass", "door", "iron")}  # noqa: E501  # fmt: skip
    nave = v["tile"][v["tile"][:, 1] < 9.0]
    assert nave[:, 2].max() == pytest.approx(65.82, abs=0.02), "the ridge of the nave"
    assert nave[:, 1].min() == pytest.approx(-17.95, abs=0.02)
    chancel = v["tile"][(v["tile"][:, 1] > 20) & (abs(v["tile"][:, 0]) < 5)]
    assert chancel[:, 2].max() == pytest.approx(64.95, abs=0.02), "the ridge of the chancel"
    w = v["weathered"]
    for y, z in ((-18.1, 68.79), (9.4, 68.72), (21.7, 67.07)):
        cross = w[(abs(w[:, 0]) < 0.6) & (abs(w[:, 1] - y) < 0.3)]
        assert cross[:, 2].max() == pytest.approx(z, abs=0.1), "a cross on the ridge"
    spire = w[(abs(w[:, 0] - 6.0) < 0.4) & (abs(w[:, 1] + 18.12) < 0.4)]
    assert spire[:, 2].max() == pytest.approx(64.95, abs=0.02), "the tall pinnacle"
    g = v["glass"]
    rose = g[(g[:, 1] < -18) & (abs(g[:, 0]) < 1.95) & (abs(g[:, 2] - 58.03) < 1.95)]
    assert [rose[:, 2].min(), rose[:, 2].max()] == pytest.approx([56.13, 59.93], abs=0.03)
    doors = sorted(float(q.vertices[:, 0].mean()) for q in m.solids if q.material == "door")
    assert doors == pytest.approx([-8.75, -0.21, 10.67], abs=0.06), "the three doors"
    assert v["iron"][v["iron"][:, 1] < -11][:, 2].max() == pytest.approx(57.87, abs=0.02)


def test_st_marys_invercargill_matches_its_measurements() -> None:
    """The roofs, the dome and the crosses from LiDAR, and the walls and windows from the
    photographs, in the church's own axes: x along the front, y to the back."""
    m = models.build("st_marys_invercargill").placed(-183.23, (0, 0), 0).placed(0, (0, 0), -2.85)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("stone", "slate", "copper", "glass", "brick")}  # noqa: E501  # fmt: skip
    stone, slate, copper = v["stone"], v["slate"], v["copper"]
    assert stone[:, 2].max() == pytest.approx(40.5, abs=0.02), "the cross on the dome"
    for x, y in ((0.0, -11.5), (11.5, 0.0), (0.0, 11.5), (-11.5, 0.0)):
        near = stone[(abs(stone[:, 0] - x) < 0.6) & (abs(stone[:, 1] - y) < 0.6)]
        assert near[:, 2].max() == pytest.approx(21.55, abs=0.02), "the cross on a gable"
    assert slate[slate[:, 1] > -11.5][:, 2].max() == pytest.approx(19.58, abs=0.02)
    assert slate[slate[:, 1] < -12.6][:, 2].max() == pytest.approx(13.42, abs=0.02), "the porch"
    r = np.hypot(copper[:, 0], copper[:, 1])
    assert r.max() * np.cos(np.pi / 32) == pytest.approx(7.18, abs=0.02), "the main cornice"
    assert copper[:, 2].max() == pytest.approx(34.45, abs=0.02), "the top of the dome"
    brick = v["brick"][v["brick"][:, 2] > 10]
    assert abs(brick[:, :2]).max() == pytest.approx(11.65, abs=0.02), "the walls of the gables"
    drum = [q for q in m.solids if q.material == "glass" and 22 < q.vertices[:, 2].mean() < 26]
    assert len(drum) == 16, "the windows of the drum"


def test_antigua_boat_sheds_match_their_measurements() -> None:
    """The roofs, the canopy and the mast from LiDAR, and the walls from the photographs, in the
    sheds' own axes: x along the front, y to the street."""
    m = models.build("antigua_boat_sheds").placed(29.63, (0, 0), 0).placed(0, (0, 0), -4.9)
    v = {k: np.concatenate([q.vertices for q in m.solids if q.material == k]) for k in ("roof", "cloth", "mast", "white")}  # noqa: E501  # fmt: skip
    roof = v["roof"]
    for x, front, back in ((-9.3, 8.95, 9.14), (-4.8, 8.83, 9.14), (-0.3, 8.68, 9.03), (4.4, 8.67, 9.06), (9.0, 10.69, 11.13), (13.7, 10.66, 11.16)):  # noqa: E501  # fmt: skip
        ridge = roof[abs(roof[:, 0] - x) < 0.3]
        assert ridge[ridge[:, 1] < -4][:, 2].max() == pytest.approx(front, abs=0.02)
        assert ridge[abs(ridge[:, 1] - 5.15) < 0.12][:, 2].max() == pytest.approx(back, abs=0.02)
    assert roof[:, 0].min() == pytest.approx(-12.0, abs=0.02), "the left eaves"
    assert roof[:, 0].max() == pytest.approx(16.15, abs=0.02), "the right eaves"
    assert v["cloth"][:, 2].max() == pytest.approx(7.79, abs=0.02), "the canopy"
    assert v["mast"][:, 2].max() == pytest.approx(17.9, abs=0.02), "the tall mast"
    assert v["white"][:, 1].min() == pytest.approx(-4.45, abs=0.02), "the front wall"
    battens = [q for q in m.solids if q.material == "green" and np.ptp(q.vertices[:, 0]) < 0.12]
    assert len(battens) > 200, "the stripes are real battens"


def test_criterion_hotel_matches_its_measurements() -> None:
    """The roofs and the parapet from LiDAR, and the urns from three photographs, in the hotel's
    own axes: x along Tyne Street, y into the building."""
    m = models.build("criterion_hotel_oamaru").placed(99.7, (0, 0), 0).placed(0, (0, 0), -6.1)
    v = np.concatenate([q.vertices for q in m.solids if q.material == "stone"])
    roof = np.concatenate([q.vertices for q in m.solids if q.material == "roof"])
    urns = [(-10.18, -7.21), (-6.81, -7.21), (3.8, -7.21), (-10.78, -6.84), (-12.21, -4.4), (-12.19, -3.71), (-8.32, 1.62), (-2.34, 9.86)]  # noqa: E501  # fmt: skip
    for x, y in urns:
        near = v[(np.hypot(v[:, 0] - x, v[:, 1] - y) < 0.12) & (v[:, 2] > 17.2)]
        assert near[:, 2].max() == pytest.approx(17.32, abs=0.02), (x, y)
    gable = v[(abs(v[:, 0] + 1.47) < 0.3) & (v[:, 1] < -6)]
    assert gable[:, 2].max() == pytest.approx(18.36, abs=0.02)
    assert roof[:, 2].max() == pytest.approx(16.5, abs=0.05), "the ridges"
    yard = roof[(roof[:, 0] > 0.9) & (roof[:, 1] > 1) & (roof[:, 1] < 8.4)]
    assert yard[:, 2].max() < 12.0, "the low roofs at the back"
    rail = v[(abs(v[:, 2] - 16.02) < 0.01) & (v[:, 1] < -6.9) & (v[:, 0] > -10)]
    assert rail[:, 1].mean() == pytest.approx(-7.215, abs=0.05), "the parapet on Tyne Street"


def test_landing_service_building_matches_its_measurements() -> None:
    """The three roofs from LiDAR and the front's openings from a photograph, in the building's
    own axes: x along George Street, y into the building."""
    m = models.build("landing_service_building_timaru")
    m = m.placed(-122.1, (0, 0), 0).placed(0, (0, 0), -5.2)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("roof", "dressed", "wood", "brick")}  # noqa: E501  # fmt: skip
    for x, y, z in ((-6.14, -12.9, 14.89), (6.09, -12.9, 14.89), (8.37, -2.2, 15.54), (14.85, 7.42, 14.8)):  # noqa: E501  # fmt: skip
        near = v["roof"][np.hypot(v["roof"][:, 0] - x, v["roof"][:, 1] - y) < 0.05]
        assert near[:, 2].max() == pytest.approx(z, abs=0.02), (x, y)
    coping = v["dressed"][v["dressed"][:, 2] > 12.7]
    assert (coping[:, 0].min(), coping[:, 0].max()) == pytest.approx((-11.6, 11.65), abs=0.02)
    assert coping[:, 2].max() == pytest.approx(12.76, abs=0.01)
    beam = v["wood"][v["wood"][:, 1] < -19]
    assert beam[:, 1].min() == pytest.approx(-19.45, abs=0.02), "the beam of the hoist"
    arch = v["brick"][(v["brick"][:, 0] > 14.5) & (v["brick"][:, 1] < 0) & (v["brick"][:, 2] > 9)]
    assert arch[:, 1].mean() == pytest.approx(-2.07, abs=0.05), "the brick arch at the north"


def test_st_gerards_matches_its_measurements() -> None:
    """The ridges, the spire and the piers from LiDAR, and the bays from a photograph, in the
    building's own axes: x to the right seen from the harbour, y into the building."""
    m = models.build("st_gerards_wellington")
    m = m.placed(-205.15, (0, 0), 0).placed(0, (0, 0), -51.7)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("slate", "lead", "cream", "glass")}  # noqa: E501  # fmt: skip
    for x, y, z in ((-17.24, 14.0, 70.2), (14.42, 15.5, 69.48), (-1.1, -3.71, 69.33), (24.5, 1.08, 64.22)):  # noqa: E501  # fmt: skip
        near = v["slate"][np.hypot(v["slate"][:, 0] - x, v["slate"][:, 1] - y) < 0.1]
        assert near[:, 2].max() == pytest.approx(z, abs=0.02), (x, y)
    assert v["lead"][:, 2].max() == pytest.approx(76.9, abs=0.02)
    assert v["lead"][:, :2].mean(axis=0) == pytest.approx((14.42, -7.9), abs=0.05)
    piers = v["cream"][(v["cream"][:, 2] > 66.5) & (v["cream"][:, 2] < 66.6)]
    assert (piers[:, 0].min(), piers[:, 0].max()) == pytest.approx((-23.55, -11.05), abs=0.1)
    sills = v["glass"][(abs(v["glass"][:, 2] - 61.7) < 0.01) & (v["glass"][:, 1] < -9)]
    left = np.unique(sills[:, 0].round(2))[::2]
    assert len(left) == 6, "six bays of the cloister wing"
    assert np.diff(left) == pytest.approx([3.46] * 5, abs=0.02)


def test_mansion_house_matches_its_measurements() -> None:
    """The ridges, the chimneys and the verandah from LiDAR, and the windows from photographs, in
    the building's own axes: x to the right seen from the beach, y into the house."""
    m = models.build("mansion_house_kawau")
    m = m.placed(-202.81, (0, 0), 0).placed(0, (0, 0), -2.2)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("slate", "white", "gutter", "glass", "iron")}  # noqa: E501  # fmt: skip
    for x, y, z in ((-5.69, -11.0, 12.47), (-5.69, 4.74, 12.47), (-10.05, -2.72, 12.45), (10.3, -7.35, 9.57), (-10.15, 12.86, 10.05)):  # noqa: E501  # fmt: skip
        near = v["slate"][np.hypot(v["slate"][:, 0] - x, v["slate"][:, 1] - y) < 0.1]
        assert near[:, 2].max() == pytest.approx(z, abs=0.02), (x, y)
    assert v["white"][:, 2].max() == pytest.approx(13.92, abs=0.02), "the tallest chimney"
    edge = v["gutter"][(v["gutter"][:, 2] > 9.2) & (v["gutter"][:, 1] < -11)]
    reach = np.hypot(edge[:, 0] + 5.69, edge[:, 1] + 11.0).max()
    assert reach == pytest.approx(6.0 / np.cos(np.pi / 8), abs=0.15), "half an octagon, 6 m deep"
    court = [q.vertices for q in m.solids if (q.vertices[:, :2].min(0) < (3.0, 6.0)).all() and (q.vertices[:, :2].max(0) > (3.0, 6.0)).all()]  # noqa: E501  # fmt: skip
    assert not court, "the court lies open to the sky"


def test_mcleans_mansion_matches_its_measurements() -> None:
    """The ridges, the domes and the parapet from LiDAR, and the windows from photographs, in the
    building's own axes: x to the right seen from the street, y into the house."""
    m = models.build("mcleans_mansion").placed(-90.0, (0, 0), 0).placed(0, (0, 0), -5.8)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("roof", "lead", "white", "glass")}  # noqa: E501  # fmt: skip
    for x, y, z in ((-6.4, 14.95, 19.8), (9.54, 11.25, 19.8), (-4.0, -13.85, 20.58), (1.57, -10.67, 20.0), (0.33, -3.49, 20.25), (-7.35, 21.72, 12.2)):  # noqa: E501  # fmt: skip
        near = v["roof"][np.hypot(v["roof"][:, 0] - x, v["roof"][:, 1] - y) < 0.1]
        assert near[:, 2].max() == pytest.approx(z, abs=0.02), (x, y)
    for x in (-6.84, 9.98):
        dome = v["lead"][np.abs(v["lead"][:, 0] - x) < 3]
        assert dome[:, 2].max() == pytest.approx(25.38, abs=0.02)
        assert np.ptp(dome[:, 1]) == pytest.approx(8.04, abs=0.05), "the eave from front to back"
    top = v["white"][(v["white"][:, 1] > 15.5) & (v["white"][:, 0] < -2)]
    assert top[:, 2].max() == pytest.approx(17.95, abs=0.02), "the balustrade of the left back part"
    sides = [sorted(np.round(np.abs(v["glass"][s * (v["glass"][:, 0] - 1.57) > 10.3][:, 1]), 2)) for s in (-1, 1)]  # noqa: E501  # fmt: skip
    assert sides[0] == pytest.approx(sides[1], abs=0.011), "the left side repeats the right"
    court = [q for q in m.solids if (q.vertices[:, :2].min(0) < (3.0, 10.0)).all() and (q.vertices[:, :2].max(0) > (3.0, 10.0)).all()]  # noqa: E501  # fmt: skip
    assert all(q.material in ("white", "stone") for q in court), "the court lies open"


def test_chief_post_office_christchurch_matches_its_measurements() -> None:
    """The ridges and the tower from LiDAR, the gables and the clocks, in the building's own axes: x
    to the right seen from the Square (north), y into the building (west)."""
    m = models.build("chief_post_office_christchurch").placed(-90.17, (0, 0), 0)
    m = m.placed(0, (0, 0), -4.8)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("roof", "stone", "dial")}  # noqa: E501  # fmt: skip
    for x, y, z in ((6.1, -17.4, 17.65), (-2.7, 19.53, 17.6), (-0.5, -10.2, 16.95), (-7.055, -21.035, 24.82)):  # noqa: E501  # fmt: skip
        near = v["roof"][np.hypot(v["roof"][:, 0] - x, v["roof"][:, 1] - y) < 0.1]
        assert near[:, 2].max() == pytest.approx(z, abs=0.02), (x, y)
    for y in (-11.67, 6.05, 20.5):
        gable = v["stone"][(np.abs(v["stone"][:, 1] - y) < 0.02) & (v["stone"][:, 0] > 11)]
        assert gable[:, 2].max() == pytest.approx(17.7, abs=0.02), y
    assert sum(q.material == "dial" for q in m.solids) == 4, "a clock on every side of the tower"
    assert (v["dial"][:, 2].min() + v["dial"][:, 2].max()) / 2 == pytest.approx(20.92, abs=0.02)
    assert sum(q.material == "glass" for q in m.solids) == 52, "26 openings on each storey"


def test_kemp_house_kerikeri_matches_its_measurements() -> None:
    """The ridges, chimneys and eaves from LiDAR, and the windows from photographs, in the house's
    own axes: x to the right seen from the river (north), y to the back (west)."""
    m = models.build("kemp_house_kerikeri").placed(-94.9, (0, 0), 0).placed(0, (0, 0), -4.4)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("shingle", "iron", "cap", "glass")}  # noqa: E501  # fmt: skip
    ridge = v["shingle"][v["shingle"][:, 2] > 12.4]
    assert ridge[:, 2].max() == pytest.approx(12.5, abs=0.02)
    assert np.ptp(ridge[:, 0]) == pytest.approx(9.03, abs=0.05)
    assert np.allclose(ridge[:, 1], -1.67, atol=0.02)
    for x, y, z in ((-9.07, -6.13, 7.27), (9.05, -6.13, 7.27), (-11.0, 4.73, 7.33), (10.7, 7.22, 6.91)):  # noqa: E501  # fmt: skip
        near = v["iron"][np.hypot(v["iron"][:, 0] - x, v["iron"][:, 1] - y) < 0.05]
        assert near[:, 2].max() == pytest.approx(z, abs=0.02), (x, y)
    tops = [q.vertices[:, 2].max() for q in m.solids if q.material == "cap"]
    assert sorted(tops) == pytest.approx([10.04, 13.31, 13.46], abs=0.02), "three chimneys"
    front = [q.vertices.mean(0) for q in m.solids if q.material == "glass"]
    upper = sorted(c[0] for c in front if c[1] < -4.1 and c[2] > 8.5)
    assert upper == pytest.approx([-4.25, 0.08, 4.33], abs=0.02), "the upper windows of the front"


def test_bank_of_otago_oamaru_matches_its_measurements() -> None:
    """The gables and roofs from LiDAR, and the columns and windows from photographs, in the
    bank's own axes: x to the right seen from Thames Street (south), y into the building."""
    m = models.build("bank_of_otago_oamaru").placed(108.2, (0, 0), 0).placed(0, (0, 0), -7.6)
    v = {n: np.concatenate([q.vertices for q in m.solids if q.material == n]) for n in ("stone", "iron", "pale iron", "glass")}  # noqa: E501  # fmt: skip
    apex = v["stone"][v["stone"][:, 2] > 19.44]
    assert np.allclose(apex[:, 0], 1.69, atol=0.01)
    assert (apex[:, 1].min(), apex[:, 1].max()) == pytest.approx((-12.96, 0.11), abs=0.02), "a gable at each end"  # noqa: E501  # fmt: skip
    ridge = v["iron"][v["iron"][:, 2] > 19.0]
    assert (ridge[:, 0].mean(), ridge[:, 2].max()) == pytest.approx((1.81, 19.09), abs=0.02)
    assert v["pale iron"][:, 2].max() == pytest.approx(12.54, abs=0.02), "the wing at the back"
    shafts = [q.vertices for q in m.solids if len(q.vertices) == 3 * 36 + 2]
    at = sorted((s[:, 0].min() + s[:, 0].max()) / 2 for s in shafts)
    assert at == pytest.approx([-2.39, 0.33, 3.05, 5.77], abs=0.02), "four columns, evenly apart"
    front = [q.vertices.mean(0) for q in m.solids if q.material == "glass" and q.vertices[:, 1].min() < -9.5]  # noqa: E501  # fmt: skip
    for low, high in ((8.5, 11.9), (12.5, 15.5)):
        assert sum(low < c[2] < high and c[0] < 9 for c in front) == 5, "five openings on a storey"


def test_sign_of_the_kiwi_matches_its_measurements() -> None:
    """Three level ridges and the chimney from LiDAR, and the pillars from photographs, in the
    house's own axes: x to the right seen from the road (west), y into the building."""
    m = models.build("sign_of_the_kiwi").placed(-167.9, (0, 0), 0).placed(0, (0, 0), -336.45)
    iron = np.concatenate([s.vertices for s in m.solids if s.material == "iron"])
    ridge = iron[iron[:, 2] > 341.61]
    assert np.allclose(ridge[:, 2], 341.62), "all at one height"
    assert sorted({(round(x, 2), round(y, 2)) for x, y, _ in ridge}) == [
        (-8.95, -1.53), (-1.75, -7.75), (-1.75, -1.53), (2.4, -1.53), (2.4, 6.05), (7.87, -1.53)
    ]  # fmt: skip
    low = {side: iron[iron[:, 1] * side > 0][:, 1] for side in (-1, 1)}
    assert (low[-1].min(), low[1].max()) == pytest.approx((-7.75, 6.05))
    top = max((s.vertices for s in m.solids), key=lambda v: v[:, 2].max())
    assert (np.ptp(top, axis=0)[:2].tolist(), top[:, 2].max()) == (
        pytest.approx([1.19, 1.88]), pytest.approx(342.7)
    ), "the chimney"  # fmt: skip
    posts = [s.vertices for s in m.solids if abs(s.vertices[:, 1].min() + 6.94) < 0.05 and np.ptp(s.vertices[:, 1]) > 0.6 and np.ptp(s.vertices[:, 0]) < 0.8]  # noqa: E501  # fmt: skip
    assert {round(float(v[:, 0].mean()), 1) for v in posts} == {-5.0, 1.6}, "two pillars"


def test_broadgreen_house_matches_its_measurements() -> None:
    """Four ridges and the chimneys from LiDAR, and the bay windows from photographs, in the
    house's own axes: x to the right seen from the drive (north-west), y into the building."""
    m = models.build("broadgreen_house").placed(126.45, (0, 0), 0).placed(0, (0, 0), -14.85)
    slate = [s.vertices for s in m.solids if s.material == "slate"]
    for x, z, y0, y1 in ((-4.14, 22.94, -10.15, 3.38), (2.89, 22.72, -10.15, 3.38), (-0.56, 22.61, -10.1, -5.47)):  # noqa: E501  # fmt: skip
        top = np.concatenate([v[abs(v[:, 2] - z) < 0.01] for v in slate])
        top = top[abs(top[:, 0] - x) < 0.01]
        assert (top[:, 1].min(), top[:, 1].max()) == (
            pytest.approx(y0, abs=0.01), pytest.approx(y1, abs=0.01)
        ), f"the ridge at {x}"  # fmt: skip
    brick = [s.vertices for s in m.solids if s.material == "brick"]
    tops = {round(float(v[:, 2].max()), 2) for v in brick}
    assert tops >= {20.87, 22.14, 22.68, 23.28}, "four chimneys"
    panes = [s.vertices for s in m.solids if s.material == "glass" and s.vertices[:, 1].min() < -10.8]  # noqa: E501  # fmt: skip
    assert [(round(float((v[:, 0].min() + v[:, 0].max()) / 2), 2), round(float(np.ptp(v[:, 0])), 2)) for v in panes] == [(-4.14, 0.94), (2.85, 0.94)]  # noqa: E501  # fmt: skip


def test_melanesian_mission_matches_its_measurements() -> None:
    """Three ridges, the walls and the chimneys from LiDAR, in the house's own axes: x to the
    right seen from the sea (north), y into the building."""
    m = models.build("melanesian_mission").placed(-167.59, (0, 0), 0).placed(0, (0, 0), -2.5)
    roofs = np.concatenate([s.vertices for s in m.solids if s.material == "shingle"])
    for axis, at, z, lo, hi in ((0, 0.09, 9.2, -8.22, 10.695), (1, 10.695, 9.21, -6.97, 3.84), (1, 5.79, 7.96, -6.97, -0.92)):  # noqa: E501  # fmt: skip
        top = roofs[(abs(roofs[:, 2] - z) < 0.011) & (abs(roofs[:, axis] - at) < 0.01)]
        ends = (top[:, 1 - axis].min(), top[:, 1 - axis].max())
        assert ends == (pytest.approx(lo, abs=0.01), pytest.approx(hi, abs=0.01)), f"ridge at {z}"
    walls = np.concatenate([s.vertices for s in m.solids if s.material == "mortar"])
    assert walls[:, 1].min() == pytest.approx(-7.72, abs=0.01)
    assert walls[:, 1].max() == pytest.approx(13.68, abs=0.01)
    assert walls[:, 0].min() == pytest.approx(-6.31, abs=0.01)
    # the brick shaft of the dining hall's chimney stands cornerwise on its foot
    brick = [s.vertices for s in m.solids if s.material == "brick"]
    cap = max(brick, key=lambda v: float(v[:, 2].max()))
    assert cap[:, 2].max() == pytest.approx(9.71, abs=0.01)
    corner = cap[cap[:, 1].argmin()]
    assert corner[0] == pytest.approx((cap[:, 0].min() + cap[:, 0].max()) / 2, abs=0.01)


def test_ophir_post_office_matches_its_measurements() -> None:
    """The hipped roof, the parapet and the low roofs from LiDAR, and the five arches, in the
    building's own axes: x to the right seen from the street, y into the building."""
    m = models.build("ophir_post_office").placed(-192.24, (0, 0), 0)
    roofs = [s.vertices for s in m.solids if s.material == "roof"]
    main = max(roofs, key=lambda v: float(np.ptp(v[:, 0]) * np.ptp(v[:, 1])))
    ridge = main[main[:, 2] > 4.95]
    assert sorted(ridge[:, 0]) == [pytest.approx(-0.03, abs=0.01), pytest.approx(2.17, abs=0.01)]
    eaves = (main[:, 0].min(), main[:, 0].max(), main[:, 1].min(), main[:, 1].max())
    assert eaves == tuple(pytest.approx(v, abs=0.01) for v in (-2.97, 5.24, -3.26, 2.86))
    # the additions at the back fall 1 in 5
    low = [v for v in roofs if v[:, 1].min() > 2.5]
    assert sorted(float(v[:, 1].max()) for v in low) == [pytest.approx(4.5, abs=0.01), pytest.approx(5.0, abs=0.01)]  # noqa: E501  # fmt: skip
    for v in low:
        edge = v[v[:, 1] > v[:, 1].max() - 0.01]
        assert edge[:, 2].max() == pytest.approx(2.71 - 0.2 * (v[:, 1].max() - 2.98), abs=0.01)
    render = np.concatenate([s.vertices for s in m.solids if s.material == "render"])
    gable = render[(render[:, 1] < -3.0) & (render[:, 2] > 4.0)]
    assert gable[:, 2].max() == pytest.approx(4.15, abs=0.01)
    # three sash windows and two panels of stone stand under the arches, 1.085 m apart
    panes = [s.vertices for s in m.solids if s.material == "glass" and s.vertices[:, 1].max() < -2]
    centres = sorted({round(float(v[:, 0].min() + v[:, 0].max()) / 2, 2) for v in panes})
    assert centres == [pytest.approx(1.045 + k * 2.17, abs=0.01) for k in (-1, 0, 1)]


def test_puhoi_church_matches_its_measurements() -> None:
    """The gabled roofs from LiDAR, and the windows, in the church's own axes: x to the right of
    the ridge seen from the road, y into the church."""
    m = models.build("puhoi_church").placed(-93.83, (0, 0)).placed(0, (-0.55, 0))
    roofs = [s.vertices for s in m.solids if s.material == "roof" and np.ptp(s.vertices[:, 2]) > 1]
    nave = np.concatenate([v for v in roofs if np.ptp(v[:, 1]) > 19])
    assert nave[:, 2].max() == pytest.approx(9.11, abs=0.01)
    assert abs(nave[nave[:, 2] > 9.05][:, 0]).max() < 0.01
    assert (nave[:, 1].min(), nave[:, 1].max()) == (pytest.approx(-10.7, abs=0.01), pytest.approx(9.0, abs=0.01))  # noqa: E501  # fmt: skip
    edge = nave[nave[:, 0] > 4.27]
    assert edge[:, 2].max() == pytest.approx(9.11 - 1.144 * 4.28, abs=0.01)
    for side, end, middle, top in ((-1, 6.88, 4.15, 5.92), (1, 6.92, 4.21, 5.96)):
        wing = np.concatenate([v for v in roofs if (v[:, 0] * side).max() > 6])
        wing = wing[wing[:, 0] * side > 0]
        ridge = wing[wing[:, 2] > wing[:, 2].max() - 0.01]
        assert ridge[:, 2].max() == pytest.approx(top, abs=0.01)
        assert ridge[:, 1] == pytest.approx(middle, abs=0.01)
        assert (ridge[:, 0] * side).max() == pytest.approx(end, abs=0.01)
    # five pointed windows in the front: two below, two above them and one at the top
    panes = [s.vertices for s in m.solids if s.material == "glass"]
    front = [v for v in panes if v[:, 1].min() == pytest.approx(-10.4, abs=0.01)]
    tops = sorted((round(float(v[:, 2].max()), 2), round(float(v[:, 0].mean()), 1)) for v in front)
    assert tops == [(3.0, -2.4), (3.0, 2.4), (5.76, -1.7), (5.76, 1.7), (7.88, 0.0)]
    spire = np.concatenate([s.vertices for s in m.solids if s.material == "spire"])
    assert spire[:, 2].max() == pytest.approx(14.1, abs=0.01)


def test_reefton_courthouse_matches_its_measurements() -> None:
    """The roofs from LiDAR and the openings from photographs, in the building's own axes: x to
    the right of the ridge seen from the street, y into the building."""
    m = models.build("reefton_courthouse").placed(92.39, (0, 0)).placed(0, (0.02, 0))
    roofs = [s.vertices for s in m.solids if s.material == "roof" and np.ptp(s.vertices[:, 2]) > 0.5]  # noqa: E501  # fmt: skip
    hall = np.concatenate([v for v in roofs if v[:, 2].max() > 7])
    assert hall[:, 2].max() == pytest.approx(7.09, abs=0.01)
    assert (hall[:, 1].min(), hall[:, 1].max()) == (pytest.approx(-7.92, abs=0.01), pytest.approx(4.5, abs=0.01))  # noqa: E501  # fmt: skip
    assert hall[hall[:, 0] > 3.3][:, 2].max() == pytest.approx(7.09 - 0.548 * 3.33, abs=0.01)
    rear = next(v for v in roofs if v[:, 1].max() > 10.9 and np.ptp(v[:, 0]) > 12)
    top = rear[rear[:, 2] > 5.39]
    assert sorted(top[:, 0]) == pytest.approx([-3.0, 3.0], abs=0.01)
    assert top[:, 1] == pytest.approx(7.505, abs=0.01)
    # the roofs of the two wings rise outwards, behind a parapet of 4.33 m
    for side in (-1, 1):
        wing = next(v for v in roofs if v[:, 2].max() < 4.3 and (v[:, 0] * side).max() > 5.9)
        outer = wing[wing[:, 0] * side > 5.9][:, 2].max()
        assert outer - wing[wing[:, 0] * side < 3][:, 2].max() == pytest.approx(0.655, abs=0.01)
    rim = np.concatenate([s.vertices for s in m.solids if s.material == "flashing"])
    assert rim[:, 2].max() == pytest.approx(4.33, abs=0.01)
    # three round-topped windows in the front
    panes = [s.vertices for s in m.solids if s.material == "glass"]
    tall = [v for v in panes if v[:, 1].min() == pytest.approx(-7.59, abs=0.005)]
    assert sorted(round(float(v[:, 0].mean()), 1) for v in tall) == [-1.7, 0.0, 1.7]
    assert {round(float(v[:, 2].max()), 2) for v in tall} == {3.6}


def test_hokitika_customhouse_matches_its_measurements() -> None:
    """The roofs from LiDAR and the openings from photographs, in the building's own axes: x to
    the right of the door seen from the quay, y into the building."""
    m = models.build("hokitika_customhouse").placed(-166.11, (0, 0)).placed(0, (-0.42, 0))
    roofs = [s.vertices for s in m.solids if s.material == "roof"]
    main = next(v for v in roofs if v[:, 2].max() > 6)
    top = main[main[:, 2] > 6.29]
    assert sorted(top[:, 0]) == pytest.approx([-1.37, 1.37], abs=0.01)
    assert top[:, 1] == pytest.approx(-1.425, abs=0.01)
    assert (np.ptp(main[:, 0]), np.ptp(main[:, 1])) == (pytest.approx(10.94, abs=0.01), pytest.approx(8.29, abs=0.01))  # noqa: E501  # fmt: skip
    porch = np.concatenate([v for v in roofs if v[:, 2].max() < 6])
    assert porch[:, 2].max() == pytest.approx(5.45, abs=0.01)
    assert porch[:, 1].min() == pytest.approx(-6.81, abs=0.01)
    # two windows each side of the porch and two in each side wall, with their feet at 1.82 m
    panes = [s.vertices for s in m.solids if s.material == "glass"]
    low = [v for v in panes if v[:, 2].min() == pytest.approx(1.82, abs=0.01)]
    front = sorted(float(v[:4, 0].mean()) for v in low if v[:, 1].max() < -4.5)
    assert front == pytest.approx([-2.89, 2.89], abs=0.01)
    left = sorted(float(v[:4, 1].mean()) for v in low if v[:4, 0].max() < -4.9)
    right = sorted(float(v[:4, 1].mean()) for v in low if v[:4, 0].min() > 4.9)
    assert left == pytest.approx([-2.5, -0.33], abs=0.01)
    assert right == pytest.approx([-3.0, 0.28], abs=0.01)
    # the flagpole is the highest point
    assert m.bounds[1][2] == pytest.approx(7.65, abs=0.01)


def test_st_james_franz_josef_matches_its_measurements() -> None:
    """The roofs from LiDAR and the openings from photographs, in the church's own axes: x to the
    right of the tower seen from the north, y towards the apse."""
    m = models.build("st_james_franz_josef").placed(-177.957, (0, 0)).placed(0, (-0.433, 0))
    roofs = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    nave = roofs[abs(roofs[:, 2] - 7.39) < 0.01]
    assert nave[:, 0] == pytest.approx(0.0, abs=0.01)
    assert nave[:, 1].max() == pytest.approx(3.92, abs=0.01)
    arms = roofs[abs(roofs[:, 2] - 5.28) < 0.01]
    assert arms[:, 1] == pytest.approx(-0.15, abs=0.01)
    assert (arms[:, 0].min(), arms[:, 0].max()) == (pytest.approx(-5.66, abs=0.01), pytest.approx(5.66, abs=0.01))  # noqa: E501  # fmt: skip
    # the nave's pitch, from two corners of its east slope
    low = roofs[(abs(roofs[:, 0] + 3.72) < 0.01) & (roofs[:, 1] > 3.9)][:, 2].max()
    assert (7.39 - low) / 3.72 == pytest.approx(1.105, abs=0.01)
    # two panes each in the two nave windows and the arm window of either side
    panes = [s.vertices for s in m.solids if s.material == "glass"]
    side = [v for v in panes if abs(v[:, 0]).max() > 3.19 and abs(np.ptp(v[:4, 0])) < 0.01 and v[:, 1].max() < 1]  # noqa: E501  # fmt: skip
    assert len(side) == 12
    assert sum(v[:, 0].mean() < 0 for v in side) == 6
    # the battlements are the top, over a tower of 3.02 by 3.07 m
    top = np.concatenate([s.vertices for s in m.solids])
    top = top[top[:, 2] > 7.92]
    assert (top[:, 1].min(), top[:, 1].max()) == (pytest.approx(-10.44, abs=0.01), pytest.approx(-7.33, abs=0.01))  # noqa: E501  # fmt: skip


def test_ewelme_cottage_matches_its_measurements() -> None:
    """The roofs from LiDAR and the verandah and openings from photographs, in the house's own
    axes: x to the right as seen from Ayr Street, y towards the garden."""
    m = models.build("ewelme_cottage").placed(40.73, (0, 0))
    roofs = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    ridge = roofs[abs(roofs[:, 2] - 7.13) < 0.005]
    assert ridge[:, 1] == pytest.approx(3.98, abs=0.01)
    assert (ridge[:, 0].min(), ridge[:, 0].max()) == (pytest.approx(-2.1, abs=0.01), pytest.approx(10.28, abs=0.01))  # noqa: E501  # fmt: skip
    wing = roofs[abs(roofs[:, 2] - 7.14) < 0.005]
    assert wing[:, 0] == pytest.approx(0.288, abs=0.01)
    assert wing[:, 1].min() == pytest.approx(-3.15, abs=0.01)
    low = roofs[abs(roofs[:, 2] - 4.909) < 0.005]
    assert low[:, 1] == pytest.approx(1.008, abs=0.01)
    # the garden's low roof falls by 0.348 from the main eave to the gutter
    edge = roofs[abs(roofs[:, 1] - 9.42) < 0.01][:, 2].max()
    eave = roofs[(abs(roofs[:, 1] - 7.3) < 0.01) & (abs(roofs[:, 0] - 9.55) < 0.01)][:, 2].max()
    assert (eave - edge) / (9.42 - 7.3) == pytest.approx(0.348, abs=0.005)
    # seven pairs of posts along the verandah
    slim = [s.vertices for s in m.solids if s.material == "trim" and np.ptp(s.vertices, axis=0) == pytest.approx([0.08, 0.08, 2.11], abs=0.005)]  # noqa: E501  # fmt: skip
    assert sorted(v[:, 0].mean().round(2) for v in slim)[::2] == pytest.approx([-1.55, -0.17, 0.91, 3.09, 4.75, 6.98, 9.67], abs=0.01)  # noqa: E501  # fmt: skip
    assert len(slim) == 14
    # four chimneys; the pot on the middle one is the top
    top = np.concatenate([s.vertices for s in m.solids])
    top = top[top[:, 2] > 9.09]
    assert top[:, :2].mean(0) == pytest.approx([5.76, 4.75], abs=0.02)


def test_st_john_parnell_matches_its_measurements() -> None:
    """The roofs and walls from LiDAR and the openings from photographs, in the church's own
    axes: x to the right as seen from Parnell Road, y to the back."""
    m = models.build("st_john_parnell").placed(65.226, (0, 0)).placed(0, (-1.16, 0))
    roofs = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    for z, x, y0, y1 in ((10.0, 0.0, -14.18, 1.4), (11.18, -0.045, 1.16, 14.4), (13.24, 0.05, -14.33, -10.19)):  # noqa: E501  # fmt: skip
        ridge = roofs[abs(roofs[:, 2] - z) < 0.001]
        assert ridge[:, 0] == pytest.approx(x, abs=0.01)
        assert (ridge[:, 1].min(), ridge[:, 1].max()) == (pytest.approx(y0, abs=0.01), pytest.approx(y1, abs=0.01))  # noqa: E501  # fmt: skip
    # the nave's eaves, 4.25 m out on both sides and 4.27 m below the ridge
    eaves = roofs[(abs(abs(roofs[:, 0]) - 4.25) < 0.001) & (roofs[:, 1] < -14)]
    assert sorted({round(float(x), 2) for x in eaves[:, 0]}) == [-4.25, 4.25]
    assert eaves[:, 2].max() == pytest.approx(5.73, abs=0.01)
    # pointed windows: three in each side of the nave, three at the back left and one at the
    # back right, all with their tops at about the same height
    glass = [s.vertices for s in m.solids if s.material == "glass"]
    tall = [v for v in glass if 5.2 < v[:, 2].max() < 5.4 and abs(v[:, 0]).min() > 3.5]
    assert len(tall) == 10
    assert sum(v[:, 0].mean() < 0 for v in tall) == 6
    # the cross is the top
    top = np.concatenate([s.vertices for s in m.solids])
    top = top[top[:, 2] > 14.68]
    assert top[:, :2].mean(0) == pytest.approx([0.05, -14.27], abs=0.02)


def test_minniesdale_chapel_matches_its_measurements() -> None:
    """The roofs and walls from LiDAR and the openings from photographs, in the chapel's own
    axes: x to the right as seen from the porch, y to the back."""
    m = models.build("minniesdale_chapel").placed(-130.992, (0, 0)).placed(0, (0.345, 0))
    roofs = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    for z, x, y0, y1 in ((6.96, 0.0, -5.05, 1.4), (6.5, 0.0, 1.3, 4.38), (5.64, 0.03, -6.56, -4.9)):
        ridge = roofs[abs(roofs[:, 2] - z) < 0.001]
        assert ridge[:, 0] == pytest.approx(x, abs=0.01)
        assert (ridge[:, 1].min(), ridge[:, 1].max()) == (pytest.approx(y0, abs=0.01), pytest.approx(y1, abs=0.01))  # noqa: E501  # fmt: skip
    walls = np.concatenate([s.vertices for s in m.solids if s.material == "wall"])
    assert (walls[:, 0].min(), walls[:, 0].max()) == (pytest.approx(-2.315, abs=0.001), pytest.approx(2.315, abs=0.001))  # noqa: E501  # fmt: skip
    # pointed windows: two in each side and two in the back wall, with three small lights above
    glass = [s.vertices for s in m.solids if s.material == "glass"]
    sides = [v for v in glass if abs(v[:, 0]).min() > 1.9]
    assert len(glass) == 9
    assert sorted(round(float(v[:, 1].min() + v[:, 1].max()) / 2, 2) for v in sides) == [-3.31, -3.31, -0.32, -0.32]  # noqa: E501  # fmt: skip
    assert all(v[:, 2].max() == pytest.approx(4.83, abs=0.07) for v in sides)
    # the spike of the belfry is the top
    top = max((s.vertices for s in m.solids), key=lambda v: v[:, 2].max())
    assert top[:, :2].mean(0) == pytest.approx([-0.05, -4.46], abs=0.01)


def test_ponsonby_post_office_matches_its_measurements() -> None:
    """The plan, the roofs and the tower from LiDAR and the openings from photographs, in the
    building's own axes: x to the right as seen from the entrance, y to the back."""
    m = models.build("ponsonby_post_office").placed(80.0, (0, 0))
    dome = np.concatenate([s.vertices for s in m.solids if s.material == "dome"])
    ball = dome[dome[:, 2] > 21.3]
    assert ball[:, :2].mean(0) == pytest.approx([-0.65, -10.42], abs=0.02)
    # a clock on each side of the tower
    dials = [s.vertices for s in m.solids if s.material == "dial"]
    assert len(dials) == 4
    for v in dials:
        face = v[:-1]
        assert face[:, 2].mean() == pytest.approx(17.28, abs=0.01)
        assert np.hypot(face[:, 0] + 0.58, face[:, 1] + 10.42).min() == pytest.approx(2.07, abs=0.02)  # noqa: E501  # fmt: skip
    # along the south side, whose far corner is 24 m from the entrance's
    a = np.radians(74.2)
    glass = [s.vertices for s in m.solids if s.material == "glass"]
    along = [(v[:, 0] - 2.54) * np.cos(a) + (v[:, 1] + 12.69) * np.sin(a) for v in glass]
    inside = [(2.54 - v[:, 0]) * np.sin(a) + (v[:, 1] + 12.69) * np.cos(a) for v in glass]
    south = [
        (round(float(s[:-1].min() + s[:-1].max()) / 2, 2), float(v[:, 2].max()))
        for s, e, v in zip(along, inside, glass, strict=True)
        if abs(e[:-1]).max() < 0.2 and s.min() > 0.5
    ]
    upper = sorted(s for s, z in south if z > 9)
    lower = sorted(s for s, z in south if z < 5)
    assert upper == pytest.approx([2.15, 4.95, 8.46, 11.26, 14.58, 18.4, 21.2], abs=0.02)
    assert lower == pytest.approx(upper, abs=0.02)
    walls = np.concatenate([s.vertices for s in m.solids if s.material in ("wall", "recess")])
    far = (walls[:, 0] - 2.54) * np.cos(a) + (walls[:, 1] + 12.69) * np.sin(a)
    assert far.max() == pytest.approx(24.0, abs=0.01)


def test_st_marys_hokitika_matches_its_measurements() -> None:
    """The roofs and the tower from LiDAR and the openings from photographs, in the church's own
    axes: x to the right as seen from the street with 0 in the middle, y to the back."""
    m = models.build("st_marys_hokitika").placed(-55.7, (0, 0)).placed(0, (1.15, 0))

    def parts(material: str) -> list[np.ndarray]:
        return [s.vertices for s in m.solids if s.material == material]

    dome = np.concatenate(parts("dome"))
    low = dome[dome[:, 2] < 24.5]
    assert (low.min(0) + low.max(0))[:2] / 2 == pytest.approx([0, -15.15], abs=0.02)
    assert low[:, 2].max() == pytest.approx(24.1, abs=0.01)
    slate = np.concatenate(parts("slate"))
    assert slate[:, 2].max() == pytest.approx(13.18, abs=0.01)
    assert slate[:, 1].max() - slate[:, 1].min() == pytest.approx(30.24, abs=0.01)
    # eight tall windows on each side of the nave, with the same spacing
    tall = [v for v in parts("glass") if v[:, 1].min() > -11]
    assert len(tall) == 16
    for side in (-1, 1):
        y = sorted(
            float(v[:, 1].min() + v[:, 1].max()) / 2 for v in tall if side * v[:, 0].mean() > 0
        )
        assert y == pytest.approx([-7.64, -4.5, -1.33, 1.84, 4.99, 8.16, 11.17, 13.99], abs=0.02)
    # only the left side has a door, under a window that starts higher
    sills = {s: {round(float(v[:, 2].min()), 2) for v in tall if s * v[:, 0].mean() > 0} for s in (-1, 1)}  # noqa: E501  # fmt: skip
    assert sills == {-1: {3.19, 3.84}, 1: {3.19}}


def test_esplanade_hotel_matches_its_measurements() -> None:
    """The roofs and walls from LiDAR and the openings from photographs, in the hotel's own axes
    and in those of its two wings: s along the front, n from the street to the back."""
    m = models.build("esplanade_hotel").placed(-27.05, (0, 0))

    def wing(v: np.ndarray, angle: float) -> tuple[np.ndarray, np.ndarray]:
        c, t = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        return c * v[:, 0] + t * v[:, 1], c * v[:, 1] - t * v[:, 0]

    roofs = np.concatenate([s.vertices for s in m.solids if s.material == "roof"])
    assert roofs[:, 2].max() == pytest.approx(15.32, abs=0.01)
    walls = np.concatenate([s.vertices for s in m.solids if s.material == "wall"])
    main = walls[np.isclose(walls[:, 2], 13.64, atol=0.01)]
    assert wing(main, 36.5)[0].max() == pytest.approx(14.75, abs=0.01)
    assert wing(main, -41.6)[0].min() == pytest.approx(-6.75, abs=0.01)
    # the windows of the top floor in the plane of each front
    glass = [s.vertices for s in m.solids if s.material == "glass"]
    rows = {36.5: (-16.3, [1.35, 12.8]), -41.6: (-14.75, [-4.63, -2.15, 0.3])}
    for angle, (plane, expected) in rows.items():
        found = set()
        for v in glass:
            s, n = wing(v[:-1], angle)
            if v[:-1, 2].min() > 9.9 and abs(n - plane).max() < 0.03:
                found.add(round(float(s.min() + s.max()) / 2, 2))
        assert sorted(found) == pytest.approx(expected, abs=0.02)
    # the two small domes stand at the same height on both sides of the gable
    top = walls[walls[:, 2] > 16.01]
    assert np.isclose(top[:, 2], 16.02).any()
    assert walls[:, 2].max() == pytest.approx(16.75, abs=0.02)


def test_moana_station_matches_its_measurements() -> None:
    """The roof from LiDAR and the platform front from a photograph, in the station's own axes: x
    to the right as seen from the platform with 0 in the middle, y from the ridge to the back."""
    m = models.build("moana_station").placed(-177.141, (0, 0)).placed(0, (0.964, -1.504))

    def parts(material: str) -> list[np.ndarray]:
        return [s.vertices for s in m.solids if s.material == material]

    roof = np.concatenate(parts("roof"))
    assert roof.min(0)[:2] == pytest.approx([-11.95, -3.29], abs=0.01)
    assert roof.max(0) == pytest.approx([9.42, 4.42, 4.615], abs=0.01)
    # the annexe keeps back from the platform, under the same slope
    far = roof[roof[:, 0] < -11.9]
    assert far[:, 1].min() == pytest.approx(1.4, abs=0.01)
    assert far[:, 2].max() == pytest.approx(4.24, abs=0.01)
    # the lower panes of the eight windows on the platform
    low = [v[:-1] for v in parts("glass") if abs(v[:-1, 2].min() - 1.58) < 0.01]
    at = sorted(float(v[:, 0].min() + v[:, 0].max()) / 2 for v in low)
    assert at == pytest.approx([-5.58, -2.12, 0.48, 2.5, 3.45, 4.4, 5.87, 8.62], abs=0.02)
    assert all(abs(v[:, 1] + 0.17).max() < 0.01 for v in low)


def test_a_moulding_keeps_its_width_round_a_corner() -> None:
    """``along`` follows a closed path as one solid, with its outside to the right."""
    f = walls.Front("along")
    f.along("stone", [(0, 2), (0, 0), (3, 0), (3, 2)], 0.5, 1.0, 1.2, deep=0.1)
    (s,) = f.m.solids
    assert mesh.open_edges(s) == 0
    assert mesh.volume(s) == pytest.approx(0.2 * (4 * 3 - 2.8 * 1.8))
    assert (s.vertices.min(0).tolist(), s.vertices.max(0).tolist()) == ([-0.5, -0.5, 1.0], [3.5, 2.5, 1.2])  # noqa: E501  # fmt: skip


def test_parliament_house_pavilion_has_its_roof_below_its_parapet() -> None:
    """The flat roof of the east pavilion lies open: no block covers it (LiDAR: 31.05 m)."""
    m = models.build("parliament_house_wellington").placed(3.0, (0, 0), 0)
    x, y = 33.0, 28.5
    over = [q.vertices for q in m.solids if (q.vertices[:, :2].min(0) < (x, y)).all() and (q.vertices[:, :2].max(0) > (x, y)).all()]  # noqa: E501  # fmt: skip
    assert max(v[:, 2].max() for v in over) + 12.1 == pytest.approx(31.0, abs=0.02)
