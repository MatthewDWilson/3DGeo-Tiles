"""The middle version of a tree model, for about 40 to 150 m (ADR 0101, amendment).

A full model has up to 26,000 triangles and its mid-range twin about 60, so everything
within 150 m was drawn in full. :func:`middle_parts` makes a version of about 2,000 from
the full model, by one rule for every model:

- **Leaves, flowers and fruit:** an even share of the cards is kept, along a space-filling
  order, and each is enlarged about its own centre. The enlargement is found by halving:
  the crown then covers as much of the view as the full one, cut-out included. The leaves
  on a card stay their size: it shows its picture two or three times over, not stretched.
  Long blades (cabbage trees, pandanus) are each drawn as one flat strip, or two where
  they bend over, so that most of them can stay; those left get a little wider, never
  longer. A blade fills its picture, so repeating it would make a solid plate.
- **Branches made of rings** (every EZ-Tree model): each is rebuilt with three sides and
  the fewest segments that follow its line, as wide on average as the round one.
- **Other branches, and the solid stems of cacti:** simplified (quadric), as far as they go.

It depends on nothing but the model and its leaf textures, so it is the same every time."""

from __future__ import annotations

import heapq
import itertools
import math
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Part

F = npt.NDArray[np.float64]
I = npt.NDArray[np.int64]  # noqa: E741
#: A part's leaf cut-out: the texture's alpha (rows from the top), or None when opaque.
Cutout = Callable[[str], "npt.NDArray[np.uint8] | None"]

#: A middle version with more of the full model's triangles than this isn't worth a file.
MOST_KEPT = 0.75
CARD_TRIANGLES = 1000
#: A crown whose cover would stand elsewhere (:func:`moved` over this), or whose cards would
#: be enlarged more than this, gets more cards, step by step up to a most: few large cards
#: leave it patchy, and a spruce loses its tiers.
CARD_STEP, MOST_CARD_TRIANGLES = 400, 1800
CROWN_MOVED, CROWN_ENLARGED = 0.4, 2.2
#: The crown's cover is matched over both these distances at once, and may be this much off at
#: either; else it gets more cards, and in the end the model stays whole. Small leaves vanish
#: at different distances from cards of different sizes.
CROWN_DISTANCES_M = (60.0, 120.0)
CROWN_COVER = (0.82, 1.2)
#: With the most cards and still enlarged more than this, the model stays whole.
MOST_CROWN_ENLARGED = 2.5
#: Single cards hang one way when their pictures' mean direction is at least this long (1: all
#: the same). Repeated on larger cards, such pictures line up in rows over the whole crown
#: (jacaranda, in the viewer), so a model with them stays whole where a picture repeats.
ONE_WAY = 0.8
#: A crown stands in tiers (spruce, hemlock, terminalia) when its cover varies from row to row
#: by this share of itself, seen from :data:`TIER_DISTANCE_M`. Enlarged cards fill the gaps
#: between tiers: with less of the variation kept than ``TIERS_KEPT``, the model stays whole.
#: Set by eye on 42 models: the least tiered crown that blurred was *Thuja* at 0.269.
TIERED, TIERS_KEPT, TIER_DISTANCE_M, TIER_M = 0.26, 0.8, 45.0, 1.6
#: The leaves alone cover at least this share of the full ones' at the near distance, or the
#: model stays whole: where branches make up most of the cover, the total hides lost leaves.
LEAVES_KEPT = 0.7
BRANCH_TRIANGLES = 1000
#: Branches made of rings get more, step by step up to a most, until the bare tree stands
#: where it did (:func:`moved` at most this) and covers at least this share of what it did.
#: A leafless elm is a common sight in winter.
BRANCH_STEP, MOST_BRANCH_TRIANGLES = 400, 2600
MOVED, BARE_COVER = 0.5, 0.93
#: Branches that aren't rings lose too much of a bare tree below this.
LOOSE_BRANCH_TRIANGLES = 2800
MAX_ENLARGEMENT = 3.5
#: A piece with more triangles than this may be a rosette of leaves that touch at the foot.
ROSETTE_TRIANGLES = 24
#: Leaves at least this many times longer than wide are blades.
BLADE_ASPECT = 3.0
#: Blades get this many times the triangles that other leaves do.
BLADE_SHARE = 1.8
#: A blade more than this many times its own width looks like a plank or a solid frond in
#: the viewer (cabbage tree, dragon tree and Iriartea at three times, against pandanus at
#: 1.9): the crown gets more blades, and if that isn't enough the model stays whole.
WIDEST_BLADE = 2.0
#: A blade whose middle is further than this from the line between foot and tip, as a share
#: of that line, bends over: it gets two strips.
BLADE_BEND = 0.12
#: The distance the cover is matched at, and the views it is matched from (yaw, radians): 0,
#: 80 and 160 degrees, a third of a turn of a three-sided branch's 60-degree repeat apart.
MATCH_DISTANCE_M = 90.0
MATCH_YAWS = (0.0, math.radians(80), math.radians(160))
#: Metres a pixel covers at 1 m (1080 px viewport, 60 degrees), and samples across a pixel.
_PIXEL = 2 * math.tan(math.radians(30)) / 1080
_SUB = 4
#: Points worked on at once.
_BATCH = 1_000_000
_ALPHA = 128


