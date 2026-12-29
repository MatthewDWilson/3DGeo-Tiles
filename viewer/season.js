// 3DGeo-Tiles viewer: seasons time slider (ADR 0092). SPDX-License-Identifier: AGPL-3.0-or-later
//
// A product built with `tree.season.mode: time_slider` writes each instanced tree's
// phenology code in a second feature-ID set (label "phenology") and the site's dates and
// genus profiles in the vegetation layer tileset (extras.phenology). This file colours
// and thins the leaves by day of year with a CustomShader that does the same sum as
// three_dgeo_tiles.vegetation.phenology.tree_state.
//
// URL parameters (all optional):
//   season=MM-DD   start on this day (default: the site's peak colour)
//   season=clock   follow the Cesium clock's day of year
//   season=off     no seasonal shader
//   peak=<day>     override the site's peak day (0-based day of year)
//   spring=<day>   override the site's spring base (0-based; -1: none)
//   bloom=<day>    override the site's blossom base (0-based; -1: no blossom)
//   bloomnear=<m>, bloomfar=<m>  distance (metres from the eye) over which a large
//                  tree's blossom tint fades in (defaults from the tileset, 300 and 600)
//
// Hook for a future live view: set window.ThreeDGeoSeason.daySource to a function
// (JulianDate) -> day of year (or {day, peak, spring}) to drive the shader from
// observed weather instead of climate normals. Not used by default.
"use strict";

