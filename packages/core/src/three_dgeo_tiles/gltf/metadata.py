# SPDX-License-Identifier: AGPL-3.0-or-later
"""Feature metadata schema and property tables (plan §5.4).

One class, ``feature``, is shared by every layer. The same schema is embedded in
each GLB (``EXT_structural_metadata.schema``) and declared at tileset level.

Allowed property types are deliberately narrow: ``STRING`` and ``SCALAR``
FLOAT32 / UINT32 / UINT8. Booleans are UINT8 0/1. Unknown values are the empty
string (STRING) or NaN (FLOAT32).
"""

from __future__ import annotations

import copy
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

import numpy as np

#: Plan §5.4 says `3dgeo_tiles`, but metadata ids must match ^[a-zA-Z_][a-zA-Z0-9_]*$ (ADR 0011).
SCHEMA_ID = "three_dgeo_tiles"
SCHEMA_VERSION = "1.6.0"  # 1.1.0: not_observed (ADR 0016); 1.2.0: official, procedural (ADR 0046);
#   1.4.0: model (P2-23, ADR 0108); 1.6.0: the four evidence columns (ADR 0150 §3)
#: Seasonal vegetation tiles only: the schema plus the ``phenology`` class (ADR 0095);
#: 1.3.0 was 1.2.0 plus phenology, 1.5.0 was 1.4.0 plus phenology, 1.7.0 is 1.6.0 plus
#: phenology (so the ADR 0150 schema is 1.6.0, not the 1.5.0 the ADR first named).
SEASON_SCHEMA_VERSION = "1.7.0"
CLASS_NAME = "feature"

PropertyType = Literal["STRING", "FLOAT32", "UINT32", "UINT8", "INT8"]

#: Column name -> type, in table order (plan §5.4).
FEATURE_COLUMNS: dict[str, PropertyType] = {
    "feature_id": "STRING",
    "feature_type": "STRING",
    "name": "STRING",
    "class": "STRING",
    "source_provider": "STRING",
    "source_record_id": "STRING",
    "product_version": "STRING",
    "height_m": "FLOAT32",
    "height_confidence": "FLOAT32",
    "height_source": "STRING",
    "lod": "STRING",
    "reconstruction_method": "STRING",
    "synthetic_appearance": "UINT8",
    "style_profile": "STRING",
    # ADR 0150 §3: observed, modelled or invented (three_dgeo_tiles.evidence)
    "evidence_position": "STRING",
    "evidence_shape": "STRING",
    "evidence_height": "STRING",
    "evidence_appearance": "STRING",
    # trees (ADR 0150 part 2); "" on other features
    "species_source": "STRING",
    "model_name": "STRING",
    "model_version": "STRING",
}

EVIDENCE_COLUMNS = (
    "evidence_position",
    "evidence_shape",
    "evidence_height",
    "evidence_appearance",
)

HEIGHT_SOURCES = (
    "lidar_roofer",
    "lidar_percentile",
    "dsm",
    "overture",
    "osm",
    "default",
    "not_observed",
    "official",
    "procedural",
    "model",
)
LODS = ("LoD2.2", "LoD1.2", "LoD1", "n/a")

_DESCRIPTIONS = {
    "feature_id": "Stable feature identifier, e.g. bldg:overture:<GERS id>",
    "feature_type": "building | road | water | tree | canopy | terrain",
    "height_m": "Height above ground in metres (NaN if unknown)",
    "height_confidence": "0..1 (NaN if unknown)",
    "height_source": "|".join(HEIGHT_SOURCES),
    "lod": "|".join(LODS),
    "synthetic_appearance": "1 if colours/appearance are style-inferred, not observed",
    "style_profile": "<profile id>@<version>",
    "evidence_position": "observed|modelled|invented: where the feature is (ADR 0150)",
    "evidence_shape": "observed|modelled|invented: its outline or form (ADR 0150)",
    "evidence_height": "observed|modelled|invented: its height (ADR 0150)",
    "evidence_appearance": "observed|modelled|invented: its colour and material (ADR 0150)",
    "species_source": (
        "trees: user | recorded | city | local_land_cover | global_land_cover | generic"
    ),
    "model_name": "trees: the library model drawn in the detail tiles (empty without one)",
    "model_version": "trees: the model's version in the pinned 3DGeo-Flora release",
}