def _pieces(positions: npt.NDArray[Any], tri: I) -> I:
    """The connected piece of each triangle, vertices at one place counting as one."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    _, weld = np.unique(np.round(positions, 4), axis=0, return_inverse=True)
    f = weld.ravel()[tri]
    n = int(weld.max()) + 1
    a, b = np.concatenate([f[:, 0], f[:, 1]]), np.concatenate([f[:, 1], f[:, 2]])
    lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1]
    return np.unique(lab[f[:, 0]], return_inverse=True)[1].ravel().astype(np.int64)


def _areas(p: npt.NDArray[Any], tri: I) -> F:
    t = p[tri].astype(np.float64)
    return np.asarray(vm.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2)


def _space_order(p: F) -> I:
    """The points along a Morton curve: neighbours in the crown are neighbours in it."""
    span = np.maximum(np.ptp(p, axis=0), 1e-9)
    q = ((p - p.min(axis=0)) / span * 1023).astype(np.int64)
    key = np.zeros(len(q), dtype=np.int64)
    for bit in range(10):
        for axis in range(3):
            key |= ((q[:, axis] >> bit) & 1) << (3 * bit + axis)
    return np.lexsort((np.arange(len(q)), key))


def _part(q: Part, p: F, n: npt.NDArray[Any], uv: npt.NDArray[Any], tri: npt.NDArray[Any]) -> Part:
    from three_dgeo_tiles.vegetation.instancing import Part

    return Part(
        q.name,
        p.astype(np.float32),
        n.astype(np.float32),
        uv.astype(np.float32),
        np.asarray(tri).ravel().astype(np.uint32),
    )


def _spans(a: F, owner: I, n: int) -> tuple[F, F]:
    """The least value and the span of each piece's, by column (0 for a piece left out)."""
    low, high = np.full((n, a.shape[1]), np.inf), np.full((n, a.shape[1]), -np.inf)
    np.minimum.at(low, owner, a)
    np.maximum.at(high, owner, a)
    there = np.isfinite(low)
    low, high = np.where(there, low, 0.0), np.where(there, high, 0.0)
    return low, high - low


def _along_uv(p: F, uv: F, owner: I, n: int) -> F:
    """How each piece's position changes with its texture coordinates, by least squares:
    (pieces, 2, 3), metres for a whole picture along u and along v."""

    def total(a: F) -> F:
        return np.bincount(owner, a, n)

    count = np.maximum(total(np.ones(len(p))), 1)
    t = uv - np.stack([total(uv[:, k]) / count for k in range(2)], axis=1)[owner]
    uu, vv, uw = total(t[:, 0] ** 2), total(t[:, 1] ** 2), total(t[:, 0] * t[:, 1])
    det = np.maximum(uu * vv - uw**2, 1e-12)
    out = np.zeros((n, 2, 3))
    for k in range(3):
        a, b = total(t[:, 0] * p[:, k]), total(t[:, 1] * p[:, k])
        out[:, 0, k], out[:, 1, k] = (vv * a - uw * b) / det, (uu * b - uw * a) / det
    return out


def _leaves(q: Part, tri: I) -> I:
    """The piece of each triangle, with a rosette whose leaves only touch taken apart."""
    c = _pieces(q.positions, tri)
    big = np.bincount(c)[c] > ROSETTE_TRIANGLES
    if not big.any():
        return c
    one = _pieces(np.arange(len(q.positions), dtype=np.float64)[:, None], tri)
    inside = np.zeros(int(c.max()) + 1, dtype=np.int64)
    np.add.at(inside, c[np.unique(one, return_index=True)[1]], 1)
    apart = big & (inside[c] >= 4)
    return np.unique(np.where(apart, c.max() + 1 + one, c), return_inverse=True)[1].ravel()


