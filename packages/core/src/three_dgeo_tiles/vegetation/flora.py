# SPDX-License-Identifier: AGPL-3.0-or-later
"""The plant library's files from 3DGeo-Flora, as ``flora.lock.json`` pins them (ADR 0149,
section 2).

- **The lock** is a copy of a release's ``library-lock.json``: the address, size and
  sha256 of every file.
- **:func:`fetch`** (``3dgeo-tiles fetch-library``) downloads what a build can't make
  itself, the exported models and the photo textures, into
  ``$THREEDGEO_DATA_DIR/library/<release>/``, laid out as ``models_dir`` and
  ``textures_dir``. Every file is checked, and a second run downloads only what is
  missing or damaged.
- **A build stays offline.** :func:`source_dirs` gives it the folders: the ones the
  config names, or else the fetched ones, checked again.

Generated models and textures aren't fetched: the build draws them, and a test compares
them with the lock.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import zipfile
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING, Any

from three_dgeo_tiles.config import data_dir
from three_dgeo_tiles.vegetation import library_digest as ld
from three_dgeo_tiles.vegetation.instancing import LIBRARY_DIR, MODELS_PATH

if TYPE_CHECKING:
    from three_dgeo_tiles.sources.http import HttpClient

Json = dict[str, Any]

LOCK_PATH = LIBRARY_DIR / "flora.lock.json"
#: The lock format this module reads (``scripts/library_release.py`` writes it).
FORMAT = 1
COMMAND = "3dgeo-tiles fetch-library"
#: The parts of a texture's lock entry that say where its file is, not what it shows.
_ASSET = ("asset", "url", "bytes")
WORKERS = 4


class LibraryError(RuntimeError):
    """The fetched library is missing, incomplete or not what the lock says."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_lock(path: Path = LOCK_PATH) -> Json:
    lock: Json = json.loads(path.read_text(encoding="utf-8"))
    for key, here in (("format", FORMAT), ("digest_version", ld.DIGEST_VERSION)):
        if lock.get(key) != here:
            raise LibraryError(f"{path.name}: {key} {lock.get(key)}, but this version reads {here}")
    return lock


def folder(root: Path, lock: Mapping[str, Any]) -> Path:
    """Where a release's files are kept under the data folder: a new release is a new
    folder."""
    return root / "library" / str(lock["release"]).removeprefix("v")


def exported(lock: Mapping[str, Any]) -> Json:
    return {n: m for n, m in sorted(lock["models"].items()) if m["source"] == "exported"}


def photos(lock: Mapping[str, Any]) -> Json:
    """The textures made from a photo or a print: those with a source to credit."""
    return {n: t for n, t in sorted(lock["textures"].items()) if "source" in t}


def textures_json(lock: Mapping[str, Any]) -> str:
    """The ``textures.json`` of the fetched textures. ``finished``: the blossom cards have
    their colour already, so they are drawn as they are (ADR 0149, amendment)."""
    records = {
        n: {"author": t["credit"], **{k: v for k, v in t.items() if k not in _ASSET}}
        for n, t in photos(lock).items()
    }
    doc = {"finished": True, "release": lock["release"], "textures": records}
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def expected(lock: Mapping[str, Any]) -> dict[str, str]:
    """Every fetched file's path in the folder, and its sha256."""
    out = {f"models/{f}": sha for m in exported(lock).values() for f, sha in m["files"].items()}
    out |= {f"textures/{n}": t["sha256"] for n, t in photos(lock).items()}
    out["textures/textures.json"] = _sha(textures_json(lock).encode("utf-8"))
    for path in out:
        if len(Path(path).parts) != 2 or ".." in path or "\\" in path:
            raise LibraryError(f"{path!r} is not a plain file name")
    return out


def damaged(where: Path, lock: Mapping[str, Any]) -> list[str]:
    """The files that are missing or differ from the lock."""

    def bad(item: tuple[str, str]) -> bool:
        path = where / item[0]
        return not path.is_file() or _sha(path.read_bytes()) != item[1]

    items = sorted(expected(lock).items())
    with ThreadPoolExecutor(WORKERS) as pool:
        return [i[0] for i, b in zip(items, pool.map(bad, items), strict=True) if b]


def _write(path: Path, data: bytes) -> None:
    part = path.with_name(f"{path.name}.{os.getpid()}.part")
    part.write_bytes(data)
    part.replace(path)


