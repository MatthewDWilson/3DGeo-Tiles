# Spike: empty tileset nodes in Giro3D (ADR 0025)

This is not part of the build or CI. It reproduces the evidence in ADR 0025.

```bash
cd tools/spikes/giro3d-empty-nodes
npm install                       # Giro3D 3.0.0, 3d-tiles-renderer 0.5.3, three 0.180.0
python variants.py <product dir> site ../../../viewer/viewpoints.json park-domain
ln -s <product dir>/layers/buildings site/bld
(cd site && python -m http.server 8765 --bind 127.0.0.1) &
node sweep.mjs http://127.0.0.1:8765 16 site/view.json strict       # expect 0 differing
node sweep.mjs http://127.0.0.1:8765 16 site/view.json stricthalf   # the control: differences
```

`sweep.mjs` runs the 3d-tiles-renderer traversal headless; tile content is stubbed, because only the traversal matters. It compares the visible tiles of `collapsed` and the chosen variant at 164 camera positions: four headings, 100–420 m from the viewpoint target.