def _sizes(q: Part, c: I, tri: I) -> tuple[I, F, F, F]:
    """Each vertex's piece, and each piece's least and spanned texture coordinates and its
    size in metres along both texture axes."""
    n = int(c.max()) + 1
    owner = np.zeros(len(q.positions), dtype=np.int64)
    owner[tri.ravel()] = np.repeat(c, 3)
    uv = q.uvs.astype(np.float64)
    low, span = _spans(uv, owner, n)
    slope = _along_uv(q.positions.astype(np.float64), uv, owner, n)
    return owner, low, span, vm.norm(slope, axis=2) * span


def _long_blades(size: F) -> bool:
    """Whether most pieces of a part are long blades, from their sizes."""
    long = size.max(axis=1) >= BLADE_ASPECT * np.maximum(size.min(axis=1), 1e-9)
    return bool(np.median(long))


def _hangs_one_way(q: Part) -> bool:
    """Whether the part is single flat cards whose pictures nearly all point one way."""
    tri = q.indices.reshape(-1, 3).astype(np.int64)
    c = _leaves(q, tri)
    n = int(c.max()) + 1
    if len(tri) > 2 * n:  # tufts of cards, which point all ways within each
        return False
    owner = _sizes(q, c, tri)[0]
    down = _along_uv(q.positions.astype(np.float64), q.uvs.astype(np.float64), owner, n)[:, 1]
    long = vm.norm(down, axis=1)
    on = long > 1e-9
    return bool(on.any() and vm.norm((down[on] / long[on, None]).mean(axis=0)) >= ONE_WAY)


def _has_blades(q: Part) -> bool:
    tri = q.indices.reshape(-1, 3).astype(np.int64)
    return _long_blades(_sizes(q, _leaves(q, tri), tri)[3])


def _flat_blades(q: Part, owner: I, low: F, span: F, along: int) -> tuple[Part, int]:
    """Each blade as one flat strip from its foot to its tip, or as two that meet at its
    middle when the part's blades bend over (:data:`BLADE_BEND`), and the number of strips.
    ``along`` is the texture axis that runs the length of a blade. A blade's vertices follow
    one another, in pairs across it."""
    n = len(low)
    t = (q.uvs - low[owner]) / np.maximum(span[owner], 1e-9)

    def rows(ends: Sequence[float]) -> I:
        out = np.zeros((n, len(ends), 2), dtype=np.int64)
        for i, end in enumerate(ends):
            for side in (0, 1):
                far = 2 * np.abs(t[:, along] - end) + np.abs(t[:, 1 - along] - side)
                order = np.lexsort((np.arange(len(far)), far, owner))
                out[:, i, side] = order[np.searchsorted(owner[order], np.arange(n))]
        return out

    v = rows((0.0, 0.5, 1.0))
    line = q.positions[v].astype(np.float64).mean(axis=2)
    chord = np.maximum(vm.norm(line[:, 2] - line[:, 0], axis=1), 1e-9)
    bend = vm.norm(line[:, 1] - (line[:, 0] + line[:, 2]) / 2, axis=1) / chord
    if np.median(bend) <= BLADE_BEND:
        v = v[:, [0, 2]]
    strips = v.shape[1] - 1
    p, normal = q.positions[v].astype(np.float64), q.normals[v].astype(np.float64)
    quads = []
    for i in range(strips):
        a, b, d = p[:, i, 0], p[:, i, 1], p[:, i + 1, 0]
        # the faces look the way the blade's normals do
        face = np.cross(b - a, d - a)
        back = (face * normal[:, i : i + 2].sum(axis=(1, 2))).sum(axis=1) < 0
        quads.append(
            np.where(back[:, None], [0, 3, 1, 0, 2, 3], [0, 1, 3, 0, 3, 2])
            + 2 * i
            + (2 * strips + 2) * np.arange(n)[:, None]
        )
    k = v.reshape(-1)
    return _part(q, p.reshape(-1, 3), q.normals[k], q.uvs[k], np.concatenate(quads, 1)), strips


