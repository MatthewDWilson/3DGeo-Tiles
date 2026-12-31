# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pack the plant library as release files for 3DGeo-Flora (ADR 0149, section 1).

Usage::

    pixi run python scripts/library_release.py --models-dir DIR --textures-dir DIR --out DIR
        [--previous LOCK] [--tag TAG]
    pixi run python scripts/library_release.py --check LOCK

- ``--models-dir``, ``--textures-dir``: as for ``library_build.py``, which must pass first.
- ``--out``: a new or empty folder. It gets ``assets/`` (only the files to upload),
  ``library-lock.json`` and ``ATTRIBUTION.md``; upload those two with the assets.
- ``--previous``: the ``library-lock.json`` of the release before. A file that hasn't
  changed keeps its address there and isn't packed again.
- ``--tag``: the release's tag (default ``v`` and the library version).
- ``--check``: builds every generated model and texture here and compares it with a
  published lock.

Each model is one zip, ``<model>-<version>.zip``: its ``.json`` and ``.bin`` files and a
``LICENCE.txt``. Each texture is one file named by its sha256, as it is drawn: a blossom
card already has its colour. The lock maps the textures' names to them. Their titles and
credits are the ones in ``scripts/spike_instancing/texture_sources.json``.

Exit 0 on success, 1 if a model changed without a new version, or a check fails.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import tempfile
import zipfile
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import library_digest as ld
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

FORMAT = 1
DOWNLOADS = "https://github.com/MatthewDWilson/3DGeo-Flora/releases/download"
#: Names of the languages in ``common_names``, for ``LICENCE.txt``.
LANGUAGES = {"en": "English", "mi": "Te reo Māori", "haw": "Hawaiian"}
CATALOGUE = ("models.json", "taxa.json", "catalogue.json")
SOURCES = Path(__file__).parent / "spike_instancing" / "texture_sources.json"
CREDIT = "3DGeo-Flora contributors"
EZ_TREE = "@dgreenheck/ez-tree@1.1.0"
EZ_TREE_URL = "https://github.com/dgreenheck/ez-tree"
#: What GitHub allows in one release.
MAX_ASSETS = 1000
_ASSET = ("asset", "url", "sha256", "bytes")
#: No timestamps: every file in a zip has the format's earliest date.
_EPOCH = (1980, 1, 1, 0, 0, 0)

Json = dict[str, Any]


