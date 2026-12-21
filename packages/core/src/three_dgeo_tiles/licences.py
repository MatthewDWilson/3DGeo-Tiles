"""The licence gate (ADR 0105): a source or user file whose licence restricts the output
(non-commercial, share-alike or no-derivatives) is refused unless the user accepts its
licence, and an accepted one marks the product.

ODbL (OpenStreetMap, Overture) is share-alike for the database, not for produced works,
and stays allowed. Free-text licences (government open-data terms) count as
unrestricted unless the source descriptor declares ``licence_terms``.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, ConfigDict

#: Share-alike licences that bind the database, not produced works such as these tiles.
SHARE_ALIKE_ALLOWED = frozenset({"ODBL-1.0"})


class LicenceTerms(BaseModel):
    """What a licence restricts. Declared on a source descriptor where its ``licence``
    is free text the gate cannot read."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    non_commercial: bool = False
    share_alike: bool = False
    no_derivatives: bool = False


class LicenceGateError(ValueError):
    """A build would use a restricted licence the user hasn't accepted."""


def _key(licence: str) -> str:
    """A licence id compared case-insensitively, with spaces and underscores as hyphens."""
    return re.sub(r"[\s_]+", "-", licence.strip()).upper()


def terms_of(licence: str, declared: LicenceTerms | None = None) -> LicenceTerms:
    """The terms of ``licence``: as declared, else read from a Creative Commons id
    (``CC-BY-NC-SA-4.0``, ``CC BY-NC 4.0``), else unrestricted (ODbL: share-alike)."""
    if declared is not None:
        return declared
    key = _key(licence)
    if key.startswith("ODBL"):
        return LicenceTerms(share_alike=True)
    if not key.startswith("CC-BY"):
        return LicenceTerms()
    parts = set(key.split("-"))
    return LicenceTerms(
        non_commercial="NC" in parts, share_alike="SA" in parts, no_derivatives="ND" in parts
    )


def reasons(licence: str, terms: LicenceTerms) -> list[str]:
    """Why ``licence`` restricts the output, empty if it doesn't."""
    out = []
    if terms.non_commercial:
        out.append("non-commercial")
    if terms.share_alike and _key(licence) not in SHARE_ALIKE_ALLOWED:
        out.append("share-alike")
    if terms.no_derivatives:
        out.append("no derivatives")
    return out


@dataclass(frozen=True)
class Restriction:
    source_id: str
    title: str
    licence: str
    reasons: tuple[str, ...]


def restrictions(sources: Iterable[Mapping[str, Any]]) -> list[Restriction]:
    """The restricted ones among ``sources`` (``source_id``, ``title``, ``licence`` and
    optional ``licence_terms``), sorted by id."""
    out = []
    for s in sources:
        declared = s.get("licence_terms")
        terms = terms_of(
            str(s["licence"]),
            LicenceTerms.model_validate(declared) if declared is not None else None,
        )
        why = reasons(str(s["licence"]), terms)
        if why:
            out.append(
                Restriction(
                    str(s["source_id"]),
                    str(s.get("title") or s["source_id"]),
                    str(s["licence"]),
                    tuple(why),
                )
            )
    return sorted(out, key=lambda r: r.source_id)


def unaccepted(found: Iterable[Restriction], accepted: Iterable[str]) -> list[Restriction]:
    """Those whose licence is not among ``accepted`` (ids compared case-insensitively)."""
    ok = {_key(a) for a in accepted}
    return [r for r in found if _key(r.licence) not in ok]


def notice(found: Iterable[Restriction]) -> str:
    """The sentence that tells a user what accepting means for the output."""
    found = list(found)
    licences = sorted({r.licence for r in found})
    why = sorted({w for r in found for w in r.reasons})
    names = ", ".join(f"{r.title} ({r.licence})" for r in found)
    return (
        f"This product uses {names}. Its output is then bound by "
        f"{' and '.join(licences)} ({', '.join(why)}): you may not use or share it on "
        "other terms."
    )


def output_licence(found: Iterable[Restriction]) -> dict[str, Any]:
    """The product's marking (``attribution.json`` and the manifest), ``{}`` when no
    restricted licence was used."""
    found = list(found)
    if not found:
        return {}
    return {
        "restricted": True,
        "licences": sorted({r.licence for r in found}),
        "reasons": sorted({w for r in found for w in r.reasons}),
        "sources": [r.source_id for r in found],
        "notice": notice(found),
    }


def build_sources(lock_entries: Iterable[Any], config: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Every source a build reads: the lock's entries and the user files its config
    names (species areas, ADR 0104)."""
    out = [
        {
            "source_id": e.source_id,
            "title": str(e.version.get("collection_title") or e.source_id),
            "licence": e.licence,
            "licence_terms": (
                e.licence_terms.model_dump() if e.licence_terms is not None else None
            ),
        }
        for e in lock_entries
    ]
    areas = (config.get("vegetation") or {}).get("species_areas")
    if areas:
        from pathlib import Path

        path = Path(str(areas.get("path", "")))  # named as leaf_habit.load_species_areas does
        out.append(
            {
                "source_id": areas.get("id") or f"user.species_areas.{path.stem}",
                "title": areas.get("title") or f"Species areas ({path.name})",
                "licence": str(areas.get("licence", "")),
                "licence_terms": areas.get("licence_terms"),
            }
        )
    return out


def gate(ctx: Any, accepted: Iterable[str]) -> Any:
    """``ctx`` with the product's marking in ``config.tiles.output_licence`` (so the
    tiles stage re-runs), or ``ctx`` unchanged when no restricted licence is used.
    Raises :class:`LicenceGateError` for a restricted licence not in ``accepted``."""
    import dataclasses

    found = restrictions(build_sources(ctx.lock.entries, ctx.config))
    if missing := unaccepted(found, accepted):
        raise LicenceGateError(
            notice(missing)
            + " To build it, accept "
            + ("each licence" if len({r.licence for r in missing}) > 1 else "the licence")
            + ": "
            + " ".join(f"--accept-licence {lic!r}" for lic in sorted({r.licence for r in missing}))
        )
    if not found:
        return ctx
    tiles = {**ctx.config.get("tiles", {}), "output_licence": output_licence(found)}
    return dataclasses.replace(ctx, config={**ctx.config, "tiles": tiles})