def fetch(
    root: Path,
    lock: Mapping[str, Any],
    http: HttpClient,
    progress: Callable[[int, int], None] | None = None,
) -> tuple[Path, int]:
    """Download what is missing or damaged. Returns the folder and the number of files
    downloaded. ``textures.json`` is written last."""
    where = folder(root, lock)
    todo = set(damaged(where, lock))
    for sub in ("models", "textures"):
        (where / sub).mkdir(parents=True, exist_ok=True)

    def get(asset: Mapping[str, Any]) -> bytes:
        data = http.get_bytes(asset["url"])
        if _sha(data) != asset["sha256"]:
            raise LibraryError(f"{asset['asset']}: the download's sha256 differs from the lock")
        return data

    def model(m: Mapping[str, Any]) -> None:
        with zipfile.ZipFile(io.BytesIO(get(m))) as z:
            files = {f: z.read(f) for f in m["files"]}
        for f, data in files.items():
            if _sha(data) != m["files"][f]:
                raise LibraryError(f"{m['asset']}: {f} differs from the lock")
            _write(where / "models" / f, data)

    def texture(name: str, t: Mapping[str, Any]) -> None:
        _write(where / "textures" / name, get(t))

    jobs: list[Callable[[], None]] = [
        lambda m=m: model(m)  # type: ignore[misc]
        for m in exported(lock).values()
        if any(f"models/{f}" in todo for f in m["files"])
    ]
    jobs += [
        lambda n=n, t=t: texture(n, t)  # type: ignore[misc]
        for n, t in photos(lock).items()
        if f"textures/{n}" in todo
    ]
    with ThreadPoolExecutor(WORKERS) as pool:
        futures = [pool.submit(j) for j in jobs]
        try:
            for i, f in enumerate(futures, start=1):
                f.result()
                if progress:
                    progress(i, len(jobs))
        except BaseException:
            pool.shutdown(cancel_futures=True)
            raise
    _write(where / "textures" / "textures.json", textures_json(lock).encode("utf-8"))
    return where, len(jobs)


@cache
def fetched(where: Path) -> Path:
    """The folder of the pinned release, once every file in it is checked. A process
    checks a folder once (about a second); a failure isn't remembered, so a build after
    the fetch finds the library."""
    lock = read_lock()
    if bad := damaged(where, lock):
        state = "is not here" if not where.is_dir() else f"has {len(bad)} missing or damaged files"
        raise LibraryError(
            f"the plant library {lock['release']} {state}: run `{COMMAND}`, or name a folder "
            "in vegetation.instancing.models_dir (docs/seasons.md)"
        )
    return where


def source_dirs(inst_cfg: Mapping[str, Any]) -> tuple[Path, Path | None]:
    """The folders of the exported models and of the photo textures (None: generated
    cards) for ``vegetation.instancing``. A ``models_dir`` in the config wins; without
    one, both come from the fetched library in the data folder, which must be whole."""
    named = inst_cfg.get("textures_dir")
    textures = Path(str(named)).expanduser() if named else None
    if inst_cfg.get("models_dir"):
        return Path(str(inst_cfg["models_dir"])).expanduser(), textures
    where = fetched(folder(data_dir(), read_lock()))
    return where / "models", textures or where / "textures"


def behind(
    lock: Mapping[str, Any],
    catalogue: Mapping[str, Any],
    built: Mapping[str, str],
    drawn: Mapping[str, str],
) -> list[str]:
    """Why the lock's release can't serve this version of the library: an exported model
    or a photo texture it doesn't hold as the library has it. ``catalogue``: the models of
    ``catalogue.json``; ``built``: the files of ``library.lock``; ``drawn``: the sha256 of
    the textures drawn here. A change to generated models only needs no new release."""
    out = []
    for e in json.loads(MODELS_PATH.read_text(encoding="utf-8"))["models"]:
        if e["source"] != "exported":
            continue
        name = str(e["name"])
        m = lock["models"].get(name)
        if m is None:
            out.append(f"{name}: not in the release")
        elif m["version"] != catalogue[name]["version"]:
            out.append(f"{name}: {catalogue[name]['version']} here, {m['version']} in the release")
        elif m["drawing_fields"] != ld.drawing_fields(e):
            out.append(f"{name}: drawn with other settings than in the release")
    released = photos(lock)
    for name, sha in sorted(built.items()):
        if not name.endswith(".png") or drawn.get(name) == sha:
            continue
        if name not in released:
            out.append(f"{name}: not in the release")
        elif released[name]["sha256"] != sha:
            out.append(f"{name}: differs from the release")
    return out