def thin_cards(q: Part, share: float) -> Callable[[float], Part]:
    """The part's pieces thinned, evenly, to ``share`` of its triangles; the result takes
    the enlargement."""
    tri = q.indices.reshape(-1, 3).astype(np.int64)
    c = _leaves(q, tri)
    owner, low, span, size = _sizes(q, c, tri)
    blades = _long_blades(size)
    n = len(low)
    if blades:
        budget = share * BLADE_SHARE * len(tri)
        q, strips = _flat_blades(q, owner, low, span, int(np.median(np.argmax(size, axis=1))))
        share = min(1.0, budget / (2 * strips * n))
        tri = q.indices.reshape(-1, 3).astype(np.int64)
        c = np.repeat(np.arange(n), 2 * strips)
    mid = q.positions[tri].astype(np.float64).mean(axis=1)
    count = np.bincount(c, minlength=n)
    centre = np.stack([np.bincount(c, mid[:, k], n) / count for k in range(3)], axis=1)
    keep = max(1, min(n, round(n * share)))
    kept = _space_order(centre)[((np.arange(keep) + 0.5) * n / keep).astype(np.int64)]
    on = np.isin(c, kept)
    verts, inv = np.unique(tri[on], return_inverse=True)
    owner = np.zeros(len(verts), dtype=np.int64)
    owner[inv.ravel()] = np.repeat(c[on], 3)
    base, top = q.positions[verts].astype(np.float64), float(q.positions[:, 1].max())
    uv = q.uvs[verts].astype(np.float64)
    # the point on a blade's middle line beside each vertex: the mean of its pair
    middle = (base + q.positions[verts ^ 1]) / 2 if blades else base

    def repeats(scale: float) -> F:
        """How often each piece shows its picture, per texture axis: whole pictures only,
        or a leaf would be cut off at the card's edge. A picture that runs on already runs
        on further; a part of one is stretched."""
        whole = max(1.0, float(math.floor(scale + 0.5)))
        out = np.where(span > 1.05, scale, np.where(span >= 0.9, whole, 1.0))
        return np.asarray(out)

    def enlarged(scale: float) -> Part:
        if blades:  # the same surface as a card enlarged both ways
            p, times = (base - middle) * scale**2 + middle, np.ones((n, 2))
        else:
            p, times = (base - centre[owner]) * scale + centre[owner], repeats(scale)
        p[:, 1] = np.clip(p[:, 1], min(0.0, float(base[:, 1].min())), top)
        return _part(q, p, q.normals[verts], uv * times[owner], inv)

    return enlarged


def _ring_size(p: F) -> int | None:
    """Vertices per ring of a tube written ring by ring, each closed by a repeat of its
    first vertex; None when it isn't one."""
    again = np.flatnonzero(np.abs(p[1:] - p[0]).max(axis=1) < 1e-5)
    if not len(again):
        return None
    r = int(again[0]) + 2
    if r < 4 or len(p) % r or len(p) < 2 * r:
        return None
    q = p.reshape(-1, r, 3)
    return r if np.allclose(q[:, 0], q[:, -1], atol=1e-4) else None


