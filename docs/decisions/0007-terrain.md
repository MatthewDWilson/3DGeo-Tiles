# ADR 0007: Terrain as textured GLB content meshed with pymartini

- **Status:** Accepted (2026-12-09, M1)
- **Plan:** D11, D12, §6.4

## Decision
Terrain is 3D Tiles GLB content (unlit, orthophoto-textured, with skirts), meshed per cell with pymartini RTIN on 257×257 nodes from the 1 m LINZ DEM. `geometricError` is the measured maximum deviation. Quantized-mesh is backlog.
