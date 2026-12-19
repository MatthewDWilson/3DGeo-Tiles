# SPDX-License-Identifier: AGPL-3.0-or-later
"""Small static server for the viewer and a product directory (plan §5.9).

- ``/`` serves the viewer (``viewer/``); ``/tiles/`` serves the product directory;
  ``/libraries/`` serves the shared model libraries published beside it
  (``<output>/libraries``, ADR 0086), which the product's tiles reach as
  ``../../libraries/``.
- Explicit MIME types (``.glb`` -> ``model/gltf-binary``; Python <= 3.13 lacks it, C11).
- ``Access-Control-Allow-Origin: *``.
- Never cached: ``Cache-Control: no-store``, no ``Last-Modified``, and conditional
  requests (``If-Modified-Since``, ``If-None-Match``) are ignored, so the server never
  answers ``304``. A browser that cached another product served on the same port (an
  older product can have older file times) would otherwise keep showing it.
- Single-range ``Range: bytes=a-b`` requests get ``206 Partial Content`` (the stdlib
  handler ignores Range, verified on Python 3.12).

It binds to 127.0.0.1 by default: WSL2 forwards Windows ``localhost`` to it, and an
SSH tunnel reaches it from another machine. It is for local viewing, not production.
"""

from __future__ import annotations

import http.server
import os
import re
import socketserver
from functools import partial
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from three_dgeo_tiles.logging import get_logger

MIME_TYPES = {
    ".glb": "model/gltf-binary",
    ".gltf": "model/gltf+json",
    ".json": "application/json",
    ".geojson": "application/geo+json",
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".parquet": "application/vnd.apache.parquet",
    ".subtree": "application/octet-stream",
}
_RANGE = re.compile(r"^bytes=(\d*)-(\d*)$")

log = get_logger(__name__)


class _Handler(http.server.SimpleHTTPRequestHandler):
    """Routes ``/tiles/`` to the product and everything else to the viewer."""

    viewer_dir: Path
    product_dir: Path

    def __init__(self, *args: Any, viewer_dir: Path, product_dir: Path, **kw: Any) -> None:
        self.viewer_dir = viewer_dir
        self.product_dir = product_dir
        super().__init__(*args, directory=str(viewer_dir), **kw)

    def translate_path(self, path: str) -> str:
        p = unquote(urlsplit(path).path)
        if p == "/tiles" or p.startswith("/tiles/"):
            base, rel = self.product_dir, p[len("/tiles") :]
        elif p.startswith("/libraries/"):
            base, rel = self.product_dir.parent.parent / "libraries", p[len("/libraries") :]
        else:
            base, rel = self.viewer_dir, p
        target = (base / rel.lstrip("/")).resolve()
        if target != base and base not in target.parents:
            return str(base / "__forbidden__")  # path traversal -> 404
        return str(target)

    def guess_type(self, path: str | os.PathLike[str]) -> str:
        ext = Path(path).suffix.lower()
        return MIME_TYPES.get(ext) or super().guess_type(path)

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_header(self, keyword: str, value: str) -> None:
        if keyword.lower() == "last-modified":
            return  # nothing to revalidate against: every response is a full 200
        super().send_header(keyword, value)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Range")
        self.end_headers()

    def send_head(self) -> Any:
        # The stdlib answers If-Modified-Since with 304; drop the conditionals so it
        # never does (module docstring).
        del self.headers["If-Modified-Since"]
        del self.headers["If-None-Match"]
        rng = self.headers.get("Range")
        path = Path(self.translate_path(self.path))
        if not rng or not path.is_file():
            return super().send_head()
        m = _RANGE.match(rng.strip())
        size = path.stat().st_size
        if not m or (not m.group(1) and not m.group(2)):
            return super().send_head()  # multi-range or malformed: whole file
        if m.group(1):
            start = int(m.group(1))
            end = int(m.group(2)) if m.group(2) else size - 1
        else:  # suffix range: last N bytes
            start, end = max(0, size - int(m.group(2))), size - 1
        end = min(end, size - 1)
        if start > end or start >= size:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return None
        fh = path.open("rb")
        fh.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        return _Limited(fh, end - start + 1)

    def copyfile(self, source: Any, outputfile: Any) -> None:
        if isinstance(source, _Limited):
            remaining = source.length
            while remaining > 0:
                chunk = source.fh.read(min(65536, remaining))
                if not chunk:
                    break
                outputfile.write(chunk)
                remaining -= len(chunk)
            return
        super().copyfile(source, outputfile)

    def log_message(self, format: str, *args: Any) -> None:
        """Per-request access logging is off: it is noise for a local viewer server."""


class _Limited:
    def __init__(self, fh: Any, length: int) -> None:
        self.fh, self.length = fh, length

    def close(self) -> None:
        self.fh.close()


class _Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_server(
    product_dir: Path, viewer_dir: Path, host: str = "127.0.0.1", port: int = 8080
) -> http.server.HTTPServer:
    if not (product_dir / "tileset.json").is_file():
        raise FileNotFoundError(f"{product_dir} has no tileset.json")
    if not (viewer_dir / "index.html").is_file():
        raise FileNotFoundError(f"{viewer_dir} has no index.html")
    handler = partial(_Handler, viewer_dir=viewer_dir.resolve(), product_dir=product_dir.resolve())
    return _Server((host, port), handler)