def _version(v: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        raise ValueError(f"not a version: {v!r}")
    return tuple(int(x) for x in v.split("."))


def pack(files: Mapping[str, bytes]) -> bytes:
    """A zip whose bytes depend only on ``files``."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, _EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return buf.getvalue()


def notice(name: str, entry: Mapping[str, Any]) -> str:
    """The ``LICENCE.txt`` of a model: its licence and credit, and EZ-Tree's own notice
    for a model that it generated."""
    text = (
        f"{name} {entry['version']}, from the 3DGeo-Flora plant library\n"
        f"{plant_names(entry)}"
        f"Licence: {entry['licence']} ({entry['licence_url']})\n"
        f"Credit: {entry['credit']}\n"
    )
    if entry["source"] == "ez-tree":
        ez = (inst.LIBRARY_DIR / "EZ-TREE-LICENCE.txt").read_text(encoding="utf-8")
        made = f"EZ-Tree {EZ_TREE.rpartition('@')[2]} ({EZ_TREE_URL})"
        text += f"\nThe geometry was generated with {made}, whose notice follows.\n\n{ez}"
    return text


def plant_names(entry: Mapping[str, Any]) -> str:
    """The lines of ``LICENCE.txt`` that name the plant, the scientific name first."""
    sci = entry.get("scientific_name")
    lines = [f"Scientific name: {sci or 'none: ' + entry['no_scientific_name']}"]
    for lang, names in sorted(entry.get("common_names", {}).items()):
        lines.append(f"{LANGUAGES.get(lang, lang)}: {', '.join(names)}")
    if entry.get("wikipedia"):
        lines.append(f"Read more: {entry['wikipedia']}")
    return "\n".join(lines) + "\n"


class Assets:
    """The files to upload. Each is written once, at its address in this release."""

    def __init__(self, folder: Path, tag: str) -> None:
        self.folder, self.tag = folder, tag
        self.names: set[str] = set()

    def add(self, name: str, data: bytes) -> Json:
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            raise ValueError(f"{name!r}: GitHub would rename this file")
        self.names.add(name)
        (self.folder / name).write_bytes(data)
        return {
            "asset": name,
            "url": f"{DOWNLOADS}/{self.tag}/{name}",
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
        }


def model_dir(entry: Mapping[str, Any], models_dir: Path | None, work: Path) -> Path:
    """Where the model's files are; a generated model's are written to ``work``."""
    if entry["source"] == "generated":
        ld.write_generated(inst.GENERATED_MODELS[entry["name"]](), work)
        return work
    if models_dir is None:
        raise ValueError(f"{entry['name']}: an exported model needs --models-dir")
    return models_dir


def texture_credit(
    name: str, record: Mapping[str, Any], sources: Mapping[str, Mapping[str, Any]]
) -> Json:
    """What the lock says of a texture's origin: for a photo or a print its source record,
    with the title and the credit as the source words them (CC BY asks for both)."""
    if "source" not in record:
        return {"licence": "CC-BY-4.0", "credit": CREDIT}
    if name not in sources:
        raise ValueError(f"{name}: not in {SOURCES.name}")
    src = sources[name]
    out = dict(record)
    out["licence"] = re.sub(r" us$", " US", out["licence"])
    # some sources give a credit line; a few of those are only the rights, without the name
    author, line = str(src["author"]), str(src.get("attribution") or src["author"])
    if not line.startswith("(c)") and author.split(" (")[0] not in line:
        line = f"{author}, {line}"
    return out | {"title": src["title"], "credit": line}


def build_release(
    entries: Sequence[Mapping[str, Any]],
    catalogue: Mapping[str, Mapping[str, Any]],
    models_dir: Path | None,
    textures: inst.TextureSet,
    sources: Mapping[str, Mapping[str, Any]],
    out: Path,
    library_version: str,
    tag: str,
    previous: Json | None = None,
) -> Json:
    """Write the new assets to ``out/assets`` and return the release's lock."""
    old: Json = previous or {"models": {}, "textures": {}, "catalogue": {}}
    folder = out / "assets"
    folder.mkdir(parents=True)
    assets = Assets(folder, tag)
    shas = {n: hashlib.sha256(d).hexdigest() for n, d in textures.files.items()}

    def model(entry: Mapping[str, Any]) -> tuple[str, Json]:
        name = str(entry["name"])
        cat = catalogue[name]
        with tempfile.TemporaryDirectory() as tmp:
            src = model_dir(entry, models_dir, Path(tmp))
            rec: Json = {
                "version": cat["version"],
                "model_sha256": ld.model_sha256(src, entry, shas),
                "licence": cat["licence"],
                "credit": cat["credit"],
                "source": entry["source"],
                **{k: cat[k] for k in inst.NAME_FIELDS if k in cat},
                "files": ld.model_files(src, name),
                "textures": ld.model_textures(src, entry),
                "drawing_fields": ld.drawing_fields(entry),
            }
            was = old["models"].get(name, {})
            same = ("version", "model_sha256", "licence", "credit", *inst.NAME_FIELDS)
            if all(was.get(k) == rec.get(k) for k in same):
                return name, rec | {k: was[k] for k in _ASSET}
            files = {f: (src / f).read_bytes() for f in rec["files"]}
        made = json.loads(files[f"{name}.json"])["generator"]
        if cat["source"] == "ez-tree" and made != EZ_TREE:
            raise ValueError(f"{name}: made with {made}, but the credits say {EZ_TREE}")
        files["LICENCE.txt"] = notice(name, cat).encode("utf-8")
        return name, rec | assets.add(f"{name}-{cat['version']}.zip", pack(files))

    with ThreadPoolExecutor(6) as pool:
        models = dict(pool.map(model, sorted(entries, key=lambda e: str(e["name"]))))

    uploaded = {r["sha256"]: r for r in old["textures"].values()}
    texture_locks: Json = {}
    for t in sorted({t for m in models.values() for t in m["textures"]}):
        was = uploaded.get(shas[t])
        rec = texture_credit(t, textures.records[t], sources)
        rec |= (
            {k: was[k] for k in _ASSET} if was else assets.add(f"{shas[t]}.png", textures.files[t])
        )
        texture_locks[t] = rec

    cat_locks: Json = {}
    for c in CATALOGUE:
        data = (inst.LIBRARY_DIR / c).read_bytes()
        was = old["catalogue"].get(c, {})
        same_file = was.get("sha256") == hashlib.sha256(data).hexdigest()
        cat_locks[c] = dict(was) if same_file else assets.add(c, data)

    n = len(assets.names) + 2  # the lock and the credits
    if n > MAX_ASSETS:
        raise ValueError(f"{n} files to upload; GitHub allows {MAX_ASSETS} in a release")
    return {
        "format": FORMAT,
        "digest_version": ld.DIGEST_VERSION,
        "library_version": library_version,
        "release": tag,
        "catalogue": cat_locks,
        "models": models,
        "textures": texture_locks,
    }


def problems(lock: Json, previous: Json | None) -> list[str]:
    """What is wrong with the versions, compared with the release before."""
    out = []
    for name, m in lock["models"].items():
        try:
            _version(m["version"])
        except ValueError as e:
            out.append(f"{name}: {e}")
    if previous is None or out:
        return out
    for key in ("format", "digest_version"):
        if lock[key] != previous[key]:
            return [f"the previous lock has {key} {previous[key]}, this script {lock[key]}"]
    if lock["release"] == previous["release"]:
        out.append(f"{lock['release']} is already released")
    for name, m in lock["models"].items():
        was = previous["models"].get(name)
        if was is None:
            continue
        old_v, new_v = was["version"], m["version"]
        if _version(new_v) < _version(old_v):
            out.append(f"{name}: version {new_v} is lower than the released {old_v}")
        elif m["model_sha256"] != was["model_sha256"] and new_v == old_v:
            out.append(f"{name}: it changed, but its version is still {old_v}")
    return out


def attribution(lock: Json) -> str:
    """``ATTRIBUTION.md``: every model's and every texture's licence and credit."""

    def cell(text: str) -> str:
        return " ".join(str(text).split()).replace("|", "\\|")

    ez = (inst.LIBRARY_DIR / "EZ-TREE-LICENCE.txt").read_text(encoding="utf-8").strip()
    lines = [
        f"# Credits for the 3DGeo-Flora plant library {lock['library_version']}",
        "",
        "## Models",
        "",
        "| Model | Version | Licence | Credit |",
        "|---|---|---|---|",
    ]
    for name, m in lock["models"].items():
        lines.append(f"| {name} | {m['version']} | {cell(m['licence'])} | {cell(m['credit'])} |")
    lines += [
        "",
        f"The models that credit EZ-Tree were exported from [EZ-Tree]({EZ_TREE_URL}), version "
        f"{EZ_TREE.rpartition('@')[2]}, with this project's settings. Its notice must be kept "
        "with them:",
        "",
        "```",
        ez,
        "```",
        "",
        "## Textures",
        "",
        "Every texture made from a photo or a print was cropped, cut out or recoloured from its "
        "source.",
        "",
        "| Texture | File | Source | Credit | Licence |",
        "|---|---|---|---|---|",
    ]
    for name, t in lock["textures"].items():
        title = re.sub(r"([\[\]])", r"\\\1", cell(t.get("title", "")))
        source = f"[{title}](<{t['source']}>)" if "source" in t else "drawn in code"
        lines.append(
            f"| {name} | `{t['sha256'][:12]}` | {source} | {cell(t['credit'])} | "
            f"{cell(t['licence'])} |"
        )
    return "\n".join(lines) + "\n"


def check(lock: Json, catalogue: Mapping[str, Mapping[str, Any]]) -> list[str]:
    """Where the generated models and textures built here differ from a published lock.
    A model whose version here is higher has changed since the release, as it may, and so
    may a texture that only such models use."""
    for key, here in (("format", FORMAT), ("digest_version", ld.DIGEST_VERSION)):
        if lock[key] != here:
            return [f"the lock has {key} {lock[key]}, this script {here}"]
    out = []
    shas = {n: t["sha256"] for n, t in lock["textures"].items()}
    drawn = inst.texture_files()
    kept = {
        n: m
        for n, m in lock["models"].items()
        if n not in catalogue or _version(catalogue[n]["version"]) <= _version(m["version"])
    }
    used = {t for m in kept.values() for t in m["textures"]}
    for name, t in lock["textures"].items():
        if "source" in t or name not in used:
            continue
        if name not in drawn.files:
            out.append(f"{name}: not drawn here")
        elif hashlib.sha256(drawn.files[name]).hexdigest() != t["sha256"]:
            out.append(f"{name}: differs from the released texture")
    entries = {m["name"]: m for m in TREE_MODELS}
    for name, m in kept.items():
        if m["source"] != "generated":
            continue
        if name not in entries:
            out.append(f"{name}: not in models.json here")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            src = model_dir(entries[name], None, Path(tmp))
            try:
                same = ld.model_sha256(src, entries[name], shas) == m["model_sha256"]
            except ValueError as e:
                out.append(str(e))
                continue
            if not same:
                out.append(f"{name}: differs from the released {m['version']}")
    return out


def _read(path: Path) -> Json:
    doc: Json = json.loads(path.expanduser().read_text(encoding="utf-8"))
    return doc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--models-dir", type=Path)
    ap.add_argument("--textures-dir", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--previous", type=Path)
    ap.add_argument("--tag", default=f"v{inst.LIBRARY_VERSION}")
    ap.add_argument("--check", type=Path, metavar="LOCK")
    a = ap.parse_args(argv)
    if a.check:
        errors = check(_read(a.check), _read(inst.LIBRARY_DIR / "catalogue.json")["models"])
        done = f"checked against {a.check.name}"
    else:
        if not (a.models_dir and a.textures_dir and a.out):
            ap.error("--models-dir, --textures-dir and --out are needed to pack a release")
        out = a.out.expanduser()
        if out.exists() and any(out.iterdir()):
            ap.error(f"{a.out} is not empty")
        previous = _read(a.previous) if a.previous else None
        lock = build_release(
            TREE_MODELS,
            _read(inst.LIBRARY_DIR / "catalogue.json")["models"],
            a.models_dir.expanduser(),
            inst.texture_files(a.textures_dir.expanduser()),
            {t["file"]: t for t in _read(SOURCES)["textures"]},
            out,
            inst.LIBRARY_VERSION,
            a.tag,
            previous,
        )
        errors = problems(lock, previous)
        if not errors:
            text = json.dumps(lock, indent=1, sort_keys=True, ensure_ascii=False)
            (out / "library-lock.json").write_text(text + "\n", encoding="utf-8")
            (out / "ATTRIBUTION.md").write_text(attribution(lock), encoding="utf-8")
        new = sorted((out / "assets").iterdir())
        size = sum(f.stat().st_size for f in new) / 1e6
        done = (
            f"{a.tag}: {len(lock['models'])} models, {len(lock['textures'])} textures; "
            f"{len(new)} files to upload, {size:.1f} MB"
        )
    for e in errors:
        sys.stderr.write(f"error: {e}\n")
    sys.stderr.write(f"{done}, {len(errors)} errors\n")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
