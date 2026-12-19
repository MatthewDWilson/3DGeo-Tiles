// SPDX-License-Identifier: AGPL-3.0-or-later
// Export EZ-Tree geometry (branches and leaves) for the instancing spike (ADR 0082).
// Usage: node export.mjs <out-dir> <seed> <preset> [<preset> ...]
// Writes <name>.json (counts, bounds) and <name>.<part>.<attr>.bin (little-endian).
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

globalThis.document = {
  createElementNS: () => ({ addEventListener() {}, removeEventListener() {}, style: {} }),
};
const { Tree } = await import('@dgreenheck/ez-tree');

const [outDir, seedArg, ...presets] = process.argv.slice(2);
mkdirSync(outDir, { recursive: true });
for (const preset of presets) {
  const t = new Tree();
  t.loadPreset(preset);
  t.options.seed = Number(seedArg);
  t.generate();
  const name = preset.toLowerCase().replace(/\s+/g, '_');
  const meta = { preset, seed: Number(seedArg), generator: '@dgreenheck/ez-tree@1.1.0', parts: {} };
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