def _tubes(q: Part) -> tuple[list[tuple[F, F, F]], Part | None]:
    """Each branch made of rings as (ring centres, ring radii, ring texture coordinates),
    and what is left of the part: pieces of any other form, or None."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    tri = q.indices.reshape(-1, 3).astype(np.int64)
    n = len(q.positions)
    a, b = np.concatenate([tri[:, 0], tri[:, 1]]), np.concatenate([tri[:, 1], tri[:, 2]])
    lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1]
    order = np.argsort(lab, kind="stable")
    out = []
    other = np.zeros(n, dtype=bool)
    for v in np.split(order, np.flatnonzero(np.diff(lab[order])) + 1):
        p = q.positions[v].astype(np.float64)
        r = _ring_size(p)
        if r is None:
            other[v] = True
            continue
        ring = p.reshape(-1, r, 3)
        centre = ring[:, :-1].mean(axis=1)
        radius = vm.norm(ring[:, :-1] - centre[:, None], axis=2).mean(axis=1)
        out.append((centre, radius, q.uvs[v].astype(np.float64).reshape(-1, r, 2)))
    left = tri[other[tri[:, 0]]]
    if not len(left):
        return out, None
    verts, inv = np.unique(left, return_inverse=True)
    p = q.positions[verts].astype(np.float64)
    return out, _part(q, p, q.normals[verts], q.uvs[verts], inv)


def _joined(q: Part, parts: Sequence[Part]) -> Part:
    starts = np.cumsum([0, *(len(a.positions) for a in parts[:-1])])
    return _part(
        q,
        np.concatenate([a.positions for a in parts]).astype(np.float64),
        np.concatenate([a.normals for a in parts]),
        np.concatenate([a.uvs for a in parts]),
        np.concatenate([a.indices + o for a, o in zip(parts, starts, strict=True)]),
    )


def _strays(c: F, w: F, rings: Sequence[int]) -> tuple[float, int]:
    """How far the branch strays from its present segments, and the ring where it does."""
    best = (0.0, -1)
    for i, j in itertools.pairwise(rings):
        if j - i < 2:
            continue
        m = np.arange(i + 1, j)
        axis = c[j] - c[i]
        t = np.clip(vm.rowdot(c[m] - c[i], np.broadcast_to(axis, (len(m), 3))), 0, None)
        t = np.clip(t / max(float(vm.dot(axis, axis)), 1e-12), 0, 1)
        off = vm.norm(c[m] - c[i] - t[:, None] * axis, axis=1) + np.abs(
            w[m] - w[i] - t * (w[j] - w[i])
        )
        k = int(np.argmax(off))
        if off[k] > best[0]:
            best = (float(off[k]), int(m[k]))
    return best


def slim_tubes(q: Part, tubes: Sequence[tuple[F, F, F]], target: int, sides: int = 3) -> Part:
    """The branches with ``sides`` sides and about ``target`` triangles: one segment each,
    largest first, then one more at a time where a branch strays furthest."""
    area = np.array(
        [float((vm.norm(np.diff(c, axis=0), axis=1) * (w[1:] + w[:-1])).sum()) for c, w, _ in tubes]
    )
    room = max(1, target // (2 * sides))
    keep = [int(k) for k in np.argsort(-area, kind="stable")[:room]]
    rings = {k: [0, len(tubes[k][0]) - 1] for k in keep}
    heap = [(-_strays(tubes[k][0], tubes[k][1], rings[k])[0], k) for k in keep]
    heapq.heapify(heap)
    for _ in range(room - len(keep)):
        off, k = heapq.heappop(heap)
        if off >= -1e-3:
            break
        rings[k] = sorted([*rings[k], _strays(tubes[k][0], tubes[k][1], rings[k])[1]])
        heapq.heappush(heap, (-_strays(tubes[k][0], tubes[k][1], rings[k])[0], k))
    # a prism's mean width is the round tube's when its corners stand this much further out
    wide = math.pi / (sides * math.sin(math.pi / sides))
    turn = np.arange(sides + 1) / sides * 2 * math.pi
    ps, ns, uvs, tri, o = [], [], [], [], 0
    for k in sorted(keep):
        c, w, t = (a[rings[k]] for a in tubes[k])
        d = np.gradient(c, axis=0)
        d /= np.maximum(vm.norm(d, axis=1, keepdims=True), 1e-9)
        x = np.cross(d[0], [0.0, 1.0, 0.0] if abs(d[0][1]) < 0.9 else [1.0, 0.0, 0.0])
        around = np.round(np.linspace(0, t.shape[1] - 1, sides + 1)).astype(np.int64)
        for i in range(len(c)):
            x = x - d[i] * float(vm.dot(x, d[i]))
            x /= max(float(vm.norm(x)), 1e-9)
            n = np.cos(turn)[:, None] * x + np.sin(turn)[:, None] * np.cross(d[i], x)
            ps.append(c[i] + n * w[i] * wide)
            ns.append(n)
            uvs.append(t[i][around])
            if i:
                for s in range(sides):
                    a, b = o - (sides + 1) + s, o + s
                    tri += [[a, a + 1, b], [b, a + 1, b + 1]]
            o += sides + 1
    p = np.concatenate(ps)
    p[:, 1] = np.maximum(p[:, 1], min(0.0, float(q.positions[:, 1].min())))
    return _part(q, p, np.concatenate(ns), np.concatenate(uvs), np.array(tri))


def moved(full: F, light: F) -> float:
    """How much of the cover is elsewhere, as a share of the full model's (0: the same)."""
    return float(np.abs(full - light).sum() / max(full.sum(), 1e-9))


def tiers(view: F, distance_m: float) -> list[tuple[F, F]]:
    """Per half of each picture, the cover of each row, and how far it is from its mean over
    the rows within :data:`TIER_M`: tiers of branches alternate from one side to the other."""
    pixel = distance_m * _PIXEL
    window = max(3, int(TIER_M / pixel) | 1)
    out = []
    for picture in view:
        middle = picture.shape[1] // 2
        for half in (picture[:, :middle], picture[:, middle:]):
            row = half.sum(axis=1)
            mean = np.convolve(row, np.ones(window) / window, "same")
            out.append((np.asarray(row), np.asarray(row - mean)))
    return out


def tiers_blur(full: F, light: F, distance_m: float) -> bool:
    """Whether the full crown stands in tiers and the light one loses them."""
    a, b = tiers(full, distance_m), tiers(light, distance_m)
    varies = sum(float((d * d).sum()) for _, d in a)
    if varies <= TIERED**2 * sum(float((r * r).sum()) for r, _ in a):
        return False
    same = sum(float((d * e).sum()) for (_, d), (_, e) in zip(a, b, strict=True))
    return same < TIERS_KEPT * varies


