# SPDX-License-Identifier: AGPL-3.0-or-later
"""CityJSON 2.0 building blocks for the city-model product (ADR 0053, ADR 0054).

Integer vertices with a fixed transform, materials de-duplicated by colour, the
reversible NCName escape for CityGML ``gml:id``, the reference-system URLs, and the
assembly of one CityJSON document per level-1 tile.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.config import repo_root

#: Vertex precision (1 mm).
SCALE = 0.001
#: The appearance theme: the colours the tiles show.
THEME = "3dgeo-tiles"
#: The extension's versioned path in the repository (and on GitHub Pages).
EXTENSION_REL = Path("docs/schemas/cityjson/3dgeo-tiles/1.0/3dgeo-tiles.ext.json")


def extension_path() -> Path:
    """The Extension schema in the checkout (builds run from a checkout, like the
    pipeline configuration)."""
    root = repo_root()
    if root is None or not (root / EXTENSION_REL).is_file():
        raise FileNotFoundError(f"{EXTENSION_REL} not found: run from a checkout")
    return root / EXTENSION_REL


@cache
def extension() -> dict[str, Any]:
    doc: dict[str, Any] = json.loads(extension_path().read_text(encoding="utf-8"))
    return doc


class Vertices:
    """Integer vertices (CityJSON ``transform``), de-duplicated."""

    def __init__(self, translate: tuple[float, float, float]) -> None:
        self.translate = translate
        self.index: dict[tuple[int, int, int], int] = {}
        self.items: list[tuple[int, int, int]] = []

    def add(self, x: float, y: float, z: float) -> int:
        k = (
            round((x - self.translate[0]) / SCALE),
            round((y - self.translate[1]) / SCALE),
            round((z - self.translate[2]) / SCALE),
        )
        i = self.index.get(k)
        if i is None:
            i = self.index[k] = len(self.items)
            self.items.append(k)
        return i

    def ring(self, pts: Iterable[Iterable[float]]) -> list[int]:
        """A ring's vertex indices, without consecutive duplicates after quantisation
        or a closing repeat."""
        out = [self.add(*p) for p in pts]
        ring = [v for j, v in enumerate(out) if j == 0 or v != out[j - 1]]
        if len(ring) > 1 and ring[0] == ring[-1]:
            ring.pop()
        return ring

    def coords(self, ids: Iterable[int]) -> npt.NDArray[np.float64]:
        """Quantised coordinates (metres, relative to ``translate``) of ``ids``."""
        return np.asarray([self.items[i] for i in ids], dtype=np.float64) * SCALE


class Materials:
    """CityJSON ``appearance.materials``, one per distinct colour (``#rrggbb``)."""

    def __init__(self) -> None:
        self.index: dict[str, int] = {}
        self.items: list[dict[str, Any]] = []

    def add(self, hex_colour: str | None) -> int | None:
        if not hex_colour:
            return None
        h = hex_colour.lower()
        i = self.index.get(h)
        if i is None:
            rgb = [round(int(h[k : k + 2], 16) / 255.0, 4) for k in (1, 3, 5)]
            i = self.index[h] = len(self.items)
            self.items.append({"name": h, "diffuseColor": rgb, "ambientIntensity": 1.0})
        return i


def hex_colour(rgba: Iterable[Any] | None) -> str | None:
    if rgba is None:
        return None
    v = [int(c) for c in list(rgba)[:3]]
    return "#{:02x}{:02x}{:02x}".format(*v)


def paint(g: dict[str, Any], roof: int | None, wall: int | None) -> None:
    """Roof colour on roof surfaces, facade colour on walls (and on other surface types
    roofer writes, such as outer ceilings), none on the ground surface."""
    if roof is None and wall is None:
        return
    sem = g.get("semantics")
    kinds = [s["type"] for s in sem["surfaces"]] if sem else []

    def pick(v: int | None) -> int | None:
        k = kinds[v] if v is not None and kinds else None
        return roof if k == "RoofSurface" else None if k == "GroundSurface" else wall

    if sem is None:
        vals: Any = None
    elif g["type"] == "Solid":
        vals = [[pick(v) for v in shell] for shell in sem["values"]]
    else:
        vals = [pick(v) for v in sem["values"]]
    if vals is not None:
        g["material"] = {THEME: {"values": vals}}


def ncname(feature_id: str) -> str:
    """Reversible NCName for ``gml:id``: every character but ASCII letters, digits, ``.``
    and ``-`` (and ``_`` itself) becomes ``_xHHHH_`` (the XML name-escaping convention).
    ``bldg:overture:<uuid>`` -> ``bldg_x003A_overture_x003A_<uuid>``."""
    out = "".join(
        c if (c.isascii() and c.isalnum()) or c in ".-" else f"_x{ord(c):04X}_" for c in feature_id
    )
    if not out or not out[0].isalpha():
        raise ValueError(f"feature ID does not start with a letter: {feature_id!r}")
    return out


@cache
def crs_code(hcrs: int, vcrs: int) -> int:
    """The EPSG compound CRS of ``hcrs`` + ``vcrs`` if EPSG has one, else ``hcrs``.

    Luxembourg has one (9897, LUREF + NG95), and NZ since EPSG 12 (11460, NZTM +
    NZVD2016, in the pinned PROJ 9.9 database); LV95 + LN02 does not, so Zurich's files
    name the horizontal CRS. Every file also carries ``+verticalReferenceSystem``."""
    from pyproj import CRS
    from pyproj.database import query_crs_info
    from pyproj.enums import PJType

    for info in query_crs_info(auth_name="EPSG", pj_types=PJType.COMPOUND_CRS):
        try:
            parts = CRS.from_epsg(int(info.code)).sub_crs_list
        except Exception:  # a definition PROJ cannot build is not ours
            continue
        if [p.to_epsg() for p in parts] == [hcrs, vcrs]:
            return int(info.code)
    return hcrs


def epsg_url(code: int) -> str:
    return f"https://www.opengis.net/def/crs/EPSG/0/{code}"


def compact(objs: Mapping[str, Any], items: list[tuple[int, int, int]]) -> list[list[int]]:
    """Renumber vertices in object order, keeping only those a boundary uses (rings
    dropped as degenerate leave some unused)."""
    used: dict[int, int] = {}

    def remap(b: Any) -> Any:
        if isinstance(b, int):
            return used.setdefault(b, len(used))
        return [remap(x) for x in b]

    for key in sorted(objs):
        for g in objs[key]["geometry"]:
            g["boundaries"] = remap(g["boundaries"])
    out: list[list[int]] = [[0, 0, 0]] * len(used)
    for old, new in used.items():
        out[new] = list(items[old])
    return out


def document(
    objs: Mapping[str, Any],
    vx: Vertices,
    mats: Materials | None,
    *,
    identifier: str,
    title: str,
    hcrs: int,
    vcrs: int,
    sources: list[dict[str, Any]],
    extension_url: str | None = None,
) -> dict[str, Any]:
    """One CityJSON 2.0 document. Objects are sorted by key; vertices are renumbered in
    that order, so the file depends only on its content."""
    ext = extension()
    ordered = dict(sorted(objs.items()))
    vertices = compact(ordered, vx.items)
    doc: dict[str, Any] = {
        "type": "CityJSON",
        "version": "2.0",
        "transform": {"scale": [SCALE] * 3, "translate": list(vx.translate)},
        "metadata": {
            "identifier": identifier,
            # The CityJSON 2.0 schema takes one CRS URL; the OGC crs-compound form fails it.
            "referenceSystem": epsg_url(crs_code(hcrs, vcrs)),
            "title": title,
        },
        "extensions": {
            "3DGeoTiles": {"url": extension_url or ext["url"], "version": ext["version"]}
        },
        "+verticalReferenceSystem": epsg_url(vcrs),
        "+sources": sources,
        "CityObjects": ordered,
        "vertices": vertices,
    }
    if mats is not None and mats.items:
        doc["appearance"] = {"materials": mats.items, "default-theme-material": THEME}
    return doc


def write(doc: Mapping[str, Any], path: Path) -> int:
    """Write ``doc`` compactly (one line); return its size in bytes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(doc, separators=(",", ":"), ensure_ascii=False) + "\n"
    path.write_text(data, encoding="utf-8")
    return len(data.encode())


def translate_for(x: float, y: float) -> tuple[float, float, float]:
    """A round translate near ``(x, y)`` so integer vertices stay small."""
    return (float(math.floor(x / 1000.0) * 1000), float(math.floor(y / 1000.0) * 1000), -100.0)


def _walk(v: Any, f: Any) -> Any:
    if isinstance(v, list):
        return [_walk(x, f) for x in v]
    return f(v)


def palette(doc: dict[str, Any], n: int) -> dict[str, int]:
    """Reduce a document's materials to at most ``n`` colours (median cut), remapping
    every material value in place (``citymodel.material_palette``, ADR 0053 decision 7).

    Viewers such as ninja draw nothing with more than about 200 materials. Returns the
    material counts before and after and the largest and median channel change (0-255).
    """
    from PIL import Image

    mats = doc.get("appearance", {}).get("materials") or []
    if len(mats) <= n:
        return {"before": len(mats), "after": len(mats), "max_error": 0, "median_error": 0}
    rgb = np.array(
        [[round(c * 255) for c in m["diffuseColor"]] for m in mats], dtype=np.uint8
    ).reshape(1, -1, 3)
    q = Image.fromarray(rgb).quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    k = len(q.getpalette() or []) // 3
    pal = np.array((q.getpalette() or [])[: 3 * k], dtype=np.int64).reshape(-1, 3)
    idx = np.asarray(q).reshape(-1)
    used = sorted(set(idx.tolist()))
    renum = {old: new for new, old in enumerate(used)}
    new_of = [renum[int(i)] for i in idx]
    for obj in doc["CityObjects"].values():
        for g in obj.get("geometry", []):
            for theme in (g.get("material") or {}).values():
                theme["values"] = _walk(theme["values"], lambda v: None if v is None else new_of[v])
    doc["appearance"]["materials"] = [
        {
            "name": "#{:02x}{:02x}{:02x}".format(*(int(c) for c in pal[i])),
            "diffuseColor": [round(int(c) / 255.0, 4) for c in pal[i]],
            "ambientIntensity": 1.0,
        }
        for i in used
    ]
    err = np.abs(pal[idx] - rgb.reshape(-1, 3).astype(np.int64)).max(axis=1)
    return {
        "before": len(mats),
        "after": len(used),
        "max_error": int(err.max()),
        "median_error": int(np.median(err)),
    }
