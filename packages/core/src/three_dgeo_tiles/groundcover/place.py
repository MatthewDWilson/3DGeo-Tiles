"""Where grass and tussock tufts stand (ADR 0135): pure placement, no files.

A style's ``groundcover.tufts.by_land`` lists, for a land class, the library models that
grow there. Each entry is scattered on its own lattice, anchored at the origin of the
processing CRS, so a tuft's place depends only on the style, the land class, the model
and the lattice cell: not on the tile, the AOI or the order of anything.

Every random choice is a hash of the lattice cell and a salt drawn from the style's seed
for that land class and model (a named stream), so nothing here reads a shared stream.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

#: Bump when placement changes, so that cached layers are rebuilt.
PLACEMENT_VERSION = "2"  # 2: clear of each road's real width and each stream's drawn width
#: Bump when the placement of shrubs changes. It enters the fingerprint only where a
#: style sets ``groundcover.shrubs``.
SHRUBS_VERSION = "2"
#: Shrubs that keep clear of kerbs and junctions whatever their size (thorns).
SHRUBS_KEEP_CLEAR = frozenset({"rose_bush"})
#: The zone beside water (not a land class): ``by_land`` may list it like one.
WATER_EDGE = "water_edge"
#: How an entry's tufts are arranged.
CLUMPS = ("single", "grid", "drift", "group")
#: Tufts are written at the leaf tile level and this many levels below it.
DETAIL_LEVELS = 2
#: Side of the coarse cells of a drift's on-and-off pattern.
DRIFT_M = 7.0
#: Members of a loose group, and how far from its centre they stand (in spacings).
GROUP_MEMBERS = (3, 7)
GROUP_RADIUS = 1.2

U64 = np.uint64
_MASK = (1 << 64) - 1

Floats = npt.NDArray[np.float64]


@dataclass(frozen=True)
class Tufts:
    """The tufts of one land class and model."""

    land: str
    model: str
    x: Floats
    y: Floats
    yaw: Floats  # radians
    scale: Floats
    #: A stable number in [0, 1) for each tuft: thinning keeps the lowest.
    order: Floats
    #: Another, for choices made later (the flowering variant, the season's jitter).
    pick: Floats

    def __len__(self) -> int:
        return len(self.x)

    def take(self, keep: npt.NDArray[Any]) -> Tufts:
        return Tufts(
            self.land, self.model, self.x[keep], self.y[keep], self.yaw[keep],
            self.scale[keep], self.order[keep], self.pick[keep],
        )  # fmt: skip


def settings(spec: Mapping[str, Any]) -> dict[str, Any]:
    """A style's ``groundcover`` section with its defaults filled in."""
    tufts = spec.get("tufts") or {}
    shrubs = spec.get("shrubs")
    return {
        # None: the style has no shrubs, and nothing about them is read or written
        "shrubs": None
        if shrubs is None
        else {
            "by_land": {k: [dict(e) for e in v] for k, v in (shrubs.get("by_land") or {}).items()},
            "max_per_tile": int(shrubs.get("max_per_tile", 80)),
            "spread": float(shrubs.get("spread", 0.8)),
            "edge_band_m": float(shrubs.get("edge_band_m", 3.0)),
            "max_per_site": int(shrubs.get("max_per_site", 8_000)),
            "max_triangles_per_tile": int(shrubs.get("max_triangles_per_tile", 30_000)),
            "scale": tuple(float(v) for v in shrubs.get("scale", (0.85, 1.15))),
            "far_share": float(shrubs.get("far_share", 0.15)),
        },
        "by_land": {k: [dict(e) for e in v] for k, v in (tufts.get("by_land") or {}).items()},
        "flowering_share": dict(tufts.get("flowering_share") or {}),
        "max_per_tile": int(tufts.get("max_per_tile", 400)),
        "max_per_site": int(tufts.get("max_per_site", 60_000)),
        "max_triangles_per_tile": int(tufts.get("max_triangles_per_tile", 12_000)),
        "tall_clear_m": float(tufts.get("tall_clear_m", 1.5)),
        "junction_clear_m": float(tufts.get("junction_clear_m", 12.0)),
        "clear_m": float(tufts.get("clear_m", 0.4)),
        "water_edge_m": float(tufts.get("water_edge_m", 3.0)),
        "scale": tuple(float(v) for v in tufts.get("scale", (0.8, 1.2))),
        "far_share": float(tufts.get("far_share", 0.1)),
    }


