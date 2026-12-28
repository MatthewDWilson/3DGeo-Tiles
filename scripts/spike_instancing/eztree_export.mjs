// SPDX-License-Identifier: AGPL-3.0-or-later
// Export EZ-Tree geometry (branches and leaves) for the instancing spike (ADR 0082), plus an
// optional fruit part (owner, hub #47, 24 Dec 2026).
// Usage: node eztree_export.mjs <out-dir> <seed> <preset>[=<overrides.json>[:<name>]] [...]
// An overrides file holds a partial EZ-Tree options object merged over the preset
// (A2, ADR 0088: the retuned pine); <name> names the output (default: the preset).
// Writes <name>.json (counts, bounds) and <name>.<part>.<attr>.bin (little-endian), plus,
// only when the overrides file has a `_fruit` object (otherwise the output is unchanged):
// - branch frames: the trunk (level 0, with its leader continuation) and the level-1 limbs are
//   captured during generate() by wrapping Tree methods on the instance. The wrappers only read
//   the section arrays EZ-Tree already builds, so the random stream and the branch and leaf
//   geometry are unchanged. Written to <name>.frames.json.
// - fruit placements: 'trunk', 'limbs' (on the bark) and 'tips' (hanging below the ends of
//   higher-level branches, frames of every level); shapes 'ellipsoid', 'blob' and 'pod' (an open tube);
// - a fruit part, if the overrides file has a `_fruit` object (keys starting with `_` are not
//   EZ-Tree options): <name>.fruit_<kind>.<attr>.bin with its own entry in meta.parts. The fruit
//   uses its own seeded RNG (mulberry32 from _fruit.seed), never EZ-Tree's.
// - crown-centred leaf normals, if the overrides file has `_foliage_normals` ("crown" or
//   {"mode": "crown", "blend": b}): the leaves' normals are written already turned
//   (crown_normals.mjs), and meta.foliage_normals records {mode, blend, applied: true} so the
//   library build does not apply them again.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

globalThis.document = {
  createElementNS: () => ({ addEventListener() {}, removeEventListener() {}, style: {} }),
};
const { Tree } = await import('@dgreenheck/ez-tree');
const THREE = await import('three');
const { crownNormals, foliageNormalsSpec } = await import('./crown_normals.mjs');

const [outDir, seedArg, ...presets] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
function merge(target, src) {
  for (const [k, v] of Object.entries(src)) {
    if (v && typeof v === 'object' && !Array.isArray(v) && target[k] && typeof target[k] === 'object') {
      merge(target[k], v);
    } else {
      target[k] = v;
    }
  }
  return target;
}

// ---------------------------------------------------------------- frame capture
// Every branch passes its sections ({origin, orientation, radius}) to exactly one of
// generateChildBranches (level < levels) or generateLeaves (level == levels). Wrapping
// generateBranch tells us which branch is current; new queue entries pushed by
// generateChildBranches are side branches ('child'), any other new entry is the deciduous
// leader continuation ('continuation'). None of this calls the RNG.
function installFrameCapture(t) {
  const proto = Object.getPrototypeOf(t);
  const frames = [];
  let cur = null;
  let nextId = 0;
  t.generateBranch = function (b) {
    if (b._fid === undefined) { b._fid = nextId++; b._parent = null; b._kind = 'trunk'; }
    const rec = { id: b._fid, level: b.level, parent: b._parent, kind: b._kind,
      segments: b.segmentCount, length: b.length, sections: null };
    frames.push(rec);
    cur = rec;
    const q0 = this.branchQueue.length;
    proto.generateBranch.call(this, b);
    for (let k = q0; k < this.branchQueue.length; k++) {
      const nb = this.branchQueue[k];
      if (nb._fid === undefined) { nb._fid = nextId++; nb._parent = rec.id; nb._kind = 'continuation'; }
    }
    cur = null;
  };
  t.generateChildBranches = function (count, level, sections) {
    cur.sections = sections;
    const q0 = this.branchQueue.length;
    proto.generateChildBranches.call(this, count, level, sections);
    for (let k = q0; k < this.branchQueue.length; k++) {
      const nb = this.branchQueue[k];
      if (nb._fid === undefined) { nb._fid = nextId++; nb._parent = cur.id; nb._kind = 'child'; }
    }
  };
  t.generateLeaves = function (sections) {
    cur.sections = sections;
    proto.generateLeaves.call(this, sections);
  };
  return frames;
}

