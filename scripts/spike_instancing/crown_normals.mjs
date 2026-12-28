// SPDX-License-Identifier: AGPL-3.0-or-later
// Crown-centred foliage normals for exported EZ-Tree models (fine-needle form; owner, hub #65,
// 28 Dec 2026). The same rule as three_dgeo_tiles.vegetation.needles.crown_normals: each leaf
// vertex's normal is turned towards the unit vector from the leaf-vertex centroid to the vertex,
// by `blend` (1: fully radial), then renormalised. Sums are in double precision; the result is
// float32, as the exporter writes it.
//
// As a script (for the shared fixture test): node crown_normals.mjs <in.json> <out.json>
// where in.json is {"positions": [[x, y, z], ...], "normals": [[x, y, z], ...], "blend": b}
// and out.json receives {"normals": [[x, y, z], ...]}.
import { readFileSync, writeFileSync } from 'node:fs';
import { argv } from 'node:process';
import { fileURLToPath } from 'node:url';

/** Validate an `_foliage_normals` overrides value; returns {mode, blend} or null. */
export function foliageNormalsSpec(v) {
  if (v === undefined || v === null) return null;
  const spec = typeof v === 'string' ? { mode: v } : { ...v };
  if (spec.mode !== 'crown') throw new Error(`_foliage_normals: unknown mode ${JSON.stringify(spec.mode)}`);
  spec.blend = spec.blend === undefined ? 1.0 : Number(spec.blend);
  if (!(spec.blend >= 0 && spec.blend <= 1)) throw new Error(`_foliage_normals: blend must be within 0 and 1, not ${v.blend}`);
  return { mode: 'crown', blend: spec.blend };
}

/**
 * Crown-centred normals.
 * @param {Float32Array} positions xyz per vertex
 * @param {Float32Array} normals xyz per vertex
 * @param {number} blend 0..1
 * @returns {Float32Array} the new normals
 */
export function crownNormals(positions, normals, blend = 1.0) {
  if (!(blend >= 0 && blend <= 1)) throw new Error(`blend must be within 0 and 1, not ${blend}`);
  const n = positions.length / 3;
  let cx = 0, cy = 0, cz = 0;
  for (let i = 0; i < n; i++) { cx += positions[3 * i]; cy += positions[3 * i + 1]; cz += positions[3 * i + 2]; }
  if (n > 0) { cx /= n; cy /= n; cz /= n; }
  const out = new Float32Array(normals.length);
  for (let i = 0; i < n; i++) {
    let rx = positions[3 * i] - cx, ry = positions[3 * i + 1] - cy, rz = positions[3 * i + 2] - cz;
    const r = Math.max(Math.hypot(rx, ry, rz), 1e-12);
    rx /= r; ry /= r; rz /= r;
    let x = (1 - blend) * normals[3 * i] + blend * rx;
    let y = (1 - blend) * normals[3 * i + 1] + blend * ry;
    let z = (1 - blend) * normals[3 * i + 2] + blend * rz;
    const m = Math.max(Math.hypot(x, y, z), 1e-12);
    out[3 * i] = x / m; out[3 * i + 1] = y / m; out[3 * i + 2] = z / m;
  }
  return out;
}

if (argv[1] && fileURLToPath(import.meta.url) === argv[1]) {
  const [inFile, outFile] = argv.slice(2);
  const d = JSON.parse(readFileSync(inFile, 'utf8'));
  const out = crownNormals(Float32Array.from(d.positions.flat()), Float32Array.from(d.normals.flat()), d.blend ?? 1.0);
  const rows = [];
  for (let i = 0; i < out.length; i += 3) rows.push([out[i], out[i + 1], out[i + 2]]);
  writeFileSync(outFile, JSON.stringify({ normals: rows }));
}
