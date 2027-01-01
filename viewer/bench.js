// 3DGeo-Tiles viewer: frame-time bench (ADR 0120). SPDX-License-Identifier: AGPL-3.0-or-later
//
// Open the viewer with ?bench=1 in an ordinary browser to time this product on this
// machine. For each viewpoint it waits until the tiles have loaded, renders `frames`
// frames back to back (each one waited for on the graphics card by reading back one
// pixel), drops the first third, and reports the median and 95th percentile in ms. Then it
// shows a table and the results as JSON to copy.
//
// URL parameters (with bench=1):
//   views=<id,id,...>  viewpoints to time (default: all of the product's)
//   limit=<n>          only the first n of them
//   rounds=<n>         rounds over the views, in turn (default 2)
//   frames=<n>         frames timed per view and round (default 90)
//
// The times include the whole frame (terrain, buildings, plants). Keep the window the same
// size between products, and close other tabs: both change the result.
"use strict";

(function () {
  const params = new URLSearchParams(window.location.search);
  if (params.get("bench") !== "1") return;
  const rounds = Math.max(1, Number(params.get("rounds")) || 2);
  const frames = Math.max(12, Number(params.get("frames")) || 90);
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const state = { done: false, results: [], error: null, warning: null };
  window.__bench = state;

  function panel() {
    const el = document.createElement("section");
    el.id = "bench";
    el.innerHTML = '<h2>Frame times</h2><p class="hint" id="bench-status">Waiting…</p>';
    const aside = document.querySelector("aside") || document.body;
    aside.prepend(el);
    return el;
  }

  function renderer(gl) {
    const ext = gl.getExtension("WEBGL_debug_renderer_info");
    return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
  }

  async function timeView(scene, gl) {
    const px = new Uint8Array(4);
    const times = [];
    for (let i = 0; i < frames; i++) {
      const t0 = performance.now();
      scene.render();
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);  // waits for the card
      times.push(performance.now() - t0);
      if (i % 30 === 29) await sleep(20);  // let the page breathe
    }
    const kept = times.slice(Math.floor(frames / 3)).sort((a, b) => a - b);
    const at = (q) => kept[Math.min(kept.length - 1, Math.floor(q * kept.length))];
    return { median: +at(0.5).toFixed(1), p95: +at(0.95).toFixed(1) };
  }

  function show(el, info, rows) {
    const byView = {};
    for (const r of rows) (byView[r.id] = byView[r.id] || []).push(r.median);
    const table = document.createElement("table");
    const head = table.insertRow();
    for (const h of ["View", "Median ms", "fps"]) head.insertCell().textContent = h;
    const means = [];
    for (const [id, ms] of Object.entries(byView)) {
      const m = ms.reduce((a, b) => a + b, 0) / ms.length;
      means.push(m);
      const tr = table.insertRow();
      tr.insertCell().textContent = id;
      tr.insertCell().textContent = m.toFixed(1);
      tr.insertCell().textContent = (1000 / m).toFixed(0);
    }
    const all = means.reduce((a, b) => a + b, 0) / Math.max(1, means.length);
    const tr = table.insertRow();
    tr.insertCell().textContent = "Mean";
    tr.insertCell().textContent = all.toFixed(1);
    tr.insertCell().textContent = (1000 / all).toFixed(0);
    const pre = document.createElement("pre");
    pre.id = "bench-json";
    pre.textContent = JSON.stringify({ ...info, rounds, frames, results: rows }, null, 1);
    const copy = document.createElement("button");
    copy.textContent = "Copy results";
    copy.addEventListener("click", () => navigator.clipboard.writeText(pre.textContent));
    el.append(table, copy, pre);
  }

  async function run() {
    const el = panel();
    const status = (msg) => { document.getElementById("bench-status").textContent = msg; };
    const t = window.__test;
    while (!t || !t.ready) await sleep(200);
    const scene = t.viewer.scene;
    const gl = scene.context._gl;
    const wanted = (params.get("views") || "").split(",").filter(Boolean);
    const known = t.viewpoints.map((v) => v.id);
    const unknown = wanted.filter((id) => !known.includes(id));
    if (unknown.length) throw new Error(`no such viewpoints: ${unknown.join(", ")}`);
    const limit = Number(params.get("limit")) || Infinity;
    const views = (wanted.length ? wanted : known).slice(0, limit);
    if (!views.length) throw new Error("the product has no viewpoints to time");
    // A site without viewpoints of its own gets the Kaiapoi ones; on another site they
    // look at empty ground, and their frame times mean nothing.
    const warning = t.viewpointsFallback
      ? `This product (${t.aoiId || "unknown site"}) has no viewpoints of its own, so ` +
        "the Kaiapoi ones are timed, and the times mean nothing. Add " +
        "viewer/viewpoints/<aoi_id>.json first."
      : null;
    state.warning = warning;
    const info = {
      warning,
      renderer: renderer(gl),
      canvas: [scene.canvas.width, scene.canvas.height],
      pixelRatio: window.devicePixelRatio,
      userAgent: navigator.userAgent,
    };
    for (let r = 0; r < rounds; r++) {
      // every other round in reverse, so no view is always timed first
      const order = r % 2 ? [...views].reverse() : views;
      for (const id of order) {
        status(`Round ${r + 1} of ${rounds}: ${id} (loading)`);
        t.setView(id);
        const loaded = await t.waitForTiles(600000);
        await sleep(800);
        status(`Round ${r + 1} of ${rounds}: ${id} (timing)`);
        state.results.push({ round: r + 1, id, loaded, ...(await timeView(scene, gl)) });
      }
    }
    status(
      `Done on ${info.renderer}, ${info.canvas.join(" × ")} px.` +
        (warning ? ` Warning: ${warning}` : ""),
    );
    show(el, info, state.results);
    state.info = info;
  }

  run()
    .catch((e) => { state.error = String(e); console.error(`bench: ${e}`); })
    .finally(() => { state.done = true; });
})();