function frameRecord(f) {
  const up = new THREE.Vector3(0, 1, 0);
  return {
    id: f.id, level: f.level, parent: f.parent, kind: f.kind, segments: f.segments,
    sections: (f.sections || []).map((s) => {
      const d = up.clone().applyEuler(s.orientation).normalize();
      return { origin: [s.origin.x, s.origin.y, s.origin.z], dir: [d.x, d.y, d.z], radius: s.radius };
    }),
  };
}

// ---------------------------------------------------------------- fruit
function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);

// A polyline of section origins with radius and direction, sampled by arc length or by height.
function polyline(sections) {
  const pts = sections.map((s) => ({ p: V(s.origin), d: V(s.dir), r: s.radius }));
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].p.distanceTo(pts[i - 1].p));
  return { pts, cum, len: cum[cum.length - 1] };
}
function atArc(pl, s) {
  const { pts, cum } = pl;
  s = Math.min(Math.max(s, 0), pl.len);
  let i = 0;
  while (i < cum.length - 2 && cum[i + 1] < s) i++;
  const seg = cum[i + 1] - cum[i];
  const f = seg > 0 ? (s - cum[i]) / seg : 0;
  const dir = pts[i + 1].p.clone().sub(pts[i].p).normalize();
  return { p: pts[i].p.clone().lerp(pts[i + 1].p, f), d: dir, r: pts[i].r * (1 - f) + pts[i + 1].r * f };
}
function atHeight(pl, y) {
  const { pts } = pl;
  for (let i = 0; i < pts.length - 1; i++) {
    const y0 = pts[i].p.y, y1 = pts[i + 1].p.y;
    if ((y >= y0 && y <= y1) || i === pts.length - 2) {
      const f = y1 !== y0 ? Math.min(Math.max((y - y0) / (y1 - y0), 0), 1) : 0;
      const dir = pts[i + 1].p.clone().sub(pts[i].p).normalize();
      return { p: pts[i].p.clone().lerp(pts[i + 1].p, f), d: dir, r: pts[i].r * (1 - f) + pts[i + 1].r * f };
    }
  }
  return null;
}

// Distance from c to a tapered segment's axis, and the segment radius at the closest point.
function segDist(c, a, b, ra, rb) {
  const ab = b.clone().sub(a);
  const t = Math.min(Math.max(c.clone().sub(a).dot(ab) / Math.max(ab.lengthSq(), 1e-12), 0), 1);
  return [c.distanceTo(a.clone().addScaledVector(ab, t)), ra * (1 - t) + rb * t];
}

// Unit ellipsoid (or a pear) mesh: semi-axes (ax, ay, az) in its local frame, long axis local Y.
function ellipsoidMesh(segs, rings, pear) {
  const pos = [], nrm = [], uv = [], idx = [];
  for (let i = 0; i <= rings; i++) {
    const th = (Math.PI * i) / rings; // 0 at the top pole
    const y = Math.cos(th);
    for (let j = 0; j <= segs; j++) {
      const ph = (2 * Math.PI * j) / segs;
      const w = Math.sin(th) * (1 + pear * (-y));
      pos.push([w * Math.cos(ph), y, w * Math.sin(ph)]);
      uv.push([j / segs, i / rings]);
    }
  }
  const row = segs + 1;
  for (let i = 0; i < rings; i++) {
    for (let j = 0; j < segs; j++) {
      const a = i * row + j, b = a + 1, c = a + row, d = c + 1;
      // Seen from outside: a(top,left) -> c(below) -> d -> b is counter-clockwise when phi runs
      // from +x towards +z (the check below verifies the winding against the normals).
      if (i !== 0) idx.push([a, b, c]);
      if (i !== rings - 1) idx.push([b, d, c]);
    }
  }
  // Drop the vertices no triangle uses (one per pole row).
  const used = [...new Set(idx.flat())].sort((x, y) => x - y);
  const remap = new Map(used.map((v, k) => [v, k]));
  return { pos: used.map((v) => pos[v]), uv: used.map((v) => uv[v]), idx: idx.map((t) => t.map((v) => remap.get(v))) };
}

