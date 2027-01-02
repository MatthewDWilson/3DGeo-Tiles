# ADR 0023: Water lines as narrow channels

- **Status:** accepted
- **Date:** 2026-12-11
- **Context:** M10 item 4, "water lines as narrow channels". Up to M10, Overture water lines (streams, drains, ditches) were not meshed. The water QA listed the ones that no polygon covers: 14 lines, 1,057.5 m, in the Kaiapoi POC.

## Decisions

1. **Buffer to a class width.** Every water line in the AOI is buffered to a width set by its Overture class, with flat ends and round joins, and clipped to the AOI. The widths are in `pipeline.yml`, `water.channel_width_m`, because they describe geometry, not appearance: stream 3 m, river 8 m, canal 6 m, drain 2 m, ditch 1.5 m, default 2 m.
2. **Polygons win.** Polygons and channels go through the same `non_overlapping` pass: polygons first, in `feature_id` order, then channels in `feature_id` order. A channel therefore stops at the edge of the river or pond it flows into, and gives way at crossings to channels placed before it. Slivers under 2 m² are dropped. A line wholly inside a polygon produces no channel; this is the case for the fixture's two river lines.
3. **Draped, not flat.** A channel slopes, so it has no single level. It is draped on the rendered terrain with the transport drape (ADR 0017): Z = max(bilinear DEM, L3 terrain) + 0.05 m, followed by the lift passes. It uses the same material, colour and alpha as the other water.
4. **Attributes.**
   - Channels are `feature_type = water` with the line's own `feature_id` and class.
   - `level_source = dem_drape`, a new value, documented in the companion field description, with `height_confidence` 0.3.
   - `water_level_m` is the median of the draped surface minus the offset.
   - `surface_elev_at_point_m` and `terrain_above_share` are null, because a single level means nothing for a draped surface.
   - `reconstruction_method` reads "channel W m wide from the water line, draped on the terrain + 0.05 m"; `reconstruction_params` records the width.
   - The output contract (§5.4–5.6) is unchanged: the same layer, properties and companion columns.
5. **QA.**
   - The summary adds `channels` and `channel_area_m2`, and `water_polygons` now counts polygons only.
   - Gap lines are now measured against polygons and channels together, so they report lines that are still not represented.
   - The terrain-coverage shares stay polygon-only, so they remain comparable with earlier builds; draped channels sit at the offset by construction.

## Evidence (Kaiapoi POC)

| | Before (bridges product `97bb7ffa`) | Channels |
|---|---|---|
| Water features | 10 polygons | 10 polygons + 14 channels (2,374 m²) |
| Gap lines | 14 (1,057.5 m) | 0 |
| Water tiles | 14 | 15 |
| Water GLBs | 3.19 MB (max 439 KB) | 3.29 MB (max 453 KB) |
| Product | 207.6 MB | 207.7 MB |
| Validator | 0 errors | 0 errors |

- **Screenshots:** `docs/evidence/m10/water/before-after.jpg` shows the three largest channels (two drains and a stream) from 45 m. Each channel follows the drain or swale visible in the ortho, sits on the terrain without gaps or z-fighting, and meets the road crossing at the top of the second view.

## Limitations

- **Widths are by class, not measured.** A drain that is really 4 m wide shows as 2 m. Measuring the width from LiDAR class 9 or the DEM cross-section is possible later.
- **Culverts:** where a drain passes under a road, the road (+0.15 m) is drawn over the channel (+0.05 m), which is the right look; but the channel is not cut at the culvert.
