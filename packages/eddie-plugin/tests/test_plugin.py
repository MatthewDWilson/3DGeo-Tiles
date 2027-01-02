# SPDX-License-Identifier: AGPL-3.0-or-later
"""The plugin's routes, catalogue, settings, WPS execute and task runner, inside EDDIE
(no worker: ``send_task`` is stubbed, and the core is a fake CLI script)."""

from __future__ import annotations

import json
import stat
import uuid
from pathlib import Path
from typing import Any

import pytest
from conftest import FP, make_product

PID = f"test-aoi.{FP}"


# --- settings ------------------------------------------------------------------------


def test_public_url_defaults(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from eddie_3dgeo_tiles import config

    assert config.plugin_url("/x") == "http://localhost:5000/3dgeo-tiles/x"
    monkeypatch.setenv("BACKEND_HOST", "http://twin.local")
    monkeypatch.setenv("BACKEND_PORT", "8000")
    assert config.public_url() == "http://twin.local:8000"
    monkeypatch.setattr(config.EnvVariable, "EDDIE_PUBLIC_URL", "https://twin.example.org")
    assert config.plugin_url("/x") == "https://twin.example.org/api/3dgeo-tiles/x"
    monkeypatch.setattr(config.EnvVariable, "THREEDGEO_PUBLIC_URL", "https://tiles.example.org/b")
    assert config.plugin_url("/x") == "https://tiles.example.org/b/3dgeo-tiles/x"


def test_env_variable_extends_eddie() -> None:
    from eddie.config import EnvVariable as Core
    from eddie_3dgeo_tiles.config import EnvVariable

    assert issubclass(EnvVariable, Core)
    assert EnvVariable.DATA_DIR_GEOSERVER == Core.DATA_DIR_GEOSERVER


# --- product routes ------------------------------------------------------------------


def test_product_routes(data_dir: Path, flask_client: Any) -> None:
    make_product(data_dir)
    r = flask_client.get("/3dgeo-tiles/products")
    assert r.status_code == 200
    (doc,) = r.get_json()["products"]
    assert doc["id"] == PID and doc["latest"] is True
    assert doc["tileset_url"] == f"http://localhost:5000/3dgeo-tiles/products/{PID}/tileset.json"
    assert (
        flask_client.get(f"/3dgeo-tiles/products/{PID}").get_json()["manifest"]["aoi_id"]
        == "test-aoi"
    )
    r = flask_client.get(f"/3dgeo-tiles/products/{PID}/tileset.json")
    assert r.status_code == 200 and r.mimetype == "application/json"
    assert "immutable" in r.headers["Cache-Control"]
    r = flask_client.get(f"/3dgeo-tiles/products/{PID}/layers/terrain/tiles/0/0_0.glb")
    assert r.status_code == 200 and r.mimetype == "model/gltf-binary" and r.data[:4] == b"glTF"
    etag = r.headers["ETag"]
    r = flask_client.get(
        f"/3dgeo-tiles/products/{PID}/layers/terrain/tiles/0/0_0.glb",
        headers={"Range": "bytes=0-3"},
    )
    assert r.status_code == 206 and r.data == b"glTF"
    r = flask_client.get(
        f"/3dgeo-tiles/products/{PID}/layers/terrain/tiles/0/0_0.glb",
        headers={"If-None-Match": etag},
    )
    assert r.status_code == 304


@pytest.mark.parametrize(
    "url",
    [
        "/3dgeo-tiles/products/nope",
        f"/3dgeo-tiles/products/test-aoi.{'f' * 16}",
        "/3dgeo-tiles/products/Test-Aoi.0123456789abcdef",
        f"/3dgeo-tiles/products/{PID}/missing.json",
        f"/3dgeo-tiles/products/{PID}/../latest.json",
        f"/3dgeo-tiles/products/{PID}/%2e%2e/latest.json",
        f"/3dgeo-tiles/products/{PID}/.hidden",
        "/3dgeo-tiles/jobs/not-a-uuid",
    ],
)
def test_not_found(data_dir: Path, flask_client: Any, url: str) -> None:
    make_product(data_dir)
    (data_dir / "products" / "test-aoi" / FP / ".hidden").write_text("x")
    assert flask_client.get(url).status_code == 404


def test_responses_carry_no_server_paths(data_dir: Path, flask_client: Any) -> None:
    make_product(data_dir)
    for url in ("/3dgeo-tiles/products", f"/3dgeo-tiles/products/{PID}"):
        assert str(data_dir) not in flask_client.get(url).get_data(as_text=True)


# --- catalogue -----------------------------------------------------------------------


def test_catalog_lists_latest_products(data_dir: Path) -> None:
    from eddie_3dgeo_tiles import catalog

    assert catalog.catalog() == []
    catalog.clear_cache()
    make_product(data_dir)
    make_product(data_dir, fp="fedcba9876543210", latest=False)  # QA-blocked: not listed
    make_product(data_dir, aoi_id="other")
    (group,) = catalog.catalog()
    assert group["type"] == "group"
    urls = [m["url"] for m in group["members"]]
    assert urls == [
        f"http://localhost:5000/3dgeo-tiles/products/other.{FP}/tileset.json",
        f"http://localhost:5000/3dgeo-tiles/products/{PID}/tileset.json",
    ]
    assert all(m["type"] == "3d-tiles" for m in group["members"])


def test_catalog_is_cached(data_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from eddie_3dgeo_tiles import catalog, products

    calls = []
    real = products.latest_products
    monkeypatch.setattr(products, "latest_products", lambda: calls.append(1) or real())
    catalog.catalog()
    catalog.catalog()
    assert len(calls) == 1


def test_catalog_never_raises(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch, flask_client: Any
) -> None:
    from eddie_3dgeo_tiles import catalog, products

    def boom() -> list[Any]:
        raise OSError("disk gone")

    monkeypatch.setattr(products, "latest_products", boom)
    assert catalog.catalog() == []
    catalog.clear_cache()
    r = flask_client.get("/terria-catalog.json")
    assert r.status_code == 200 and "catalog" in r.get_json()


def test_terria_catalog_includes_the_group(data_dir: Path, flask_client: Any) -> None:
    make_product(data_dir)
    groups = flask_client.get("/terria-catalog.json").get_json()["catalog"]
    names = [g["name"] for g in groups]
    assert "3D Tiles (3DGeo-Tiles)" in names


# --- jobs: submit, status, WPS execute ----------------------------------------------


class FakeResult:
    def __init__(self, task_id: str, state: str = "PENDING", result: Any = None) -> None:
        self.id = task_id
        self.state = state
        self.result = result


class FakeCelery:
    def __init__(self) -> None:
        self.sent: list[tuple[str, Any]] = []
        self.states: dict[str, str] = {}
        self.revoked: list[str] = []
        self.control = self

    def send_task(self, name: str, args: Any) -> FakeResult:
        tid = str(uuid.uuid4())
        self.sent.append((name, args))
        return FakeResult(tid)

    def AsyncResult(self, task_id: str) -> FakeResult:
        return FakeResult(task_id, self.states.get(task_id, "PENDING"))

    def revoke(self, task_id: str) -> None:
        self.revoked.append(task_id)


@pytest.fixture
def fake_celery(monkeypatch: pytest.MonkeyPatch) -> FakeCelery:
    from eddie_3dgeo_tiles import blueprint

    fake = FakeCelery()
    monkeypatch.setattr(blueprint, "_celery", lambda: fake)
    return fake


AOI = {
    "type": "Polygon",
    "coordinates": [
        [[172.66, -43.39], [172.67, -43.39], [172.67, -43.38], [172.66, -43.38], [172.66, -43.39]]
    ],
}


def test_submit_job(data_dir: Path, flask_client: Any, fake_celery: FakeCelery) -> None:
    r = flask_client.post("/3dgeo-tiles/jobs", json={"aoi": AOI, "aoi_id": "test-aoi"})
    assert r.status_code == 202
    doc = r.get_json()
    ((name, (body,)),) = fake_celery.sent
    assert name == "eddie_3dgeo_tiles.build" and body["profile"] == "nz-poc"
    assert doc["status_url"].endswith(f"/3dgeo-tiles/jobs/{doc['job_id']}")
    assert doc["tileset_url"].endswith(f"/3dgeo-tiles/jobs/{doc['job_id']}/tileset.json")
    st = flask_client.get(f"/3dgeo-tiles/jobs/{doc['job_id']}").get_json()
    assert st["state"] == "PENDING"
    assert flask_client.get(f"/3dgeo-tiles/jobs/{doc['job_id']}/tileset.json").status_code == 409


@pytest.mark.parametrize(
    "body", [None, {"aoi": AOI}, {"aoi": AOI, "aoi_id": "x", "product_dir": "/etc"}]
)
def test_submit_rejects(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery, body: Any
) -> None:
    r = flask_client.post("/3dgeo-tiles/jobs", json=body)
    assert r.status_code in (400, 415) and not fake_celery.sent


def test_job_with_result_serves_its_product(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    make_product(data_dir)
    job_id = str(uuid.uuid4())
    d = data_dir / "eddie-jobs" / job_id
    d.mkdir(parents=True)
    (d / "status.json").write_text(json.dumps({"status": "succeeded", "step": None}))
    (d / "result.json").write_text(
        json.dumps(
            {
                "environment_id": PID,
                "product_dir": str(data_dir),
                "tileset": "tileset.json",
                "qa_status": "pass",
            }
        )
    )
    fake_celery.states[job_id] = "SUCCESS"
    st = flask_client.get(f"/3dgeo-tiles/jobs/{job_id}")
    doc = st.get_json()
    assert doc["state"] == "SUCCESS" and doc["status"] == "succeeded"
    assert doc["result"]["tileset_url"].endswith(f"/products/{PID}/tileset.json")
    assert str(data_dir) not in st.get_data(as_text=True)
    r = flask_client.get(f"/3dgeo-tiles/jobs/{job_id}/layers/terrain/tiles/0/0_0.glb")
    assert r.status_code == 200 and r.mimetype == "model/gltf-binary"
    r = flask_client.post(f"/3dgeo-tiles/jobs/{job_id}/cancel")
    assert r.status_code == 202 and (d / "cancel").exists() and fake_celery.revoked == [job_id]


def test_wps_execute_queues_a_job(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    from urllib.parse import quote

    aoi = quote(json.dumps(AOI))
    url = (
        "/wps?service=WPS&version=1.0.0&request=Execute&identifier=3dgeo_tiles.build"
        f"&DataInputs=aoi={aoi}@mimeType=application/geo%2Bjson;aoi_id=test-aoi;style=default"
    )
    r = flask_client.get(url)
    text = r.get_data(as_text=True)
    assert r.status_code == 200, text
    assert "ExceptionReport" not in text, text
    ((name, (body,)),) = fake_celery.sent
    assert name == "eddie_3dgeo_tiles.build"
    assert body["aoi"]["type"] == "Polygon" and body["aoi_id"] == "test-aoi"
    assert "/3dgeo-tiles/jobs/" in text and "/tileset.json" in text


def test_wps_execute_rejects_a_bad_aoi_id(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    from urllib.parse import quote

    url = (
        "/wps?service=WPS&version=1.0.0&request=Execute&identifier=3dgeo_tiles.build"
        f"&DataInputs=aoi={quote(json.dumps(AOI))}@mimeType=application/geo%2Bjson;aoi_id=Bad%20Id"
    )
    text = flask_client.get(url).get_data(as_text=True)
    assert "Exception" in text and not fake_celery.sent


# --- the task runner (a fake core CLI) -----------------------------------------------

FAKE_CLI = r"""#!/bin/sh
# Fake 3dgeo-tiles: build --request R --job-dir D [--workers N]
job="$5"
env > "$job/env.txt"
case "$THREEDGEO_FAKE_MODE" in
  ok)
    echo '{"status": "running", "step": "terrain"}' > "$job/status.json"
    sleep 0.2
    printf '%s' '{"environment_id": "test-aoi.0123456789abcdef", "product_dir": "/srv/x",' \
      ' "tileset": "tileset.json", "qa_status": "pass"}' > "$job/result.json"
    echo '{"status": "succeeded", "step": null}' > "$job/status.json"
    exit 0 ;;
  fail)
    printf '{"status": "failed", "error": "HTTPError: https://x/wfs?key=%s&x=1"}' \
      "$LINZ_DATA_SERVICE_API_KEY" > "$job/status.json"
    exit 1 ;;
  hang)
    sleep 30 ;;
esac
"""


@pytest.fixture
def fake_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    from eddie_3dgeo_tiles import config, tasks

    cli = tmp_path / "3dgeo-tiles"
    cli.write_text(FAKE_CLI)
    cli.chmod(cli.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setattr(config.EnvVariable, "THREEDGEO_CLI", str(cli))
    monkeypatch.setattr(tasks, "POLL_SECONDS", 0.05)
    return cli


def _job(data_dir: Path) -> tuple[Path, Path]:
    from eddie_3dgeo_tiles import products, tasks

    job = products.job_dir(str(uuid.uuid4()))
    assert job is not None
    return job, tasks.write_request(job, {"aoi": AOI, "aoi_id": "test-aoi", "profile": "nz-poc"})


def test_run_core_succeeds_with_a_clean_env(
    data_dir: Path, fake_cli: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from eddie_3dgeo_tiles import tasks

    monkeypatch.setenv("THREEDGEO_FAKE_MODE", "ok")
    monkeypatch.setenv("UNRELATED_SETTING", "1")
    monkeypatch.setenv("POSTGRES_PASSWORD", "pg-secret-value")
    monkeypatch.setenv("THREEDGEO_API_TOKEN", "api-token-value")
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", "lds-key-value")
    job, req = _job(data_dir)
    steps: list[Any] = []
    result = tasks.run_core(job, req, progress=steps.append)
    assert result["qa_status"] == "pass" and "product_dir" not in result
    assert result["tileset_url"].endswith(f"/3dgeo-tiles/products/{PID}/tileset.json")
    assert {"step": "terrain"} in steps
    env = dict(
        line.split("=", 1) for line in (job / "env.txt").read_text().splitlines() if "=" in line
    )
    assert env["THREEDGEO_DATA_DIR"] == str(data_dir)
    assert env["HOME"] == str(data_dir / "home") and (data_dir / "home").is_dir()
    assert env["LINZ_DATA_SERVICE_API_KEY"] == "lds-key-value"  # sources may need it
    assert "POSTGRES_PASSWORD" not in env and "THREEDGEO_API_TOKEN" not in env
    assert "UNRELATED_SETTING" not in env


def test_run_core_failure_is_redacted(
    data_dir: Path, fake_cli: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from eddie_3dgeo_tiles import tasks

    monkeypatch.setenv("THREEDGEO_FAKE_MODE", "fail")
    monkeypatch.setenv("LINZ_DATA_SERVICE_API_KEY", "lds-key-value")
    job, req = _job(data_dir)
    with pytest.raises(tasks.BuildFailedError) as exc:
        tasks.run_core(job, req)
    assert "lds-key-value" not in str(exc.value)
    assert "build failed" in str(exc.value) and "key=***" in str(exc.value)


def test_run_core_times_out(
    data_dir: Path, fake_cli: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from eddie_3dgeo_tiles import tasks

    monkeypatch.setenv("THREEDGEO_FAKE_MODE", "hang")
    job, req = _job(data_dir)
    with pytest.raises(tasks.BuildFailedError, match="timed out"):
        tasks.run_core(job, req, timeout=0.5)


def test_write_request_refuses_unknown_fields(data_dir: Path) -> None:
    from eddie_3dgeo_tiles import tasks

    with pytest.raises(ValueError, match="unknown"):
        tasks.write_request(data_dir / "j", {"aoi": AOI, "aoi_id": "x", "output": "/etc"})


# --- image ---------------------------------------------------------------------------


@pytest.mark.skipif(not Path("/opt/3dgeo-tiles").is_dir(), reason="only in the plugin image")
def test_image_has_system_ca_bundle() -> None:
    """DuckDB's httpfs (live Overture reads) only reads the system CA paths; the EDDIE
    runtime image ships none, so the plugin image installs ca-certificates (#21)."""
    assert Path("/etc/ssl/certs/ca-certificates.crt").is_file()


# --- restricted licences (ADR 0105) --------------------------------------------------

MARK = {
    "restricted": True,
    "licences": ["CC-BY-NC-4.0"],
    "reasons": ["non-commercial"],
    "sources": ["user.species_areas.trees"],
    "notice": "Non-commercial use only (CC-BY-NC-4.0).",
}


def test_submit_passes_accept_licences(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    body = {"aoi": AOI, "aoi_id": "test-aoi", "accept_licences": ["CC-BY-NC-4.0"]}
    assert flask_client.post("/3dgeo-tiles/jobs", json=body).status_code == 202
    ((_, (sent,)),) = fake_celery.sent
    assert sent["accept_licences"] == ["CC-BY-NC-4.0"]


def test_write_request_keeps_accept_licences(data_dir: Path) -> None:
    from eddie_3dgeo_tiles import tasks

    req = {"aoi": AOI, "aoi_id": "x", "accept_licences": ["CC-BY-NC-4.0"]}
    path = tasks.write_request(data_dir / "j", req)
    assert json.loads(path.read_text())["accept_licences"] == ["CC-BY-NC-4.0"]


def _wps(extra: str) -> str:
    from urllib.parse import quote

    return (
        "/wps?service=WPS&version=1.0.0&request=Execute&identifier=3dgeo_tiles.build"
        f"&DataInputs=aoi={quote(json.dumps(AOI))}@mimeType=application/geo%2Bjson;"
        f"aoi_id=test-aoi{extra}"
    )


def test_wps_execute_passes_accept_licences(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    url = _wps(";accept_licences=CC-BY-NC-4.0;accept_licences=CC-BY-SA-4.0")
    text = flask_client.get(url).get_data(as_text=True)
    assert "ExceptionReport" not in text, text
    ((_, (body,)),) = fake_celery.sent
    assert body["accept_licences"] == ["CC-BY-NC-4.0", "CC-BY-SA-4.0"]


def test_wps_execute_without_licences_sends_none(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    flask_client.get(_wps(""))
    ((_, (body,)),) = fake_celery.sent
    assert "accept_licences" not in body


def test_wps_execute_rejects_a_bad_licence_id(
    data_dir: Path, flask_client: Any, fake_celery: FakeCelery
) -> None:
    text = flask_client.get(_wps(";accept_licences=CC%20BY%3Bx")).get_data(as_text=True)
    assert "Exception" in text and not fake_celery.sent


def test_catalog_shows_the_output_licence(data_dir: Path) -> None:
    from eddie_3dgeo_tiles import catalog

    d = make_product(data_dir)
    m = json.loads((d / "manifest.json").read_text())
    (d / "manifest.json").write_text(json.dumps(m | {"output_licence": MARK}))
    (group,) = catalog.catalog()
    (item,) = group["members"]
    assert MARK["notice"] in item["description"]
    assert item["info"][0]["name"] == "Licence" and "CC-BY-NC-4.0" in item["info"][0]["content"]
    assert item["info"][1]["name"] == "Attribution"


def test_catalog_without_output_licence_is_unchanged(data_dir: Path) -> None:
    from eddie_3dgeo_tiles import catalog

    make_product(data_dir)
    (group,) = catalog.catalog()
    (item,) = group["members"]
    assert [i["name"] for i in item["info"]] == ["Attribution"]
    assert "licence only" not in item["description"].lower()


def test_public_result_keeps_output_licence() -> None:
    from eddie_3dgeo_tiles import products

    out = products.public_result(
        {"environment_id": PID, "product_dir": "/srv/x", "output_licence": MARK}
    )
    assert out["output_licence"] == MARK and "product_dir" not in out