// Open tube (no caps) for a pod: `sides` around, `sections` along, radius 1, y in [-1, 1],
// bowed sideways by `curve` (in units of the radius) at the ends. sides*sections*2 triangles.
function podMesh(sides, sections, curve) {
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= sections; i++) {
    const y = 1 - (2 * i) / sections;
    for (let j = 0; j <= sides; j++) {
      const ph = (2 * Math.PI * j) / sides;
      pos.push([Math.cos(ph) + curve * y * y, y, Math.sin(ph)]);
      uv.push([j / sides, i / sections]);
    }
  }
  const row = sides + 1;
  for (let i = 0; i < sections; i++) {
    for (let j = 0; j < sides; j++) {
      const a = i * row + j, b = a + 1, c = a + row, d = c + 1;
      idx.push([a, b, c], [b, d, c]);
    }
  }
  return { pos, uv, idx };
}

// Two crossed vertical cards (4 triangles) for a hanging raceme: half-width 1 at the top
// (y = 1), `taper` times that at the bottom (y = -1); v runs top (0) to bottom (1).
function crossMesh(taper) {
  const pos = [], uv = [], idx = [];
  for (const [ax, az] of [[1, 0], [0, 1]]) {
    const b = pos.length;
    pos.push([-ax, 1, -az], [ax, 1, az], [-ax * taper, -1, -az * taper], [ax * taper, -1, az * taper]);
    uv.push([0, 0], [1, 0], [0, 1], [1, 1]);
    idx.push([b, b + 2, b + 1], [b + 1, b + 2, b + 3]);
  }
  return { pos, uv, idx };
}

// Lumpy icosahedron (20 triangles) for a fig cluster.
function icoMesh() {
  const g = (1 + Math.sqrt(5)) / 2;
  const pos = [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g],
    [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]].map((p) => { const l = Math.hypot(...p); return p.map((v) => v / l); });
  const idx = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6],
    [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
  const uv = pos.map((p) => [0.5 + Math.atan2(p[2], p[0]) / (2 * Math.PI), 0.5 - Math.asin(p[1]) / Math.PI]);
  return { pos, uv, idx };
}