def _mix(v: npt.NDArray[np.uint64]) -> npt.NDArray[np.uint64]:
    """splitmix64's finaliser: a well-mixed 64-bit hash of each value."""
    with np.errstate(over="ignore"):
        v = (v ^ (v >> U64(30))) * U64(0xBF58476D1CE4E5B9)
        v = (v ^ (v >> U64(27))) * U64(0x94D049BB133111EB)
        return v ^ (v >> U64(31))


def cell_hash(
    ix: npt.NDArray[np.int64], iy: npt.NDArray[np.int64], salt: int, stream: int = 0
) -> Floats:
    """A number in [0, 1) for each lattice cell, the same on every machine."""
    with np.errstate(over="ignore"):
        a = ix.astype(np.int64).view(U64) * U64(0x9E3779B97F4A7C15)
        b = iy.astype(np.int64).view(U64) * U64(0xC2B2AE3D27D4EB4F)
        s = U64((salt + stream * 0xD6E8FEB86659FD93) & _MASK)
        h = _mix(_mix(a ^ s) + b)
    return np.asarray((h >> U64(11)).astype(np.float64) / float(1 << 53), dtype=np.float64)


def _drift(x: Floats, y: Floats, salt: int) -> Floats:
    """Smooth noise in [0, 1): where it is high a drift stands."""
    gx, gy = x / DRIFT_M, y / DRIFT_M
    x0, y0 = np.floor(gx).astype(np.int64), np.floor(gy).astype(np.int64)
    fx, fy = gx - x0, gy - y0
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    c00 = cell_hash(x0, y0, salt, 7)
    c10 = cell_hash(x0 + 1, y0, salt, 7)
    c01 = cell_hash(x0, y0 + 1, salt, 7)
    c11 = cell_hash(x0 + 1, y0 + 1, salt, 7)
    out: Floats = (c00 * (1 - fx) + c10 * fx) * (1 - fy) + (c01 * (1 - fx) + c11 * fx) * fy
    return out


def scatter(
    zone: BaseGeometry,
    land: str,
    entry: Mapping[str, Any],
    salt: int,
    scale: tuple[float, float] = (0.8, 1.2),
) -> Tufts:
    """One entry's tufts inside ``zone``.

    ``entry``: ``model``, ``weight`` (the share of lattice cells that hold a tuft, or of
    group centres that hold a group), ``spacing_m`` and ``clump``."""
    model = str(entry["model"])
    spacing = float(entry["spacing_m"])
    weight = float(entry.get("weight", 1.0))
    clump = str(entry.get("clump", "single"))
    if clump not in CLUMPS:
        raise ValueError(f"groundcover: unknown clump {clump!r} (one of {', '.join(CLUMPS)})")
    if spacing <= 0:
        raise ValueError("groundcover: spacing_m must be positive")
    empty = np.zeros(0)
    none = Tufts(land, model, empty, empty, empty, empty, empty, empty)
    if zone.is_empty or weight <= 0:
        return none
    step = spacing * 4.0 if clump == "group" else spacing
    x0, y0, x1, y1 = zone.bounds
    reach = spacing * GROUP_RADIUS if clump == "group" else 0.0
    ixs = np.arange(int(np.floor((x0 - reach) / step)), int(np.floor((x1 + reach) / step)) + 1)
    iys = np.arange(int(np.floor((y0 - reach) / step)), int(np.floor((y1 + reach) / step)) + 1)
    ix, iy = (a.ravel() for a in np.meshgrid(ixs, iys, indexing="ij"))
    keep = cell_hash(ix, iy, salt, 1) < weight
    ix, iy = ix[keep], iy[keep]
    jitter = 0.25 if clump == "grid" else 0.9
    x = (ix + 0.5 + (cell_hash(ix, iy, salt, 2) - 0.5) * jitter) * step
    y = (iy + 0.5 + (cell_hash(ix, iy, salt, 3) - 0.5) * jitter) * step
    if clump == "drift":
        on = _drift(x, y, salt) > 0.5
        ix, iy, x, y = ix[on], iy[on], x[on], y[on]
    member = np.zeros(len(ix), dtype=np.int64)
    if clump == "group":
        lo, hi = GROUP_MEMBERS
        n = lo + np.floor(cell_hash(ix, iy, salt, 4) * (hi - lo + 1)).astype(np.int64)
        idx = np.repeat(np.arange(len(ix)), n)
        member = np.concatenate([np.arange(k) for k in n]) if len(n) else member
        ix, iy = ix[idx], iy[idx]
        ang = cell_hash(ix * 16 + member, iy, salt, 5) * 2 * np.pi
        rad = np.sqrt(cell_hash(ix * 16 + member, iy, salt, 6)) * spacing * GROUP_RADIUS
        x, y = x[idx] + rad * np.cos(ang), y[idx] + rad * np.sin(ang)
    inside = shapely.contains_xy(zone, x, y)
    ix, iy, x, y, member = ix[inside], iy[inside], x[inside], y[inside], member[inside]
    key = ix * 16 + member
    lo_s, hi_s = scale
    return Tufts(
        land,
        model,
        x,
        y,
        cell_hash(key, iy, salt, 8) * 2 * np.pi,
        lo_s + cell_hash(key, iy, salt, 9) * (hi_s - lo_s),
        cell_hash(key, iy, salt, 10),
        cell_hash(key, iy, salt, 11),
    )


