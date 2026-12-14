// SPDX-License-Identifier: AGPL-3.0-or-later
globalThis.window = globalThis; globalThis.requestAnimationFrame ??= (f) => setTimeout(() => f(performance.now()), 16); globalThis.cancelAnimationFrame ??= clearTimeout;
globalThis.location ??= new URL("http://127.0.0.1:" + (process.argv[6] || "8765") + "/index.html");
// Headless traversal with 3d-tiles-renderer 0.5.3 (the library inside Giro3D 3.0.0).
const { TilesRenderer } = await import("3d-tiles-renderer"); // from '3d-tiles-renderer';
import { PerspectiveCamera, Vector3, Group } from 'three';
import fs from 'node:fs';
const [base, errorTarget] = [process.argv[2], Number(process.argv[3])];
const view = JSON.parse(fs.readFileSync(process.argv[4]));
async function run(variant, d, hd = 0) {
  const tiles = new TilesRenderer(`${base}/${variant}.json`);
  tiles.errorTarget = errorTarget;
  tiles.parseTile = async (buffer, tile) => { const e = tile.engineData; e.scene = new Group(); e.materials = []; e.geometry = []; e.textures = []; e.metadata = null; };
  const cam = new PerspectiveCamera(60, 1280 / 800, 1, 1e7);
  const t = new Vector3(...view.tgt), c = new Vector3(...view.cam);
  const dir = c.clone().sub(t).normalize().applyAxisAngle(t.clone().normalize(), hd * Math.PI / 180);
  cam.position.copy(t.clone().add(dir.multiplyScalar(d)));
  cam.up.copy(cam.position.clone().normalize()); cam.lookAt(t); cam.updateMatrixWorld();
  tiles.setCamera(cam); tiles.setResolution(cam, 1280, 800);
  let quiet = 0;
  for (let i = 0; i < 400 && quiet < 5; i++) {
    tiles.update();
    await new Promise((r) => setTimeout(r, 50));
    const s = tiles.stats;
    quiet = s.downloading === 0 && s.parsing === 0 ? quiet + 1 : 0;
  }
  const vis = [...tiles.visibleTiles].map((x) => x.extras?.tile_id || '?').sort();
  const act = [...tiles.activeTiles].map((x) => x.extras?.tile_id || '?').sort();
  tiles.dispose();
  return { vis, act };
}
let n = 0, diff = 0;
for (const hd of [0, 90, 180, 270]) {
  for (let d = 100; d <= 420; d += 8) {
    const a = await run('collapsed', d, hd), b = await run(process.argv[5] || 'strict', d, hd);
    n++;
    const va = a.vis.join(','), vb = b.vis.join(',');
    if (va !== vb) {
      diff++;
      const missing = a.vis.filter((x) => !b.vis.includes(x));
      console.log('DIFF', hd, d, 'collapsed', a.vis.length, 'strict', b.vis.length, 'missing in strict', missing.join(' '));
    }
  }
}
console.log('positions', n, 'differing', diff);
