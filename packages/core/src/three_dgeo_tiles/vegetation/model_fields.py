# SPDX-License-Identifier: AGPL-3.0-or-later
"""A library model's name, version and digest, as a tree records them (ADR 0150 part 2).

The version and digest are those of the 3DGeo-Flora release that ``flora.lock.json`` pins
(ADR 0149 section 1). A model the release doesn't hold yet takes its ``version`` from
``catalogue.json`` and no digest: it has none until it is published. The scientific name
always comes from ``catalogue.json`` (empty for the few models without one, such as a
stump).
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from functools import lru_cache
from typing import Any

from three_dgeo_tiles.vegetation import flora
from three_dgeo_tiles.vegetation.instancing import LIBRARY_DIR

CATALOGUE_PATH = LIBRARY_DIR / "catalogue.json"


@lru_cache(maxsize=1)
def _records() -> dict[str, dict[str, str]]:
    lock = flora.read_lock()["models"]
    cat = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["models"]
    out: dict[str, dict[str, str]] = {}
    for name in sorted(set(lock) | set(cat)):
        pinned = lock.get(name)
        c = cat.get(name) or {}
        out[name] = {
            "name": name,
            "scientific_name": str(c.get("scientific_name") or ""),
            "version": str((pinned or c).get("version") or ""),
            "sha256": str(pinned["model_sha256"]) if pinned else "",
            "licence": str((pinned or c).get("licence") or ""),
            "credit": str((pinned or c).get("credit") or ""),
        }
    return out


def model_record(name: str) -> dict[str, str]:
    """The companion and tile-table fields of a tree drawn with model ``name``."""
    r = _records().get(name) or {"version": "", "sha256": ""}
    return {"model_name": name, "model_version": r["version"], "model_sha256": r["sha256"]}


_EMPTY = dict.fromkeys(("name", "scientific_name", "version", "sha256", "licence", "credit"), "")


def models_manifest(names: Iterable[str]) -> list[dict[str, Any]]:
    """The manifest's ``models`` list (ADR 0150 part 2): one record per model used,
    sorted by name, with its scientific name, version, digest, licence and credit."""
    recs = _records()
    return [dict(recs.get(n) or _EMPTY | {"name": n}) for n in sorted(set(names))]
