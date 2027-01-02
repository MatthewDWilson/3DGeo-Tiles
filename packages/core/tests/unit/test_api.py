# SPDX-License-Identifier: AGPL-3.0-or-later
"""Standalone API (plan §7 M11, ADR 0050): auth, validation, job state, cancel, and
product serving. Jobs do not run here (a stub executor); the fixture build through
the API is an integration test."""

from __future__ import annotations

import json
from concurrent.futures import Executor, Future
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from three_dgeo_tiles.api.app import Settings, create_app

TOKEN = "test-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
AOI = {
    "type": "Polygon",
    "coordinates": [[[172.66, -43.39], [172.67, -43.39], [172.67, -43.38], [172.66, -43.38],
                     [172.66, -43.39]]],
}  # fmt: skip


class Stub(Executor):
    """Records submissions; runs nothing."""

    def __init__(self) -> None:
        self.calls: list[tuple[Any, ...]] = []

    def submit(self, fn: Any, /, *args: Any, **kwargs: Any) -> Future[Any]:
        self.calls.append(args)
        f: Future[Any] = Future()
        f.set_result(None)
        return f


@pytest.fixture
def client(tmp_path: Path) -> TestClient:
    stub = Stub()
    app = create_app(Settings(token=TOKEN, data_root=tmp_path, executor=lambda: stub))
    with TestClient(app) as c:
        c.stub = stub  # type: ignore[attr-defined]
        yield c


def _req(**over: Any) -> dict[str, Any]:
    return {"aoi": AOI, "aoi_id": "test-aoi", "profile": "nz-poc", **over}


def test_health_needs_no_token(client: TestClient) -> None:
    assert client.get("/api/v1/health").json()["status"] == "ok"


@pytest.mark.parametrize(
    "headers", [{}, {"Authorization": "Bearer wrong"}, {"Authorization": TOKEN}]
)
def test_auth_failure(client: TestClient, headers: dict[str, str]) -> None:
    for method, url in [("post", "/api/v1/environments"), ("get", "/api/v1/jobs/job-0"),
                        ("get", "/api/v1/styles"), ("get", "/api/v1/sources")]:  # fmt: skip
        r = client.request(method, url, headers=headers, json=_req())
        assert r.status_code == 401, (method, url)


def test_no_token_no_app(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError):
        create_app(Settings(token="", data_root=tmp_path))


def test_submit_status_and_cancel(client: TestClient) -> None:
    r = client.post("/api/v1/environments", json=_req(), headers=AUTH)
    assert r.status_code == 202, r.text
    job = r.json()
    assert job["status"] == "queued" and job["job_id"].startswith("job-")
    assert len(job["request_fingerprint"]) == 64 and 0 < job["aoi_area_km2"] < 2
    assert client.stub.calls[0][1] == job["job_id"]  # type: ignore[attr-defined]
    st = client.get(job["status_url"], headers=AUTH).json()
    assert st["status"] == "queued" and st["aoi_id"] == "test-aoi"
    c = client.post(f"{job['status_url']}/cancel", headers=AUTH).json()
    assert c["status"] == "cancelled"
    assert client.get("/api/v1/jobs/job-ffff", headers=AUTH).status_code == 404
    assert client.get("/api/v1/jobs/..%2Fetc", headers=AUTH).status_code == 404


@pytest.mark.parametrize(
    ("over", "needle"),
    [
        ({"profile": "no-such-profile"}, "unknown profile"),
        ({"style": "schema"}, "unknown style"),
        ({"profile": "../secrets"}, "slug"),
        ({"aoi_id": "Has Spaces"}, "slug"),
        ({"aoi": {"type": "Point", "coordinates": [0, 0]}}, "AOI"),
        ({"options": {"not_an_option": True}}, "extra"),
        ({"aoi": {"type": "Polygon", "coordinates": [[[172, -44], [173, -44], [173, -43],
                                                       [172, -43], [172, -44]]]}}, "limit"),
    ],
)  # fmt: skip
def test_submit_rejects(client: TestClient, over: dict[str, Any], needle: str) -> None:
    r = client.post("/api/v1/environments", json=_req(**over), headers=AUTH)
    assert r.status_code == 422 and needle.lower() in r.text.lower(), r.text
    assert not client.stub.calls  # type: ignore[attr-defined]


def test_body_limit(client: TestClient) -> None:
    big = _req(aoi={**AOI, "pad": "x" * 1_100_000})
    r = client.post("/api/v1/environments", json=big, headers=AUTH)
    assert r.status_code == 413


def test_styles_and_sources(client: TestClient) -> None:
    styles = {s["id"]: s for s in client.get("/api/v1/styles", headers=AUTH).json()}
    assert {"default", "canterbury", "switzerland", "luxembourg"} <= set(styles)
    assert styles["canterbury"]["provisional"] and styles["canterbury"]["evidence"]
    nz = client.get("/api/v1/sources", params={"bbox": "172.6,-43.4,172.7,-43.3"}, headers=AUTH)
    ids = {p["id"] for p in nz.json()}
    assert "nz-poc" in ids and "ch-zurich" not in ids
    assert client.get("/api/v1/sources", params={"bbox": "1,2"}, headers=AUTH).status_code == 422


def test_environment_and_ranged_assets(client: TestClient, tmp_path: Path) -> None:
    d = tmp_path / "products" / "test-aoi" / "abcdef0123456789"
    (d / "qa").mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps({"aoi_id": "test-aoi", "files": {"a": "b"}}))
    (d / "attribution.json").write_text(json.dumps({"sources": []}))
    (d / "qa" / "qa-report.json").write_text(json.dumps({"status": "pass"}))
    (d / "tileset.json").write_text("0123456789")
    env = "test-aoi.abcdef0123456789"
    e = client.get(f"/api/v1/environments/{env}", headers=AUTH).json()
    assert e["qa_status"] == "pass" and "files" not in e["manifest"]
    r = client.get(f"/api/v1/environments/{env}/tileset.json",
                   headers={**AUTH, "Range": "bytes=2-4"})  # fmt: skip
    assert r.status_code == 206 and r.content == b"234"
    for bad in ["../../jobs", "%2E%2E/manifest.json", "nope.json"]:
        assert client.get(f"/api/v1/environments/{env}/{bad}", headers=AUTH).status_code == 404
    assert client.get("/api/v1/environments/test-aoi.zzz", headers=AUTH).status_code == 404


def test_cancel_flag_stops_the_job_between_steps(tmp_path: Path) -> None:
    """The worker checks the flag before each step; a set flag ends the job as
    cancelled before any source is resolved."""
    from three_dgeo_tiles.api.store import JobStore, execute
    from three_dgeo_tiles.jobs import BuildRequest

    store = JobStore(tmp_path / "jobs")
    st = store.create(BuildRequest.model_validate(_req()))
    (store.dir(st["job_id"]) / "cancel").touch()
    assert execute(str(store.root), st["job_id"]) == "cancelled"
    done = store.status(st["job_id"])
    assert done["status"] == "cancelled" and done["step"] == "sources"