def keep_tall_clear(tufts: Tufts, keep_out: BaseGeometry) -> Tufts:
    """A tall model's tufts without those inside ``keep_out`` (kerbs and junctions)."""
    if keep_out.is_empty or not len(tufts):
        return tufts
    return tufts.take(~shapely.contains_xy(keep_out, tufts.x, tufts.y))


def place_shrubs(
    zones: Mapping[str, BaseGeometry],
    cfg: Mapping[str, Any],
    salt_of: Callable[[str], int],
    radius: Mapping[str, float],
    keep_clear: frozenset[str] | set[str],
    keep_out: BaseGeometry,
) -> list[Tufts]:
    """Every shrub entry's plants (``cfg``: the settings' ``shrubs``), in a fixed order.

    A shrub is wide, so it stands where its whole footprint is on its land: the zone is
    drawn in by the model's ``radius`` at the largest scale. The models of
    ``keep_clear`` (the tall ones, and those with thorns) also stay out of ``keep_out``
    (beside kerbs, at junctions). Shrubs use their own named streams, so adding them
    moves no tuft.

    Shrubs are planted along the edges of their land, in a band ``edge_band_m`` wide
    (beside the paths, buildings and roads that bound it), and the middle is left open:
    over a whole park lawn they looked dropped there. A bed narrower than twice the
    band is planted all over. 0 plants the whole zone."""
    band = float(cfg.get("edge_band_m", 0.0))
    out: list[Tufts] = []
    for land in sorted(cfg["by_land"]):
        zone = zones.get(land)
        if zone is None or zone.is_empty:
            continue
        for k, entry in enumerate(cfg["by_land"][land]):
            name = str(entry["model"])
            inner = zone.buffer(-float(radius[name]) * float(cfg["scale"][1]))
            if band > 0:
                inner = shapely.difference(inner, zone.buffer(-band))
            if inner.is_empty:
                continue
            shapely.prepare(inner)
            t = scatter(inner, land, entry, salt_of(f"shrubs/{land}/{k}/{name}"), cfg["scale"])
            if name in keep_clear:
                t = keep_tall_clear(t, keep_out)
            if len(t):
                out.append(t)
    return out


def spread_shrubs(
    groups: Sequence[Tufts], radius: Mapping[str, float], share: float
) -> tuple[list[Tufts], int]:
    """The shrubs without those that stand inside a neighbour, and how many went.

    Entries are scattered each on its own lattice, so in a bed many shrubs would stand
    deep in one another. Of two shrubs closer than ``share`` times their two radii
    added together (each at its own scale), the narrower one goes, and of two of one
    width the one with the higher ``order``: a wide shrub meets more neighbours, so on
    ``order`` alone the large models all but vanished from a bed, and now the small ones
    fill the gaps between them. They are taken widest first, so a shrub that has gone
    removes no other."""
    n = sum(len(g) for g in groups)
    if n < 2 or share <= 0:
        return list(groups), 0
    x = np.concatenate([g.x for g in groups])
    y = np.concatenate([g.y for g in groups])
    r = np.concatenate([g.scale * float(radius[g.model]) for g in groups])
    order = np.concatenate([g.order for g in groups])
    # ties in ``order`` (never expected) fall back on the place, so the result is fixed
    rank = np.empty(n, dtype=np.int64)
    rank[np.lexsort((y, x, order, -np.round(r, 6)))] = np.arange(n)
    pts = shapely.points(x, y)
    a, b = shapely.STRtree(pts).query(pts, predicate="dwithin", distance=2 * share * float(r.max()))
    close = (a != b) & (np.hypot(x[a] - x[b], y[a] - y[b]) < share * (r[a] + r[b]))
    near: dict[int, list[int]] = {}
    for i, j in zip(a[close].tolist(), b[close].tolist(), strict=True):
        near.setdefault(i, []).append(j)
    gone = np.zeros(n, dtype=bool)
    for i in np.argsort(rank).tolist():
        if gone[i]:
            continue
        for j in near.get(i, ()):
            if rank[j] > rank[i]:
                gone[j] = True
    out, at = [], 0
    for g in groups:
        keep = ~gone[at : at + len(g)]
        at += len(g)
        if keep.any():
            out.append(g.take(keep))
    return out, int(gone.sum())


