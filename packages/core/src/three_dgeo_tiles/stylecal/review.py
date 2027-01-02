# SPDX-License-Identifier: AGPL-3.0-or-later
"""Render-review support: fixed views per context and a per-context product summary
(plan E3, ADR 0085).

- ``pick_views``: for each building context and each vegetation context, up to
  ``per_context`` places to look at, chosen deterministically from the companion layer
  (200 m grid cells holding enough features of that context, ranked by a hash of the cell
  key), so two products of the same AOI are seen from exactly the same cameras.
- ``summarise``: per context, the style variants drawn (archetype, facade group and
  variant, roof pattern; tree archetype and detail), the fallbacks taken (no archetype
  evidence, unobserved roof colour, geometry fallback, an ``unknown`` or catch-all context),
  plus the product's size and build time (``qa/stages.json``).

The camera, sun and exposure are fixed by the viewer (heading north, the March-equinox
sun at 11:00 local solar time, no HDR); the renderer is ``scripts/evaluate/render_compare.py``.
"""

from __future__ import annotations

import collections
import hashlib
import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np

from three_dgeo_tiles.stylecal import UNKNOWN
from three_dgeo_tiles.stylecal.structure import context_of

#: Grid cell (m) for choosing review places.
CELL_M = 200.0
#: A cell is a candidate for a context when it holds at least this many of its features.
MIN_FEATURES = 8
#: Camera: range (m) and pitch (degrees) per kind; heading is north.
CAMERA = {"building": (260.0, -35.0), "tree": (160.0, -30.0)}
#: Context keys in ``style_choices`` per feature type.
CONTEXT_KEY = {"building": "context", "tree": "vegetation_context"}
#: Style-choice keys counted as variants per feature type.
VARIANT_KEYS = {
    "building": ("archetype", "facade_group", "facade_variant", "roof_pattern"),
    "tree": ("archetype", "detail"),
}
#: Vegetation contexts that are catch-alls rather than evidence.
CATCH_ALL = frozenset({"other", UNKNOWN})


@dataclass(frozen=True)
class View:
    kind: str  # "building" or "tree"
    context: str
    cell: str
    x: float
    y: float
    z: float  # median ground (or base) elevation of the features, orthometric
    n: int  # features of the context in the cell
    range_m: float
    pitch_deg: float


def _choices(value: Any) -> dict[str, Any]:
    if isinstance(value, str):
        try:
            doc = json.loads(value)
        except ValueError:
            return {}
        return doc if isinstance(doc, dict) else {}
    return dict(value) if isinstance(value, Mapping) else {}


def _text(value: Any) -> str:
    """A text column's value, with None and NaN (missing in parquet) as empty."""
    if value is None or (isinstance(value, float) and value != value):
        return ""
    return str(value)


def _labelled(companion: gpd.GeoDataFrame, kind: str) -> gpd.GeoDataFrame:
    f = companion[(companion["feature_type"] == kind) & companion.geometry.notna()].copy()
    f["ctx_"] = [context_of(c, CONTEXT_KEY[kind]) for c in f["style_choices"]]
    pts = f.geometry.representative_point()
    f["x_"], f["y_"] = pts.x.to_numpy(), pts.y.to_numpy()
    return f


def pick_views(companion: gpd.GeoDataFrame, per_context: int = 2) -> list[View]:
    """Review places per context, the same for any product of the same AOI (as long as
    the context labels agree)."""
    out: list[View] = []
    for kind in ("building", "tree"):
        f = _labelled(companion, kind)
        if f.empty:
            continue
        f["cell_"] = [
            f"{int(np.floor(x / CELL_M))}_{int(np.floor(y / CELL_M))}"
            for x, y in zip(f["x_"], f["y_"], strict=True)
        ]
        elev_col = "ground_elev_m" if kind == "building" else "base_elev_m"
        rng_m, pitch = CAMERA[kind]
        for ctx in sorted(set(f["ctx_"])):
            sub = f[f["ctx_"] == ctx]
            counts = sub.groupby("cell_").size()

            def rank(c: str, k: str = kind, x: str = ctx) -> str:
                return hashlib.sha256(f"{k}|{x}|{c}".encode()).hexdigest()

            cells = sorted((str(c) for c, n in counts.items() if n >= MIN_FEATURES), key=rank)
            for cell in cells[:per_context]:
                s = sub[sub["cell_"] == cell]
                z = np.asarray(s[elev_col], dtype=np.float64) if elev_col in s else np.zeros(1)
                z = z[np.isfinite(z)]
                zm = float(np.median(z)) if len(z) else 0.0
                x, y = float(s["x_"].mean()), float(s["y_"].mean())
                out.append(View(kind, ctx, cell, x, y, zm, len(s), rng_m, pitch))
    return out


def summarise(product: Path, companion: gpd.GeoDataFrame | None = None) -> dict[str, Any]:
    """Per-context variants and fallbacks, product size and build time."""
    comp = companion if companion is not None else gpd.read_parquet(
        product / "metadata" / "features.parquet")  # fmt: skip
    size = sum(p.stat().st_size for p in product.rglob("*") if p.is_file())
    stages_file = product / "qa" / "stages.json"
    stages = json.loads(stages_file.read_text()) if stages_file.is_file() else {}
    report: dict[str, Any] = {
        "product": product.name,
        "style_profile": None,
        "size_bytes": size,
        "build_seconds": round(sum(float(s.get("seconds", 0.0)) for s in stages.values()), 1),
        "stage_seconds": {k: round(float(v.get("seconds", 0.0)), 1) for k, v in stages.items()},
        "contexts": {},
    }
    style = product / "style_profile.json"
    if style.is_file():
        doc = json.loads(style.read_text())
        report["style_profile"] = f"{doc.get('id')}@{doc.get('version')}"
    for kind in ("building", "tree"):
        f = comp[comp["feature_type"] == kind]
        per: dict[str, dict[str, Any]] = {}
        for _, row in f.iterrows():
            ch = _choices(row["style_choices"])
            ctx = str(ch.get(CONTEXT_KEY[kind]) or UNKNOWN)
            e = per.setdefault(ctx, {"features": 0, "variants": collections.defaultdict(
                collections.Counter), "fallbacks": collections.Counter()})  # fmt: skip
            e["features"] += 1
            for k in VARIANT_KEYS[kind]:
                if k in ch:
                    e["variants"][k][str(ch[k])] += 1
            if kind == "building":
                if not ch:
                    # No style drawn at all, e.g. official 3D building models used as given.
                    e["fallbacks"]["style_not_applied"] += 1
                elif ch.get("archetype_evidence") in (None, "none"):
                    e["fallbacks"]["archetype_without_evidence"] += 1
                if "roof_fallback_colour" in ch:
                    e["fallbacks"]["roof_colour_not_observed"] += 1
                if _text(row.get("fallback_reason")):
                    e["fallbacks"]["geometry_fallback"] += 1
            if ctx in CATCH_ALL:
                e["fallbacks"]["catch_all_context"] += 1
        report["contexts"][kind] = {
            ctx: {
                "features": e["features"],
                "variants": {k: dict(sorted(c.items())) for k, c in sorted(e["variants"].items())},
                "distinct_variants": {k: len(c) for k, c in sorted(e["variants"].items())},
                "fallbacks": dict(sorted(e["fallbacks"].items())),
            }
            for ctx, e in sorted(per.items())
        }
    return report


def views_json(views: list[View]) -> list[dict[str, Any]]:
    return [asdict(v) for v in views]
