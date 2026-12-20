// SPDX-License-Identifier: AGPL-3.0-or-later
// Export EZ-Tree geometry (branches and leaves) for the instancing spike (ADR 0082).
// Usage: node export.mjs <out-dir> <seed> <preset>[=<overrides.json>[:<name>]] [...]
// An overrides file holds a partial EZ-Tree options object merged over the preset
// (A2, ADR 0088: the retuned pine); <name> names the output (default: the preset).
// Writes <name>.json (counts, bounds) and <name>.<part>.<attr>.bin (little-endian).
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

globalThis.document = {
  createElementNS: () => ({ addEventListener() {}, removeEventListener() {}, style: {} }),
};
const { Tree } = await import('@dgreenheck/ez-tree');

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

for (const arg of presets) {
  const [preset, spec] = arg.split('=');
  const [overridesFile, outName] = spec ? spec.split(':') : [null, null];
  const overrides = overridesFile ? JSON.parse(readFileSync(overridesFile, 'utf8')) : null;
  const t = new Tree();
  t.loadPreset(preset);
  if (overrides) merge(t.options, Object.fromEntries(Object.entries(overrides).filter(([k]) => !k.startsWith('_'))));
  t.options.seed = Number(seedArg);
  t.generate();
  const name = outName || preset.toLowerCase().replace(/\s+/g, '_');
  const meta = { preset, seed: Number(seedArg), generator: '@dgreenheck/ez-tree@1.1.0', parts: {} };
  if (overrides) meta.overrides = overrides;
  const meshes = [];
  t.traverse((o) => { if (o.isMesh) meshes.push(o); });
  // The first mesh is the branches, the second the leaves (Tree adds them in that order).
  ['branches', 'leaves'].forEach((part, i) => {
    const g = meshes[i].geometry;
    const files = {};
    for (const a of ['position', 'normal', 'uv']) {
      const arr = Float32Array.from(g.attributes[a].array);
      const f = `${name}.${part}.${a}.bin`;
      writeFileSync(join(outDir, f), Buffer.from(arr.buffer));
      files[a] = f;
    }
    const idx = g.index ? Uint32Array.from(g.index.array)
      : Uint32Array.from({ length: g.attributes.position.count }, (_, k) => k);
    const fi = `${name}.${part}.index.bin`;
    writeFileSync(join(outDir, fi), Buffer.from(idx.buffer));
    files.index = fi;
    meta.parts[part] = { vertices: g.attributes.position.count, triangles: idx.length / 3, files };
  });
  writeFileSync(join(outDir, `${name}.json`), JSON.stringify(meta, null, 2));
  console.log(name, meta.parts.branches.triangles, meta.parts.leaves.triangles);
}
