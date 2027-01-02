# SPDX-License-Identifier: AGPL-3.0-or-later
"""HTTP client: retries, resume, checksums and credential handling (respx-mocked)."""

from __future__ import annotations

import hashlib
from pathlib import Path

import httpx
import pytest
import respx
import structlog

from three_dgeo_tiles.logging import configure_logging
from three_dgeo_tiles.sources.config import CredentialSpec
from three_dgeo_tiles.sources.http import (
    MAX_ATTEMPTS,
    ChecksumError,
    HttpClient,
    MissingCredentialError,
    SourceHTTPError,
    multihash_to_sha256,
)

URL = "https://data.example.org/tiles/a.laz"
BODY = bytes(range(256)) * 64  # 16 KiB
SHA = hashlib.sha256(BODY).hexdigest()
SENTINEL = "SENTINEL-KEY-7f3a9c1e"  # must never appear in any output
CRED = CredentialSpec(env="TEST_SOURCE_API_KEY", query_param="key")


@pytest.fixture
def client() -> HttpClient:
    return HttpClient(wait_multiplier=0.0)


@respx.mock
def test_retries_then_succeeds(client: HttpClient) -> None:
    route = respx.get(URL).mock(
        side_effect=[httpx.Response(503), httpx.ConnectError("boom"), httpx.Response(200, json={})]
    )
    assert client.get_json(URL) == {}
    assert route.call_count == 3


@respx.mock
def test_gives_up_after_max_attempts(client: HttpClient) -> None:
    route = respx.get(URL).mock(return_value=httpx.Response(500))
    with pytest.raises(SourceHTTPError, match="HTTP 500"):
        client.get_bytes(URL)
    assert route.call_count == MAX_ATTEMPTS


@respx.mock
def test_client_errors_are_not_retried(client: HttpClient) -> None:
    route = respx.get(URL).mock(return_value=httpx.Response(404))
    with pytest.raises(SourceHTTPError, match="HTTP 404"):
        client.get_bytes(URL)
    assert route.call_count == 1


@respx.mock
def test_download_verifies_and_reuses(client: HttpClient, tmp_path: Path) -> None:
    route = respx.get(URL).mock(return_value=httpx.Response(200, content=BODY))
    dest = tmp_path / "a.laz"
    assert client.download(URL, dest, sha256=SHA, size=len(BODY)) == (SHA, len(BODY))
    assert dest.read_bytes() == BODY
    client.download(URL, dest, sha256=SHA)  # cached and matching: no request
    assert route.call_count == 1


@respx.mock
def test_download_reuses_a_complete_file_without_checksum(
    client: HttpClient, tmp_path: Path
) -> None:
    """An acquire interrupted after this file: no checksum in the lock yet, but the file
    has the size the caller expects, so it is not fetched again."""
    get = respx.get(URL).mock(return_value=httpx.Response(200, content=BODY))
    dest = tmp_path / "a.laz"
    dest.write_bytes(BODY)
    assert client.download(URL, dest, size=len(BODY)) == (SHA, len(BODY))
    assert get.call_count == 0
    client.download(URL, dest)  # no size known: fetched, as before
    assert get.call_count == 1
    dest.write_bytes(BODY[:-10])  # wrong size: fetched again
    assert client.download(URL, dest, size=len(BODY)) == (SHA, len(BODY))
    assert get.call_count == 2 and dest.read_bytes() == BODY


@respx.mock
def test_download_resumes_with_range(client: HttpClient, tmp_path: Path) -> None:
    dest = tmp_path / "a.laz"
    (tmp_path / "a.laz.part").write_bytes(BODY[:1000])

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Range"] == "bytes=1000-"
        return httpx.Response(206, content=BODY[1000:])

    respx.get(URL).mock(side_effect=handler)
    assert client.download(URL, dest, sha256=SHA, size=len(BODY))[0] == SHA
    assert not (tmp_path / "a.laz.part").exists()


@respx.mock
def test_download_restarts_when_range_ignored(client: HttpClient, tmp_path: Path) -> None:
    (tmp_path / "a.laz.part").write_bytes(b"x" * 1000)
    respx.get(URL).mock(return_value=httpx.Response(200, content=BODY))
    assert client.download(URL, tmp_path / "a.laz", sha256=SHA)[0] == SHA


@respx.mock
def test_checksum_mismatch_fails_and_cleans_up(client: HttpClient, tmp_path: Path) -> None:
    respx.get(URL).mock(return_value=httpx.Response(200, content=BODY[:-1] + b"!"))
    dest = tmp_path / "a.laz"
    with pytest.raises(ChecksumError, match="sha256 mismatch"):
        client.download(URL, dest, sha256=SHA)
    assert not dest.exists() and not (tmp_path / "a.laz.part").exists()


@respx.mock
def test_size_mismatch_fails(client: HttpClient, tmp_path: Path) -> None:
    respx.get(URL).mock(return_value=httpx.Response(200, content=BODY))
    with pytest.raises(ChecksumError, match="size"):
        client.download(URL, tmp_path / "a.laz", size=len(BODY) + 1)


def test_missing_credential(client: HttpClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(CRED.env, raising=False)
    with pytest.raises(MissingCredentialError, match=CRED.env):
        client.get_json(URL, credential=CRED)


@respx.mock
def test_credential_injected_but_never_leaked(
    client: HttpClient, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Sentinel test: the key reaches the server and nothing else."""
    monkeypatch.setenv(CRED.env, SENTINEL)
    configure_logging()
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.params.get("key", ""))
        return httpx.Response(500)

    respx.get(host="data.example.org").mock(side_effect=handler)
    with pytest.raises(SourceHTTPError) as info:
        client.get_json(URL, credential=CRED)
    assert seen and all(v == SENTINEL for v in seen)
    assert SENTINEL not in str(info.value)
    assert info.value.__cause__ is None and info.value.__context__ is None
    assert SENTINEL not in repr(info.value)
    captured = capsys.readouterr()
    assert SENTINEL not in captured.out + captured.err
    structlog.reset_defaults()


@respx.mock
def test_header_credential(client: HttpClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_HDR_TOKEN", SENTINEL)
    cred = CredentialSpec(env="TEST_HDR_TOKEN", header="Authorization")
    route = respx.get(URL).mock(return_value=httpx.Response(200, json=[1]))
    assert client.get_json(URL, credential=cred) == [1]
    req = route.calls.last.request
    assert req.headers["Authorization"] == SENTINEL and "key" not in req.url.params


def test_credential_spec_needs_one_place() -> None:
    with pytest.raises(ValueError):
        CredentialSpec(env="X")
    with pytest.raises(ValueError):
        CredentialSpec(env="X", query_param="k", header="h")


def test_multihash() -> None:
    assert multihash_to_sha256("1220" + SHA) == SHA
    with pytest.raises(ValueError):
        multihash_to_sha256("1114" + SHA)


@respx.mock
def test_url_query_is_kept(client: HttpClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """A URL's own query survives, with and without a query-parameter credential
    (httpx replaces it when ``params`` is passed; ADR 0040)."""
    seen: list[dict[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(dict(request.url.params))
        return httpx.Response(200, json={})

    respx.get(host="data.example.org").mock(side_effect=handler)
    client.get_json("https://data.example.org/search?collections=c&bbox=1,2,3,4")
    monkeypatch.setenv(CRED.env, SENTINEL)
    client.get_json("https://data.example.org/search?collections=c", credential=CRED)
    assert seen[0] == {"collections": "c", "bbox": "1,2,3,4"}
    assert seen[1] == {"collections": "c", "key": SENTINEL}
