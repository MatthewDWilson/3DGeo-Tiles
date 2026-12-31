# SPDX-License-Identifier: AGPL-3.0-or-later
"""Models of single buildings (ADR 0156): well-known shapes that the reconstruction
from LiDAR and footprints gets wrong, such as towers and shells.

Each building is a module that builds its shape in code, with a record beside it
(``<name>.json``) that says where the building stands, what the model was made from and
what rights attach to it.

**No build uses these yet.** Putting a model in place of a reconstructed building is a
later, opt-in step. Until then only the picture script and the tests import this package.
"""

from __future__ import annotations

import importlib
import json
from datetime import date
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

from three_dgeo_tiles.buildings.models.mesh import Model, shaded

HERE = Path(__file__).parent
#: The most triangles a model may have.
MAX_TRIANGLES = 15_000
#: A year, or a whole date.
DAY = r"^\d{4}(-\d{2}-\d{2})?$"


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Anchor(_Strict):
    """Where the model's origin stands. The model's x and y run east and north on the
    grid of ``horizontal_crs``, not true north."""

    lon: float = Field(description="WGS84 longitude, degrees")
    lat: float = Field(description="WGS84 latitude, degrees")
    region: str
    horizontal_crs: str
    easting: float
    northing: float
    vertical_crs: str
    height_m: float
    height_reference: str
    method: str


class Ids(_Strict):
    """What a build can match the building on."""

    osm: list[str]
    wikidata: str
    overture: list[str] = []


class Input(_Strict):
    """One thing the model was made from."""

    kind: Literal["lidar", "photograph", "dimension", "footprint"]
    title: str
    author: str
    licence: str
    url: str
    date: str
    used_for: str
    sha1: str | None = None


class Architect(_Strict):
    name: str
    died: int | None
    note: str = ""


class Rights(_Strict):
    """The policy's checks (docs/reference/landmark-policy.md, section 6.3)."""

    architects: list[Architect]
    design_copyright: str
    panorama_table: str
    heritage_law: str
    trademarks: str
    owner_terms: str
    other: str
    archived: str = Field(description="Where copies of the pages read are kept")


class Decision(_Strict):
    outcome: Literal["use", "use with conditions", "do not use"]
    design: Literal["expired", "permission", "freedom of panorama"] = Field(
        description="What lets us model the design: its copyright has run out, the holder "
        "agreed, or it is in copyright and the owner's panorama rule allows it"
    )
    opt_in: bool = Field(description="Used only when a build asks for it")
    remove_on_request: bool
    release_alone: Literal["yes", "after letters", "no"] = Field(
        description="Whether the model may be published by itself, outside a product"
    )
    conditions: list[str]
    filled_by: str
    approved_by: str | None = Field(description="The owner's approval, with where and when")
    second_check: str | None = Field(
        description="Who checked the record without having filled it in; none while open"
    )
    open_points: list[str] = Field(description="What must be settled before a build uses it")

    @model_validator(mode="after")
    def _in_copyright(self) -> Decision:
        """A design still in copyright, used under the panorama rule, always carries the
        owner's three conditions (hub #65, 30 December 2026)."""
        if self.design == "freedom of panorama" and not (
            self.outcome == "use with conditions"
            and self.opt_in
            and self.remove_on_request
            and self.release_alone != "yes"
        ):
            raise ValueError("a design in copyright needs the owner's conditions (ADR 0156)")
        return self


class State(_Strict):
    """One of several models of the same building at different times. The models of a group
    stand on the same anchor, so that one can take the other's place, and exactly one of them
    is the default."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    group: str = Field(description="The same for every model of the building")
    label: str = Field(description="What to call this state, in a few words")
    from_: str = Field(alias="from", pattern=DAY, description="When it began: a year or a date")
    to: str | None = Field(pattern=DAY, description="When it ended; none while it lasts")
    default: bool

    @model_validator(mode="after")
    def _in_order(self) -> State:
        if self.to is not None and self.to < self.from_:
            raise ValueError("a state can't end before it begins")
        return self


class Record(_Strict):
    """What ``<name>.json`` holds."""

    name: str
    title: str
    city: str
    country: str
    completed: int
    ids: Ids
    state: State | None = None
    anchor: Anchor
    height_m: float = Field(description="Top of the model above the anchor")
    model_licence: str
    model_credit: str
    capture_method: str
    made_by: str
    inputs: list[Input]
    accuracy: list[str]
    rights: Rights
    decision: Decision
    checked: date


def names() -> list[str]:
    """The models, by name: every record file in this folder."""
    return sorted(p.stem for p in HERE.glob("*.json"))


def record(name: str) -> Record:
    return Record.model_validate(json.loads((HERE / f"{name}.json").read_text(encoding="utf-8")))


def build(name: str) -> Model:
    if name not in names():
        raise KeyError(f"no building model {name!r}; there are: {', '.join(names())}")
    model: Model = importlib.import_module(f"{__name__}.{name}").build()
    return model


def _linear(hex_colour: str) -> tuple[float, float, float]:
    """``#rrggbb`` as linear light, which glTF material colours are in."""
    v = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v)
    return round(r, 5), round(g, 5), round(b, 5)


def glb(name: str) -> bytes:
    """The model as a binary glTF file, one primitive for each material."""
    from three_dgeo_tiles.crs import enu_to_gltf
    from three_dgeo_tiles.gltf.writer import MaterialSpec, PrimitiveSpec, build_glb

    model = build(name)
    materials: dict[str, tuple[str, float]] = importlib.import_module(
        f"{__name__}.{name}"
    ).MATERIALS
    prims = []
    for key in sorted({s.material for s in model.solids}):
        pos, nor, tri, n = [], [], [], 0
        for s in model.solids:
            if s.material != key:
                continue
            p, q, t = shaded(s)
            pos.append(p)
            nor.append(q)
            tri.append(t + n)
            n += len(p)
        colour, rough = materials[key]
        prims.append(
            PrimitiveSpec(
                positions=enu_to_gltf(np.concatenate(pos)),
                indices=np.concatenate(tri).astype(np.uint32).ravel(),
                feature_ids=np.zeros(n, dtype=np.uint32),
                material=MaterialSpec(key, base_color=(*_linear(colour), 1.0), roughness=rough),
                label=key,
                normals=enu_to_gltf(np.concatenate(nor)),
            )
        )
    return build_glb(prims, None)
