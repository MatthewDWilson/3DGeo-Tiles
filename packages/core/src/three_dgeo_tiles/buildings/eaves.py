"""The underside and the edge board of a template roof's overhang (ADR 0147).

The roof strips of :func:`templates.overhang` are single-sided: from the street the
overhang is open from below and has a knife edge. This module closes it: a **soffit**
under every strip, parallel to the roof and a board's depth below it, and a **fascia**
(a bargeboard on a verge) down the strip's outer edge. Drawing only, in the trim tone;
the building's mesh, table and city model are unchanged.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

EAVES_VERSION = "2"  # 2: the record is read from the row as the stage holds it

#: The fascia's depth, and so the soffit's drop below the roof strip (m).
FASCIA_M = 0.18
#: Part ids of :func:`eaves_triangles`.
SOFFIT, FASCIA = 0, 1


def _key(p: Any) -> tuple[float, float, float]:
    return (round(float(p[0]), 6), round(float(p[1]), 6), round(float(p[2]), 6))


def eaves_triangles(
    strips: FloatArray, roof: FloatArray, *, fascia_m: float = FASCIA_M
) -> tuple[FloatArray, npt.NDArray[np.int64]]:
    """Soffit and fascia triangles (k, 3, 3) for overhang ``strips`` (m, 3, 3), and the
    part of each (:data:`SOFFIT`, :data:`FASCIA`). ``roof`` is the roof the strips hang
    from (its triangles, without the strips): a strip edge shared with it is the wall
    line, where nothing is drawn.

    - **Soffit:** each strip again, ``fascia_m`` lower and facing down.
    - **Fascia:** a vertical board ``fascia_m`` deep under every free edge of the
      strips (an edge of one strip only, and not on the roof), facing away from the
      strips. The ends of a run of strips are closed the same way.
    """
    strips = np.asarray(strips, dtype=np.float64).reshape(-1, 3, 3)
    if not len(strips):
        return np.zeros((0, 3, 3)), np.zeros(0, dtype=np.int64)
    drop = np.array([0.0, 0.0, float(fascia_m)])
    soffit = strips[:, ::-1] - drop

    on_roof = {_key(p) for p in np.asarray(roof, dtype=np.float64).reshape(-1, 3)}
    edges: dict[tuple[Any, Any], list[tuple[FloatArray, FloatArray, FloatArray]]] = {}
    for tri in strips:
        for k in range(3):
            a, b, c = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
            ka, kb = _key(a), _key(b)
            edges.setdefault((min(ka, kb), max(ka, kb)), []).append((a, b, c))
    fascia: list[FloatArray] = []
    for (ka, kb), users in sorted(edges.items()):
        if len(users) != 1 or (ka in on_roof and kb in on_roof):
            continue
        a, b, c = users[0]
        if np.hypot(*(b - a)[:2]) < 1e-9:
            continue  # a vertical edge has no board under it
        # outward: away from the strip's third corner, in plan
        out = np.array([(b - a)[1], -(b - a)[0], 0.0])
        if float(out @ (c - a)) < 0:
            a, b = b, a
        fascia += [np.stack([a, b, b - drop]), np.stack([a, b - drop, a - drop])]
    tris = np.concatenate([soffit, np.stack(fascia)]) if fascia else soffit
    part = np.asarray([SOFFIT] * len(soffit) + [FASCIA] * len(fascia), dtype=np.int64)
    return tris, part
