# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build the building style gallery: every look of every style pack on a grid, for review
(workstream I, ADR 0115 section 8).

Usage::

    pixi run python scripts/catalogue/building_gallery.py --out DIR [--library DIR] [--serve PORT]

- ``--library``: a building style library folder (default: the one in the package).
- ``--serve PORT``: then serve the gallery at http://127.0.0.1:PORT/ until Ctrl-C.

The output folder is static (``index.html``, ``gallery.json``, ``models/``) and can be hosted
anywhere. See ``docs/catalogue/building-gallery.md``.
"""

from __future__ import annotations

import argparse
import contextlib
import functools
import http.server
import sys
from pathlib import Path

from three_dgeo_tiles.buildings import gallery
from three_dgeo_tiles.buildings import packs as packs_mod
from three_dgeo_tiles.serve import _Handler

PAGE_DIR = Path(__file__).resolve().parents[2] / "viewer" / "building-gallery"


def serve(directory: Path, port: int) -> None:
    handler = functools.partial(_Handler, viewer_dir=directory, product_dir=directory)
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        sys.stderr.write(f"serving the gallery at http://127.0.0.1:{port}/ (Ctrl-C stops)\n")
        with contextlib.suppress(KeyboardInterrupt):
            httpd.serve_forever()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--library", type=Path, default=packs_mod.LIBRARY_DIR)
    ap.add_argument("--serve", type=int, metavar="PORT")
    a = ap.parse_args(argv)
    out = a.out.expanduser()
    try:
        doc = gallery.build_gallery(out, PAGE_DIR, a.library.expanduser())
    except (gallery.GalleryError, packs_mod.PackError) as e:
        sys.stderr.write(f"error: {e}\n")
        return 1
    looks = sum(len(p["looks"]) for p in doc["packs"].values())
    sys.stderr.write(
        f"gallery for {doc['library']} {doc['version']}: {len(doc['packs'])} packs, "
        f"{looks} looks in {a.out}\n"
    )
    if a.serve:
        serve(out, a.serve)
    return 0


if __name__ == "__main__":
    sys.exit(main())