def slim_until_still(q: Part, tubes: Sequence[tuple[F, F, F]], share: float) -> Part:
    """:func:`slim_tubes` with ``share`` of the branches' triangles, and more when the
    branches would stand elsewhere, or be too few, without."""
    full = cover([slim_tubes(q, tubes, len(q.indices), sides=8)], lambda _: None)
    for total in range(BRANCH_TRIANGLES, MOST_BRANCH_TRIANGLES + 1, BRANCH_STEP):
        out = slim_tubes(q, tubes, max(12, round(total * share)))
        light = cover([out], lambda _: None)
        if moved(full, light) <= MOVED and light.sum() >= BARE_COVER * full.sum():
            break
    return out


def simplified(q: Part, target: int) -> Part:
    """The part welded and simplified towards ``target`` triangles, normals made anew."""
    import fast_simplification
    from scipy.spatial import cKDTree

    tri = q.indices.reshape(-1, 3).astype(np.int64)
    if target >= len(tri):
        return q
    pos, weld = np.unique(np.round(q.positions, 4), axis=0, return_inverse=True)
    p, f = fast_simplification.simplify(
        pos.astype(np.float32), weld.ravel()[tri].astype(np.int32), target_count=target, agg=3
    )
    if not 0 < len(f) < len(tri):
        return q
    t = p[f].astype(np.float64)
    face = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n = np.stack(
        [np.bincount(f.ravel(), np.repeat(face[:, k], 3), len(p)) for k in range(3)], axis=1
    )
    size = vm.norm(n, axis=1, keepdims=True)
    near = cKDTree(q.positions.astype(np.float64)).query(p.astype(np.float64))[1]
    # faces that cancel out, or are flat to nothing, leave no direction: take the model's
    n = np.where(size > 1e-12, n / np.maximum(size, 1e-12), q.normals[near])
    return _part(q, p.astype(np.float64), n, q.uvs[near], f)


def _across(
    a: npt.NDArray[np.float32], tri: I, k: I, u: npt.NDArray[np.float32], v: npt.NDArray[np.float32]
) -> npt.NDArray[np.float32]:
    """A value at the corners, at points inside the triangles ``k``."""
    c = a[tri].astype(np.float32)
    base = c[:, 0]
    return np.asarray(base[k] + u * (c[:, 1] - base)[k] + v * (c[:, 2] - base)[k])


def _levels(alpha: npt.NDArray[np.uint8]) -> list[npt.NDArray[np.float32]]:
    """The cut-out and its smaller versions, each half the size of the one before."""
    out = [alpha.astype(np.float32)]
    while min(out[-1].shape) > 1:
        a = out[-1][: out[-1].shape[0] // 2 * 2, : out[-1].shape[1] // 2 * 2]
        four = a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]
        out.append((four / 4).astype(np.float32))
    return out


def _level(q: Part, tri: I, yaw: float, pixel: float, shape: tuple[int, ...]) -> F:
    """How far down :func:`_levels` a graphics card goes for each triangle: until a pixel
    is at most one texel across and down. A card seen at a slant goes further."""
    p, uv = q.positions.astype(np.float64), q.uvs.astype(np.float64) * [shape[1], shape[0]]
    x, y, t = (p[:, 0] * math.cos(yaw) + p[:, 2] * math.sin(yaw))[tri], p[:, 1][tri], uv[tri]
    ax, ay, bx, by = (a[:, k] - a[:, 0] for k in (1, 2) for a in (x, y))
    det = ax * by - ay * bx
    det = np.where(np.abs(det) < 1e-9, 1e-9, det)[:, None]
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    across, down = (
        (a * by[:, None] - b * ay[:, None]) / det,
        (b * ax[:, None] - a * bx[:, None]) / det,
    )
    most = np.maximum(vm.norm(across, axis=1), vm.norm(down, axis=1)) * pixel
    return np.asarray(np.log2(np.maximum(most, 1.0)))


