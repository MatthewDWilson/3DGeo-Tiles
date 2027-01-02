# tools

- `node/`: pinned Node tools (`3d-tiles-validator` 0.6.1, `@gltf-transform/cli` 4.5.1). Install with `pixi run node-install` (`npm ci` against `package-lock.json`). Run the validator through `pixi run 3dgeo-tiles validate <tileset.json>`, which fails on any error. **The validator CLI itself exits 0 even when it reports errors**, so do not call it directly in scripts that rely on the exit code.
- `bin/` (git-ignored): pinned binaries such as roofer (M6, `scripts/install_roofer.sh`).
