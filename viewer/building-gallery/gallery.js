// 3DGeo-Tiles building style gallery (ADR 0115). SPDX-License-Identifier: AGPL-3.0-or-later
//
// Reads gallery.json (scripts/catalogue/building_gallery.py) and shows one glTF per style
// pack: every look of every building class as its typical building, with a label and a
// 1.8 m figure.
//
// URL parameters (the page keeps them current, so a view can be shared):
//   pack=<pack id>       look=<class>/<look id>   zoom to the look
//   shadows=0|1          labels=0|1               test=1 (exposes window.__gallery)
//   panels=0             hide the side panels (for screenshots)
"use strict";

(async function () {
  const params = new URLSearchParams(window.location.search);
  const test = { ready: false, errors: [], state: null };
  if (params.get("test") === "1") window.__gallery = test;
  window.addEventListener("error", (e) => test.errors.push(String(e.message || e)));
  window.addEventListener("unhandledrejection", (e) => test.errors.push(String(e.reason)));
  const status = (msg) => { document.getElementById("status").textContent = msg; };
  if (params.get("panels") === "0") {
    for (const el of document.querySelectorAll(".panel")) el.style.display = "none";
  }

  const doc = await (await fetch("gallery.json")).json();
  test.doc = doc;
  document.getElementById("version").textContent = `${doc.version}`;
  document.getElementById("rendererNote").textContent = doc.renderer_note;

  const packIds = Object.keys(doc.packs).sort();
  const state = {
    pack: packIds.includes(params.get("pack")) ? params.get("pack") : packIds[0],
    look: params.get("look") || "",
    // row=<class> shows one class row; part=a/b shows the a-th of b equal runs of its looks
    row: params.get("row") || "",
    part: (params.get("part") || "1/1").split("/").map(Number),
    shadows: params.get("shadows") === "1",
    labels: params.get("labels") !== "0",
  };
  test.state = state;

  const viewer = new Cesium.Viewer("cesiumContainer", {
    baseLayer: false,
    baseLayerPicker: false,
    geocoder: false,
    timeline: false,
    animation: false,
    homeButton: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    fullscreenButton: false,
    infoBox: false,
    selectionIndicator: false,
    contextOptions: { webgl: { preserveDrawingBuffer: true } },
  });
  const scene = viewer.scene;
  scene.globe.baseColor = Cesium.Color.fromCssColorString("#8a8f86");
  scene.globe.showGroundAtmosphere = false;
  scene.globe.depthTestAgainstTerrain = true;
  scene.fog.enabled = false;
  viewer.shadowMap.softShadows = true;
  viewer.shadowMap.maximumDistance = 400;
  test.viewer = viewer;

  // The viewer's fixed sun: the March equinox at 11:00 local solar time (viewer/app.js).
  const SUN_DATE_UTC = Date.UTC(2026, 2, 20, 11, 0, 0);
  viewer.clock.shouldAnimate = false;
  viewer.clock.currentTime = Cesium.JulianDate.fromDate(
    new Date(SUN_DATE_UTC - (doc.anchor.lon / 15) * 3600 * 1000));

  const Cartesian3 = Cesium.Cartesian3;
  // Local frame: east, north, up (m) at the anchor; the ground falls away from its
  // tangent plane by (e^2 + n^2) / 2R, as the buildings were lowered by the generator.
  const frame = Cesium.Transforms.eastNorthUpToFixedFrame(
    Cartesian3.fromDegrees(doc.anchor.lon, doc.anchor.lat, 0));
  const inverse = Cesium.Matrix4.inverseTransformation(frame, new Cesium.Matrix4());
  const ground = (e, n) => -(e * e + n * n) / (2 * doc.earth_radius_m);
  const local = (e, n, u) => Cesium.Matrix4.multiplyByPoint(
    frame, new Cartesian3(e, n, ground(e, n) + u), new Cartesian3());

  // -- controls ------------------------------------------------------------------------
  const packSelect = document.getElementById("pack");
  for (const id of packIds) {
    const o = document.createElement("option");
    o.value = id;
    o.textContent = `${doc.packs[id].name} (${id})`;
    packSelect.append(o);
  }
  packSelect.value = state.pack;
  packSelect.addEventListener("change", () => { state.pack = packSelect.value; state.look = ""; state.row = ""; update("pack"); });
  const lookSelect = document.getElementById("look");
  lookSelect.addEventListener("change", () => { state.look = lookSelect.value; state.row = ""; showLook(1.2); writeUrl(); });
  const shadowBox = document.getElementById("shadows");
  shadowBox.checked = state.shadows;
  shadowBox.addEventListener("change", () => { state.shadows = shadowBox.checked; update("shadows"); });
  const labelBox = document.getElementById("labels");
  labelBox.checked = state.labels;
  labelBox.addEventListener("change", () => { state.labels = labelBox.checked; update("labels"); });

  function writeUrl() {
    const p = new URLSearchParams(window.location.search);
    p.set("pack", state.pack);
    if (state.look) p.set("look", state.look); else p.delete("look");
    if (state.shadows) p.set("shadows", "1"); else p.delete("shadows");
    if (state.labels) p.delete("labels"); else p.set("labels", "0");
    window.history.replaceState(null, "", `?${p.toString()}`);
  }

  function fillLooks() {
    const pack = doc.packs[state.pack];
    lookSelect.innerHTML = '<option value="">Overview (all classes)</option>';
    const groups = new Map();
    for (const key of Object.keys(pack.looks).sort((a, b) => order(a) - order(b))) {
      const look = pack.looks[key];
      if (!groups.has(look.key)) {
        const og = document.createElement("optgroup");
        og.label = doc.archetype_labels[look.key] || look.key;
        groups.set(look.key, og);
        lookSelect.append(og);
      }
      const o = document.createElement("option");
      o.value = key;
      o.textContent = `${look.label} (${Math.round(100 * look.weight)}%)`;
      groups.get(look.key).append(o);
    }
  }
  // looks in the order of their first slot (row by row, west to east)
  function order(key) {
    const slots = doc.packs[state.pack].slots;
    const i = slots.findIndex((s) => `${s.key}/${s.look}` === key);
    return i < 0 ? 1e9 : i;
  }

  // -- the scene -------------------------------------------------------------------------
  const models = new Map(); // "pack id/class" -> Promise<Cesium.Model>
  // The pack's models, one per class row: [{ key, model }].
  function model(id) {
    return Promise.all(Object.keys(doc.packs[id].glbs).map(
      async (key) => ({ key, model: await rowModel(id, key) })));
  }
  async function rowModel(pack, key) {
    const id = `${pack}/${key}`;
    if (!models.has(id)) {
      models.set(id, Cesium.Model.fromGltfAsync({
        url: doc.packs[pack].glbs[key],
        modelMatrix: frame,
        upAxis: Cesium.Axis.Y,
        forwardAxis: Cesium.Axis.X,
        incrementallyLoadTextures: false,
        shadows: Cesium.ShadowMode.ENABLED,
      }).then((m) => {
        m.show = false;
        scene.primitives.add(m);
        return new Promise((resolve) => {
          if (m.ready) resolve(m);
          else m.readyEvent.addEventListener(() => resolve(m));
        });
      }));
    }
    return models.get(id);
  }

  const SKIN = Cesium.Color.fromCssColorString("#e0a070");
  const SHIRT = Cesium.Color.fromCssColorString("#d0312d");
  const TROUSERS = Cesium.Color.fromCssColorString("#303845");
  function cylinder(e, n, u0, length, radius, color) {
    return new Cesium.GeometryInstance({
      geometry: new Cesium.CylinderGeometry({ length, topRadius: radius, bottomRadius: radius, slices: 12 }),
      modelMatrix: Cesium.Matrix4.multiplyByTranslation(
        frame, new Cartesian3(e, n, ground(e, n) + u0 + length / 2), new Cesium.Matrix4()),
      attributes: { color: Cesium.ColorGeometryInstanceAttribute.fromColor(color) },
    });
  }
  function sphere(e, n, u, r, color) {
    return new Cesium.GeometryInstance({
      geometry: new Cesium.EllipsoidGeometry({ radii: new Cartesian3(r, r * 0.9, r * 1.1) }),
      modelMatrix: Cesium.Matrix4.multiplyByTranslation(
        frame, new Cartesian3(e, n, ground(e, n) + u), new Cesium.Matrix4()),
      attributes: { color: Cesium.ColorGeometryInstanceAttribute.fromColor(color) },
    });
  }
  // A 1.8 m figure standing at (e, n): legs to 0.85 m, torso to 1.5 m, head to 1.8 m.
  function figure(e, n, out) {
    out.push(cylinder(e - 0.09, n, 0, 0.85, 0.075, TROUSERS));
    out.push(cylinder(e + 0.09, n, 0, 0.85, 0.075, TROUSERS));
    out.push(cylinder(e, n, 0.85, 0.62, 0.18, SHIRT));
    out.push(cylinder(e - 0.24, n, 0.82, 0.62, 0.05, SKIN));
    out.push(cylinder(e + 0.24, n, 0.82, 0.62, 0.05, SKIN));
    out.push(cylinder(e, n, 1.47, 0.07, 0.05, SKIN));
    out.push(sphere(e, n, 1.69, 0.1, SKIN));
  }

  const extras = new Map(); // pack id -> {labels, figures}
  function buildExtras(id) {
    if (extras.has(id)) return extras.get(id);
    const pack = doc.packs[id];
    const labels = scene.primitives.add(new Cesium.LabelCollection());
    const parts = new Map();
    const seen = new Set();
    for (const s of pack.slots) {
      // the figure stands at the front right corner of every building
      if (!parts.has(s.key)) parts.set(s.key, []);
      figure(s.e + s.width_m / 2 + 1.0, s.n - s.depth_m / 2 - 0.6, parts.get(s.key));
      const key = `${s.key}/${s.look}`;
      if (seen.has(key)) continue;
      seen.add(key);
      const look = pack.looks[key];
      labels.add({
        position: local(s.e - s.width_m / 2, s.n - s.depth_m / 2 - (s.front_m || 0) - 3.0, 0.2),
        text: `${look.label}\n${look.wall_label} · ${Math.round(100 * look.weight)}%`,
        font: "600 15px system-ui, sans-serif",
        fillColor: Cesium.Color.WHITE,
        showBackground: true,
        backgroundColor: new Cesium.Color(0.08, 0.1, 0.12, 0.75),
        horizontalOrigin: Cesium.HorizontalOrigin.LEFT,
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        scaleByDistance: new Cesium.NearFarScalar(40, 1.0, 600, 0.45),
        translucencyByDistance: new Cesium.NearFarScalar(120, 1.0, 200, 0.0),
      });
    }
    for (const l of pack.labels) {
      labels.add({
        position: local(l.e, l.n, 0.3),
        text: `${l.label} · ${l.count} look${l.count === 1 ? "" : "s"}`,
        font: "700 18px system-ui, sans-serif",
        fillColor: Cesium.Color.fromCssColorString("#ffd27a"),
        outlineColor: Cesium.Color.BLACK,
        outlineWidth: 3,
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        horizontalOrigin: Cesium.HorizontalOrigin.LEFT,
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        scaleByDistance: new Cesium.NearFarScalar(60, 1.0, 700, 0.55),
      });
    }
    // one primitive of figures per class row, shown with its row
    const figures = new Map();
    for (const [key, instances] of parts) {
      figures.set(key, scene.primitives.add(new Cesium.Primitive({
        geometryInstances: instances,
        appearance: new Cesium.PerInstanceColorAppearance({ translucent: false }),
        shadows: Cesium.ShadowMode.ENABLED,
        asynchronous: false,
      })));
    }
    const out = { labels, figures };
    extras.set(id, out);
    return out;
  }

  // -- camera --------------------------------------------------------------------------
  function lookFrom(eye, target, duration) {
    const dir = Cartesian3.subtract(target, eye, new Cartesian3());
    Cartesian3.normalize(dir, dir);
    const up = Cesium.Matrix4.multiplyByPointAsVector(frame, Cartesian3.UNIT_Z, new Cartesian3());
    const right = Cartesian3.cross(dir, up, new Cartesian3());
    Cartesian3.normalize(right, right);
    const camUp = Cartesian3.cross(right, dir, new Cartesian3());
    const opts = { destination: eye, orientation: { direction: dir, up: camUp } };
    if (duration) viewer.camera.flyTo({ ...opts, duration });
    else viewer.camera.setView(opts);
  }
  function fov() {
    const f = viewer.camera.frustum;
    const aspect = scene.canvas.clientWidth / Math.max(1, scene.canvas.clientHeight);
    const fovy = f.fovy !== undefined ? f.fovy : f.fov;
    return { fovx: 2 * Math.atan(Math.tan(fovy / 2) * aspect), fovy };
  }
  // Frame the box [e0, e1] x [n0, n1], h high, from the south at `pitchDeg`.
  function frameBox(e0, n0, e1, n1, h, pitchDeg, duration) {
    const { fovx, fovy } = fov();
    const pitch = Cesium.Math.toRadians(pitchDeg);
    const w = e1 - e0;
    const d = n1 - n0;
    const tall = d * Math.sin(pitch) + h * Math.cos(pitch);
    const dist = 1.15 * Math.max((w / 2) / Math.tan(fovx / 2), (tall / 2) / Math.tan(fovy / 2))
      + (d / 2) * Math.cos(pitch);
    const target = [(e0 + e1) / 2, (n0 + n1) / 2, h * 0.4];
    const eye = [target[0], target[1] - dist * Math.cos(pitch), target[2] + dist * Math.sin(pitch)];
    lookFrom(local(...eye), local(...target), duration);
  }

  // With a look chosen, only its class row is drawn, so nothing stands in front of it.
  function showRows() {
    const key = state.look ? state.look.split("/")[0] : state.row;
    for (const row of shown) row.model.show = !key || row.key === key;
    for (const [id, x] of extras) {
      x.labels.show = id === state.pack && state.labels && !key;
      for (const [k, f] of x.figures) f.show = id === state.pack && (!key || k === key);
    }
  }
  function showLook(duration) {
    const pack = doc.packs[state.pack];
    let slots = pack.slots.filter((s) => `${s.key}/${s.look}` === state.look);
    if (!slots.length) state.look = "";
    if (!slots.length && state.row) {
      const row = pack.slots.filter((s) => s.key === state.row);
      const ids = [...new Set(row.map((s) => s.look))];
      const [a, b] = state.part;
      const per = Math.ceil(ids.length / (b || 1));
      const keep = new Set(ids.slice((a - 1) * per, a * per));
      slots = row.filter((s) => keep.has(s.look));
      if (!slots.length) state.row = "";
    }
    showRows();
    if (!slots.length) {
      const [e0, n0, e1, n1] = pack.extent;
      frameBox(e0, n0, e1, n1, 10, 32, duration);
      details(null);
      return;
    }
    const e0 = Math.min(...slots.map((s) => s.e - s.width_m / 2)) - 2;
    let e1 = Math.max(...slots.map((s) => s.e + s.width_m / 2)) + doc.figure_space_m;
    // a row view never zooms closer than about 100 m across, so strips keep one scale
    if (!state.look && e1 - e0 < 100) e1 = e0 + 100;
    const n0 = Math.min(...slots.map((s) => s.n - s.depth_m / 2 - (s.front_m || 0))) - 3;
    const n1 = Math.max(...slots.map((s) => s.n + s.depth_m / 2));
    const h = Math.max(...slots.map((s) => s.height_m));
    frameBox(e0, n0, e1, n1, h, state.look ? 10 : 14, duration);
    details(state.look ? pack.looks[state.look] : null);
  }

  // For the screenshot script: show a class row (or the a-th of b runs of its looks).
  test.view = (row, a, b) => {
    state.look = ""; state.row = row; state.part = [a || 1, b || 1];
    showLook(0);
  };

  // -- the side panel --------------------------------------------------------------------
  const esc = (v) => String(v == null ? "" : v).replace(/[&<>"]/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const REPO = "https://github.com/MatthewDWilson/3DGeo-Tiles/blob/main/";
  const link = (url, text) =>
    url && /^https?:\/\//i.test(url)
      ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(text || url)}</a>`
      : esc(text || url || "");
  const pct = (v) => `${Math.round(100 * v)}%`;
  const sw = (col) => `<span class="swatch" style="background:${esc(col)}"></span>`;
  const palette = (pal) => (pal || []).map((c) => `${sw(c.colour)}${esc(c.colour)} ${pct(c.weight)}`).join("<br>") || "—";

  function details(look) {
    const el = document.getElementById("details");
    const pack = doc.packs[state.pack];
    if (!look) {
      el.innerHTML = `<h3>${esc(pack.name)}</h3><p>${esc(pack.description || "")}</p>` +
        `<p class="hint">${Object.keys(pack.looks).length} looks in ${pack.labels.length} classes. Choose a look in the list, or click a building.</p>`;
      return;
    }
    const w = look.windows;
    const t = look.typical;
    const c = look.catalogue || {};
    const roofs = Object.entries(look.roof_materials).sort((a, b) => b[1].share - a[1].share)
      .map(([, m]) => `${esc(m.label)} ${pct(m.share)}`).join("<br>");
    const rows = [
      ["class", esc(doc.archetype_labels[look.key] || look.key)],
      ["share of class", pct(look.weight)],
      ["era", esc(look.eras || "—")],
      ["wall", esc(look.wall_label)],
      ["wall colours", palette(look.wall_palette)],
      ["trim", `${sw(look.trim)}${esc(look.trim)}`],
      ["windows", `${esc(w.shape)}, ${pct(w.width)} of a ${w.bay_m} m bay, ${pct(w.height)} of a ${w.storey_m} m storey` +
        `${w.shutters ? `, shutters on ${pct(w.shutters)}` : ""}`],
      ["roof", roofs],
      ["roof colours<br>(where not observed)", palette(look.roof_palette)],
      ["eaves", look.eaves_m == null ? "—" : `${look.eaves_m} m`],
      ["door colours", palette(look.door_palette)],
      ["balconies", look.balcony ? `${pct(look.balcony.share)}${look.balcony.kind ? ` (${esc(look.balcony.kind)})` : ""}` : "—"],
      ["at the door", look.porch ? `${esc(look.porch.kind)}${look.door_kind ? `, ${esc(look.door_kind)} door` : ""}` : (look.door_kind ? `${esc(look.door_kind)} door` : "—")],
      ["shown as", `${t.storeys} storey${t.storeys === 1 ? "" : "s"}, ${t.width_m} × ${t.depth_m} m, ${esc(t.roof_form.replace("_", "-"))} roof${t.pitch_deg ? ` at ${t.pitch_deg}°` : ""}${t.plan && t.plan !== "rect" ? `, ${esc(t.plan)}-shaped plan` : ""}`],
      ["evidence", esc(c.evidence || "—")],
      ["survey", c.survey ? link(REPO + c.survey, c.survey.split("/").pop()) : "—"],
      ["status", esc(c.status || "—")],
    ];
    el.innerHTML = `<h3>${esc(look.label)}</h3>` +
      (c.description ? `<p>${esc(c.description)}</p>` : "") +
      (look.note ? `<p class="hint">${esc(look.note)}</p>` : "") +
      `<table class="kv">${rows.map(([k, v]) => `<tr><td>${k}</td><td>${v}</td></tr>`).join("")}</table>`;
  }

  function evidence() {
    const pack = doc.packs[state.pack];
    const ev = pack.evidence || {};
    document.getElementById("packEvidence").innerHTML =
      `<p><b>${esc(pack.name)}</b> ${esc(pack.version)} · confidence ${esc(ev.confidence || "—")}<br>` +
      `survey: ${ev.survey ? link(REPO + ev.survey, ev.survey.split("/").pop()) : "—"}<br>` +
      `licence: ${esc(pack.licence || "—")}</p>` +
      (ev.note ? `<p class="hint">${esc(ev.note)}</p>` : "");
  }

  // -- picking: the slot whose footprint holds the clicked ground point ------------------
  viewer.screenSpaceEventHandler.setInputAction((ev) => {
    if (!scene.pickPositionSupported) return;
    const world = scene.pickPosition(ev.position);
    if (!Cesium.defined(world)) return;
    const p = Cesium.Matrix4.multiplyByPoint(inverse, world, new Cartesian3());
    const pack = doc.packs[state.pack];
    let best = null;
    let bestD = 4.0; // metres of slack around a footprint
    for (const s of pack.slots) {
      const de = Math.max(0, Math.abs(p.x - s.e) - s.width_m / 2);
      const dn = Math.max(0, Math.abs(p.y - s.n) - s.depth_m / 2);
      const d = Math.hypot(de, dn);
      if (d < bestD) { bestD = d; best = s; }
    }
    if (!best) return;
    state.look = `${best.key}/${best.look}`;
    lookSelect.value = state.look;
    details(pack.looks[state.look]);
    writeUrl();
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);

  // -- state changes --------------------------------------------------------------------
  let shown = [];
  async function update(key) {
    test.ready = false;
    status("Loading…");
    const m = await model(state.pack);
    for (const row of shown) row.model.show = false;
    shown = m;
    buildExtras(state.pack);
    showRows();
    viewer.shadows = state.shadows;
    if (key === "pack" || key === "init") {
      fillLooks();
      if (state.look && !doc.packs[state.pack].looks[state.look]) state.look = "";
      lookSelect.value = state.look;
      evidence();
      showLook(key === "init" ? 0 : 1.0);
    }
    writeUrl();
    const pack = doc.packs[state.pack];
    status(`${Object.keys(pack.looks).length} looks · ${pack.slots.length} buildings · ${(pack.bytes / 1e6).toFixed(1)} MB`);
    let frames = 0;
    const done = scene.postRender.addEventListener(() => {
      frames += 1;
      if (frames >= 10) { done(); test.ready = true; }
    });
  }

  await update("init");
})().catch((e) => {
  const el = document.getElementById("status");
  if (el) el.textContent = `Error: ${e}`;
  if (window.__gallery) window.__gallery.errors.push(String(e));
  throw e;
});