def clear_of_shrubs(
    groups: Sequence[Tufts], shrubs: Sequence[Tufts], radius: Mapping[str, float]
) -> tuple[list[Tufts], int]:
    """The tufts without those that stand under a shrub (within its radius at its
    scale), and how many went."""
    if not groups or not shrubs:
        return list(groups), 0
    sx = np.concatenate([g.x for g in shrubs])
    sy = np.concatenate([g.y for g in shrubs])
    sr = np.concatenate([g.scale * float(radius[g.model]) for g in shrubs])
    tree = shapely.STRtree(shapely.points(sx, sy))
    out, dropped = [], 0
    for g in groups:
        t, k = tree.query(shapely.points(g.x, g.y), predicate="dwithin", distance=float(sr.max()))
        under = np.zeros(len(g), dtype=bool)
        hit = np.hypot(g.x[t] - sx[k], g.y[t] - sy[k]) < sr[k]
        under[t[hit]] = True
        dropped += int(under.sum())
        if not under.all():
            out.append(g.take(~under))
    return out, dropped


def thin_site(groups: Sequence[Tufts], max_per_site: int) -> tuple[list[Tufts], int]:
    """Thin every group by the same share, so the site holds at most ``max_per_site``.
    Returns the groups and how many tufts were dropped."""
    total = sum(len(g) for g in groups)
    if total <= max_per_site:
        return list(groups), 0
    order = np.sort(np.concatenate([g.order for g in groups]))
    cut = float(order[max_per_site])  # the lowest ``max_per_site`` stay
    out = [g.take(g.order < cut) for g in groups]
    return out, total - sum(len(g) for g in out)


def thin_tile(
    order: Floats, triangles: npt.NDArray[np.int64], max_count: int, max_triangles: int
) -> npt.NDArray[np.bool_]:
    """Which of a tile's tufts stay: those with the lowest ``order``, as many as fit the
    count and the triangle budget. The tufts that go are spread through the tile."""
    rank = np.argsort(order, kind="stable")
    fits = np.cumsum(triangles[rank]) <= max_triangles
    n = min(max_count, int(fits.sum()))
    keep = np.zeros(len(order), dtype=bool)
    keep[rank[:n]] = True
    return keep


def junctions(lines: Sequence[BaseGeometry], min_ways: int = 3) -> list[tuple[float, float]]:
    """Points where at least ``min_ways`` street ends meet."""
    count: dict[tuple[float, float], int] = {}
    for g in lines:
        for part in getattr(g, "geoms", [g]):
            cs = list(part.coords)
            for c in (cs[0], cs[-1]):
                k = (round(float(c[0]), 1), round(float(c[1]), 1))
                count[k] = count.get(k, 0) + 1
    return sorted(k for k, n in count.items() if n >= min_ways)


def flowering(tufts: Tufts, share: float) -> npt.NDArray[np.bool_]:
    """Which tufts take their model's flowering variant."""
    out: npt.NDArray[np.bool_] = tufts.pick < share
    return out


def place(
    zones: Mapping[str, BaseGeometry],
    cfg: Mapping[str, Any],
    salt_of: Callable[[str], int],
    tall: frozenset[str] | set[str],
    tall_keep_out: BaseGeometry,
) -> list[Tufts]:
    """Every entry's tufts, in a fixed order (land class, then the entry's position)."""
    out: list[Tufts] = []
    for land in sorted(cfg["by_land"]):
        zone = zones.get(land)
        if zone is None or zone.is_empty:
            continue
        shapely.prepare(zone)
        for k, entry in enumerate(cfg["by_land"][land]):
            t = scatter(zone, land, entry, salt_of(f"{land}/{k}/{entry['model']}"), cfg["scale"])
            if entry["model"] in tall:
                t = keep_tall_clear(t, tall_keep_out)
            if len(t):
                out.append(t)
    return out
