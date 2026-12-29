# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mapping files: one source's class codes -> the land map's four properties (ADR 0151 §2).

A mapping lives in ``landcover/mappings/<source_id>.yml``. It records the source, its
version, author, date and review status, and for each class code the properties that
class can say. A property a class leaves out is unknown. Only ``reviewed`` mappings are
used unless drafts are allowed.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

MAPPINGS_DIR = Path(__file__).parent / "mappings"

#: The four properties, in the order they are filled, and their values. Code 0 is
#: always ``unknown``; the other codes are the value's place in this list.
PROPERTIES: dict[str, tuple[str, ...]] = {
    "land": (
        "unknown",
        "built",
        "forest",
        "scrub",
        "grassland",
        "cropland",
        "orchard",
        "wetland",
        "mangrove",
        "bare",
        "water",
    ),
    "origin": ("unknown", "native", "planted"),
    "leaf_type": ("unknown", "needleleaf", "broadleaf", "mixed"),
    "leaf_habit": ("unknown", "evergreen", "deciduous", "mixed"),
}

LandValue = Literal[
    "built", "forest", "scrub", "grassland", "cropland", "orchard", "wetland", "mangrove",
    "bare", "water",
]  # fmt: skip


def code(prop: str, value: str) -> int:
    """The stored code of ``value`` for property ``prop`` (0 is unknown)."""
    return PROPERTIES[prop].index(value)


class ClassMap(BaseModel):
    """What one class of a source says. Leaving a property out means unknown."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: str
    land: LandValue | None = None
    origin: Literal["native", "planted"] | None = None
    leaf_type: Literal["needleleaf", "broadleaf", "mixed"] | None = None
    leaf_habit: Literal["evergreen", "deciduous", "mixed"] | None = None


class SourceMapping(BaseModel):
    """One source's mapping file."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    source_id: str
    source_version: str
    author: str
    date: str
    status: Literal["draft", "reviewed"]
    nodata: int | None = None
    #: Use this source only in cells whose land (from every source) is one of these.
    where_land: tuple[LandValue, ...] | None = None
    classes: dict[int, ClassMap] = Field(min_length=1)

    @model_validator(mode="after")
    def _nodata_not_a_class(self) -> SourceMapping:
        if self.nodata is not None and self.nodata in self.classes:
            raise ValueError(f"{self.source_id}: nodata {self.nodata} is also a class")
        return self

    def lookup(self, prop: str) -> dict[int, int]:
        """Class code -> stored code of ``prop``, for the classes that say it."""
        out = {}
        for k, c in self.classes.items():
            v = getattr(c, prop)
            if v is not None:
                out[k] = code(prop, v)
        return out


def load(path: Path) -> SourceMapping:
    """Read and check one mapping file."""
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    m = SourceMapping.model_validate(doc)
    if path.stem != m.source_id:
        raise ValueError(f"{path.name}: the file must be named after its source_id ({m.source_id})")
    return m


def shipped(*, drafts: bool = False) -> dict[str, SourceMapping]:
    """The shipped mappings by source id: reviewed ones, and drafts only if asked."""
    found = {}
    for p in sorted(MAPPINGS_DIR.glob("*.yml")):
        m = load(p)
        if m.status == "reviewed" or drafts:
            found[m.source_id] = m
    return found


def versions(mappings: Mapping[str, SourceMapping]) -> dict[str, str]:
    """A fingerprint of the mappings in use: each file's sha256, by source id."""
    import hashlib

    return {
        sid: hashlib.sha256((MAPPINGS_DIR / f"{sid}.yml").read_bytes()).hexdigest()
        for sid in sorted(mappings)
    }
