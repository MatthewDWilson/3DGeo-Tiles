// 3DGeo-Tiles viewer (plan §5.9). SPDX-License-Identifier: AGPL-3.0-or-later
//
// URL parameters:
//   tileset=<url>  root tileset.json (default: tiles/tileset.json, as served by `3dgeo-tiles serve`)
//   view=<id>      start at a viewpoint from viewpoints.json
//   test=1         expose window.__test for Playwright (plan §5.9)
//   time=<ISO 8601> sun time for lighting (default: a fixed time, see SUN_*)
//   season=...     seasons time slider, when the product has one (see season.js)
//   bench=1        time each viewpoint in this browser (see bench.js; ADR 0120)
"use strict";

(function () {
  const params = new URLSearchParams(window.location.search);
  // bench=1 (bench.js) drives the same hook
  const TEST = params.get("test") === "1" || params.get("bench") === "1";
  const tilesetUrl = params.get("tileset") || "tiles/tileset.json";
  // maximumScreenSpaceError, tuned in M9 from screenshots (docs/decisions/0019).
  const SSE = 16;
  const baseUrl = new URL(tilesetUrl, window.location.href);
  // Lit layers (buildings, roads, trees) are shaded by the sun at the clock time.
  // Cesium's clock defaults to the wall clock, so the model looked darker at dawn
  // and black at night, and screenshots depended on when they were taken. The sun
  // is fixed instead: the March equinox at 11:00 local solar time, at the tileset's
  // longitude, so it stands high in either hemisphere.
  const SUN_DATE_UTC = Date.UTC(2026, 2, 20, 11, 0, 0);

  // Layer (external tileset) -> feature_type values it contains (plan §5.5).
  const LAYER_TYPES = {
    terrain: ["terrain"],
    buildings: ["building"],
    transport: ["road"],
    water: ["water"],
    vegetation: ["tree", "canopy"],
    barriers: ["barrier"],
    furniture: ["furniture"],
    groundcover: ["groundcover"],
  };

  const test = {
    ready: false,
    errors: [],
    tilesLoaded: false,
    viewpoints: [],
  };
  if (TEST) window.__test = test;
  window.addEventListener("error", (e) => test.errors.push(String(e.message || e)));
  window.addEventListener("unhandledrejection", (e) => test.errors.push(String(e.reason)));

  const status = (msg) => { document.getElementById("status").textContent = msg; };

  const viewer = new Cesium.Viewer("cesiumContainer", {
    baseLayer: Cesium.ImageryLayer.fromProviderAsync(
      Cesium.TileMapServiceImageryProvider.fromUrl(
        Cesium.buildModuleUrl("Assets/Textures/NaturalEarthII"))),
    baseLayerPicker: false,
    geocoder: false,
    timeline: false,
    animation: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    fullscreenButton: false,
    infoBox: false,
    selectionIndicator: false,
    contextOptions: { webgl: { preserveDrawingBuffer: true } },
  });
  const scene = viewer.scene;
  scene.globe.depthTestAgainstTerrain = false;
  test.viewer = viewer;

  let tileset = null;

  function setSunTime(ts) {
    let ms = Date.parse(params.get("time") || "");
    if (Number.isNaN(ms)) {
      const lon = Cesium.Math.toDegrees(
        Cesium.Cartographic.fromCartesian(ts.boundingSphere.center).longitude);
      ms = SUN_DATE_UTC - (lon / 15) * 3600 * 1000;
    }
    viewer.clock.shouldAnimate = false;
    viewer.clock.currentTime = Cesium.JulianDate.fromDate(new Date(ms));
    test.sunTime = new Date(ms).toISOString();
  }
  const hidden = new Set();

  function applyLayerStyle() {
    if (!tileset) return;
    const types = [...hidden].flatMap((l) => LAYER_TYPES[l] || []);
    tileset.style = types.length
      ? new Cesium.Cesium3DTileStyle({
          show: types.map((t) => `\${feature_type} !== '${t}'`).join(" && "),
        })
      : undefined;
  }

  function buildLayerToggles(rootJson) {
    const box = document.getElementById("layers");
    const layers = (rootJson.root.children || [])
      .map((c) => (c.extras && c.extras.layer) || c.content.uri);
    for (const name of layers) {
      const label = document.createElement("label");
      const cb = document.createElement("input");
      cb.type = "checkbox";
      cb.checked = true;
      cb.dataset.layer = name;
      cb.addEventListener("change", () => {
        if (cb.checked) hidden.delete(name); else hidden.add(name);
        applyLayerStyle();
      });
      label.append(cb, " " + name);
      box.append(label);
    }
  }

  async function loadAttribution() {
    const el = document.getElementById("attribution");
    try {
      const res = await fetch(new URL("attribution.json", baseUrl));
      const doc = await res.json();
      if (doc.output_licence) {
        // ADR 0105: a restricted licence the builder accepted binds this product
        const w = document.createElement("p");
        w.className = "output-licence";
        w.textContent = `Output licence: ${doc.output_licence.notice}`;
        el.append(w);
      }
      for (const s of doc.sources || []) {
        const p = document.createElement("p");
        p.textContent = `${s.title || s.source_id}: ${s.attribution} (${s.licence})`;
        el.append(p);
      }
    } catch (e) {
      el.textContent = "No attribution.json found next to the tileset.";
    }
    const p = document.createElement("p");
    p.textContent = "Base map: Natural Earth II (public domain), bundled with CesiumJS.";
    el.append(p);
  }

  function setView(vp, duration) {
    const dest = Cesium.Cartesian3.fromDegrees(vp.lon, vp.lat, vp.height);
    const orientation = {
      heading: Cesium.Math.toRadians(vp.heading || 0),
      pitch: Cesium.Math.toRadians(vp.pitch === undefined ? -45 : vp.pitch),
      roll: 0,
    };
    test.tilesLoaded = false;
    if (duration) viewer.camera.flyTo({ destination: dest, orientation, duration });
    else viewer.camera.setView({ destination: dest, orientation });
  }

  async function loadViewpoints() {
    const sel = document.getElementById("viewpoints");
    try {
      // Per-AOI viewpoints (viewpoints/<aoi_id>.json, from the product manifest), else
      // the POC's viewpoints.json (ADR 0028).
      let doc = null;
      try {
        const m = await (await fetch(new URL("manifest.json", baseUrl))).json();
        test.aoiId = m.aoi_id;
        const index = await (await fetch("viewpoints/index.json")).json();
        if ((index.aois || []).includes(m.aoi_id)) {
          doc = await (await fetch(`viewpoints/${m.aoi_id}.json`)).json();
        }
      } catch (e) {
        /* fall back below */
      }
      // The bench warns when it times these fallback views on another site (docs, 1 Jan).
      // viewpoints.json is the POC's: a fallback only off Kaiapoi.
      test.viewpointsFallback = !doc && !String(test.aoiId || "").startsWith("kaiapoi");
      if (!doc) doc = await (await fetch("viewpoints.json")).json();
      test.viewpoints = doc.viewpoints || [];
      for (const vp of test.viewpoints) {
        const o = document.createElement("option");
        o.value = vp.id;
        o.textContent = `${vp.name} (${vp.type})`;
        sel.append(o);
      }
    } catch (e) {
      /* viewpoints are optional */
    }
    sel.addEventListener("change", () => {
      const vp = test.viewpoints.find((v) => v.id === sel.value);
      if (vp) setView(vp, 1.5);
      else if (tileset) viewer.zoomTo(tileset);
    });
  }

  // Picking: highlight + property panel (all ids via getPropertyIds()).
  let picked = null;
  function featureProperties(f) {
    const out = {};
    for (const id of f.getPropertyIds()) out[id] = f.getProperty(id);
    return out;
  }
  function showPick(f) {
    if (picked) { try { picked.color = Cesium.Color.WHITE; } catch (e) { /* unloaded */ } }
    picked = null;
    const el = document.getElementById("pick");
    if (!(f instanceof Cesium.Cesium3DTileFeature)) {
      el.innerHTML = '<p class="hint">Click a feature to see its properties.</p>';
      return;
    }
    picked = f;
    f.color = Cesium.Color.YELLOW;
    const table = document.createElement("table");
    for (const [k, v] of Object.entries(featureProperties(f))) {
      const tr = table.insertRow();
      tr.insertCell().textContent = k;
      tr.insertCell().textContent = typeof v === "number" ? +v.toFixed(3) : String(v);
    }
    el.replaceChildren(table);
  }
  new Cesium.ScreenSpaceEventHandler(scene.canvas).setInputAction((ev) => {
    showPick(scene.pick(ev.position));
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);

  // ---- test hook (plan §5.9) ----
  const toWindow = (Cesium.SceneTransforms.worldToWindowCoordinates
    || Cesium.SceneTransforms.wgs84ToWindowCoordinates).bind(Cesium.SceneTransforms);

  function nextFrame() {
    return new Promise((resolve) => {
      const remove = scene.postRender.addEventListener(() => { remove(); resolve(); });
      scene.requestRender();
    });
  }

  // Right after a camera jump Cesium defers tile requests while the camera "moves"
  // (cullRequestsWhileMoving), so tilesLoaded can read true before anything was
  // requested. Require it to hold for STABLE_FRAMES consecutive frames.
  const STABLE_FRAMES = 20;
  test.waitForTiles = async function (timeoutMs) {
    const t0 = performance.now();
    let stable = 0;
    while (performance.now() - t0 < (timeoutMs || 300000)) {
      await nextFrame();
      stable = tileset && tileset.tilesLoaded ? stable + 1 : 0;
      if (stable >= STABLE_FRAMES) { test.tilesLoaded = true; return true; }
    }
    return false;
  };

  test.setView = function (vp) {
    const v = typeof vp === "string" ? test.viewpoints.find((x) => x.id === vp) : vp;
    const sel = document.getElementById("viewpoints");
    sel.value = test.viewpoints.some((x) => x.id === v.id) ? v.id : "";
    setView(v, 0);
  };

  // Aim the camera at a point (lon, lat, ellipsoidal h), from `range` metres away.
  test.lookAt = function (lon, lat, h, range, pitchDeg) {
    const target = Cesium.Cartesian3.fromDegrees(lon, lat, h);
    viewer.camera.lookAt(target, new Cesium.HeadingPitchRange(
      0, Cesium.Math.toRadians(pitchDeg === undefined ? -60 : pitchDeg), range || 150));
    viewer.camera.lookAtTransform(Cesium.Matrix4.IDENTITY);
    test.tilesLoaded = false;
  };

  // Project (lon, lat, h) to window coordinates and pick there.
  test.pick = async function (lon, lat, h) {
    await nextFrame();
    const world = Cesium.Cartesian3.fromDegrees(lon, lat, h);
    const win = toWindow(scene, world);
    if (!win) return { error: "point not on screen" };
    const f = scene.pick(win);
    const result = { window: [win.x, win.y], properties: null, pickedHeight: null };
    if (f instanceof Cesium.Cesium3DTileFeature) result.properties = featureProperties(f);
    if (scene.pickPositionSupported) {
      const pos = scene.pickPosition(win);
      if (pos) {
        const c = Cesium.Cartographic.fromCartesian(pos);
        result.pickedHeight = c.height;
      }
    }
    return result;
  };

  async function main() {
    await loadViewpoints();
    loadAttribution();
    let rootJson;
    try {
      rootJson = await (await fetch(baseUrl)).json();
      buildLayerToggles(rootJson);
      tileset = await Cesium.Cesium3DTileset.fromUrl(baseUrl.href);
    } catch (e) {
      status(`Failed to load ${baseUrl.href}: ${e}`);
      test.errors.push(`tileset load failed: ${e}`);
      return;
    }
    // ?sse=<n> overrides maximumScreenSpaceError (M9 tuning; the default is SSE).
    const sse = Number(params.get("sse"));
    tileset.maximumScreenSpaceError = sse > 0 ? sse : SSE;
    test.tileset = tileset;
    setSunTime(tileset);
    scene.primitives.add(tileset);
    tileset.tileFailed.addEventListener((err) => {
      test.errors.push(`tile failed: ${err.url}: ${err.message}`);
    });
    tileset.allTilesLoaded.addEventListener(() => {
      test.tilesLoaded = true;
      status("All visible tiles loaded.");
    });
    const start = test.viewpoints.find((v) => v.id === params.get("view"));
    if (start) {
      setView(start, 0);
      document.getElementById("viewpoints").value = start.id;
    } else {
      await viewer.zoomTo(tileset);
    }
    await attachSeason(rootJson);
    status("Loading tiles…");
    test.ready = true;
  }

  // ADR 0092: a time_slider product carries extras.phenology in its vegetation layer.
  async function attachSeason(rootJson) {
    const veg = (rootJson.root.children || []).find(
      (c) => c.extras && c.extras.layer === "vegetation" && c.content);
    if (!window.ThreeDGeoSeason) return;
    let table = null;
    if (veg) {
      try {
        const doc = await (await fetch(new URL(veg.content.uri, baseUrl))).json();
        table = doc.extras && doc.extras.phenology;
      } catch (e) {
        test.errors.push(`season: ${e}`);
        return;
      }
    }
    if (table) window.ThreeDGeoSeason.attach(viewer, tileset, table, params, test);
    else window.ThreeDGeoSeason.unavailable(test);
  }
  main();
})();