#: Little-endian dtype strings for the integer property types.
_INT_DTYPE: dict[PropertyType, str] = {"UINT32": "<u4", "UINT8": "u1", "INT8": "i1"}


def feature_schema(columns: Mapping[str, PropertyType] = FEATURE_COLUMNS) -> dict[str, Any]:
    """The ``EXT_structural_metadata`` schema object (also used as ``tileset.schema``)."""
    props: dict[str, Any] = {}
    for name, ptype in columns.items():
        prop: dict[str, Any] = (
            {"type": "STRING"} if ptype == "STRING" else {"type": "SCALAR", "componentType": ptype}
        )
        if name in _DESCRIPTIONS:
            prop["description"] = _DESCRIPTIONS[name]
        props[name] = prop
    return {
        "id": SCHEMA_ID,
        "version": SCHEMA_VERSION,
        "classes": {CLASS_NAME: {"properties": props}},
    }


class PropertyTableError(ValueError):
    """Rows do not match the schema."""


@dataclass(frozen=True)
class Column:
    """One encoded property column: value bytes, plus offsets for strings."""

    name: str
    ptype: PropertyType
    values: bytes
    string_offsets: bytes | None = None


@dataclass(frozen=True)
class PropertyTable:
    """An encoded property table, ready to be laid out in a GLB buffer."""

    count: int
    columns: tuple[Column, ...]
    class_name: str = CLASS_NAME


def _encode_strings(values: Sequence[Any]) -> tuple[bytes, bytes]:
    parts = ["" if v is None else str(v) for v in values]
    encoded = [p.encode("utf-8") for p in parts]
    offsets = np.zeros(len(encoded) + 1, dtype=np.uint32)
    np.cumsum([len(b) for b in encoded], out=offsets[1:])
    return b"".join(encoded), offsets.astype("<u4").tobytes()


def _encode_scalar(values: Sequence[Any], ptype: PropertyType, name: str) -> bytes:
    if ptype == "FLOAT32":
        arr = np.array([math.nan if v is None else float(v) for v in values], dtype="<f4")
        return arr.tobytes()
    dtype = np.dtype(_INT_DTYPE[ptype])
    info = np.iinfo(dtype)
    out = []
    for v in values:
        if v is None:
            raise PropertyTableError(f"column {name!r}: integer columns cannot be null")
        iv = int(v)
        if not (info.min <= iv <= info.max) or iv != v:
            raise PropertyTableError(f"column {name!r}: {v!r} does not fit {ptype}")
        out.append(iv)
    return np.array(out, dtype=dtype).tobytes()


def build_property_table(
    rows: Sequence[Mapping[str, Any]],
    columns: Mapping[str, PropertyType] = FEATURE_COLUMNS,
    class_name: str = CLASS_NAME,
) -> PropertyTable:
    """Encode ``rows`` (one mapping per feature, in feature-index order).

    Missing STRING values become ``""`` and missing FLOAT32 values NaN. Unknown
    keys are an error, so a typo never silently drops a column.

    A STRING column whose values are all empty is omitted from the table: a glTF
    bufferView cannot be zero bytes long. The schema still declares the property
    (it is optional), and the companion layer carries the full record.
    """
    if not rows:
        raise PropertyTableError("a property table needs at least one row")
    if all(c in columns for c in EVIDENCE_COLUMNS):  # ADR 0150 §3: derived, not passed
        from three_dgeo_tiles.evidence import evidence_of

        rows = [{**evidence_of(r), **r} for r in rows]
    allowed = set(columns)
    for i, row in enumerate(rows):
        extra = set(row) - allowed
        if extra:
            raise PropertyTableError(f"row {i}: unknown columns {sorted(extra)}")
    cols: list[Column] = []
    for name, ptype in columns.items():
        if ptype == "STRING":
            values, offsets = _encode_strings([r.get(name, "") for r in rows])
            if not values:
                continue
            cols.append(Column(name, ptype, values, offsets))
        else:
            default = None if ptype == "FLOAT32" else 0
            cols.append(
                Column(
                    name, ptype, _encode_scalar([r.get(name, default) for r in rows], ptype, name)
                )
            )
    return PropertyTable(count=len(rows), columns=tuple(cols), class_name=class_name)


def tileset_schema() -> dict[str, Any]:
    """A fresh copy of the schema for ``tileset.json`` (identical to the GLB schema)."""
    return copy.deepcopy(feature_schema())
