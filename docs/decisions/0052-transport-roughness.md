# ADR 0052: Transport uses every roughness in the style

- **Status:** accepted. The human chose option A on issue 5 (2026-12-15), which named the change "one transport material per distinct roughness". This amends plan §5.4 ("a shared PBR material per layer") for the transport layer, after M9, with that approval.

## Context
The style's `road` section sets a roughness for every surface class, for unpaved surfaces, for bridge structures, rail tracks and sleepers. The schema requires them, but the transport stage used only `road.default.roughness` for one material per tile (`docs/METHODS.md`, transport limitations). The options on issue 5 were: A, honour them; B, remove them from the schema; C, keep them documented as reserved.

## Decisions
1. **Roughness per piece:** a road surface takes `road.unpaved.roughness` when its `road_surface` is unpaved, else `road.surface_by_class.<class>.roughness`, else `road.default.roughness`. Bridge structures, rail tracks and sleepers take `road.bridge_structure`, `road.rail_track` and `road.rail_sleeper`; markings keep the default.
2. **Materials:** one material per distinct roughness. The default one keeps the name `transport`; the others are `transport-r<hundredths>` (for example `transport-r60`). Equal values share a material, so the shipped styles (roads 0.95, structures and sleepers 0.9, rails 0.6) give at most three: `transport`, `transport-r90`, `transport-r60`.
3. **Primitives:** `surface_glb` writes one primitive per material, the default first, then the others by name. Every primitive indexes the tile's one property table, and every primitive's `EXT_mesh_features` label is the layer's (`transport`), as in buildings: labels must be identifiers, and a first build with the material names (`transport-r90`) failed the validator. Tiles with only the default material are unchanged, and so are the water and vegetation layers, which use one material.
4. `TransportStage.algorithm_version` 11.

## Consequences
- Default products change: bridge sides and sleepers are slightly less rough, and rail tracks noticeably shinier (0.6). This is a MINOR release (0.2.0).
- Tests: `test_transport_materials_follow_the_style_roughness`, `test_surface_glb_writes_one_primitive_per_material`.
