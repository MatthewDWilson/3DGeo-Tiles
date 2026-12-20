# Catalogue

What a 3DGeo-Tiles product can contain, layer by layer. Each catalogue entry gives:
- an example render;
- when the entry is used;
- its source data;
- the method, with links to [METHODS](../METHODS.md) and the ADRs.

| Layer | Catalogue | Contents |
|---|---|---|
| Buildings | [buildings.md](buildings.md) | reconstruction levels (LoD2.2, LoD1.2, LoD1) and their shares per site; roof forms; facade groups, archetypes, wall fitting and the Sonoran set; measured and generated colours; official 3D buildings (Luxembourg, Zurich); limits |

All catalogue renders use the fixed camera, sun and exposure of the E3 render comparisons ([ADR 0085](../decisions/0085-render-comparisons-per-context.md)). The images are in `img/<layer>/`.
