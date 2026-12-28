# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build the tree library and check it against ``library.lock`` (ADR 0111).

Usage::

    pixi run python scripts/library_build.py --models-dir DIR --textures-dir DIR [--out DIR]
        [--update-lock] [--zip FILE]

- ``--models-dir``: the exported EZ-Tree and imported models (``<name>.json`` and buffers,
  made by ``scripts/spike_instancing``).
- ``--textures-dir``: the photo textures (``make_textures.py``). Leave it out for generated
  textures only.
- Without ``--update-lock``: fails if any built file differs from ``library.lock``, or if
  a catalogued model is over its triangle budget.
- With ``--update-lock``: writes the new hashes. Do this only together with a new
  ``library/VERSION`` and a CHANGELOG entry.
- ``--zip``: also writes the built library as a zip with its README, LICENCE, CHANGELOG
  and catalogue, for a release asset.

Exit 0 on success, 1 on a mismatch, a budget failure or a catalogue problem.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import zipfile
from pathlib import Path

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import taxa
from three_dgeo_tiles.vegetation.stage import TREE_MODELS


def build(models_dir: Path, textures_dir: Path | None, out: Path) -> dict:
    models = [
        inst.load_exported(
            models_dir,
            m["name"],
            m["leaf"],
            m["bark"],
            m.get("base", "lowest"),
            fruit_part=inst.fruit_part_of(m),
            flower_part=inst.flower_part_of(m),
        )
        if m["source"] == "exported"
        else inst.GENERATED_MODELS[m["name"]]()
        for m in TREE_MODELS
    ]
    inst.write_library(models, out, inst.LIBRARY_VERSION, inst.texture_files(textures_dir))
    return json.loads((out / "library.json").read_text(encoding="utf-8"))


def _ver(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split(".") if x.isdigit())


def problems(built: dict, lock: dict, catalogue: dict) -> tuple[list[str], list[str]]:
    """(errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    if lock["version"] != built["version"]:
        errors.append(f"library.lock is for {lock['version']}, the build is {built['version']}")
    for name in sorted(set(lock["files"]) | set(built["files"])):
        if lock["files"].get(name) != built["files"].get(name):
            errors.append(f"{name}: differs from library.lock")
    names = {m["name"] for m in TREE_MODELS}
    states = frozenset(m["name"] for m in TREE_MODELS if "state" in m)
    errors += inst.check_catalogue(catalogue, names, states)
    errors += taxa.check_plants(taxa.load_table(), TREE_MODELS)
    built_tris = {n: int(m["triangles"]) for n, m in built["models"].items()}
    errors += inst.check_small_plants(TREE_MODELS, built_tris)
    for name, entry in sorted(catalogue.get("models", {}).items()):
        tri = built["models"].get(name, {}).get("triangles")
        size = entry.get("size")
        if tri is None or size not in inst.TRIANGLE_BUDGETS:
            continue
        status = inst.budget_status(tri, size)
        msg = f"{name}: {tri} triangles, budget {inst.TRIANGLE_BUDGETS[size]} ({size})"
        if status == "over" and _ver(entry.get("added_in", "0")) >= (1, 5, 0):
            errors.append(msg)  # models from 1.5.0 on are held to the budget
        elif status != "ok":
            warnings.append(msg)
    return errors, warnings


def write_zip(built_dir: Path, target: Path) -> None:
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(built_dir.iterdir()):
            z.write(f, f"trees-{inst.LIBRARY_VERSION}/{f.name}")
        for name in ("README.md", "LICENCE.md", "CHANGELOG.md", "catalogue.json"):
            z.write(inst.LIBRARY_DIR / name, f"trees-{inst.LIBRARY_VERSION}/{name}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--models-dir", type=Path, required=True)
    ap.add_argument("--textures-dir", type=Path)
    ap.add_argument("--out", type=Path, help="where to keep the built library (default: temp)")
    ap.add_argument("--update-lock", action="store_true")
    ap.add_argument("--zip", type=Path)
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        out = (a.out or Path(tmp) / "trees").expanduser()
        tdir = a.textures_dir.expanduser() if a.textures_dir else None
        built = build(a.models_dir.expanduser(), tdir, out)
        lock_path = inst.LIBRARY_DIR / "library.lock"
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        catalogue = json.loads((inst.LIBRARY_DIR / "catalogue.json").read_text(encoding="utf-8"))
        if a.update_lock:
            lock["version"] = built["version"]
            lock["files"] = dict(sorted(built["files"].items()))
            lock_path.write_text(json.dumps(lock, indent=1) + "\n", encoding="utf-8")
            sys.stderr.write(f"library.lock updated for {built['version']}\n")
        errors, warnings = problems(built, lock, catalogue)
        for w in warnings:
            sys.stderr.write(f"warning: {w}\n")
        for e in errors:
            sys.stderr.write(f"error: {e}\n")
        if not errors and a.zip:
            write_zip(out, a.zip.expanduser())
            sys.stderr.write(f"wrote {a.zip}\n")
        n = len(built["files"])
        sys.stderr.write(f"trees {built['version']}: {n} files, {len(errors)} errors\n")
        return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
