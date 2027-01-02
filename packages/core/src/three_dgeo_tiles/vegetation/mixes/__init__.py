# SPDX-License-Identifier: AGPL-3.0-or-later
"""Species mixes by land and region (ADR 0151 §3).

One YAML file per scope in this folder: ``ecoregion-<ECO_ID>.yml`` (RESOLVE 2017),
``country-<ISO 3166-1 alpha-2>.yml`` or ``biome-<BIOME_NUM, two digits>.yml``. Each file
has a list of rows, keyed by:

- ``land``: one land value or a list (``landcover.mapping.PROPERTIES["land"]``);
- ``origin``: native or planted (default native). A cell whose origin is unknown takes
  the native row (ADR 0151 §2: global maps can't tell native from planted);
- ``leaf_type`` (optional): needleleaf, broadleaf or mixed, for forest cells whose
  forest type is known; a row without it serves any;
- ``realm`` (optional, biome files only): a RESOLVE realm, e.g. ``Palearctic``, since one
  biome spans continents with different trees; a row without it serves any realm.

Each row gives ``trees`` (names of the taxa table, ``taxa.json``, with weights), ``low``
(low-plant model names with weights, written by flora; ADR 0151 §5), ``evidence`` (a
citation, or ``estimate``) and, where a common shape has no candidate, ``shapes_missing``
with the reason. Files carry ``author``, ``date`` and ``status`` (draft or reviewed):
only reviewed files are used unless drafts are allowed.

**The low plants** (``low``) are estimates, chosen by these rules:

- Names are base models of the tree library, never a flowering variant. Shares add to 1;
  how densely a land is planted is the ground cover stage's choice, not the mix's.
- Grassland lists are for native grassland. Global maps also call pasture and lawns
  grassland, so the ground cover stage plants it only where the origin is known to be
  native.
- Temperate forest has two ferns, the only forest-floor plants of the library: the crown
  fern for shade, bracken for open or drier ground. Other forest and true desert have an
  empty ``low``, but for the open savanna and spinifex woodlands: neither fern is typical
  of a tropical or boreal forest floor, and a wrong plant is worse than none.
- ``bare`` rows hold dune plants and no trees. They suit sand by the sea only, not
  riverbeds or rock, which the map does not tell apart. Biome 13 is the exception: its
  ``bare`` rows hold sparse desert plants, for the ground cover stage's desert rule.
- Australasian rows of biomes 4 and 8 are written for New Zealand.

**The lookup** (:meth:`MixTable.pick`): the ecoregion's file, then the country's, then
the biome's; for mangrove cells, finally the mangrove biome. Within a file the most
specific matching row wins (realm, then leaf type).
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

from three_dgeo_tiles.landcover.mapping import PROPERTIES

HERE = Path(__file__).parent
SCOPES = ("ecoregion", "country", "biome")
_NAME = re.compile(r"^(ecoregion-\d+|country-[A-Z]{2}|biome-\d{2})\.yml$")
#: Shapes every mix should have a candidate for (ADR 0151 §3), unless it says why not.
COMMON_SHAPES = ("round_broadleaf", "conifer")
#: RESOLVE's mangrove biome, the last resort for mangrove cells.
MANGROVE_BIOME = "14"


class MixError(ValueError):
    pass


class Row(BaseModel):
    model_config = ConfigDict(extra="forbid")
    land: list[str]
    origin: Literal["native", "planted"] = "native"
    leaf_type: Literal["needleleaf", "broadleaf", "mixed"] | None = None
    realm: str | None = None
    trees: dict[str, float]
    low: dict[str, float] = Field(default_factory=dict)
    evidence: str
    shapes_missing: dict[str, str] = Field(default_factory=dict)

    @field_validator("land", mode="before")
    @classmethod
    def _as_list(cls, v: object) -> object:
        return [v] if isinstance(v, str) else v

    @field_validator("land")
    @classmethod
    def _known_land(cls, v: list[str]) -> list[str]:
        bad = [x for x in v if x not in PROPERTIES["land"] or x == "unknown"]
        if bad:
            raise ValueError(f"unknown land values {bad}")
        return v

    @field_validator("trees", "low")
    @classmethod
    def _positive(cls, v: dict[str, float]) -> dict[str, float]:
        if any(w <= 0 for w in v.values()):
            raise ValueError("weights must be positive")
        return v


class MixFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scope: Literal["ecoregion", "country", "biome"]
    id: str
    name: str
    author: str
    date: str
    status: Literal["draft", "reviewed"]
    rows: list[Row]

    @field_validator("id", mode="before")
    @classmethod
    def _id_text(cls, v: object) -> object:
        return str(v) if isinstance(v, int) else v


@dataclass(frozen=True)
class Mix:
    """One row, as the stages use it."""

    id: str  # "<scope>:<id>/<land>/<origin>[/<leaf_type>][/<realm>]"
    scope: str
    trees: dict[str, float]
    low: dict[str, float]
    evidence: str
    status: str
    #: whether the row was chosen by the cell's leaf type or the ecoregions (the biome,
    #: realm or ecoregion), for the tree's licence_refs (ADR 0151 §9)
    by_leaf_type: bool = False
    by_ecoregions: bool = False


def _key(scope: str, ident: object) -> str:
    if scope == "biome":
        return f"{int(str(ident)):02d}"
    return str(ident)


def load_file(path: Path) -> MixFile:
    if not _NAME.match(path.name):
        raise MixError(f"{path.name}: name it ecoregion-<id>, country-<XX> or biome-<NN>.yml")
    try:
        doc = MixFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except ValueError as exc:
        raise MixError(f"{path.name}: {exc}") from exc
    if path.stem != f"{doc.scope}-{_key(doc.scope, doc.id)}":
        raise MixError(f"{path.name}: scope and id say {doc.scope}-{doc.id}")
    if doc.scope != "biome" and any(r.realm for r in doc.rows):
        raise MixError(f"{path.name}: realm is for biome files only")
    return doc


class MixTable:
    def __init__(self, files: Sequence[MixFile]) -> None:
        self.files: dict[tuple[str, str], MixFile] = {
            (f.scope, _key(f.scope, f.id)): f for f in files
        }

    def pick(
        self,
        *,
        land: str,
        origin: str,
        leaf_type: str | None,
        eco_id: int | None,
        iso3: str | None = None,
        biome: int | None,
        realm: str | None = None,
        country: str | None = None,
    ) -> Mix | None:
        """The mix for a place: the ecoregion's, then the country's (ISO 3166-1
        alpha-2; ``iso3`` is accepted as the same value for the ground cover stage),
        then the biome's. ``origin`` unknown takes the native row; ``leaf_type``
        unknown or None takes rows without one."""
        want_origin = "native" if origin in ("unknown", "", None) else origin
        lt = None if leaf_type in ("unknown", "", None) else leaf_type
        cc = country or iso3
        tries = (
            ("ecoregion", None if not eco_id else str(eco_id), True),
            ("country", cc, False),
            ("biome", None if not biome else _key("biome", biome), True),
            # mangroves have a biome of their own: a mangrove cell in another biome
            # (a harbour in a temperate ecoregion) takes it last
            ("biome", MANGROVE_BIOME if land == "mangrove" else None, False),
        )
        for scope, ident, by_eco in tries:
            f = self.files.get((scope, ident)) if ident else None
            if f is None:
                continue
            best: tuple[int, Row] | None = None
            for r in f.rows:
                if land not in r.land or r.origin != want_origin:
                    continue
                if r.leaf_type and r.leaf_type != lt:
                    continue
                if r.realm and r.realm != realm:
                    continue
                rank = (2 if r.realm else 0) + (1 if r.leaf_type else 0)
                if best is None or rank > best[0]:
                    best = (rank, r)
            if best is not None:
                r = best[1]
                parts = [f"{scope}:{ident}", land, r.origin]
                parts += [r.leaf_type] if r.leaf_type else []
                parts += [r.realm] if r.realm else []
                return Mix(
                    id="/".join(parts), scope=scope, trees=dict(r.trees), low=dict(r.low),
                    evidence=r.evidence, status=f.status, by_leaf_type=bool(r.leaf_type),
                    by_ecoregions=by_eco or bool(r.realm),
                )  # fmt: skip
        return None


def paths() -> list[Path]:
    return sorted(HERE.glob("*.yml"))


@lru_cache(maxsize=4)
def load(*, drafts: bool = False) -> MixTable:
    """The shipped mixes; drafts only when asked."""
    files = [load_file(p) for p in paths()]
    return MixTable([f for f in files if drafts or f.status == "reviewed"])


def versions(*, drafts: bool = False) -> dict[str, str]:
    """The sha256 of each mix file in use, for the fingerprint."""
    out = {}
    for p in paths():
        if drafts or load_file(p).status == "reviewed":
            out[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def all_rows() -> Mapping[str, list[Row]]:
    """Every file's rows, drafts included (for tests and the catalogue)."""
    return {p.name: load_file(p).rows for p in paths()}
