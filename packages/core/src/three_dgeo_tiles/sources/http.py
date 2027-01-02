# SPDX-License-Identifier: AGPL-3.0-or-later
"""HTTP for source adapters (plan §5.7).

- httpx with tenacity retries (exponential backoff, at most 5 attempts) on network
  errors, 429 and 5xx;
- at most 4 concurrent requests per host;
- resumable downloads (``Range`` onto a ``.part`` file) with size and sha256 checks;
- credentials injected at call time from environment variables, never stored, and
  stripped from anything returned or logged.
"""

from __future__ import annotations

import hashlib
import os
import threading
from collections import defaultdict
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

from three_dgeo_tiles import __version__
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.secrets import redact
from three_dgeo_tiles.sources.config import CredentialSpec
from three_dgeo_tiles.sources.lock import strip_credentials

MAX_ATTEMPTS = 5
PER_HOST = 4
CHUNK = 1 << 20
USER_AGENT = f"3dgeo-tiles/{__version__}"

log = get_logger(__name__)


class SourceHTTPError(RuntimeError):
    """A request failed after retries. The message never contains credentials."""


class ChecksumError(RuntimeError):
    """A downloaded file does not match its expected size or sha256."""


class MissingCredentialError(RuntimeError):
    """A source needs a key that is not set in the environment."""


def _retryable(exc: BaseException) -> bool:
    if isinstance(exc, httpx.TransportError):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code == 429 or exc.response.status_code >= 500
    return False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(CHUNK), b""):
            h.update(chunk)
    return h.hexdigest()


def multihash_to_sha256(mh: str) -> str:
    """STAC ``file:checksum`` multihash (``1220`` + hex) -> plain sha256 hex."""
    if not mh.startswith("1220") or len(mh) != 68:
        raise ValueError(f"not a sha2-256 multihash: {mh[:8]}...")
    return mh[4:].lower()  # swisstopo writes upper-case hex


class HttpClient:
    """Shared client. ``wait`` is injectable so tests do not sleep."""

    def __init__(
        self,
        *,
        timeout: float = 60.0,
        transport: httpx.BaseTransport | None = None,
        wait_multiplier: float = 1.0,
    ) -> None:
        self._client = httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
            transport=transport,
        )
        self._locks: dict[str, threading.Semaphore] = defaultdict(
            lambda: threading.Semaphore(PER_HOST)
        )
        self._wait = wait_exponential(multiplier=wait_multiplier, min=0, max=30 * wait_multiplier)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> HttpClient:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    @contextmanager
    def _slot(self, url: str) -> Iterator[None]:
        sem = self._locks[urlsplit(url).netloc]
        with sem:
            yield

    @staticmethod
    def _auth(
        credential: CredentialSpec | None,
    ) -> tuple[dict[str, str], dict[str, str]]:
        if credential is None:
            return {}, {}
        value = os.environ.get(credential.env, "").strip()
        if not value:
            raise MissingCredentialError(
                f"{credential.env} is not set (needed for this source; see .env.example)"
            )
        if credential.query_param:
            return {credential.query_param: value}, {}
        assert credential.header is not None
        return {}, {credential.header: credential.header_prefix + value}

    def _request(
        self,
        method: str,
        url: str,
        *,
        credential: CredentialSpec | None = None,
        headers: dict[str, str] | None = None,
        stream: bool = False,
    ) -> httpx.Response:
        params, auth_headers = self._auth(credential)
        all_headers = {**(headers or {}), **auth_headers}

        @retry(
            retry=retry_if_exception(_retryable),
            stop=stop_after_attempt(MAX_ATTEMPTS),
            wait=self._wait,
            reraise=True,
        )
        def once() -> httpx.Response:
            with self._slot(url):
                # httpx replaces a URL's own query with ``params`` (even ``{}``), which
                # dropped STAC search filters (ADR 0040); merge the credential instead.
                target = httpx.URL(url).copy_merge_params(params) if params else url
                req = self._client.build_request(method, target, headers=all_headers)
                resp = self._client.send(req, stream=stream)
                if resp.status_code >= 400:
                    resp.read()
                    resp.raise_for_status()
                return resp

        # Build the error outside the except block: the httpx exception (whose text
        # holds the full URL, key included) must not survive as __context__.
        message = ""
        try:
            return once()
        except httpx.HTTPStatusError as exc:
            message = f"{method} {strip_credentials(url)} -> HTTP {exc.response.status_code}"
        except httpx.TransportError as exc:
            message = f"{method} {strip_credentials(url)} failed: {type(exc).__name__}"
        raise SourceHTTPError(redact(message))

    def get_json(self, url: str, *, credential: CredentialSpec | None = None) -> Any:
        return self._request("GET", url, credential=credential).json()

    def get_bytes(self, url: str, *, credential: CredentialSpec | None = None) -> bytes:
        return self._request("GET", url, credential=credential).content

    def head_headers(
        self, url: str, names: tuple[str, ...], *, credential: CredentialSpec | None = None
    ) -> dict[str, str | None]:
        """The response headers ``names`` (lower case) of a HEAD request."""
        resp = self._request("HEAD", url, credential=credential)
        return {n: resp.headers.get(n) for n in names}

    def head_size(self, url: str, *, credential: CredentialSpec | None = None) -> int | None:
        resp = self._request("HEAD", url, credential=credential)
        n = resp.headers.get("content-length")
        return int(n) if n is not None else None

    def download(
        self,
        url: str,
        dest: Path,
        *,
        sha256: str | None = None,
        size: int | None = None,
        credential: CredentialSpec | None = None,
    ) -> tuple[str, int]:
        """Download ``url`` to ``dest`` (resuming a ``.part`` file). Returns (sha256, size).

        An existing ``dest`` whose checksum matches is reused without a request. With no
        checksum yet (a first acquire interrupted after this file), an existing ``dest``
        whose size equals the caller's ``size`` is reused too: ``dest`` only appears after
        a complete download.
        """
        if dest.is_file() and sha256 is not None and sha256_file(dest) == sha256:
            return sha256, dest.stat().st_size
        if dest.is_file() and sha256 is None and dest.stat().st_size == size:
            log.info("reused", url=strip_credentials(url), bytes=size)
            return sha256_file(dest), size
        dest.parent.mkdir(parents=True, exist_ok=True)
        part = dest.with_name(dest.name + ".part")
        have = part.stat().st_size if part.is_file() else 0
        if size is not None and have > size:
            part.unlink()
            have = 0
        headers = {"Range": f"bytes={have}-"} if have else {}
        if not (size is not None and have == size):
            resp = self._request("GET", url, credential=credential, headers=headers, stream=True)
            try:
                mode = "ab" if have and resp.status_code == 206 else "wb"
                with part.open(mode) as fh:
                    for chunk in resp.iter_bytes(CHUNK):
                        fh.write(chunk)
            finally:
                resp.close()
        got_size = part.stat().st_size
        got_sha = sha256_file(part)
        safe = strip_credentials(url)
        if size is not None and got_size != size:
            part.unlink()
            raise ChecksumError(f"{safe}: size {got_size} != expected {size}")
        if sha256 is not None and got_sha != sha256:
            part.unlink()
            raise ChecksumError(f"{safe}: sha256 mismatch (expected {sha256[:12]}…)")
        part.replace(dest)
        log.info("downloaded", url=safe, bytes=got_size)
        return got_sha, got_size
