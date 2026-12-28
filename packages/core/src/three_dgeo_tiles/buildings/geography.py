# SPDX-License-Identifier: AGPL-3.0-or-later
"""Which style pack a building takes under ``--style auto`` (P2-57, ADR 0144).

The library's ``geography.json`` (workstream I) says where each pack applies: a regional
pack lists ISO 3166-2 subdivision codes, or GSS codes in England (where ISO 3166-2 has
no regions); a country pack lists only its ISO 3166-1 code; a pack with ``auto: false``
is reached only by naming it. A building's codes come from the boundary pieces its
representative point falls in (the OSM boundaries table, ADR 0142, or Natural Earth).

The order: a GSS code, then the ISO 3166-2 subdivision, then the more local ISO 3166-2
code, then the country's pack; a building matching none has no pack and keeps the style's generic appearance.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

#: How a building's pack was found, in the order tried (recorded as ``pack_by``).
PACK_BY = ("gss", "subdivision", "local", "country", "generic")


@dataclass(frozen=True)
class PackIndex:
    """Code → pack id, per kind of code."""

    gss: dict[str, str] = field(default_factory=dict)
    subdivision: dict[str, str] = field(default_factory=dict)
    country: dict[str, str] = field(default_factory=dict)


def pack_index(geography: Mapping[str, Any]) -> PackIndex:
    """The lookup tables of the library's pack geography, by pack id
    (:func:`~three_dgeo_tiles.buildings.packs.load_geography`). A code claimed by two
    packs is an error (the library check also refuses it); ``auto: false`` packs are left
    out."""
    gss: dict[str, str] = {}
    sub: dict[str, str] = {}
    country: dict[str, str] = {}

    def claim(table: dict[str, str], code: str, pack: str) -> None:
        if table.get(code, pack) != pack:
            raise ValueError(f"geography: {code} is claimed by {table[code]} and {pack}")
        table[code] = pack

    for pack, e in sorted(geography.items()):
        if e.get("auto") is False:
            continue
        codes_gss, codes_sub = e.get("gss") or [], e.get("iso3166_2") or []
        for c in codes_gss:
            claim(gss, str(c), pack)
        for c in codes_sub:
            claim(sub, str(c), pack)
        if not codes_gss and not codes_sub:
            claim(country, str(e["iso3166_1"]), pack)
    return PackIndex(gss, sub, country)


def library_index() -> PackIndex:
    """:func:`pack_index` of the shipped library."""
    from three_dgeo_tiles.buildings import packs

    return pack_index(packs.load_geography())


def choose(
    index: PackIndex,
    iso3166_1: str | None,
    iso3166_2: str | None = None,
    iso3166_2_local: str | None = None,
    gss: str | None = None,
) -> tuple[str | None, str]:
    """``(pack id, pack_by)`` for a building's codes; ``(None, "generic")`` when none
    matches: no pack, so the building keeps the style's generic appearance."""
    if gss and gss in index.gss:
        return index.gss[gss], "gss"
    if iso3166_2 and iso3166_2 in index.subdivision:
        return index.subdivision[iso3166_2], "subdivision"
    if iso3166_2_local and iso3166_2_local in index.subdivision:
        return index.subdivision[iso3166_2_local], "local"
    if iso3166_1 and iso3166_1 in index.country:
        return index.country[iso3166_1], "country"
    return None, "generic"


#: The boundary codes a piece carries and a building records (ADR 0142 column names).
CODE_COLUMNS = ("iso3166_1", "iso3166_2", "iso3166_2_local", "gss")


def assign(
    points: Mapping[str, Any],
    pieces: Sequence[tuple[Any, Mapping[str, str | None]]],
    index: PackIndex,
) -> dict[str, dict[str, str]]:
    """Feature id → ``{pack, pack_by, <codes>}`` (codes that are set only; ``pack``
    absent for the generic looks). ``points``: each building's representative point;
    ``pieces``: ``(polygon, codes)`` in the table's order, the first piece holding a point
    wins. A point in no piece (outside the cells asked about) gets ``pack_by: none``."""
    import shapely

    geoms = [g for g, _ in pieces]
    tree = shapely.STRtree(geoms)
    fids = sorted(points)
    hit: dict[int, int] = {}
    if fids and geoms:
        pi, gi = tree.query([points[f] for f in fids], predicate="intersects")
        for p, g in sorted(zip(pi.tolist(), gi.tolist(), strict=True)):
            hit.setdefault(p, g)
    out: dict[str, dict[str, str]] = {}
    for k, fid in enumerate(fids):
        if k not in hit:
            out[fid] = {"pack_by": "none"}
            continue
        codes = {c: v for c in CODE_COLUMNS if (v := pieces[hit[k]][1].get(c))}
        pack, by = choose(index, *(codes.get(c) for c in CODE_COLUMNS))
        out[fid] = {**codes, "pack_by": by, **({"pack": pack} if pack else {})}
    return out
