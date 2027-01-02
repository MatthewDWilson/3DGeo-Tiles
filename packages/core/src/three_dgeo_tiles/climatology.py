# SPDX-License-Identifier: AGPL-3.0-or-later
"""A site's monthly mean temperatures for the season time slider (ADR 0103).

The source is ERA5 1991-2020 daily mean 2 m temperature from the Open-Meteo archive API
(CC BY 4.0, checked in ADR 0092; the reanalysis is credited to the Copernicus Climate
Change Service). Only the twelve derived means are kept, with their citation, in the
``phenology`` block the vegetation stage reads (``monthly_c``, ``source``).

``build --season time-slider`` looks the site up (:func:`resolve`): the cache under
``$THREEDGEO_DATA_DIR/climatology``, then the bundled test-site table, then one fetch,
which is cached. If all fail, the vegetation stage uses the latitude-only model
(``phenology.latitude_site``), flagged as low confidence. The block goes into the build
config, so it is in the vegetation fingerprint like hand-entered values.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Sequence
from importlib import resources
from pathlib import Path
from typing import Any

import numpy as np
import structlog

from three_dgeo_tiles.config import data_dir

log = structlog.get_logger(__name__)

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
PERIOD = ("1991-01-01", "2020-12-31")
#: Cache entries are keyed by the site rounded to this many decimal places (about 1 km).
ROUND = 2
#: A bundled site serves AOIs within this distance of it.
BUNDLED_RADIUS_KM = 25.0


def site_key(lat: float, lon: float) -> tuple[float, float]:
    return round(lat, ROUND), round(lon, ROUND)


def cache_path(lat: float, lon: float, root: Path | None = None) -> Path:
    la, lo = site_key(lat, lon)
    base = (root or data_dir()) / "climatology"
    return base / f"era5-1991-2020_{la:+.{ROUND}f}_{lo:+.{ROUND}f}.json"


def monthly_means(dates: Sequence[str], temps: Sequence[float | None]) -> list[float]:
    """Twelve monthly means (°C, January first) of daily values: the mean over all days
    of each calendar month in the period (missing days skipped), to two decimals."""
    month = np.array([int(d[5:7]) for d in dates])
    t = np.array([np.nan if v is None else float(v) for v in temps])
    out = []
    for m in range(1, 13):
        sel = (month == m) & np.isfinite(t)
        if not sel.any():
            raise ValueError(f"no daily values for month {m}")
        out.append(round(float(t[sel].mean()), 2))
    return out


def citation(lat: float, lon: float) -> str:
    la, lo = site_key(lat, lon)
    ns = f"{abs(la):.2f} {'N' if la >= 0 else 'S'}"
    ew = f"{abs(lo):.2f} {'E' if lo >= 0 else 'W'}"
    return (
        f"ERA5 1991-2020 monthly means at {ns}, {ew} "
        "(Open-Meteo archive API, CC BY 4.0; Copernicus C3S)"
    )


def fetch(lat: float, lon: float, client: Any) -> dict[str, Any]:
    """The ``phenology`` block for a site: ERA5 1991-2020 daily means from the archive
    API, averaged per calendar month. ``client`` is a ``sources.http.HttpClient``."""
    la, lo = site_key(lat, lon)
    url = (
        f"{ARCHIVE_URL}?latitude={la}&longitude={lo}&start_date={PERIOD[0]}"
        f"&end_date={PERIOD[1]}&daily=temperature_2m_mean&timezone=GMT"
    )
    doc = client.get_json(url)
    daily = doc["daily"]
    return {
        "monthly_c": monthly_means(daily["time"], daily["temperature_2m_mean"]),
        "source": citation(lat, lon),
    }


def save(block: dict[str, Any], lat: float, lon: float, root: Path | None = None) -> Path:
    path = cache_path(lat, lon, root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(block, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def bundled_sites() -> list[dict[str, Any]]:
    """The bundled table: ERA5 values at each test site (``vegetation/climatology_sites.json``)."""
    text = resources.files("three_dgeo_tiles.vegetation").joinpath("climatology_sites.json")
    return list(json.loads(text.read_text("utf-8"))["sites"])


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance on a 6371 km sphere."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


def nearest_bundled(
    lat: float, lon: float, radius_km: float = BUNDLED_RADIUS_KM
) -> dict[str, Any] | None:
    """The bundled site nearest the point, if one is within ``radius_km``; its block."""
    best = min(bundled_sites(), key=lambda s: distance_km(lat, lon, s["lat"], s["lon"]))
    if distance_km(lat, lon, best["lat"], best["lon"]) > radius_km:
        return None
    return {"monthly_c": [float(v) for v in best["monthly_c"]], "source": str(best["source"])}


def resolve(
    lat: float,
    lon: float,
    *,
    fetch_missing: bool = True,
    client_factory: Callable[[], Any] | None = None,
    root: Path | None = None,
) -> tuple[dict[str, Any] | None, str]:
    """The site's ``phenology`` block and where it came from, in this order: the cache,
    the bundled table (within 25 km), a fetch (cached for next time), else None (the
    vegetation stage then uses the latitude-only model). A failed fetch is logged and
    falls through: a build never fails for want of site temperatures."""
    block = cached(lat, lon, root)
    if block is not None:
        return block, "cache"
    block = nearest_bundled(lat, lon)
    if block is not None:
        return block, "bundled"
    if fetch_missing:
        if client_factory is None:
            from three_dgeo_tiles.sources.http import HttpClient

            client_factory = HttpClient
        try:
            with client_factory() as client:
                block = fetch(lat, lon, client)
        except Exception as exc:  # network, HTTP or a malformed answer: fall back
            log.warning("site climatology fetch failed; latitude only", error=str(exc))
            return None, "latitude"
        save(block, lat, lon, root)
        return block, "fetched"
    return None, "latitude"


def cached(lat: float, lon: float, root: Path | None = None) -> dict[str, Any] | None:
    """The cached ``phenology`` block for the site, or None. A malformed file is an error,
    not a silent fallback."""
    path = cache_path(lat, lon, root)
    if not path.is_file():
        return None
    block = json.loads(path.read_text(encoding="utf-8"))
    if len(block.get("monthly_c", ())) != 12 or not block.get("source"):
        raise ValueError(f"{path}: not a phenology block (twelve monthly_c and a source)")
    return {"monthly_c": [float(v) for v in block["monthly_c"]], "source": str(block["source"])}
