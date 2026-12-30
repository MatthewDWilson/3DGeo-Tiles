# SPDX-License-Identifier: AGPL-3.0-or-later
"""One model's digest, ``model_sha256`` (ADR 0149, section 1): the release files of
3DGeo-Flora, the build's check of a fetched model and the product's record of each tree all
use this one function.

The digest is the sha256 of a canonical JSON document (sorted keys, no spaces) with:

- ``files``: the sha256 of the model's ``<name>.json`` and of every ``.bin`` it lists;
- ``textures``: the sha256 of every texture it draws with, by file name;
- ``fields``: its ``models.json`` fields that change what is drawn
  (:data:`DRAWING_FIELDS`), as written;
- ``digest_version``: :data:`DIGEST_VERSION`.

A generated model has no files of its own, so :func:`write_generated` writes the generator's
output in the layout of the exported ones. What a texture is multiplied by, and other
settings of a material that stand in code (``instancing.MATERIALS``), are not covered.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

#: Raise it whenever the digest covers something else, so that a reader can refuse a lock it
#: doesn't understand.
DIGEST_VERSION = 1

#: The ``models.json`` fields that change how the model looks.
DRAWING_FIELDS: tuple[str, ...] = (
    "bark",
    "base",
    "blossom_card",
    "crown_gain",
    "crown_palette",
    "flower",
    "foliage_normals",
    "fruit",
    "leaf",
    "stretch",
)

#: The fields that don't, and what they are for. Every field must be in one of the two.
NOT_DRAWN: dict[str, str] = {
    "name": "the model's name",
    "source": "exported or generated",
    "shapes": "which crown shapes choose it",
    "species": "which species choose it",
    "by_shape": "whether a crown shape alone may choose it",
    "height_m": "which tree heights choose it",
    "group": "sizes of one plant, chosen by height",
    "size": "sizes of one plant, chosen by height",
    "state": "which trees choose it: dying, dead, a snag or a stump",
    "variant_of": "another look of the same plant, chosen at random",
    "low_of": "the lighter version of another model",
    "kind": "tree, shrub or grass: which stage places it",
    "size_m": "the size a small plant is placed at",
    "evergreen": "whether its leaves fall, for the season",
    "leaf_card": "which generated card stands in for a missing photo: the texture's hash has it",
}

_ARRAYS = (("position", "positions"), ("normal", "normals"), ("uv", "uvs"), ("index", "indices"))


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_generated(model: Model, directory: Path) -> Path:
    """``<name>.json`` and a ``.bin`` for each array of each part, as little-endian ``f4``
    and ``u4``. The parts are named by their materials. Returns the ``.json``'s path."""
    directory.mkdir(parents=True, exist_ok=True)
    parts: dict[str, Any] = {}
    for part in model.parts:
        if part.name in parts:
            raise ValueError(f"{model.name}: two parts named {part.name!r}")
        files = {}
        for key, attr in _ARRAYS:
            files[key] = f"{model.name}.{part.name}.{key}.bin"
            data = getattr(part, attr).astype("<u4" if key == "index" else "<f4").tobytes()
            (directory / files[key]).write_bytes(data)
        parts[part.name] = {
            "vertices": len(part.positions),
            "triangles": len(part.indices) // 3,
            "files": files,
        }
    meta = {"generator": model.source, "licence": model.licence, "parts": parts}
    path = directory / f"{model.name}.json"
    path.write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return path


def drawing_fields(entry: Mapping[str, Any]) -> dict[str, Any]:
    """The entry's fields that enter its digest, as written."""
    unknown = sorted(set(entry) - set(DRAWING_FIELDS) - set(NOT_DRAWN))
    if unknown:
        raise ValueError(
            f"{entry.get('name')}: {', '.join(unknown)}: say in library_digest.py whether "
            "the field changes what is drawn"
        )
    return {k: entry[k] for k in DRAWING_FIELDS if k in entry}


def model_files(model_dir: Path, name: str) -> dict[str, str]:
    """The sha256 of the model's ``.json`` and of every ``.bin`` it lists, by file name."""
    raw = (model_dir / f"{name}.json").read_bytes()
    out = {f"{name}.json": _sha(raw)}
    for part in json.loads(raw)["parts"].values():
        for f in part["files"].values():
            if Path(f).name != f:
                raise ValueError(f"{name}.json: {f!r} is not a plain file name")
            out[f] = _sha((model_dir / f).read_bytes())
    return dict(sorted(out.items()))


def model_textures(model_dir: Path, entry: Mapping[str, Any]) -> list[str]:
    """The names of the textures the model draws with. Its flower and fruit cards are parts
    named by their material, so they are covered as the bark and leaves are; only the
    blossom card, which the build adds from the entry, is not a part."""
    from three_dgeo_tiles.vegetation.instancing import MATERIALS

    name = str(entry["name"])
    meta = json.loads((model_dir / f"{name}.json").read_text(encoding="utf-8"))
    bark = str(entry.get("bark", "broadleaf"))
    # the two part names of an exported model that don't name their material
    material = {
        "branches": "bark" if bark == "broadleaf" else f"bark_{bark}",
        "leaves": f"leaves_{entry.get('leaf')}",
    }
    used = {material.get(p, p) for p in meta["parts"]}
    if entry.get("blossom_card"):
        used.add(f"leaves_{entry['blossom_card']}_blossom")
    unknown = sorted(used - set(MATERIALS))
    if unknown:
        raise ValueError(f"{name}: no such material: {', '.join(unknown)}")
    return sorted({str(MATERIALS[m]["texture"]) for m in used if MATERIALS[m]["texture"]})


def model_sha256(model_dir: Path, entry: Mapping[str, Any], textures: Mapping[str, str]) -> str:
    """The digest of the model of one ``models.json`` ``entry``, whose files are in
    ``model_dir``. ``textures``: the sha256 of each library texture, by file name."""
    names = model_textures(model_dir, entry)
    missing = [t for t in names if t not in textures]
    if missing:
        raise ValueError(f"{entry['name']}: no sha256 for {', '.join(missing)}")
    doc = {
        "digest_version": DIGEST_VERSION,
        "files": model_files(model_dir, str(entry["name"])),
        "textures": {t: textures[t] for t in names},
        "fields": drawing_fields(entry),
    }
    text = json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return _sha(text.encode("utf-8"))