def cover(parts: Sequence[Part], cutout: Cutout, distance_m: float = MATCH_DISTANCE_M) -> F:
    """What the parts cover of the view at a distance, from the side, one picture per yaw of
    :data:`MATCH_YAWS`: each pixel's share, by points spread over the surfaces.

    The cut-out is read as the viewer reads it, from the smaller version its graphics card
    takes at that size and slant: leaves vanish there, which shows in a crown with few cards
    and not in the full one, whose cards lie ten deep."""
    pixel = distance_m * _PIXEL
    sub = pixel / _SUB
    rng = np.random.default_rng(1)
    half, tall = 10.0, 12.0  # metres: a model is 10 m tall
    nx, ny = int(2 * half / sub) // _SUB * _SUB, int(tall / sub) // _SUB * _SUB
    out = np.zeros((len(MATCH_YAWS), ny, nx), dtype=bool)
    for q in parts:
        tri = q.indices.reshape(-1, 3).astype(np.int64)
        each = rng.poisson(_areas(q.positions, tri) / sub**2 * 2)
        every = np.repeat(np.arange(len(tri), dtype=np.int32), each)
        us, vs = rng.random((2, len(every)), dtype=np.float32)
        alpha = cutout(q.name)
        deeps = []
        if alpha is not None:
            levels = _levels(alpha)
            flat = np.concatenate([a.ravel() for a in levels])
            size = np.array([a.shape for a in levels])
            start = np.cumsum([0, *(a.size for a in levels[:-1])])
            last = len(levels) - 1
            deeps = [
                np.minimum(_level(q, tri, yaw, pixel, alpha.shape), last) for yaw in MATCH_YAWS
            ]
        # a full crown has tens of millions of points: in batches, or they fill gigabytes
        for first in range(0, len(every), _BATCH):
            part = slice(first, first + _BATCH)
            k, u, v = every[part].astype(np.int64), us[part], vs[part]
            over = u + v > 1
            u[over], v[over] = 1 - u[over], 1 - v[over]
            px, py, pz = (_across(q.positions[:, a], tri, k, u, v) for a in range(3))
            y = ((py + 1.0) / sub).astype(np.int32)
            if alpha is not None:
                tu, tv = (_across(q.uvs[:, a], tri, k, u, v) % 1.0 for a in (0, 1))
            for i, yaw in enumerate(MATCH_YAWS):
                x = ((px * math.cos(yaw) + pz * math.sin(yaw) + half) / sub).astype(np.int32)
                on = (x >= 0) & (x < nx) & (y >= 0) & (y < ny)
                if alpha is not None:
                    at = np.flatnonzero(on)
                    kk, uu, vv = k[at], tu[at], tv[at]
                    value = np.zeros(len(at), dtype=np.float32)
                    deep = deeps[i]
                    for lv, share in ((np.floor(deep), 1 - deep % 1), (np.ceil(deep), deep % 1)):
                        lv = lv.astype(np.int64)
                        h, w = (size[lv, a].astype(np.int32)[kk] for a in (0, 1))
                        row = np.minimum((vv * h).astype(np.int32), h - 1)
                        column = np.minimum((uu * w).astype(np.int32), w - 1)
                        cell = start[lv].astype(np.int32)[kk] + row * w + column
                        value += share.astype(np.float32)[kk] * flat[cell]
                    on[at] = value >= _ALPHA
                out[i, y[on], x[on]] = True
    return np.asarray(
        out.reshape(len(out), ny // _SUB, _SUB, nx // _SUB, _SUB).mean(
            axis=(2, 4), dtype=np.float64
        )
    )