function buildFruit(spec, frames, H, rngSeed) {
  const rng = mulberry32(spec.seed ?? rngSeed);
  const rand = (a, b) => a + (b - a) * rng();
  const randInt = (a, b) => Math.floor(rand(a, b + 1 - 1e-9));
  const uPerM = H / spec.tree_height_m; // export units per metre
  const kind = spec.kind;
  const shape = spec.shape || (kind === 'fig' ? 'blob' : 'ellipsoid');
  const [lenM, widM] = spec.size_m.length > 1 ? spec.size_m : [spec.size_m[0], spec.size_m[0]];
  const jit = spec.size_jitter ?? 0.2;
  const [segs, rings] = spec.segments || [8, 4];
  const hang = spec.hang || 'pendant';

  // The trunk axis: the level-0 frame plus its chain of leader continuations (levels 0-1 only;
  // the higher-level frames are for 'tips' placement).
  const all = frames;
  frames = all.filter((f) => f.level <= 1);
  const trunkFrames = [];
  let tf = frames.find((f) => f.level === 0);
  while (tf) { trunkFrames.push(tf); const cur = tf; tf = frames.find((f) => f.parent === cur.id && f.kind === 'continuation'); }
  const trunkIds = new Set(trunkFrames.map((f) => f.id));
  const trunkSecs = [];
  trunkFrames.forEach((f, k) => trunkSecs.push(...(k === 0 ? f.sections : f.sections.slice(1))));
  const trunk = polyline(trunkSecs);
  const limbs = frames.filter((f) => f.level === 1 && f.kind === 'child' && trunkIds.has(f.parent))
    .map((f) => ({ f, pl: polyline(f.sections) }));
  const crownBase = Math.min(...limbs.map((l) => l.pl.pts[0].p.y));
  // Obstacles: trunk and limb segments (capsules).
  const obst = [];
  for (const pl of [trunk, ...limbs.map((l) => l.pl)]) {
    for (let i = 0; i < pl.pts.length - 1; i++) obst.push([pl.pts[i].p, pl.pts[i + 1].p, pl.pts[i].r, pl.pts[i + 1].r]);
  }

  const proto = shape === 'blob' ? icoMesh()
    : shape === 'pod' ? podMesh(segs, rings, spec.curve ?? 0)
      : shape === 'cross' ? crossMesh(spec.taper ?? 0.4)
      : ellipsoidMesh(segs, rings, spec.pear ?? 0);
  // Twigs and branches above the limbs, for 'tips' placement (frames of every level).
  const maxLevel = Math.max(...all.map((f) => f.level));
  const placed = [];
  const counts = {};
  const P = [], N = [], UV = [], I = [];
  const total = spec.count;
  const groups = spec.placement;
  const shareSum = groups.reduce((s, g) => s + g.share, 0);
  let assigned = 0;
  groups.forEach((g, gi) => {
    const n = gi === groups.length - 1 ? total - assigned : Math.round((total * g.share) / shareSum);
    assigned += n;
    counts[g.on] = (counts[g.on] || 0);
    let made = 0, tries = 0;
    while (made < n && tries < n * 400) {
      tries++;
      // A cluster anchor on the bark.
      let site = null;
      if (g.on === 'trunk') {
        const y0 = (g.from_m ?? 0.3) * uPerM;
        const y1 = g.to === 'crown_base' || g.to === undefined ? crownBase - (g.below_crown_m ?? 0) * uPerM
          : g.to * uPerM;
        if (y1 <= y0) break;
        const y = rand(y0, y1);
        site = atHeight(trunk, y);
        site.on = 'trunk';
        site.seg = trunkFrames[0].segments;
        site.at = (off) => atHeight(trunk, Math.min(Math.max(y + off, y0), y1));
      } else if (g.on === 'limbs') {
        const pool = limbs.filter((l) => {
          const y = l.pl.pts[0].p.y;
          return y >= (g.min_m ?? 0) * uPerM && y <= (g.max_m ?? 1e9) * uPerM;
        });
        if (!pool.length) break;
        // Weight by base radius (thick limbs bear more).
        const w = pool.map((l) => l.pl.pts[0].r ** 2);
        let x = rand(0, w.reduce((a, b) => a + b, 0)), k = 0;
        while (k < pool.length - 1 && x > w[k]) { x -= w[k]; k++; }
        const l = pool[k];
        let s;
        if (g.along_m) s = rand(g.along_m[0], g.along_m[1]) * uPerM;
        else { const a = g.along || [0, 1]; s = rand(a[0], a[1]) * l.pl.len; }
        site = atArc(l.pl, s);
        site.on = 'limbs';
        site.seg = l.f.segments;
        site.at = (off) => atArc(l.pl, s + off);
        if (site.p.y < (g.min_m ?? 0) * uPerM || site.p.y > (g.max_m ?? 1e9) * uPerM) continue;
      } else if (g.on === 'tips') {
        // Near the end of a branch of the given levels (default: the twigs), hanging below it.
        const lv = g.levels || [maxLevel];
        if (!g._pool) {
          g._pool = all.filter((f) => lv.includes(f.level) && f.sections && f.sections.length > 1)
            .map((f) => ({ f, pl: polyline(f.sections) }));
        }
        if (!g._pool.length) break;
        const l = g._pool[randInt(0, g._pool.length - 1)];
        const a = g.along || [0.85, 1];
        const s = rand(a[0], a[1]) * l.pl.len;
        site = atArc(l.pl, s);
        if (site.p.y < (g.min_m ?? 0) * uPerM || site.p.y > (g.max_m ?? 1e9) * uPerM) continue;
        // Outer crown only: horizontal distance from the trunk axis at least this share of the widest.
        if (g.outer) {
          if (!g._rmax) g._rmax = Math.max(...g._pool.map((q) => Math.hypot(q.pl.pts.at(-1).p.x, q.pl.pts.at(-1).p.z)));
          if (Math.hypot(site.p.x, site.p.z) < g.outer * g._rmax) continue;
        }
        site.on = 'tips';
        site.seg = l.f.segments;
        site.at = (off) => atArc(l.pl, s + off);
        site.hang = true;
        site.stalk = g.stalk_m || [0.05, 0.1];
      }
      const cl = g.cluster || spec.cluster || [1, 1];
      const nc = Math.min(randInt(cl[0], cl[1]), n - made);
      // Radial reference: the 'down' direction projected off the branch axis (for undersides).
      let baseAng;
      const side = g.side || 'any';
      if (side === 'under') baseAng = rand(-0.6, 0.6);
      else if (side === 'under_flank') baseAng = rand(-1.8, 1.8);
      else baseAng = rand(0, 2 * Math.PI);
      for (let c = 0; c < nc; c++) {
        let ok = false;
        for (let attempt = 0; attempt < 12 && !ok; attempt++) {
          const sc = 1 + rand(-jit, jit);
          const L = lenM * uPerM * sc, W = widM * uPerM * sc * (1 + rand(-0.08, 0.08));
          // Semi-axes in the fruit frame (long axis local Y).
          const ax = W / 2, ay = L / 2, az = (shape === 'blob' ? W * (spec.flatten ?? 0.75) : W) / 2;
          const ang = baseAng + (c === 0 ? 0 : rand(-1, 1) * (1.2 * W) / Math.max(site.r + W / 2, 1e-6));
          const along = c === 0 ? 0 : rand(-1, 1) * Math.max(L, W) * 0.9;
          const u = new THREE.Vector3();
          const ms = c === 0 ? site : site.at(along);
          const md = ms.d.clone().normalize();
          const mref = Math.abs(md.y) > 0.95 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, -1, 0);
          const m1 = mref.clone().addScaledVector(md, -mref.dot(md)).normalize();
          const m2 = new THREE.Vector3().crossVectors(md, m1).normalize();
          u.copy(m1.multiplyScalar(Math.cos(ang)).addScaledVector(m2, Math.sin(ang)).normalize());
          const p0 = ms.p.clone();
          // Fruit orientation.
          let q;
          if (shape === 'blob') {
            // Blob: its flat axis (local z) along u, so it sits flat on the bark.
            const m = new THREE.Matrix4();
            const zAx = u.clone();
            const yAx = md.clone().addScaledVector(zAx, -md.dot(zAx)).normalize();
            const xAx = new THREE.Vector3().crossVectors(yAx, zAx).normalize();
            m.makeBasis(xAx, yAx, zAx);
            q = new THREE.Quaternion().setFromRotationMatrix(m);
            q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), rand(0, 2 * Math.PI)));
          } else {
            // Pendant: the long axis about vertical, a small random tilt, random spin.
            const tilt = rand(0, (spec.tilt_deg ?? 10) * Math.PI / 180);
            const spin = rand(0, 2 * Math.PI);
            q = new THREE.Quaternion().setFromEuler(new THREE.Euler(tilt * Math.cos(spin), spin, tilt * Math.sin(spin), 'YXZ'));
          }
          // Support distance of the ellipsoid along u (in the fruit frame).
          const ul = u.clone().applyQuaternion(q.clone().invert());
          const h = Math.sqrt((ax * ul.x) ** 2 + (ay * ul.y) ** 2 + (az * ul.z) ** 2);
          const rIn = ms.r * Math.cos(Math.PI / Math.max(3, site.seg));
          // Tip fruit hangs below its twig on a short stalk; bark fruit sits against the bark.
          const ctr = site.hang
            ? p0.clone().add(new THREE.Vector3(Math.cos(ang), 0, Math.sin(ang)).multiplyScalar(c === 0 ? 0 : 0.6 * W))
              .add(new THREE.Vector3(0, -(rIn + rand(site.stalk[0], site.stalk[1]) * uPerM + ay), 0))
            : p0.clone().addScaledVector(u, rIn + h * (spec.press ?? 0.95));
          const bound = Math.max(ax, ay, az);
          const minAx = Math.min(ax, az);
          // Checks: above ground, clear of other fruit, not inside the trunk or another limb.
          if (ctr.y - ay < 0.05 * uPerM) continue;
          if (placed.some((o) => o.c.distanceTo(ctr) < 0.9 * (o.minAx + minAx))) continue;
          let clash = false;
          // Not buried: the centre must be at least 0.6 of the fruit's smallest semi-axis outside
          // every trunk or limb segment (the host itself passes by construction).
          for (const [a, b, ra, rb] of obst) {
            const [dist, rr] = segDist(ctr, a, b, ra, rb);
            if (dist < rr * 0.92 + 0.6 * minAx) { clash = true; break; }
          }
          if (clash) continue;
          placed.push({ c: ctr, minAx, on: site.on });
          counts[site.on] = (counts[site.on] || 0) + 1;
          // Emit the mesh.
          const base = P.length;
          const lumps = proto.pos.map(() => (shape === 'blob' ? 1 + rand(-(spec.lumpiness ?? 0.18), spec.lumpiness ?? 0.18) : 1));
          const lp = proto.pos.map((p, k) => new THREE.Vector3(p[0] * ax * lumps[k], p[1] * ay * lumps[k], p[2] * az * lumps[k]));
          lp.forEach((v) => P.push(v.clone().applyQuaternion(q).add(ctr)));
          proto.uv.forEach((t) => UV.push(t));
          proto.idx.forEach((t) => I.push([t[0] + base, t[1] + base, t[2] + base]));
          // Normals: area-weighted face normals of the placed mesh (seam vertices share position
          // but not index, so average by position).
          const acc = lp.map(() => new THREE.Vector3());
          for (const t of proto.idx) {
            const [a, b, c2] = t.map((k) => P[base + k]);
            const fn = new THREE.Vector3().crossVectors(b.clone().sub(a), c2.clone().sub(a));
            t.forEach((k) => acc[k].add(fn));
          }
          const key = (v) => `${v.x.toFixed(6)},${v.y.toFixed(6)},${v.z.toFixed(6)}`;
          const byPos = new Map();
          acc.forEach((n, k) => { const kk = key(P[base + k]); byPos.set(kk, (byPos.get(kk) || new THREE.Vector3()).add(n)); });
          acc.forEach((_, k) => N.push(byPos.get(key(P[base + k])).clone().normalize()));
          ok = true;
          made++;
          if (made >= n) break;
        }
      }
    }
  });
  return {
    P, N, UV, I, counts, placed: placed.length,
    info: { units_per_m: uPerM, export_height: H, crown_base_units: crownBase, crown_base_m: crownBase / uPerM,
      trunk_frames: trunkFrames.length, limbs: limbs.length },
  };
}

