// 3DGeo-Tiles tree library gallery (hub #47). SPDX-License-Identifier: AGPL-3.0-or-later
//
// Reads gallery.json (scripts/catalogue/library_gallery.py) and shows one instanced glTF
// per view (grouping x season x level of detail), with a label, a 1.8 m figure and a
// height pole beside every model.
//
// URL parameters (the page keeps them current, so a view can be shared):
//   group=region|family  season=leaf_on|leaf_off|autumn  lod=near|mid
//   model=<name>         zoom to the model (its first place in the grouping)
//   solo=1               only the selected model (its place, pole, figure and label)
//   shadows=0|1          labels=0|1          test=1 (exposes window.__gallery)
"use strict";

(async function () {
  const params = new URLSearchParams(window.location.search);
  const test = { ready: false, errors: [], state: null, slot: null };
  if (params.get("test") === "1") window.__gallery = test;
  window.addEventListener("error", (e) => test.errors.push(String(e.message || e)));
  window.addEventListener("unhandledrejection", (e) => test.errors.push(String(e.reason)));
  const status = (msg) => { document.getElementById("status").textContent = msg; };

  const doc = await (await fetch("gallery.json")).json();
  test.doc = doc;
  document.getElementById("version").textContent = `${doc.version}`;
  document.getElementById("regionRule").textContent = doc.region_rule;
  document.getElementById("heightRule").textContent = doc.height_rule;

  const LABELS = { leaf_on: "leaf-on", leaf_off: "leaf-off", autumn: "autumn", near: "near model",
                   mid: "mid-range twin" };
  const pick = (k, allowed, d) => (allowed.includes(params.get(k)) ? params.get(k) : d);
  const state = {
    group: pick("group", Object.keys(doc.groupings), doc.default_grouping),
    season: pick("season", doc.seasons, "leaf_on"),
    lod: pick("lod", doc.lods, "near"),
    model: params.get("model") || "",
    shadows: params.get("shadows") === "1",
    labels: params.get("labels") !== "0",
    solo: params.get("solo") === "1",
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
  scene.globe.baseColor = Cesium.Color.fromCssColorString("#7f8b6c");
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
  // tangent plane by (e^2 + n^2) / 2R, as the models were lowered by the generator.
  const frame = Cesium.Transforms.eastNorthUpToFixedFrame(
    Cesium.Cartesian3.fromDegrees(doc.anchor.lon, doc.anchor.lat, 0));
  const ground = (e, n) => -(e * e + n * n) / (2 * doc.earth_radius_m);
  const local = (e, n, u) => Cesium.Matrix4.multiplyByPoint(
    frame, new Cartesian3(e, n, ground(e, n) + u), new Cartesian3());

  // -- controls ------------------------------------------------------------------------
  function segmented(id, values, label, key) {
    const box = document.getElementById(id);
    box.innerHTML = "";
    for (const v of values) {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = label(v);
      b.dataset.value = v;
      b.setAttribute("aria-pressed", String(state[key] === v));
      b.addEventListener("click", () => {
        state[key] = v;
        for (const o of box.children) o.setAttribute("aria-pressed", String(o === b));
        update(key);
      });
      box.append(b);
    }
  }
  segmented("grouping", Object.keys(doc.groupings), (g) => doc.groupings[g].label, "group");
  segmented("season", doc.seasons, (s) => LABELS[s] || s, "season");
  segmented("lod", doc.lods, (s) => LABELS[s] || s, "lod");
  const shadowBox = document.getElementById("shadows");
  shadowBox.checked = state.shadows;
  shadowBox.addEventListener("change", () => { state.shadows = shadowBox.checked; update("shadows"); });
  const labelBox = document.getElementById("labels");
  labelBox.checked = state.labels;
  labelBox.addEventListener("change", () => { state.labels = labelBox.checked; update("labels"); });
  const soloBox = document.getElementById("solo");
  soloBox.checked = state.solo;
  soloBox.addEventListener("change", () => { state.solo = soloBox.checked; update("solo"); });
  const select = document.getElementById("model");
  select.addEventListener("change", () => {
    state.model = select.value ? doc.groupings[state.group].slots[Number(select.value)].model : "";
    showSlot(select.value === "" ? null : Number(select.value), 1.2);
    writeUrl();
  });

  function writeUrl() {
    const p = new URLSearchParams(window.location.search);
    p.set("group", state.group);
    p.set("season", state.season);
    p.set("lod", state.lod);
    if (state.model) p.set("model", state.model); else p.delete("model");
    for (const k of ["shadows", "solo"]) { if (state[k]) p.set(k, "1"); else p.delete(k); }
    if (state.labels) p.delete("labels"); else p.set("labels", "0");
    window.history.replaceState(null, "", `?${p.toString()}`);
  }

  function fillSelect() {
    const g = doc.groupings[state.group];
    select.innerHTML = '<option value="">Overview (all models)</option>';
    const groups = new Map();
    g.slots.forEach((s, i) => {
      if (!groups.has(s.group)) {
        const og = document.createElement("optgroup");
        og.label = s.group;
        groups.set(s.group, og);
        select.append(og);
      }
      const m = doc.models[s.model];
      const o = document.createElement("option");
      o.value = String(i);
      o.textContent = `${m.genus || "—"} · ${m.name} (${m.height_m} m)`;
      groups.get(s.group).append(o);
    });
  }

  // -- the scene: models, labels, figures and poles -------------------------------------
  const models = new Map(); // variant key -> Promise<Cesium.Model>
  async function variant(key) {
    if (!models.has(key)) {
      models.set(key, Cesium.Model.fromGltfAsync({
        url: doc.variants[key],
        modelMatrix: frame,
        // as 3D Tiles content: glTF y-up to z-up only (the products' frame)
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
    return models.get(key);
  }

  const extras = new Map(); // grouping -> {labels, primitive}
  const RED = Cesium.Color.fromCssColorString("#d0312d");
  const WHITE = Cesium.Color.fromCssColorString("#f2f2f2");
  const BLACK = Cesium.Color.fromCssColorString("#151515");
  const SKIN = Cesium.Color.fromCssColorString("#e0a070");
  const SHIRT = Cesium.Color.fromCssColorString("#2f6fd0");
  const TROUSERS = Cesium.Color.fromCssColorString("#303845");

  function cylinder(e, n, u0, length, radius, color) {
    return new Cesium.GeometryInstance({
      geometry: new Cesium.CylinderGeometry({ length, topRadius: radius, bottomRadius: radius,
                                              slices: 12 }),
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
  // A pole banded every metre (red and white; every fifth metre black) to the model's
  // display height, rounded up.
  function pole(e, n, h, out) {
    const top = Math.max(1, Math.ceil(h - 1e-6));
    for (let i = 0; i < top; i += 1) {
      const c = (i + 1) % 5 === 0 ? BLACK : (i % 2 === 0 ? RED : WHITE);
      out.push(cylinder(e, n, i, 1, 0.07, c));
    }
  }

  function buildExtras(group) {
    if (extras.has(group)) return extras.get(group);
    const g = doc.groupings[group];
    const labels = scene.primitives.add(new Cesium.LabelCollection());
    const near = new Cesium.NearFarScalar(40, 1.0, 900, 0.35);
    const slotLabels = [];
    const slotParts = [];
    g.slots.forEach((s) => {
      const m = doc.models[s.model];
      const parts = [];
      const xp = s.e + m.radius_m + 0.8;
      pole(xp, s.n, m.height_m, parts);
      figure(xp + 1.4, s.n, parts);
      slotParts.push(scene.primitives.add(new Cesium.Primitive({
        geometryInstances: parts,
        appearance: new Cesium.PerInstanceColorAppearance({ translucent: false }),
        shadows: Cesium.ShadowMode.ENABLED,
        asynchronous: false,
      })));
      const taxon = m.genus ? `${m.genus}${m.family ? ` (${m.family})` : ""}` : "uncatalogued";
      slotLabels.push(labels.add({
        position: local(s.e, s.n - m.radius_m - 2.5, 0.2),
        text: `${m.name}\n${taxon}\n${m.height_m} m${m.catalogue.size ? ` · ${m.catalogue.size}` : ""}`,
        font: "600 15px system-ui, sans-serif",
        fillColor: Cesium.Color.WHITE,
        showBackground: true,
        backgroundColor: new Cesium.Color(0.08, 0.1, 0.12, 0.75),
        horizontalOrigin: Cesium.HorizontalOrigin.CENTER,
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        // depth-tested, so trees in front hide the labels behind them; faded out in
        // the overview, where the group names lead. Drawn 6 m nearer the eye, so the
        // tree's own low shoots and leaf cards do not cut through the text.
        eyeOffset: new Cesium.Cartesian3(0, 0, -6),
        scaleByDistance: near,
        translucencyByDistance: new Cesium.NearFarScalar(120, 1.0, 200, 0.0),
      }));
    });
    const groupLabels = g.labels.map((l) => labels.add({
      position: local(l.e, l.n, 0.3),
      text: `${l.group}\n${l.count} model${l.count === 1 ? "" : "s"}`,
      font: "700 18px system-ui, sans-serif",
      fillColor: Cesium.Color.fromCssColorString("#ffd27a"),
      outlineColor: Cesium.Color.BLACK,
      outlineWidth: 3,
      style: Cesium.LabelStyle.FILL_AND_OUTLINE,
      horizontalOrigin: Cesium.HorizontalOrigin.LEFT,
      verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
      scaleByDistance: new Cesium.NearFarScalar(60, 1.0, 600, 0.6),
    }));
    const out = { labels, slotLabels, slotParts, groupLabels };
    extras.set(group, out);
    return out;
  }

  // What is shown: the current grouping's scene, or with "only this model" the
  // selected place alone (the model's other places and every other model hidden).
  function applyVisibility() {
    const solo = state.solo && test.slot !== null && test.slot !== undefined;
    for (const [g, x] of extras) {
      const on = g === state.group;
      x.labels.show = on && state.labels;
      x.slotLabels.forEach((l, i) => { l.show = !solo || i === test.slot; });
      x.groupLabels.forEach((l) => { l.show = !solo; });
      x.slotParts.forEach((p, i) => { p.show = on && (!solo || i === test.slot); });
    }
    if (shown) {
      const name = solo ? doc.groupings[state.group].slots[test.slot].model : null;
      shown.style = name ? new Cesium.Cesium3DTileStyle({
        show: `\${feature_id} === '${name}'`,
      }) : undefined;
    }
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
    const fovx = 2 * Math.atan(Math.tan(fovy / 2) * aspect);
    return { fovx, fovy };
  }

  function overview(duration) {
    const [e0, n0, e1, n1] = doc.groupings[state.group].extent;
    const { fovx } = fov();
    const w = e1 - e0;
    const { fovy } = fov();
    const pitch = Cesium.Math.toRadians(55);
    const d = n1 - n0;
    // fit the width at the near (south) edge, and the depth as seen at this pitch
    const dist = 1.08 * Math.max((w / 2) / Math.tan(fovx / 2) + (d / 2) * Math.cos(pitch),
                                 (d * Math.sin(pitch) / 2) / Math.tan(fovy / 2) + d * Math.cos(pitch) / 2);
    const target = [(e0 + e1) / 2, (n0 + n1) / 2, 0];
    const eye = [target[0], target[1] - dist * Math.cos(pitch), dist * Math.sin(pitch)];
    lookFrom(local(...eye), local(...target), duration);
  }

  function showSlot(i, duration) {
    test.slot = i;
    if (i === null) {
      overview(duration);
      details(null);
      applyVisibility();
      return;
    }
    const s = doc.groupings[state.group].slots[i];
    const m = doc.models[s.model];
    const { fovx, fovy } = fov();
    // frame the model, its pole and the figure
    const left = s.e - m.radius_m;
    const right = s.e + m.radius_m + doc.figure_space_m;
    const w = right - left;
    const h = Math.max(m.height_m, 2.2);
    const dist = 1.2 * Math.max((h / 2) / Math.tan(fovy / 2), (w / 2) / Math.tan(fovx / 2)) + m.radius_m;
    const pitch = Cesium.Math.toRadians(8);
    const target = [(left + right) / 2, s.n, h * 0.45];
    const eye = [target[0], s.n - dist * Math.cos(pitch), target[2] + dist * Math.sin(pitch)];
    lookFrom(local(...eye), local(...target), duration);
    details(m, s.group);
    applyVisibility();
  }

  // -- the side panel --------------------------------------------------------------------
  const esc = (v) => String(v == null ? "" : v).replace(/[&<>"]/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const REPO = "https://github.com/MatthewDWilson/3DGeo-Tiles/blob/main/";
  // only http(s) links: the URLs come from library data (review nit on #105)
  const link = (url, text) =>
    url && /^https?:\/\//i.test(url)
      ? `<a href="${esc(url)}" target="_blank" rel="noopener">${esc(text || url)}</a>`
      : esc(text || url || "");

  function credit(file) {
    const t = doc.textures[file] || {};
    if (!t.author && !t.source) {
      return `<div class="credit"><b>${esc(file)}</b>: generated here (${esc(t.licence || doc.generated_licence)})</div>`;
    }
    const lic = t.licence_url ? link(t.licence_url, t.licence) : esc(t.licence);
    return `<div class="credit"><b>${esc(file)}</b>: ${esc(t.description || "")}<br>` +
      `by ${esc(t.author || "unknown")}, ${lic}, ${link(t.source, "source")}` +
      `${t.processing ? `<br><span class="hint">${esc(t.processing)}</span>` : ""}</div>`;
  }

  function details(m, group) {
    const el = document.getElementById("details");
    if (!m) {
      el.innerHTML = `<p class="hint">${Object.keys(doc.models).length} models. Choose a model in the list, or click a tree.</p>`;
      return;
    }
    const c = m.catalogue || {};
    const sw = (col) => (col ? `<span class="swatch" style="background:${esc(col)}"></span>${esc(col)}` : "—");
    const rows = [
      ["genus", m.genus ? `<i>${esc(m.genus)}</i>` : "—"],
      ["species", (m.species || []).map((s) => `<i>${esc(s)}</i>`).join(", ") || "—"],
      ["family", esc(m.family || "—")],
      ["form", esc(c.form || "—")],
      ["size", esc(c.size || "—")],
      ["regions", esc((c.regions || []).join(", ") || "—")],
      ["seasons", esc(m.seasons.map((s) => LABELS[s] || s).join(", "))],
      ["state", esc(m.state || "—")],
      ["triangles", `${m.triangles.toLocaleString("en")} near · ${m.mid_triangles.toLocaleString("en")} mid twin`],
      ["shown at", `${m.height_m} m tall, crown ${(2 * m.radius_m).toFixed(1)} m across`],
      ["crown colour", `${sw(m.leaf_colour)}${m.autumn_colour ? ` · autumn ${sw(m.autumn_colour)}` : ""}`],
      ["source", esc(c.source || "—")],
      ["recipe", `<code>${esc(c.recipe || m.source || "—")}</code>`],
      ["seed", esc(c.seed == null ? "—" : c.seed)],
      ["licence", c.licence_url ? link(c.licence_url, c.licence) : esc(c.licence || m.licence || "—")],
      ["library licence", esc(m.licence || "—")],
      ["status", esc(c.status || "—")],
      ["added in", esc(c.added_in || "—")],
      ["references", (c.references || []).map((r) => link(/^https?:/.test(r) ? r : REPO + r, r.split("/").pop())).join("<br>") || "—"],
    ];
    if (group) rows.unshift(["group", esc(group)]);
    el.innerHTML = `<h3>${esc(m.name)}</h3>` +
      (m.catalogued ? "" : '<p class="hint">Not in catalogue.json yet.</p>') +
      `<table class="kv">${rows.map(([k, v]) => `<tr><td>${esc(k)}</td><td>${v}</td></tr>`).join("")}</table>` +
      `<h2>Texture credits</h2>${m.textures.map(credit).join("") || '<p class="hint">none</p>'}`;
  }

  document.getElementById("allCredits").innerHTML = Object.keys(doc.textures).sort().map(credit).join("");

  // -- picking --------------------------------------------------------------------------
  viewer.screenSpaceEventHandler.setInputAction((ev) => {
    const p = scene.pick(ev.position);
    if (!p || typeof p.getProperty !== "function") return;
    const id = p.featureId;
    const slots = doc.groupings[state.group].slots;
    if (id === undefined || !slots[id]) return;
    select.value = String(id);
    state.model = slots[id].model;
    details(doc.models[state.model], slots[id].group);
    test.slot = id;
    applyVisibility();
    writeUrl();
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);

  // -- state changes --------------------------------------------------------------------
  let shown = null;
  async function update(key) {
    test.ready = false;
    status("Loading…");
    const vkey = `${state.group}/${state.season}/${state.lod}`;
    const m = await variant(vkey);
    if (shown && shown !== m) shown.show = false;
    m.show = true;
    shown = m;
    buildExtras(state.group);
    viewer.shadows = state.shadows;
    if (key === "group" || key === "init") {
      fillSelect();
      const slots = doc.groupings[state.group].slots;
      const i = state.model ? slots.findIndex((s) => s.model === state.model) : -1;
      select.value = i >= 0 ? String(i) : "";
      showSlot(i >= 0 ? i : null, key === "init" ? 0 : 1.0);
    }
    applyVisibility();
    writeUrl();
    const n = Object.keys(doc.models).length;
    status(`${n} models · ${doc.groupings[state.group].slots.length} places · ${LABELS[state.season]} · ${LABELS[state.lod]}`);
    // ready for a screenshot once a few frames have been drawn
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