def middle_parts(
    parts: Sequence[Part], cutout: Cutout, seasonal: tuple[str, ...]
) -> tuple[Part, ...] | None:
    """The parts of the middle version, in the model's order, or None when the model
    would hardly get lighter, its blades far too wide (:data:`WIDEST_BLADE`) or its cards
    far too large (:data:`MOST_CROWN_ENLARGED`, :data:`ONE_WAY`),
    its crown too thin or dense near or far, its leaves too few (:data:`LEAVES_KEPT`) or its
    tiers blurred (:data:`TIERED`).

    Parts whose names start with ``seasonal`` (flowers, fruit) are thinned and enlarged as
    the leaves are, but don't count towards the crown."""
    is_bark = [q.name.startswith("bark") for q in parts]
    crown = [q for q, b in zip(parts, is_bark, strict=True) if not b]
    crown = [q for q in crown if not q.name.startswith(seasonal)]
    cards = sum(len(q.indices) // 3 for q in crown)
    wood = sum(len(q.indices) // 3 for q, b in zip(parts, is_bark, strict=True) if b)
    bark: dict[int, Part] = {}
    for i, q in enumerate(parts):
        if not is_bark[i]:
            continue
        if wood <= BRANCH_TRIANGLES:
            bark[i] = q
            continue
        tubes, left = _tubes(q)
        own = len(q.indices) // 3 / wood
        loose = len(left.indices) / len(q.indices) if left is not None else 0.0
        made = []
        if tubes:
            part = own * (1 - loose)
            made.append(slim_until_still(q, tubes, part))
        if left is not None:
            made.append(simplified(left, max(12, round(LOOSE_BRANCH_TRIANGLES * own * loose))))
        bark[i] = made[0] if len(made) == 1 else _joined(q, made)

    def tree(ps: Sequence[Part]) -> list[F]:
        drawn = [q for q in ps if not q.name.startswith(seasonal)]
        return [cover(drawn, cutout, d) for d in CROWN_DISTANCES_M]

    def shares(views: Sequence[F]) -> list[float]:
        """What the tree covers of what the full one does, at each distance."""
        return [
            float(a.sum()) / max(float(b.sum()), 1e-9) for a, b in zip(views, full, strict=True)
        ]

    bladed = any(cutout(q.name) is not None and _has_blades(q) for q in crown)
    one_way = any(cutout(q.name) is not None and _hangs_one_way(q) for q in crown)

    def with_crown(share: float) -> tuple[list[Part], float, list[F]]:
        """The tree with this share of its cards, enlarged to cover what all of them did,
        the enlargement, and what it covers."""
        fixed, thin = dict(bark), {}
        for i, q in enumerate(parts):
            if is_bark[i]:
                continue
            if share >= 1.0:  # every card stays: nothing to flatten or widen
                fixed[i] = q
            elif cutout(q.name) is None:  # a cactus's stems and pads are solid, not cards
                fixed[i] = simplified(q, max(12, round(len(q.indices) // 3 * share)))
            else:
                thin[i] = thin_cards(q, share)

        def at(scale: float) -> list[Part]:
            return [fixed[i] if i in fixed else thin[i](scale) for i in range(len(parts))]

        if not thin:
            return at(1.0), 1.0, tree(at(1.0))
        seen: dict[float, list[F]] = {}

        def off(scale: float) -> float:
            if scale not in seen:
                seen[scale] = tree(at(scale))
            return sum(shares(seen[scale])) / len(CROWN_DISTANCES_M) - 1

        lo, hi = 1.0, MAX_ENLARGEMENT
        for _ in range(6):
            scale = (lo + hi) / 2
            lo, hi = (scale, hi) if off(scale) < 0 else (lo, scale)
        # the cover steps up where cards begin to show their picture once more: the search
        # can end on such a step, and the better side of it is taken
        best = min((lo, hi), key=lambda k: (abs(off(k)), k))
        return at(best), best, seen[best]

    def leaves(ps: Sequence[Part]) -> float:
        """What the leaves cover without the branches, at the near distance."""
        own = [q for q, wood in zip(ps, is_bark, strict=True) if not wood]
        own = [q for q in own if not q.name.startswith(seasonal)]
        return float(cover(own, cutout, CROWN_DISTANCES_M[0]).sum())

    full, all_leaves = tree(parts), leaves(parts)
    out: list[Part] = []
    wide, uneven, scale = False, False, 1.0
    for most in range(CARD_TRIANGLES, MOST_CARD_TRIANGLES + 1, CARD_STEP):
        share = min(1.0, most / cards) if cards else 1.0
        out, scale, views = with_crown(share)
        wide = bladed and scale**2 > WIDEST_BLADE
        uneven = not all(CROWN_COVER[0] <= k <= CROWN_COVER[1] for k in shares(views))
        uneven = uneven or leaves(out) < LEAVES_KEPT * all_leaves
        elsewhere = [moved(a, b) for a, b in zip(full, views, strict=True)]
        still = sum(elsewhere) / len(elsewhere) <= CROWN_MOVED
        if share >= 1.0 or (still and scale <= CROWN_ENLARGED and not wide and not uneven):
            break
    most_enlarged = 1.5 if one_way else MOST_CROWN_ENLARGED  # from 1.5 a picture repeats
    if wide or uneven or (not bladed and scale >= most_enlarged):
        return None
    near = [
        cover([q for q in ps if not q.name.startswith(seasonal)], cutout, TIER_DISTANCE_M)
        for ps in (parts, out)
    ]
    if tiers_blur(near[0], near[1], TIER_DISTANCE_M):
        return None
    kept = sum(len(q.indices) for q in out) / sum(len(q.indices) for q in parts)
    return tuple(out) if kept <= MOST_KEPT else None


def cutouts(files: Mapping[str, bytes], materials: Mapping[str, Mapping[str, Any]]) -> Cutout:
    """The leaf cut-outs of a texture set, read once each."""
    import io

    from PIL import Image

    read: dict[str, npt.NDArray[np.uint8] | None] = {}

    def of(name: str) -> npt.NDArray[np.uint8] | None:
        spec = materials[name]
        if not spec.get("alpha"):
            return None
        f = str(spec["texture"])
        if f not in read:
            with Image.open(io.BytesIO(files[f])) as im:
                read[f] = np.asarray(im.convert("RGBA"))[..., 3]
        return read[f]

    return of