// ---------------------------------------------------------------- main
for (const arg of presets) {
  const [preset, spec] = arg.split('=');
  const [overridesFile, outName] = spec ? spec.split(':') : [null, null];
  const overrides = overridesFile ? JSON.parse(readFileSync(overridesFile, 'utf8')) : null;
  const t = new Tree();
  t.loadPreset(preset);
  if (overrides) merge(t.options, Object.fromEntries(Object.entries(overrides).filter(([k]) => !k.startsWith('_'))));
  t.options.seed = Number(seedArg);
  // Frames and fruit only when the overrides ask for fruit; otherwise the output is exactly
  // eztree_export.mjs's (same files, same meta).
  const fruitSpec = overrides && overrides._fruit;
  const flowerSpec = overrides && overrides._flower;
  // Crown-centred leaf normals (crown_normals.mjs), only when the overrides ask for them.
  const normalsSpec = foliageNormalsSpec(overrides && overrides._foliage_normals);
  const frames = fruitSpec || flowerSpec ? installFrameCapture(t) : null;
  t.generate();
  const name = outName || preset.toLowerCase().replace(/\s+/g, '_');
  const meta = { preset, seed: Number(seedArg), generator: '@dgreenheck/ez-tree@1.1.0', parts: {} };
  if (overrides) meta.overrides = overrides;
  const meshes = [];
  t.traverse((o) => { if (o.isMesh) meshes.push(o); });
  // The first mesh is the branches, the second the leaves (Tree adds them in that order).
  let H = 0;
  ['branches', 'leaves'].forEach((part, i) => {
    const g = meshes[i].geometry;
    const files = {};
    for (const a of ['position', 'normal', 'uv']) {
      let arr = Float32Array.from(g.attributes[a].array);
      if (part === 'leaves' && a === 'normal' && normalsSpec) {
        arr = crownNormals(Float32Array.from(g.attributes.position.array), arr, normalsSpec.blend);
      }
      // glTF puts v = 0 at the image's top row; three.js (flipY) at its bottom. EZ-Tree's leaf
      // quad has v = 0 at the stem, and the leaf textures have the stem at the bottom, so the
      // leaves part is written as 1 - v (tree library 1.32.0; before, leaves drew upside down).
      if (part === 'leaves' && a === 'uv') for (let k = 1; k < arr.length; k += 2) arr[k] = 1 - arr[k];
      const f = `${name}.${part}.${a}.bin`;
      writeFileSync(join(outDir, f), Buffer.from(arr.buffer));
      files[a] = f;
      if (a === 'position') for (let k = 1; k < arr.length; k += 3) H = Math.max(H, arr[k]);
    }
    const idx = g.index ? Uint32Array.from(g.index.array)
      : Uint32Array.from({ length: g.attributes.position.count }, (_, k) => k);
    const fi = `${name}.${part}.index.bin`;
    writeFileSync(join(outDir, fi), Buffer.from(idx.buffer));
    files.index = fi;
    meta.parts[part] = { vertices: g.attributes.position.count, triangles: idx.length / 3, files };
  });
  if (normalsSpec) meta.foliage_normals = { ...normalsSpec, applied: true };
  if (frames) {
    // Frames of the trunk (level 0 and its leader continuations) and the level-1 limbs.
    const all = frames.map(frameRecord);
    const fr = all.filter((f) => f.level <= 1);
    const frFile = `${name}.frames.json`;
    writeFileSync(join(outDir, frFile), JSON.stringify({ export_height: H, frames: fr }));
    meta.frames = frFile;
    // The fruit part, then the flower part (a raceme or other flower geometry shown in the
    // blossom window), each with its own seeded RNG.
    for (const [spec, prefix, flag] of [[fruitSpec, 'fruit', 'fruit'], [flowerSpec, 'flower', 'flower']]) {
      if (!spec) continue;
      const r = buildFruit(spec, all, H, Number(seedArg));
      const part = `${prefix}_${spec.kind}`;
      const files = {};
      const flat = { position: r.P.flatMap((v) => [v.x, v.y, v.z]), normal: r.N.flatMap((v) => [v.x, v.y, v.z]), uv: r.UV.flat() };
      for (const a of ['position', 'normal', 'uv']) {
        const f = `${name}.${part}.${a}.bin`;
        writeFileSync(join(outDir, f), Buffer.from(Float32Array.from(flat[a]).buffer));
        files[a] = f;
      }
      const fi = `${name}.${part}.index.bin`;
      writeFileSync(join(outDir, fi), Buffer.from(Uint32Array.from(r.I.flat()).buffer));
      files.index = fi;
      meta.parts[part] = { vertices: r.P.length, triangles: r.I.length, files, [flag]: true,
        kind: spec.kind,
        count: r.placed, requested: spec.count, by_placement: r.counts };
      meta[prefix] = { spec, ...r.info };
    }
  }
  writeFileSync(join(outDir, `${name}.json`), JSON.stringify(meta, null, 2));
  console.log(name, ...Object.entries(meta.parts).map(([k, v]) => `${k}=${v.triangles}`),
    ...[[fruitSpec, 'fruit'], [flowerSpec, 'flower']].filter(([sp]) => sp)
      .map(([sp, p]) => JSON.stringify(meta.parts[`${p}_${sp.kind}`].by_placement)));
}
