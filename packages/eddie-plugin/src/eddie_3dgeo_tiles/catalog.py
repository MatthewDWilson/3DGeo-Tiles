# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Terria catalogue group (plan §7 M12).

EDDIE calls ``catalog()`` on every ``/terria-catalog.json`` request, and an exception
breaks the whole catalogue, so the result is cached for a short time and any error
gives an empty group list (logged).
"""

from __future__ import annotations

import threading
import time
from typing import Any

from eddie_3dgeo_tiles import config, products
from eddie_3dgeo_tiles.logs import get_logger

log = get_logger(__name__)

GROUP_NAME = "3D Tiles (3DGeo-Tiles)"
_lock = threading.Lock()
_cache: tuple[float, list[dict[str, Any]]] | None = None


def _item(p: products.Product) -> dict[str, Any]:
    manifest = products.manifest(p)
    name = p.aoi_id.replace("-", " ").title()
    generator = manifest.get("generator")
    attribution = config.plugin_url(f"/products/{p.id}/ATTRIBUTION.md")
    mark = manifest.get("output_licence") or {}  # ADR 0105: set only when restricted
    info = [{"name": "Attribution", "content": f"[ATTRIBUTION.md]({attribution})"}]
    if mark:
        info.insert(
            0,
            {
                "name": "Licence",
                "content": f"**{mark.get('notice', 'Restricted licence')}** "
                f"({', '.join(mark.get('licences', []))})",
            },
        )
    return {
        "type": "3d-tiles",
        "id": f"3dgeo-tiles-{p.id}",
        "name": f"{name} ({p.fp16[:8]})",
        "url": config.plugin_url(f"/products/{p.id}/tileset.json"),
        "description": (
            f"3DGeo-Tiles product {p.id}"
            + (f", built with {generator}" if generator else "")
            + ". "
            + (f"{mark['notice']} " if mark.get("notice") else "")
            + "Attribution and licences: ATTRIBUTION.md in the product."
        ),
        "info": info,
    }


def build_groups() -> list[dict[str, Any]]:
    items = [_item(p) for p in products.latest_products()]
    if not items:
        return []
    return [{"type": "group", "name": GROUP_NAME, "members": items, "isOpen": False}]


def catalog() -> list[dict[str, Any]]:
    """One Terria group with a ``3d-tiles`` item per published product (the latest
    per AOI); ``[]`` when there is none or on any error."""
    global _cache
    with _lock:
        now = time.monotonic()
        if _cache is not None and now - _cache[0] < config.EnvVariable.THREEDGEO_CATALOG_TTL:
            return _cache[1]
        try:
            groups = build_groups()
        except Exception as exc:
            log.exception("catalog failed", error=f"{type(exc).__name__}: {exc}")
            groups = []
        _cache = (now, groups)
        return groups


def clear_cache() -> None:
    global _cache
    with _lock:
        _cache = None
