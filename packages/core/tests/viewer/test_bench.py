"""The frame-time bench (viewer/bench.js, ADR 0120): ?bench=1 times every viewpoint in the
browser it runs in, so the owner can check the 45 fps target outside WSL."""

from __future__ import annotations

import json

from conftest import BROWSER_ENV, CHROMIUM_ARGS, LOAD_TIMEOUT_MS


def test_bench_times_each_view(base_url: str) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(LOAD_TIMEOUT_MS)
        # two views keep it short under the software renderer
        page.goto(f"{base_url}/?bench=1&rounds=2&frames=24&limit=2", wait_until="domcontentloaded")
        page.wait_for_function("window.__bench && window.__bench.done", timeout=LOAD_TIMEOUT_MS)
        state = page.evaluate("window.__bench")
        views = page.evaluate("window.__test.viewpoints.slice(0, 2).map(v => v.id)")
        table = page.locator("#bench table").inner_text()
        browser.close()
    assert state["error"] is None
    assert state["warning"] is None  # a Kaiapoi product with the Kaiapoi viewpoints
    assert len(views) == 2
    rows = state["results"]
    assert len(rows) == 4
    first, second = [r["id"] for r in rows[:2]], [r["id"] for r in rows[2:]]
    assert first == views
    assert second == list(reversed(views))  # no view is always timed first
    assert all(r["median"] > 0 and r["p95"] >= r["median"] for r in rows)
    assert state["info"]["renderer"]
    assert "Mean" in table


def test_bench_warns_when_it_times_another_sites_views(base_url: str) -> None:
    """A site without viewpoints of its own gets the Kaiapoi ones, which look at empty
    ground there: the bench says so (docs agent, 1 January 2027)."""
    from playwright.sync_api import Route, sync_playwright

    def elsewhere(route: Route) -> None:
        doc = route.fetch().json()
        route.fulfill(json={**doc, "aoi_id": "somewhere-else"})

    with sync_playwright() as p:
        browser = p.chromium.launch(args=CHROMIUM_ARGS, env=BROWSER_ENV)
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(LOAD_TIMEOUT_MS)
        page.route("**/manifest.json", elsewhere)
        page.goto(f"{base_url}/?bench=1&rounds=1&frames=6&limit=1", wait_until="domcontentloaded")
        page.wait_for_function("window.__bench && window.__bench.done", timeout=LOAD_TIMEOUT_MS)
        state = page.evaluate("window.__bench")
        status = page.locator("#bench-status").inner_text()
        browser.close()
    assert state["error"] is None
    assert "somewhere-else" in state["warning"]
    assert state["info"]["warning"] == state["warning"]
    assert "Warning" in status
    json.dumps(state)  # the results stay copyable
