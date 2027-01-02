# SPDX-License-Identifier: AGPL-3.0-or-later
"""Reading the land map at points (ADR 0151 §1): for the vegetation and ground cover stages.

Open the ``landcover`` stage's result with :func:`open_site`; it is None when the stage
was off or wrote no site record. Points are in the processing CRS. Off the map, or where
no source said, a property is ``unknown`` (code 0); off the ecoregions, ``eco_id`` and
``biome`` are 0 (none).
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.landcover.mapping import PROPERTIES

BANDS = tuple(PROPERTIES)


@dataclass
class Site:
    country: str | None
    map_path: Path | None
    ecoregions: list[tuple[Any, dict[str, Any]]] = field(default_factory=list)
    #: the map's sources in order, and the ecoregions' source (ADR 0151 §9)
    sources: list[str] = field(default_factory=list)
    ecoregion_source: str | None = None

    @property
    def iso3(self) -> str | None:
        """The country code (ISO 3166-1 alpha-2), under the name the ground cover
        stage first used."""
        return self.country

    def properties_at(self, x: npt.ArrayLike, y: npt.ArrayLike) -> dict[str, npt.NDArray[np.uint8]]:
        """The four property codes at each point (index into ``PROPERTIES[prop]``)."""
        xs, ys = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        out = {p: np.zeros(xs.shape, dtype=np.uint8) for p in BANDS}
        if self.map_path is None or xs.size == 0:
            return out
        import rasterio

        with rasterio.open(self.map_path) as src:
            rows, cols = rasterio.transform.rowcol(src.transform, xs, ys)
            r, c = np.asarray(rows), np.asarray(cols)
            inside = (r >= 0) & (r < src.height) & (c >= 0) & (c < src.width)
            for i, p in enumerate(BANDS, start=1):
                band = src.read(i)
                out[p][inside] = band[r[inside], c[inside]]
        return out

    def sources_at(self, x: npt.ArrayLike, y: npt.ArrayLike) -> dict[str, list[str]]:
        """Per property, the source id that gave each point's value ("" where none did,
        or the map predates the source bands)."""
        xs, ys = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        out = {p: [""] * xs.size for p in BANDS}
        if self.map_path is None or xs.size == 0:
            return out
        import rasterio

        with rasterio.open(self.map_path) as src:
            if src.count < 2 * len(BANDS):
                return out
            rows, cols = rasterio.transform.rowcol(src.transform, xs, ys)
            r, c = np.asarray(rows), np.asarray(cols)
            inside = (r >= 0) & (r < src.height) & (c >= 0) & (c < src.width)
            for i, p in enumerate(BANDS, start=len(BANDS) + 1):
                band = src.read(i)
                idx = np.zeros(xs.shape, dtype=np.int64)
                idx[inside] = band[r[inside], c[inside]]
                out[p] = [
                    self.sources[k - 1] if 0 < k <= len(self.sources) else ""
                    for k in idx.ravel().tolist()
                ]
        return out

    @staticmethod
    def names(prop: str, codes: Sequence[int] | npt.ArrayLike) -> list[str]:
        values = PROPERTIES[prop]
        return [values[int(k)] for k in np.asarray(codes).ravel()]

    def ecoregion_at(
        self, x: npt.ArrayLike, y: npt.ArrayLike
    ) -> tuple[npt.NDArray[np.int64], npt.NDArray[np.int64]]:
        """``eco_id`` and ``biome`` at each point; 0 where there is none."""
        import shapely

        xs, ys = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        eco = np.zeros(xs.shape, dtype=np.int64)
        biome = np.zeros(xs.shape, dtype=np.int64)
        for geom, props in self.ecoregions:
            hit = shapely.contains_xy(geom, xs, ys) & (eco == 0)
            eco[hit] = int(props["eco_id"])
            biome[hit] = int(props["biome"])
        return eco, biome

    def realm_of(self, eco_id: int) -> str | None:
        for _, props in self.ecoregions:
            if int(props["eco_id"]) == int(eco_id):
                return str(props["realm"])
        return None


def open_site(result: Any) -> Site | None:
    """The land map of a ``landcover`` stage result, or None when it has none."""
    if result is None or "site" not in result.outputs:
        return None
    import shapely

    doc = json.loads((result.dir / result.outputs["site"]["file"]).read_text(encoding="utf-8"))
    map_path = result.dir / doc["map"]["file"] if doc.get("map") else None
    ecos: list[tuple[Any, dict[str, Any]]] = []
    if doc.get("ecoregions"):
        gj = json.loads((result.dir / doc["ecoregions"]["file"]).read_text(encoding="utf-8"))
        for f in gj["features"]:
            g = shapely.geometry.shape(f["geometry"])
            shapely.prepare(g)
            ecos.append((g, f["properties"]))
    return Site(
        country=doc.get("country"), map_path=map_path, ecoregions=ecos,
        sources=list(doc.get("sources") or []), ecoregion_source=doc.get("ecoregion_source"),
    )  # fmt: skip
