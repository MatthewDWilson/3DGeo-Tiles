# SPDX-License-Identifier: AGPL-3.0-or-later
"""The building style library: materials and regional style packs (ADR 0115).

``buildings/library/`` holds ``materials.json`` (wall and roof materials, shared), one
``packs/<region_id>.json`` per survey region, their JSON Schemas, ``catalogue.json`` and
``library.lock``. This module loads and checks them. A build reads a pack only when its
style names one with ``building.pack`` (ADR 0115 step 2; see ``style.building_pack``),
so products built with any other style are unchanged by anything here.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from functools import cache
from pathlib import Path
from typing import Any

import jsonschema

LIBRARY_DIR = Path(__file__).resolve().parent / "library"
LIBRARY_NAME = "building-styles"
#: Files a build would read, listed in ``library.lock``.
LOCKED_GLOBS = (
    "VERSION",
    "materials.json",
    "shared.json",
    "landmarks.json",
    "geography.json",
    "national/*.json",
    "packs/*.json",
)
#: ADR 0136: the generic landmark looks, tried after a pack's own (optional file).
LANDMARKS_FILE = "landmarks.json"
#: P2-57: where each pack applies, for ``--style auto`` (optional file). Not part of
#: :func:`pack_sha256`: a style that names its pack does not read it.
GEOGRAPHY_FILE = "geography.json"
WEIGHT_TOL = 0.011
#: ADR 0115 section 3: few looks per archetype, because each costs texture bytes in a tile.
MAX_LOOKS = 7


class PackError(ValueError):
    """A library file that fails its schema or a cross-check."""


def library_version(library: Path = LIBRARY_DIR) -> str:
    return (library / "VERSION").read_text(encoding="utf-8").strip()


def _validator(schema: Path) -> jsonschema.Draft202012Validator:
    """A validator for ``schema`` that resolves references to its sibling schemas by file
    name (``landmarks.schema.json`` reuses ``pack.schema.json``'s definitions; ADR 0136)."""
    from referencing import Registry, Resource

    registry: Registry[Any] = Registry().with_resources(
        (p.name, Resource.from_contents(json.loads(p.read_text(encoding="utf-8"))))
        for p in sorted(schema.parent.glob("*.schema.json"))
    )
    doc = json.loads(schema.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(doc, registry=registry)


def _load(path: Path, schema: Path) -> dict[str, Any]:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        _validator(schema).validate(doc)
    except json.JSONDecodeError as e:
        raise PackError(f"{path.name}: not JSON: {e}") from e
    except jsonschema.ValidationError as e:
        where = "/".join(str(p) for p in e.absolute_path)
        raise PackError(f"{path.name}: {where}: {e.message}") from e
    return dict(doc)


def load_materials(library: Path = LIBRARY_DIR) -> dict[str, dict[str, Any]]:
    """The materials, by name."""
    doc = _load(library / "materials.json", library / "materials.schema.json")
    return dict(doc["materials"])


def load_shared(
    library: Path = LIBRARY_DIR, country: str | None = None
) -> dict[str, dict[str, Any]]:
    """The looks a pack can take with ``{"use": id, "weight": w}``, by id: the shared looks
    (``shared.json``, ids starting ``intl-``: buildings that are the same in many countries)
    and, with ``country``, that country's looks (``national/<iso3>.json``: buildings found
    in several of its regions)."""
    out: dict[str, dict[str, Any]] = {}
    path = library / "shared.json"
    if path.is_file():
        out.update(_load(path, library / "shared.schema.json")["looks"])
    national = library / "national" / f"{country}.json"
    if country and national.is_file():
        out.update(_load(national, library / "national.schema.json")["looks"])
    return out


def resolve_looks(
    pack: Mapping[str, Any], shared: Mapping[str, Mapping[str, Any]]
) -> dict[str, list[dict[str, Any]]]:
    """The pack's looks with every ``use`` entry replaced by the shared look it names,
    carrying the pack's weight and its ``typical`` and ``wall_palette`` where given."""
    out: dict[str, list[dict[str, Any]]] = {}
    for key, looks in pack["looks"].items():
        out[key] = []
        for look in looks:
            if "use" not in look:
                out[key].append(dict(look))
                continue
            base = shared.get(look["use"])
            where = f"{pack['id']}: looks.{key}: {look['use']!r}"
            if base is None:
                raise PackError(f"{where} is not in shared.json or the country's national file")
            if base["class"] != key:
                raise PackError(f"{where} is a {base['class']} look")
            full = {k: v for k, v in json.loads(json.dumps(base)).items() if k != "class"}
            full = {"id": look["use"], "label": full.pop("label"), "weight": look["weight"], **full}
            if "note" in look:
                full["note"] = look["note"]
            if "typical" in look:
                full["typical"] = {**full["typical"], **look["typical"]}
            if "wall_palette" in look:
                full["wall"] = {**full["wall"], "palette": look["wall_palette"]}
            if "roof" in look:
                full["roof"] = {**full["roof"], **look["roof"]}
            if "parapet" in look:  # ADR 0138: a pack sets its own share and numbers
                full["parapet"] = {**full.get("parapet", {}), **look["parapet"]}
            full["shared"] = True
            out[key].append(full)
    return out


def pack_ids(library: Path = LIBRARY_DIR) -> list[str]:
    return sorted(p.stem for p in (library / "packs").glob("*.json"))


def _shares(where: str, weights: list[float]) -> None:
    total = sum(weights)
    if abs(total - 1.0) > WEIGHT_TOL:
        raise PackError(f"{where}: weights sum to {total:.3f}, not 1")


def _check_look(look: Mapping[str, Any], lw: str, need: Callable[[str, str, str], None]) -> None:
    """The cross-checks of one look (materials exist, palettes and tables sum to 1)."""
    need(look["wall"]["material"], "wall", lw)
    if "material" in look.get("base", {}):
        need(look["base"]["material"], "wall", lw)
    if "palette" in look.get("base", {}):
        _shares(f"{lw}.base.palette", [float(c["weight"]) for c in look["base"]["palette"]])
    if "palette" in look.get("balcony", {}):
        bp = look["balcony"]["palette"]
        _shares(f"{lw}.balcony.palette", [float(c["weight"]) for c in bp])
    _shares(f"{lw}.wall.palette", [float(c["weight"]) for c in look["wall"]["palette"]])
    roof = look["roof"]
    tables = [roof["materials"], *(roof.get("material_by_colour") or {}).values()]
    for table in tables:
        _shares(f"{lw}.roof", [float(v) for v in table.values()])
        for name in table:
            need(name, "roof", lw)
    _shares(
        f"{lw}.roof.fallback_palette",
        [float(c["weight"]) for c in roof["fallback_palette"]],
    )
    if "door" in look:
        _shares(f"{lw}.door.palette", [float(c["weight"]) for c in look["door"]["palette"]])
    typical = look["typical"]
    if typical["roof_form"] != "flat" and "pitch_deg" not in typical:
        raise PackError(f"{lw}.typical: a pitched roof form needs 'pitch_deg'")


def _need(materials: Mapping[str, Mapping[str, Any]]) -> Callable[[str, str, str], None]:
    def need(name: str, kind: str, where: str) -> None:
        mat = materials.get(name)
        if mat is None or mat["kind"] != kind:
            raise PackError(f"{where}: {name!r} is not a {kind} material in materials.json")

    return need


def _check_landmarks(
    entries: Sequence[Mapping[str, Any]], where: str, need: Callable[[str, str, str], None]
) -> None:
    ids = [e["id"] for e in entries]
    if len(set(ids)) != len(ids):
        raise PackError(f"{where} ids must be unique")
    for e in entries:
        _check_look(e["look"], f"{where}.{e['id']}", need)
    from three_dgeo_tiles.buildings.landmarks import check_built_years

    if problems := check_built_years(entries, where):  # row 47
        raise PackError("; ".join(problems))


def load_landmarks(library: Path = LIBRARY_DIR) -> list[dict[str, Any]]:
    """The generic landmark looks (ADR 0136), checked against their schema and the
    materials like a pack's own; an empty list when the library has none."""
    path = library / LANDMARKS_FILE
    if not path.is_file():
        return []
    entries = list(_load(path, library / "landmarks.schema.json")["looks"])
    _check_landmarks(entries, LANDMARKS_FILE, _need(load_materials(library)))
    return entries


def load_geography(library: Path = LIBRARY_DIR) -> dict[str, dict[str, Any]]:
    """Where each pack applies (P2-57), by pack id; empty when the library has no
    ``geography.json``. Checks that it names exactly the library's packs, that a pack's
    subdivision codes belong to its country, and that no subdivision code (ISO 3166-2 or
    GSS) and no whole country is claimed by two packs that ``--style auto`` may choose."""
    path = library / GEOGRAPHY_FILE
    if not path.is_file():
        return {}
    entries: dict[str, dict[str, Any]] = _load(path, library / "geography.schema.json")["packs"]
    ids = set(pack_ids(library))
    if set(entries) != ids:
        missing, extra = sorted(ids - set(entries)), sorted(set(entries) - ids)
        raise PackError(f"{GEOGRAPHY_FILE}: packs missing {missing}, unknown {extra}")
    owner: dict[str, str] = {}
    for pid, entry in sorted(entries.items()):
        country = entry["iso3166_1"]
        for code in entry.get("iso3166_2", []):
            if not code.startswith(country + "-"):
                raise PackError(f"{GEOGRAPHY_FILE}: {pid}: {code} is not in {country}")
        if entry.get("auto", True) is False:
            continue
        codes = entry.get("iso3166_2", []) + entry.get("gss", [])
        if not codes and pid.endswith("-country"):
            codes = [country]
        elif not codes:
            raise PackError(f"{GEOGRAPHY_FILE}: {pid}: a regional pack needs codes or auto false")
        for code in codes:
            if code in owner:
                raise PackError(f"{GEOGRAPHY_FILE}: {code} is claimed by {owner[code]} and {pid}")
            owner[code] = pid
    return entries


def check_pack(pack: Mapping[str, Any], materials: Mapping[str, Mapping[str, Any]]) -> None:
    """Cross-checks the schema cannot express: the id matches the region, look ids are
    unique in their list, weights and shares sum to 1, and every material exists and is
    of the right kind."""
    pid = str(pack["id"])
    if pack["region"] != pid:
        raise PackError(f"{pid}: 'region' must equal 'id' (one pack per survey region)")
    need = _need(materials)

    for key, looks in pack["looks"].items():
        where = f"{pid}: looks.{key}"
        ids = [look["id"] for look in looks]
        if len(set(ids)) != len(ids):
            raise PackError(f"{where}: look ids must be unique")
        _shares(where, [float(look["weight"]) for look in looks])
        for look in looks:
            _check_look(look, f"{where}.{look['id']}", need)
    _check_landmarks(pack.get("landmark_looks") or [], f"{pid}: landmark_looks", need)  # ADR 0133
    for key, nl in (pack.get("no_lidar") or {}).items():
        where = f"{pid}: no_lidar.{key}"
        _shares(f"{where}.storeys", [float(v) for v in nl["storeys"].values()])
        _shares(f"{where}.roof_forms", [float(v) for v in nl["roof_forms"].values()])
        if set(nl["roof_forms"]) - {"flat"} and "pitch_deg" not in nl:
            raise PackError(f"{where}: pitched roof forms need 'pitch_deg'")
        if "pitch_deg" in nl and nl["pitch_deg"][0] > nl["pitch_deg"][1]:
            raise PackError(f"{where}: 'pitch_deg' must be [min, max]")


def load_pack(pack_id: str, library: Path = LIBRARY_DIR) -> dict[str, Any]:
    """The pack ``pack_id``, validated against its schema and the materials, with its
    shared looks filled in (each marked ``shared: true``)."""
    path = library / "packs" / f"{pack_id}.json"
    if not path.is_file():
        known = ", ".join(pack_ids(library)) or "none"
        raise PackError(f"unknown building style pack {pack_id!r} (known: {known})")
    pack = _load(path, library / "pack.schema.json")
    if pack["id"] != pack_id:
        raise PackError(f"{path.name}: its 'id' is {pack['id']!r}")
    pack["looks"] = resolve_looks(pack, load_shared(library, pack_id[:3]))
    check_pack(pack, load_materials(library))
    # ADR 0136: tried after the pack's own landmark_looks; in the pack's hash below
    pack["generic_landmarks"] = load_landmarks(library)
    return pack


def lock_entries(library: Path = LIBRARY_DIR) -> dict[str, str]:
    """sha256 of every file a build would read, by path relative to the library."""
    files = sorted({p for g in LOCKED_GLOBS for p in library.glob(g)})
    return {
        p.relative_to(library).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files
    }


def lock_text(library: Path = LIBRARY_DIR) -> str:
    doc = {
        "library": LIBRARY_NAME,
        "version": library_version(library),
        "files": lock_entries(library),
    }
    return json.dumps(doc, indent=1, sort_keys=True) + "\n"


@cache
def pack_sha256(pack_id: str, library: Path = LIBRARY_DIR) -> str:
    """The pack's hash for a fingerprint: its own file, the materials, the shared looks
    it draws on and the generic landmark looks (ADR 0136; nothing while the library has
    none, so hashes from before that file are unchanged)."""
    entries = lock_entries(library)
    key = f"packs/{pack_id}.json"
    if key not in entries:
        raise PackError(f"unknown building style pack {pack_id!r}")
    national = entries.get(f"national/{pack_id[:3]}.json", "")
    parts = (
        entries[key]
        + entries["materials.json"]
        + entries.get("shared.json", "")
        + national
        + entries.get(LANDMARKS_FILE, "")
    )
    return hashlib.sha256(parts.encode()).hexdigest()


def load_catalogue(library: Path = LIBRARY_DIR) -> dict[str, Any]:
    """The catalogue: ``catalogue.json`` (materials, shared and national looks) with one
    ``catalogue/<pack_id>.json`` per pack under the key ``packs``."""
    catalogue: dict[str, Any] = json.loads((library / "catalogue.json").read_text(encoding="utf-8"))
    entries = dict(catalogue.get("packs") or {})
    for path in sorted((library / "catalogue").glob("*.json")):
        entries[path.stem] = json.loads(path.read_text(encoding="utf-8"))
    catalogue["packs"] = entries
    return catalogue


def check_library(library: Path = LIBRARY_DIR) -> list[str]:
    """Validate everything; returns the pack ids. Raises :class:`PackError`, also when
    ``library.lock`` does not match the files or ``catalogue.json`` misses a look."""
    materials = load_materials(library)
    ids = pack_ids(library)
    catalogue = load_catalogue(library)
    for pid in ids:
        pack = load_pack(pid, library)
        entry = (catalogue.get("packs") or {}).get(pid)
        if entry is None:
            raise PackError(f"catalogue/{pid}.json is missing")
        described = (
            set(entry.get("looks") or {})
            | set(catalogue.get("shared") or {})
            | set((catalogue.get("national") or {}).get(pid[:3]) or {})
        )
        looks = {look["id"] for group in pack["looks"].values() for look in group}
        if looks - described:
            raise PackError(f"catalogue.json: {pid}: no entry for {sorted(looks - described)}")
    load_geography(library)
    for name in materials:
        if name not in (catalogue.get("materials") or {}):
            raise PackError(f"catalogue.json: no entry for material {name!r}")
    lock = library / "library.lock"
    if not lock.is_file() or lock.read_text(encoding="utf-8") != lock_text(library):
        raise PackError(
            "library.lock does not match the library files: bump VERSION and refresh it "
            "(python -m three_dgeo_tiles.buildings.packs --write-lock)"
        )
    return ids


def main(argv: list[str] | None = None) -> int:
    import argparse
    import sys

    ap = argparse.ArgumentParser(description="Check the building style library.")
    ap.add_argument("--write-lock", action="store_true", help="rewrite library.lock")
    a = ap.parse_args(argv)
    if a.write_lock:
        (LIBRARY_DIR / "library.lock").write_text(lock_text(), encoding="utf-8")
    try:
        ids = check_library()
    except PackError as e:
        sys.stderr.write(f"error: {e}\n")
        return 1
    sys.stderr.write(f"{LIBRARY_NAME} {library_version()}: {len(ids)} packs ok\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