(function () {
  const YEAR = 365;
  // 4 colour rows, offsets, flags, blossom colour, blossom window, fruit, dry window (2 rows)
  const ROWS = 11;
  const DAY0 = Date.UTC(2001, 0, 1);

  function hexRgb(h) {
    const c = h.replace("#", "");
    return [0, 2, 4].map((i) => parseInt(c.slice(i, i + 2), 16));
  }

  // Profiles as an N x 10 RGBA8 texture: rows 0-3 colours, row 4 offsets (+128), row 5
  // flags (autumn window, colour count, leaf pieces per metre), row 6 blossom colour
  // (alpha: strength), row 7 the blossom window: start and end as days 0-364 (low bytes
  // in red and green; blue 255: tints from afar, 128: cards only; alpha 252: from the
  // blossom base, 128: from the solstice, plus 1 for the start's high bit and 2 for the
  // end's). A window may reach more than 127 days from its base (pampas: 71 to 254), so
  // a signed byte is too short.
  // phenology.viewer_table writes the days this packs; blossomDays (GLSL) unpacks them,
  // and test_season_windows.py holds the three together.
  // Row 8 the fruit window (§5.4 amendment, 0.118.0): start and end as days 0-364 (low
  // bytes in red and green; blue: bit 0 the start's high bit, bit 1 the end's, bit 2 set:
  // from the solstice; alpha 255 where the profile has one).
  // Rows 9-10 the dry-season window (ADR 0092 amendment): its start and end in days from
  // the solstice do not fit a byte, so row 9 holds each as a low and a high byte (start
  // lo, start hi, end lo, end hi; 0-364), row 10 its cover (x 255), ramp (days), the
  // blossom's card strength and alpha 255 where the profile has a dry window.
  function profileTexture(table) {
    const n = table.profiles.length;
    const data = new Uint8Array(n * ROWS * 4);
    const set = (x, y, v) => data.set(v, (y * n + x) * 4);
    const b = (v) => Math.max(0, Math.min(255, Math.round((v == null ? 0 : v) + 128)));
    const day = (v) => ((Math.round(v) % YEAR) + YEAR) % YEAR;
    const fallback = table.profiles[0].colours;  // generic, as tree_state falls back
    table.profiles.forEach((p, i) => {
      const cols = (p.colours.length ? p.colours : fallback).slice(0, 4);
      const bl = p.blossom;
      if (bl) {
        set(i, 6, [...hexRgb(bl.colour), Math.round(255 * bl.strength)]);
        const s = day(bl.start), e = day(bl.end);
        set(i, 7, [s & 255, e & 255, bl.tint === "distant" ? 255 : 128,
                   (bl.anchor === "solstice" ? 128 : 252) + (s >> 8) + 2 * (e >> 8)]);
      }
      const fr = p.fruit;
      if (fr) {
        const s = day(fr.start), e = day(fr.end);
        set(i, 8, [s & 255, e & 255, (s >> 8) + 2 * (e >> 8) + (fr.anchor === "solstice" ? 4 : 0),
                   255]);
      }
      const dry = p.dry;
      // row 10 blue: the blossom's card strength (x 255; 0: the strength as for the tint)
      const cs = bl && bl.card_strength != null ? Math.max(1, Math.round(255 * bl.card_strength)) : 0;
      if (dry) {
        const s = day(dry.start), e = day(dry.end);
        set(i, 9, [s & 255, s >> 8, e & 255, e >> 8]);
        set(i, 10, [Math.round(255 * dry.cover),
                    Math.max(0, Math.min(255, Math.round(dry.ramp == null ? 21 : dry.ramp))),
                    cs, 255]);
      } else if (cs) {
        set(i, 10, [0, 0, cs, 0]);
      }
      cols.forEach((c, r) => set(i, r, [...hexRgb(c), 255]));
      set(i, 4, [b(p.colour_start), b(p.peak), b(p.fall_end), b(p.leafout)]);
      const windowed = p.colour_start != null && p.fall_end != null;
      // blue: how many pieces a metre of leaves falls in; 0 is a tree's 4
      const pieces = p.leaf_piece_m ? Math.min(Math.round(1 / p.leaf_piece_m), 255) : 0;
      set(i, 5, [windowed ? 255 : 0, cols.length, pieces, 255]);
    });
    return { typedArray: data, width: n, height: ROWS };
  }

  // Instanced trees carry the phenology set per instance (ADR 0092), merged vegetation
  // per vertex as _FEATURE_ID_1 (ADR 0095); every other primitive (buildings, terrain,
  // and products before 0.33) skips the code, which would not compile there.
  const FRAGMENT = `
    vec4 prof(float i, float row) {
      return texture(u_profiles, vec2((i + 0.5) / u_n, (row + 0.5) / ${ROWS}.0));
    }
    float wrapDay(float x) { return mod(x, ${YEAR}.0); }
    // row 7 (bytes) -> the blossom window's start and end, days 0-364 after its base
    vec2 blossomDays(vec4 w) {
      float hi = mod(w.a, 4.0);
      return vec2(w.r + 256.0 * mod(hi, 2.0), w.g + 256.0 * floor(hi / 2.0));
    }
    void fragmentMain(FragmentInput fsInput, inout czm_modelMaterial material) {
    #if defined(HAS_INSTANCING) || defined(HAS_FEATURE_ID_1)
      float code = float(fsInput.featureIds.phenology);
      if (u_enabled < 0.5 || code < 0.5) return;
      // flowers (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026): the
      // flower node's code carries u_wflag, the largest flag, so it is stripped first;
      // never with another flag. The flowers show through the profile's blossom window
      // exactly as a flower card does (weight with the ramp, from the solstice or the
      // blossom base, the hash under the weight), also in the tropics from the solstice;
      // products without flowers have no flag (0)
      if (u_wflag > 0.0 && code >= u_wflag) {
        code -= u_wflag;
        if (code < 0.5) discard;  // a tree with no seasons: no flowers
        float widx = floor(code / u_base) - 1.0;
        float wjit = mod(code, u_base) - u_joff;
        vec4 ww = floor(prof(widx, 7.0) * 255.0 + 0.5);
        float wbase = ww.a < 200.0 ? u_solstice : u_bloom;
        if (ww.b < 0.5 || wbase < 0.0) discard;  // no blossom window, or no blossom base
        vec2 wdays = blossomDays(ww);
        float wstart = wbase + wjit + wdays.x;
        float wspan = max(1.0, wrapDay(wdays.y - wdays.x));
        float wt = wrapDay(u_day - wstart);
        if (wt > wspan) discard;
        float wramp = max(1.0, u_bloomRamp * wspan);
        float wbw = prof(widx, 6.0).a * min(1.0, min(wt / wramp, (wspan - wt) / wramp));
        vec3 wcell = floor(fsInput.attributes.positionMC * 4.0) + wjit;
        float wh = fract(sin(dot(wcell, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
        if (wbw <= 0.0 || wh >= wbw) discard;
        return;  // its own colour
      }
      // fruit (§5.4 amendment, 0.118.0): the fruit node's code carries u_fflag, stripped
      // after the flower flag; never with another flag. Fruit shows
      // inside its profile's window (also in the tropics, from the solstice), in its own
      // colour; products without fruit have no flag (0)
      if (u_fflag > 0.0 && code >= u_fflag) {
        code -= u_fflag;
        if (code < 0.5) discard;  // a tree with no seasons: no fruit
        float fidx = floor(code / u_base) - 1.0;
        vec4 fw = floor(prof(fidx, 8.0) * 255.0 + 0.5);
        float fbase = fw.b > 3.5 ? u_solstice : u_bloom;
        if (fw.a < 127.5 || fbase < 0.0) discard;  // no window, or no blossom base
        float fs = fw.r + 256.0 * mod(fw.b, 2.0);
        float fe = fw.g + 256.0 * mod(floor(fw.b / 2.0), 2.0);
        float ft = wrapDay(u_day - (fbase + mod(code, u_base) - u_joff + fs));
        if (ft > max(1.0, wrapDay(fe - fs))) discard;
        return;
      }
      // no site peak (the tropics): no autumn below, but a blossom window counted from
      // the solstice, and its flower cards, still apply
      // blossom cards (level 2): the card node's code carries u_bflag, the leaf node of
      // a model with a card u_cflag; products without cards have neither
      // the larger flag first: a carded leaf code (code + u_cflag) is also >= u_bflag
      float card = u_cflag > 0.0 && code >= u_cflag ? 1.0 : 0.0;
      code -= card * u_cflag;
      float bnode = u_bflag > 0.0 && code >= u_bflag ? 1.0 : 0.0;
      code -= bnode * u_bflag;
      if (code < 0.5) {
        if (bnode > 0.5) discard;  // a tree with no seasons: no flowers
        return;
      }
      float idx = floor(code / u_base) - 1.0;
      float jit = mod(code, u_base) - u_joff;
      vec4 off = floor(prof(idx, 4.0) * 255.0 + 0.5) - 128.0;
      vec4 meta = floor(prof(idx, 5.0) * 255.0 + 0.5);
      vec3 w = vec3(0.2126, 0.7152, 0.0722);
      float ratio = clamp(dot(material.diffuse, w) / max(dot(czm_srgbToLinear(u_summer), w), 1e-3),
                          0.4, 2.5);
      float cover = 1.0;
      vec3 leaf = u_summer;  // this tree's leaf colour today (sRGB)
      // an autumn window (not evergreen blossom, jacaranda or a dry-season profile),
      // only where the site has a peak
      if (meta.r > 0.5 && u_peak >= 0.0) {
        float k = u_spread;
        float start = u_peak + jit + floor(k * off.r + 0.5);
        float pk = u_peak + jit + floor(k * off.g + 0.5);
        float end = u_peak + jit + floor(k * off.b + 0.5);
        float span = max(1.0, wrapDay(end - start));
        float t = wrapDay(u_day - start);
        if (t <= span) {
          float nc = max(1.0, meta.g);
          float x = t / span * (nc - 1.0);
          float i = min(floor(x), max(0.0, nc - 2.0));
          vec3 c0 = prof(idx, i).rgb;
          vec3 c1 = prof(idx, min(i + 1.0, nc - 1.0)).rgb;
          vec3 c = mix(c0, c1, clamp(x - i, 0.0, 1.0));
          c = c * u_value * u_intensity + u_summer * (1.0 - u_intensity);  // autumn tones only
          leaf = c;
          material.diffuse = czm_srgbToLinear(c) * ratio;
          float toPeak = min(wrapDay(pk - start), span);
          cover = t <= toPeak ? 1.0 : max(0.0, 1.0 - (t - toPeak) / max(1.0, span - toPeak));
        } else {
          float leafout = u_spring >= 0.0 ? u_spring + jit + off.a : end + u_mildBare;
          float since = wrapDay(u_day - end);
          if (since > 0.0 && since < wrapDay(leafout - end)) cover = 0.0;
        }
      }
      // dry-season leaf-off (ADR 0092 amendment): from the solstice, down to the
      // window's cover over its ramp and back; the minimum with the autumn cover, and
      // the leaf colour as it is
      vec4 dhi = floor(prof(idx, 10.0) * 255.0 + 0.5);
      if (dhi.a > 127.5) {
        vec4 dlo = floor(prof(idx, 9.0) * 255.0 + 0.5);
        float ds = dlo.r + 256.0 * dlo.g;
        float dspan = max(1.0, wrapDay(dlo.b + 256.0 * dlo.a - ds));
        float dd = wrapDay(u_day - (u_solstice + jit + ds));
        if (dd <= dspan) {
          float dramp = max(1.0, min(dhi.g, dspan * 0.5));
          float f = min(1.0, min(dd / dramp, (dspan - dd) / dramp));
          cover = min(cover, 1.0 - (1.0 - dhi.r / 255.0) * f);
        }
      }
      // blossom (hub #47): over the leaves from the blossom base + start to + end, only
      // for large trees (blue 255) and only from afar: a tint looks wrong up close
      vec4 bwin = floor(prof(idx, 7.0) * 255.0 + 0.5);
      float far = smoothstep(u_bloomNear, u_bloomFar, length(fsInput.attributes.positionEC));
      float bw = 0.0;  // how far into flower: the tint's share
      float cw = 0.0;  // the cards' share (card strength where set, whatever the tint)
      float bbase = bwin.a < 200.0 ? u_solstice : u_bloom;
      if (bwin.b > 0.5 && bbase >= 0.0) {
        vec2 bdays = blossomDays(bwin);
        float bstart = bbase + jit + bdays.x;
        float bspan = max(1.0, wrapDay(bdays.y - bdays.x));
        float bt = wrapDay(u_day - bstart);
        if (bt <= bspan) {
          vec4 bc = prof(idx, 6.0);  // rgb: level 1 colour, a: strength
          float ramp = max(1.0, u_bloomRamp * bspan);
          float rf = min(1.0, min(bt / ramp, (bspan - bt) / ramp));
          bw = bc.a * rf;
          float cs = prof(idx, 10.0).b;
          cw = (cs > 0.0 ? cs : bc.a) * rf;
          float tw = bw * far;  // level 1 tint: large trees (blue 255), from afar, no card
          // no tint without a site peak, as tree_state (cards follow blossom_weight)
          if (tw > 0.0 && bwin.b > 200.0 && card < 0.5 && bnode < 0.5 && u_peak >= 0.0) {
            material.diffuse = czm_srgbToLinear(mix(leaf, bc.rgb, tw)) * ratio;
            cover = max(cover, tw);
          }
        }
      }
      float fine = meta.b > 0.5 ? meta.b : 4.0;  // pieces per metre
      vec3 piece = fsInput.attributes.positionMC * fine;
      if (fine > 4.0) piece += 0.45 * sin(piece.yzx * 2.3);  // no straight edges up close
      vec3 cell = floor(piece) + jit;
      float h = fract(sin(dot(cell, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
      if (bnode > 0.5) {
        // the card keeps its own colour; it shows where the hash falls under the weight
        if (cw <= 0.0 || h >= cw) discard;
        return;
      }
      if (card > 0.5 && cw > 0.0 && h < cw) discard;  // the card shows here instead
      if (cover < 0.999 && h >= cover) discard;
    #endif
    }`;

  function dayOf(julian) {
    const ms = Cesium.JulianDate.toDate(julian).getTime();
    const d = new Date(ms);
    return Math.floor((Date.UTC(2001, d.getUTCMonth(), d.getUTCDate()) - DAY0) / 86400000);
  }

  function dateLabel(day) {
    return new Date(DAY0 + day * 86400000)
      .toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: "UTC" });
  }

  function parseDay(s) {
    const m = /^(\d{1,2})-(\d{1,2})$/.exec(s || "");
    if (!m) return null;
    return Math.floor((Date.UTC(2001, Number(m[1]) - 1, Number(m[2])) - DAY0) / 86400000);
  }

  const api = { daySource: null, shader: null, table: null, profileTexture };  // the last for tests

  api.attach = function (viewer, tileset, table, params, test) {
    const mode = params.get("season") || "";
    if (mode === "off") return null;
    const site = table.site;
    const num = (k, d) => (params.has(k) ? Number(params.get(k)) : d);
    const peak = num("peak", site.peak_day == null ? -1 : site.peak_day);
    const spring = num("spring", site.spring_day == null ? -1 : site.spring_day);
    // products before blossom (0.107) have no bloom_day: none
    const bloom = num("bloom", site.bloom_day == null ? -1 : site.bloom_day);
    const summer = hexRgb(table.summer).map((v) => v / 255);
    const shader = new Cesium.CustomShader({
      uniforms: {
        u_profiles: { type: Cesium.UniformType.SAMPLER_2D,
                      value: new Cesium.TextureUniform(profileTexture(table)) },
        u_n: { type: Cesium.UniformType.FLOAT, value: table.profiles.length },
        u_day: { type: Cesium.UniformType.FLOAT, value: Math.max(0, peak) },
        u_peak: { type: Cesium.UniformType.FLOAT, value: peak },
        u_spring: { type: Cesium.UniformType.FLOAT, value: spring },
        u_intensity: { type: Cesium.UniformType.FLOAT, value: site.intensity },
        // the style's dimming of autumn colours; ?autumn=0.8 overrides (ADR 0095)
        u_value: { type: Cesium.UniformType.FLOAT,
                   value: num("autumn", table.autumn_value == null ? 1.0 : table.autumn_value) },
        u_spread: { type: Cesium.UniformType.FLOAT, value: site.spread },
        u_mildBare: { type: Cesium.UniformType.FLOAT, value: table.mild_bare_days },
        u_bloom: { type: Cesium.UniformType.FLOAT, value: bloom },
        u_solstice: { type: Cesium.UniformType.FLOAT,
                      value: site.solstice_day == null ? (site.lat < 0 ? 354 : 171) : site.solstice_day },
        u_bloomRamp: { type: Cesium.UniformType.FLOAT,
                       value: table.bloom_ramp == null ? 0.3 : table.bloom_ramp },
        u_bloomNear: { type: Cesium.UniformType.FLOAT,
                       value: num("bloomnear", table.bloom_near_m == null ? 300 : table.bloom_near_m) },
        u_bloomFar: { type: Cesium.UniformType.FLOAT,
                      value: num("bloomfar", table.bloom_far_m == null ? 600 : table.bloom_far_m) },
        u_base: { type: Cesium.UniformType.FLOAT, value: table.code.base },
        u_joff: { type: Cesium.UniformType.FLOAT, value: table.code.jitter_offset },
        // blossom card flags (level 2); 0 in products without them
        u_bflag: { type: Cesium.UniformType.FLOAT, value: table.code.blossom_flag || 0 },
        u_cflag: { type: Cesium.UniformType.FLOAT, value: table.code.card_flag || 0 },
        // the fruit flag (§5.4 amendment, 0.118.0); 0 in products without fruit
        u_fflag: { type: Cesium.UniformType.FLOAT, value: table.code.fruit_flag || 0 },
        // the flower flag (§5.4 amendment, hub #47); 0 in products without flowers
        u_wflag: { type: Cesium.UniformType.FLOAT, value: table.code.flower_flag || 0 },
        u_summer: { type: Cesium.UniformType.VEC3, value: new Cesium.Cartesian3(...summer) },
        u_enabled: { type: Cesium.UniformType.FLOAT, value: 1.0 },
      },
      fragmentShaderText: FRAGMENT,
    });
    tileset.customShader = shader;
    api.shader = shader;
    api.table = table;

    const section = document.getElementById("season");
    const slider = document.getElementById("seasonDay");
    const label = document.getElementById("seasonDate");
    const follow = document.getElementById("seasonClock");
    section.hidden = false;
    document.getElementById("seasonSite").textContent =
      `Peak ${peak >= 0 ? dateLabel(peak) : "none"} (${site.regime})` +
      (site.source ? `. Climate: ${site.source}` : "");

    function setDay(day) {
      const d = ((Math.round(day) % YEAR) + YEAR) % YEAR;
      shader.setUniform("u_day", d);
      slider.value = String(d);
      label.textContent = dateLabel(d);
      if (test) test.seasonDay = d;
    }
    slider.addEventListener("input", () => { follow.checked = false; setDay(Number(slider.value)); });
    viewer.scene.preRender.addEventListener(() => {
      if (!follow.checked) return;
      const src = api.daySource;
      const got = src ? src(viewer.clock.currentTime) : dayOf(viewer.clock.currentTime);
      if (got && typeof got === "object") {
        if (got.peak != null) shader.setUniform("u_peak", got.peak);
        if (got.spring != null) shader.setUniform("u_spring", got.spring);
        setDay(got.day);
      } else {
        setDay(got);
      }
    });
    follow.checked = mode === "clock";
    setDay(parseDay(mode) ?? Math.max(0, peak));
    if (test) {
      test.setSeasonDay = (d) => { follow.checked = false; setDay(d); };
      test.season = { peak, spring, regime: site.regime, profiles: table.profiles.length };
    }
    return shader;
  };

  // A product without seasonal data shows the panel disabled, with how to build one, so
  // the slider can be found (the owner on hub #32).
  api.unavailable = function (test) {
    const section = document.getElementById("season");
    const slider = document.getElementById("seasonDay");
    section.hidden = false;
    section.classList.add("disabled");
    slider.disabled = true;
    document.getElementById("seasonClock").disabled = true;
    document.getElementById("seasonDate").textContent = "";
    document.getElementById("seasonSite").textContent =
      "No seasonal data in this product. To add the slider, build with " +
      "--season time-slider (see docs/seasons.md).";
    if (test) test.season = null;
  };

  window.ThreeDGeoSeason = api;
})();
