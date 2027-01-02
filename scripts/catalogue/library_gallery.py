# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build the tree library gallery: every library model on a grid, for review (hub #47).

Usage::

    pixi run python scripts/catalogue/library_gallery.py --library DIR --out DIR
        [--models-dir DIR] [--catalogue FILE] [--serve PORT]

- ``--library``: a built library (``library.json``, buffers, textures), e.g. the unzipped
  release asset ``trees-<version>/``, or ``library_build.py --out``.
- ``--models-dir``: the exported EZ-Tree models (as for ``library_build.py``; default
  ``~/3dgeo-data/spikes/instancing/models``), to rebuild the exported models' parts.
- ``--catalogue``: default the library's own ``catalogue.json`` if it lists models, else
  the repository's ``vegetation/library/catalogue.json``.
- ``--serve PORT``: then serve the gallery at http://127.0.0.1:PORT/ until Ctrl-C.

The output folder is static (``index.html``, ``gallery.json``, ``models/``, ``lib/``) and
can be hosted anywhere. See ``docs/catalogue/vegetation-gallery.md``.
"""

from __future__ import annotations

import argparse
import contextlib
import functools
import http.server
import json
import sys
from pathlib import Path

from three_dgeo_tiles.serve import _Handler
from three_dgeo_tiles.style import default_style_path
from three_dgeo_tiles.vegetation import gallery
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

PAGE_DIR = Path(__file__).resolve().parents[2] / "viewer" / "gallery"
DEFAULT_MODELS_DIR = Path("~/3dgeo-data/spikes/instancing/models")


def load_catalogue(library: Path, path: Path | None) -> dict:
    if path is not None:
        return json.loads(path.expanduser().read_text(encoding="utf-8"))
    own = library / "catalogue.json"
    if own.is_file():
        doc = json.loads(own.read_text(encoding="utf-8"))
        if doc.get("models"):
            return doc
    return json.loads((inst.LIBRARY_DIR / "catalogue.json").read_text(encoding="utf-8"))


def serve(directory: Path, port: int) -> None:
    handler = functools.partial(_Handler, viewer_dir=directory, product_dir=directory)
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        sys.stderr.write(f"serving the gallery at http://127.0.0.1:{port}/ (Ctrl-C stops)\n")
        with contextlib.suppress(KeyboardInterrupt):
            httpd.serve_forever()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--library", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--models-dir", type=Path, default=DEFAULT_MODELS_DIR)
    ap.add_argument("--catalogue", type=Path)
    ap.add_argument("--serve", type=int, metavar="PORT")
    a = ap.parse_args(argv)
    library = a.library.expanduser()
    out = a.out.expanduser()
    models_dir = a.models_dir.expanduser() if a.models_dir else None
    style = json.loads(default_style_path().read_text(encoding="utf-8"))
    try:
        doc = gallery.build_gallery(
            library,
            out,
            catalogue=load_catalogue(library, a.catalogue),
            tree_models=TREE_MODELS,
            models_dir=models_dir,
            style=style,
            page_dir=PAGE_DIR,
        )
    except gallery.GalleryError as e:
        sys.stderr.write(f"error: {e}\n")
        return 1
    sys.stderr.write(
        f"gallery for {doc['library']} {doc['version']}: {len(doc['models'])} models, "
        f"{len(doc['variants'])} views in {a.out}\n"
    )
    if a.serve:
        serve(out, a.serve)
    return 0


if __name__ == "__main__":
    sys.exit(main())
