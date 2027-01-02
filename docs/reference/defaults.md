# Settings and their defaults

Every setting in `config/pipeline.yml`, with its default and the reason the file gives
for it. ADR numbers and plan sections are the evidence. A changed default is recorded
in an ADR with a build before and after it (v1.0 plan, V1).

This page is written by `python scripts/defaults_table.py`, and a unit test fails when it
is out of date. Style values (colours, archetypes, seeds, building styles) are in the
style profile, `styles/default.json`. Source choices are in each site's profile.

## Optional features

Optional features are off by default, so a default product shows what the sources
observe and what the plan requires. Each is turned on by a setting, the style or a build
option.

| Feature | Default | Turned on by | Why it is off |
|---|---|---|---|
| Detailed trees up close (ADR 0082, 0086, 0101) | off | `vegetation.instancing.enabled: true`; the `detailed` preset, `--detail` and `--season` set it | Needs the tree library (about 260 MB to fetch), and products link to its models. |
| Seasons (ADR 0104) | off | a style with a season block; `build --season` | Turns on the detailed trees, so products are much larger. On top of the `detailed` preset it adds about 5% at Kaiapoi. |
| Building styles by region (ADR 0144) | off | `build --style auto` | Styles are opt-in, never a region's default (owner). |
| The `detailed` preset (ADR 0155) | off | `build --style detailed` | The default style plus street detail (pavements, kerbs, furniture, facade detail, water surface), building styles by region and the tree library's models. About 39% larger at Kaiapoi. Needs the tree library (`3dgeo-tiles fetch-library`). No seasons, no vehicles: each has its own switch ([how to combine them](../detail.md)). |
| Street detail on a regional style (ADR 0155) | off | `build --style styles/<region>.json --detail` | Adds the preset's street detail to a style that keeps its own look. |
| Vehicles (ADR 0155) | off | `build --vehicles` | Parked cars in mapped spaces, car parks and at the kerb, for a style with street furniture (for example `--style detailed`). Left out of the preset as transitory. |
| Street furniture (ADR 0112) | off | a style with a `furniture` section | Mostly modelled, not observed. |
| Ground cover tufts (ADR 0135) | off | a style with a ground cover section, or `vegetation.species_from_land: true` | Modelled detail. |
| Species from land cover (ADR 0151) | off | `vegetation.species_from_land: true` | Changes the trees drawn and adds low plants. It needs land cover sources, a list of named trees, or both. |
| City model files (ADR 0053, 0054) | off | `build --citymodel` | An extra product (CityJSON, and CityGML with `--citymodel-xml`). |
| Feature table as a GeoPackage | off | `build --gpkg` | An extra file; the Parquet table is always written. |
| Mid-level canopy surfaces (ADR 0049) | **on** | `vegetation.mid_canopy.enabled` | Standard since #52. |
| Hedge leaf cards (ADR 0102) | **on** | `barriers.hedge_cards.enabled` | Standard. |

`vegetation.species_from_land` is not written in `config/pipeline.yml`: the code reads
it as `false` when it is absent. Every other switch above is in the file or the style.


## Every setting

| Setting | Default | Reason and evidence |
|---|---|---|
| `halo_m` | `50` | Pipeline parameters (plan §5.2, §5.3, §5.8, §6). Starting values; consumed from M4. Changing a stage's section changes that stage's fingerprint. |
| `terrain` | *(section)* | — |
| `terrain.grid_nodes` | `257` | — |
| `terrain.martini_max_error_m` | `{0: 4.0, 1: 1.5, 2: 0.5, 3: 0.15}` | — |
| `terrain.texture_px` | `{0: 1024, 1: 1024, 2: 1024, 3: 2048}` | — |
| `terrain.jpeg_quality` | `85` | — |
| `terrain.texture` | `procedural` | procedural: generated from OSM land classes with the ortho as evidence (ADR 0033, style section `ground`); ortho: the orthophoto itself. |
| `terrain.skirt_min_m` | `1.0` | skirt depth = max(this, 2 x measured error) |
| `terrain.under_surfaces` | `{enabled: true, road_buffer_m: 8.0, water_buffer_m: 5.0}` | Coarse levels (L0-L2) are lowered to the DEM inside these corridors, so a coarse tile never covers roads or water draped on the leaf terrain (ADR 0030). |
| `terrain.qa` | `{rmse_m: 0.15, p95_m: 0.35, outlier_m: 1.0, outlier_share_max: 0.01}` | L3 mesh vs LiDAR ground points: RMSE and P95 over the points within outlier_m of the mesh; the share beyond it has its own limit (ADR 0043, #49 option B). |
| `gltf` | `{quantize: true, meshopt: true}` | How every layer GLB stores vertex data (ADR 0026). quantize: KHR_mesh_quantization (SHORT positions, BYTE normals); meshopt: EXT_meshopt_compression on vertex and index data. |
| `buildings` | *(section)* | plan §6.5, §6.6; roofer pinned in ADR 0016 |
| `buildings.archetypes` | *(section)* | Building archetypes (ADR 0075): from the mapped class, the land use under the footprint, the context label and the form (area, LiDAR height, floors, shared walls). |
| `buildings.archetypes.adjacency_tol_m` | `0.5` | outline within this of another footprint is shared |
| `buildings.archetypes.storey_m` | `3.0` | floors from height where none are mapped |
| `buildings.archetypes.outbuilding_max_m2` | `40.0` | with outbuilding_max_h_m: garages and sheds |
| `buildings.archetypes.outbuilding_max_h_m` | `4.5` | — |
| `buildings.archetypes.house_max_m2` | `450.0` | larger residential footprints are apartment blocks |
| `buildings.archetypes.apartment_min_floors` | `3.5` | — |
| `buildings.archetypes.attached_min_share` | `0.1` | shared-wall share for terraces and semis |
| `buildings.archetypes.midrise_min_floors` | `4` | — |
| `buildings.archetypes.tower_min_h_m` | `40.0` | — |
| `buildings.archetypes.label_max_m2` | `3000.0` | a context label alone decides footprints up to this |
| `buildings.walls` | *(section)* | Facades fitted to the walls (ADR 0078, plan C3; near-LOD textured tiles only): whole bays per wall face, whole storeys to the eaves, and no openings on party walls. |
| `buildings.walls.fit` | `true` | — |
| `buildings.walls.party_tol_m` | `0.5` | footprints this close share a wall |
| `buildings.walls.party_reach_m` | `0.75` | a wall this close to a shared outline is shared there |
| `buildings.walls.party_bay_share` | `0.25` | a bay with at least this share of it shared has no window |
| `buildings.walls.face_angle_deg` | `2.0` | wall triangles in one face: direction within this ... |
| `buildings.walls.face_offset_m` | `0.25` | ... and plane offset within this |
| `buildings.walls.min_bay_share` | `0.5` | faces shorter than this share of a bay are plain |
| `buildings.walls.min_eaves_share` | `0.6` | faces lower than this share of a storey don't set the eaves |
| `buildings.walls.vertical_max_nz` | `0.3` | \|normal z\| above this is not a wall |
| `buildings.walls.top_fit_share` | `0.65` | with a style pack: a cut top window is fitted into this share of a storey or more |
| `buildings.roofer_version` | `1.1.0-beta.2` | — |
| `buildings.roofer_sha256` | `d9535d349c20ec87e2b7525e9bbe48b84a5913d67c65e77005a855eecb1b17a1` | — |
| `buildings.surface_check` | `{over_m: 5.0, margin_m: 1.0, max_point_share: 0.5}` | Cranes and stray points (ADR 0016, amended): a roofer model more than over_m above the highest surface model (DSM) cell of its footprint. If at most max_point_share of its LiDAR building points are more than margin_m above that cell, roofer runs again without them; with a larger share the building is newer than the DSM and is kept. null: off. |
| `buildings.solid_roofs` | `{tree_classes: [3, 4, 5], neighbours: 16, flat_m: 0.08, link_m: 0.8, min_area_m2: 4.0, reach_m: 0.6, min_multi_share: 0.4, min_ground_share: 0.5, only_trees_max_m2: 200.0, see_through: [greenhouse], min_leaf_share: 0.15, max_beyond_m: 2.0, max_beyond_share: 0.02, over_m: 2.0, min_over_leaf_share: 0.45, near_tree_m: 2.0, min_near_tree_share: 0.2}` | Trees over a roof (ADR 0016), where the survey has none of tree_classes. A building point is kept if it lies within reach_m of a smooth surface of at least min_area_m2, made of points whose `neighbours` nearest lie within flat_m (RMS) of a plane. With no such surface, an outline where at least min_multi_share of the points are from pulses with several echoes (leaves) has no visible roof; with ground seen under min_ground_share of it, only trees stand there, and `unobserved` applies. A building keeps all its points where fewer than min_leaf_share of those over its solid roof have several echoes: a spire or a tower, not leaves. Where leaves are left out, the ground under them is too, or roofer cuts the building there; if faces more than max_beyond_m above or below the roof points then cover more than max_beyond_share of the outline, the building is made again with its ground, and the better model stays. Where the survey has tree_classes, only a roof more than over_m above its solid part is made again, without the leaves: only if min_over_leaf_share of them have several echoes and min_near_tree_share are within near_tree_m of a point of those classes, as a chimney has no tree beside it (over_m null: none is). null: off. |
| `buildings.under_trees` | `{min_tree_share: 0.5, min_area_m2: 2.0, min_roof_share: 0.2, small_m2: 50.0, small_height_m: 3.0}` | Small buildings under trees (ADR 0016). Where the survey has tree_classes: with no roof points and trees over at least min_tree_share of the outline, the surface model shows the trees. The height is then the lowest solid surface (as above, but from min_area_m2) among the tree points, over at least min_roof_share of the outline; else the mapped or the default height (small_height_m for an outline under small_m2: a shed or a garage), never above the trees. Where it has none: the same for the outlines in which solid_roofs found no roof. null: the surface model's height. |
| `buildings.deck_check` | `{reach_m: 6.0, min_height_m: 5.0, below_m: 2.0, gap_m: 6.0, max_gap_share: 0.02, above_m: 4.0, max_above_share: 0.1, level_m: 1.5, min_level_share: 0.5, max_away_share: 0.1, min_points: 20}` | Buildings under a mapped bridge (ADR 0016, #381): the points from the deck up are left out when the gap_m below it is empty, and the roof is made again. Null: no check. |
| `buildings.bridge_roof` | `{mode: drop, min_share: 0.8, min_height_m: 3.0, margin_m: 2.0}` | Open roofs that stand on a bridge (ADR 0016): left out, because a footprint is drawn as walls down to the ground. min_share: of the roof on the bridge, within margin_m of its edge; min_height_m: the deck above the ground. keep: drawn as any other footprint. |
| `buildings.unobserved` | `{mode: drop, max_height_m: 1.0, dsm_conflict_m: null, conflict_mode: flag, procedural_radius_m: 150}` | Footprints the LiDAR does not confirm (ADR 0016 item 14, ADR 0042, #54): - no building (LOD1 from the DSM, under max_height_m tall): `mode`; - a roofer roof the DSM disagrees with by more than dsm_conflict_m (median: tree canopy, a bridge, a building site): `conflict_mode`. Off (null) by default: in NZ and Zurich these are mostly tall or complex buildings roofer gets wrong, not missing ones; Luxembourg's profile turns it on for the footprints the official buildings leave (ADR 0042). drop: left out; flag: kept, height_source=not_observed (missing data); procedural: a block as tall as the median observed building within procedural_radius_m. |
| `buildings.newer_footprint` | `{mode: use, min_ratio: 2.0}` | Latest source wins (#39, ADR 0045): a footprint record edited after the LiDAR capture that gives a height at least min_ratio times the LiDAR's becomes an LoD1 block at the record's height (height_source overture). Off where no source dates the LiDAR. |
| `buildings.street_conflict` | `{mode: drop, min_share: 0.25}` | Public streets win over footprints with at least min_share on them (ADR 0035). |
| `buildings.official` | `{replace_min_share: 0.5}` | Official 3D buildings (sources with role buildings_3d, ADR 0042) come first, in their priority order; an Overture footprint with at least replace_min_share of its area under them is dropped, the rest are reconstructed with roofer as before. |
| `buildings.qa` | `{lod22_share_min: 0.80, lod22_share_warn: 0.70, roof_dsm_median_abs_m: 0.5, roof_dsm_official_median_abs_m: 1.0, min_area_m2: 30}` | roof_dsm: roofs roofer reconstructs; roof_dsm_official: official 3D buildings, kept as published (an independent survey; the human, #54). |
| `transport` | *(section)* | plan §6.7 roads; widths and colours come from the style profile (§5.10) |
| `transport.segment_m` | `2.0` | boundary densification (step 4) |
| `transport.steiner_m` | `3.0` | interior Steiner grid (step 5) |
| `transport.drape_offset_m` | `0.15` | Z = max(DEM, rendered L3 terrain) + offset (step 6, ADR 0017) |
| `transport.skip_subtypes` | `[water]` | — |
| `transport.rail` | *(section)* | Railway (ADR 0024): the ballast bed is a transport surface (style width and colour) on a grade-limited profile from the LiDAR ground; sleepers and two rails sit on it. |
| `transport.rail.gauge_m` | `{standard_gauge: 1.435, narrow_gauge: 1.067, default: 1.435}` | — |
| `transport.rail.rail_width_m` | `0.15` | — |
| `transport.rail.rail_height_m` | `0.14` | rail top above the bed (over the sleepers) |
| `transport.rail.sleeper` | *(section)* | — |
| `transport.rail.sleeper.spacing_m` | `0.7` | — |
| `transport.rail.sleeper.width_m` | `0.25` | — |
| `transport.rail.sleeper.height_m` | `0.07` | sleeper top above the bed |
| `transport.rail.sleeper.length_m` | `{standard_gauge: 2.6, narrow_gauge: 2.1, default: 2.6}` | — |
| `transport.rail.profile` | *(section)* | — |
| `transport.rail.profile.station_m` | `2.0` | — |
| `transport.rail.profile.median_window` | `11` | stations (22 m): removes isolated ground spikes |
| `transport.rail.profile.span_m` | `120.0` | dips narrower than this (rivers, underpasses) are spanned |
| `transport.rail.profile.dip_m` | `0.25` | ... where the ground is this far below the closed profile |
| `transport.rail.profile.max_grade` | `0.01` | 1 %: a railway cannot change level quickly |
| `transport.rail.profile.join_m` | `0.5` | segment ends this close to another rail part are joined (ADR 0024 amendment) |
| `transport.rail.profile.blend_m` | `60.0` | ... and ramped back into their own profile over this, or longer (adding at most half of max_grade) |
| `transport.rail.profile.branch_step_max_m` | `1.5` | a branch end further than this from the main line's height is a level crossing: left alone |
| `transport.bridges` | *(section)* | Bridge decks (ADR 0020): profile from the LiDAR DSM along Overture level/is_bridge ranges. |
| `transport.bridges.station_m` | `2.0` | profile station spacing along the centreline |
| `transport.bridges.sample_half_width_m` | `1.5` | DSM samples across the deck (at most a quarter of the width) |
| `transport.bridges.median_window` | `5` | rolling median over this many stations |
| `transport.bridges.end_pin_m` | `1.0` | a deck end this close to the DEM is joined to the ground |
| `transport.bridges.max_extend_m` | `15.0` | a higher end is moved up to this far to the abutment |
| `transport.bridges.max_grade` | `0.08` | deck slope limit: removes what the DSM sees above the deck |
| `transport.bridges.max_grade_marked` | `0.12` | the same for decks that the survey marks as a bridge |
| `transport.bridges.max_grade_stairs` | `0.8` | the same for stairs mapped as a bridge |
| `transport.bridges.crossing` | `{max_length_m: 20.0, end_clearance_m: 0.5, end_reach_m: 8.0, building_clear_m: 2.0}` | A short bridge that meets a road on the ground at both ends starts and ends there: under trees the DSM is the treetops. building_clear_m: not one that ends this close to a building. |
| `transport.bridges.thickness_m` | `1.0` | skirt and underside depth below the deck top |
| `transport.bridges.ground_cut_below_m` | `2.0` | ground roads are cut under deck parts lower than this |
| `transport.stairs` | `{riser_m: 0.17, max_riser_m: 0.25, min_going_m: 0.25, min_climb_m: 0.12, max_tilt_m: 0.5}` | Steps on paths mapped as stairs (ADR 0020): a new one where the surface has risen by about riser_m. Where that gives treads shorter than min_going_m, the steps are higher, up to max_riser_m, and only then shorter. None where a flight climbs less than min_climb_m, or where the surface tilts sideways by more than max_tilt_m: that is a wall or a bank. null: a smooth ramp. |
| `transport.priority` | `[motorway, trunk, primary, secondary, tertiary, residential, living_street, unclassified, unknown, service, track, cycleway, pedestrian, footway, path, steps]` | — |
| `water` | *(section)* | plan §6.7; colour, alpha and roughness come from the style profile |
| `water.min_class9_points` | `20` | — |
| `water.connected_level` | `{min_points_m2: 0.05, agree_m: 0.2}` | A body with fewer class-9 points per m2 than this takes the level of the denser water it touches (ADR 0017), if that is at least two bodies whose levels agree with each other within agree_m. Otherwise it keeps its own. null: off. |
| `water.surface_offset_m` | `0.05` | — |
| `water.segment_m` | `2.0` | vertex spacing where the surface follows the terrain (ADR 0017) |
| `water.steiner_m` | `3.0` | — |
| `water.gap_line_buffer_m` | `3.0` | a water line counts as covered when within this of a surface |
| `water.channel_width_m` | `{stream: 3.0, river: 8.0, canal: 6.0, drain: 2.0, ditch: 1.5, default: 2.0}` | Water lines become channels this wide (m), by Overture class (ADR 0023). |
| `water.dry` | *(section)* | Wet or dry per water feature (ADR 0066): a dry one is drawn as an opaque bed draped on the terrain, coloured from the ortho, instead of a water surface. Imagery evidence needs prepare.ortho.green_band and nir_band (NAIP); LiDAR evidence is the point density inside against a ring around, and the class-9 share. |
| `water.dry.ndwi_threshold` | `0.1` | NDWI above this counts as an open-water pixel |
| `water.dry.ndwi_wet_share` | `0.3` | wet at or above this share of such pixels (pools: 0.57-0.84) |
| `water.dry.ndwi_dry_share` | `0.1` | dry at or below (washes and the Santa Cruz River: <= 0.07) |
| `water.dry.min_pixels` | `20` | — |
| `water.dry.cell_m` | `1.0` | LiDAR count grid |
| `water.dry.ring_m` | `15.0` | reference ring around each feature |
| `water.dry.min_points` | `50` | — |
| `water.dry.density_wet_ratio` | `0.5` | inside/ring density at or below: wet (pools 2.4-8 vs 10-34/m2) |
| `water.dry.density_dry_ratio` | `0.8` | — |
| `water.dry.class9_wet_share` | `0.2` | — |
| `water.dry.class9_dry_share` | `0.02` | — |
| `water.dry.s2_res_m` | `10.0` | Sentinel-2 (ADR 0067), used only where there is no imagery evidence |
| `water.dry.s2_ndwi_threshold` | `0.0` | per clear scene: NDWI above this is a water pixel |
| `water.dry.s2_min_clear` | `5` | pixels with fewer clear scenes are ignored |
| `water.dry.s2_wet_freq` | `0.15` | wet at or above this water frequency (any touched pixel) |
| `water.dry.s2_dry_freq` | `0.05` | dry at or below, only with the intermittent tag |
| `water.dry_bed` | `{colour: "#c9b38a", ortho_weight: 0.8, blur_m: 2.0, roughness: 1.0}` | The bed's look until the arid style profile (step 4, D) takes it over: the colour off the ortho, and how far the vertex colours move towards the blurred ortho. |
| `barriers` | *(section)* | ADR 0038 (issue #31); types, rules and colours come from the style profile |
| `barriers.margin_m` | `30` | plots and streets are computed over the AOI plus this |
| `barriers.mesh_step_m` | `3.0` | longest span between ground samples along a line |
| `barriers.evidence` | *(section)* | photo + nDSM: a rule line becomes a hedge |
| `barriers.evidence.step_m` | `1.0` | — |
| `barriers.evidence.offset_m` | `0.75` | also sampled this far either side of the line |
| `barriers.evidence.ndsm_min_m` | `0.6` | — |
| `barriers.evidence.ndsm_max_m` | `3.5` | — |
| `barriers.evidence.exg_min` | `0.04` | excess green (2G - R - B) / (R + G + B) |
| `barriers.evidence.share_min` | `0.6` | share of samples that must agree |
| `barriers.evidence.hedge_height_m` | `[0.8, 3.0]` | — |
| `barriers.hedge_cards` | `{enabled: true, per_m2: 8.0, size_m: 0.4, push_m: 0.25}` | ADR 0102: leaf cards over each hedge (cut-out fine-leaved cards from the tree library, per_m2 per square metre of hedge surface, size_m across, up to push_m out) around an inset box core, so up close a hedge reads as foliage rather than a green wall. |
| `barriers.bridges` | `{min_share: 0.5, margin_m: 2.0, blend_m: 6.0}` | Mapped walls and fences on a bridge stand on its deck (ADR 0038, amendment of 31 December 2026): min_share of the length over decks, within margin_m of their edges; past the deck's end they return to the terrain over blend_m. |
| `vegetation` | *(section)* | plan §6.8; archetypes, colours and seeds come from the style profile |
| `vegetation.classes` | `[3, 4, 5]` | — |
| `vegetation.fallback` | *(section)* | Plan §6.8 step 1: without classes 3-5 in the AOI (3DEP Tucson; ADR 0065), class 1 points above hag_min_m and outside the footprints buffered by footprint_buffer_m. ndvi_min applies where prepare has an NDVI raster (prepare.ortho.nir_band set). |
| `vegetation.fallback.from_class` | `1` | — |
| `vegetation.fallback.hag_min_m` | `2.0` | — |
| `vegetation.fallback.footprint_buffer_m` | `1.5` | — |
| `vegetation.fallback.ndvi_min` | `0.1` | — |
| `vegetation.fallback.suspended` | `{gap_m: 3.0, cell_m: 1.0, max_neighbours: 40}` | Wires and bridge decks (ADR 0068): points above a vertical gap of gap_m in a cell_m column, with fewer than max_neighbours such points in the 3 x 3 cells around them. |
| `vegetation.fallback.min_relative_fill` | `0.25` | Poles and masts (ADR 0068): peaks whose points above half their height per m² of crown are below this share of the window's median are dropped. |
| `vegetation.chm_res_m` | `0.5` | — |
| `vegetation.margin_m` | `15` | CHM context around each L2 cell |
| `vegetation.trunk_sink_m` | `0.3` | trunk base below the rendered terrain |
| `vegetation.off_street` | `{max_move_m: 6.0}` | trunks on public streets move beside them (ADR 0035) |
| `vegetation.canopy_relief` | `{res_m: 3.0}` | patch tops follow ground + smoothed CHM on this grid (#52); {} = flat |
| `vegetation.context` | *(section)* | Vegetation contexts (ADR 0073): where each tree stands, recorded in style_choices. Riparian and street reaches from water and carriageway edges; rows of touching crowns (edge gap <= row_gap_m) at least row_min_length_m long, at most row_max_width_m wide, locally straight (minor/major variance <= row_max_spread within row_window_m) and with a median height >= row_min_height_m are shelterbelts or, near roads, avenues. |
| `vegetation.context.riparian_m` | `15.0` | — |
| `vegetation.context.street_m` | `6.0` | — |
| `vegetation.context.street_row_m` | `12.0` | — |
| `vegetation.context.wet_cell_share` | `0.5` | — |
| `vegetation.context.row_gap_m` | `3.0` | — |
| `vegetation.context.row_min_trees` | `5` | — |
| `vegetation.context.row_min_length_m` | `50.0` | — |
| `vegetation.context.row_max_width_m` | `12.0` | — |
| `vegetation.context.row_window_m` | `25.0` | — |
| `vegetation.context.row_max_spread` | `0.1` | — |
| `vegetation.context.row_min_height_m` | `6.0` | — |
| `vegetation.mid_canopy` | *(section)* | Mid-level canopy surfaces (#52, ADR 0049): a coarse 3D canopy at L1 and L2 that the trees replace at L3 (the layer refines REPLACE). Errors keep the trees' load distance. |
| `vegetation.mid_canopy.enabled` | `true` | standard (the human, #52); false keeps the L3-only layer |
| `vegetation.mid_canopy.block_res_m` | `2.0` | per-cell CHM blocks, averaged per level below |
| `vegetation.mid_canopy.min_height_m` | `2.0` | — |
| `vegetation.mid_canopy.shade` | `0.8` | crown self-shadowing the flat surface lacks (#52) |
| `vegetation.mid_canopy.root_error` | `400` | — |
| `vegetation.mid_canopy.levels` | *(section)* | — |
| `vegetation.mid_canopy.levels.1` | `{res_m: 8.0, geometric_error: 100}` | — |
| `vegetation.mid_canopy.levels.2` | `{res_m: 4.0, geometric_error: 40}` | — |
| `vegetation.leaf_habit` | `{land_cover: true}` | Instanced detail trees (ADR 0082, 0086; off): below every L3 cell, or the listed ones, models from the plant library. Not part of any default product. ADR 0104: which trees are deciduous, where the style has a season block. In order: a drawn taxon's leaf habit, a species area's deciduous_share, the Copernicus forest type (for trees of its leaf type; mixed and unknown say nothing), the style's share. |
| `vegetation.species_areas` | `null` | A user GeoJSON (CRS84) of polygons, each with species_weights (as in a style), deciduous_share (0-1) or both, for example native forest that land cover misses: species_areas: {path: ~/areas.geojson, licence: CC-BY-4.0, attribution: "..."} (also id and title). It is a source of the product: fingerprinted and credited. |
| `vegetation.instancing` | *(section)* | — |
| `vegetation.instancing.enabled` | `false` | — |
| `vegetation.instancing.cells` | `[]` | L3 tile IDs, e.g. nztm-q/3/6130/20234; empty: every cell |
| `vegetation.instancing.l3_error` | `2.0` | L3 tiles refine to the detail tiles near the camera |
| `vegetation.instancing.detail_distance_m` | `1000` | ADR 0101: the distance (m) at which the detailed trees replace the far form, in the default viewer (1080 px high, 60 degree field of view, maximum screen-space error 16); it sets the L3 error (distance / 58.5) and overrides l3_error. null: l3_error. |
| `vegetation.instancing.mid_range` | `{enabled: true, near_distance_m: 150}` | ADR 0101: a mid-range level of low-poly twins (16-58 triangles each) between the far form and the detailed trees, which then take over at near_distance_m. |
| `vegetation.instancing.max_triangles` | `2000000` | per detail tile; a fuller quarter is split again |
| `vegetation.instancing.max_depth` | `2` | splits below the L3 quarters |
| `vegetation.instancing.library` | *(section)* | — |
| `vegetation.instancing.library.mode` | `bundle` | bundle: in the product; shared: <output>/libraries (ADR 0086) |
| `vegetation.instancing.library.version` | `null` | null: the code's LIBRARY_VERSION |
| `vegetation.instancing.embed` | `false` | true: models in every tile (comparison) |
| `vegetation.instancing.only` | `null` | one model for every tree (comparison screenshots) |
| `vegetation.instancing.models_dir` | `null` | null: the library fetched with `3dgeo-tiles fetch-library` (ADR 0149). For work on the library itself, name your own folders; then textures_dir null: generated cards. |
| `vegetation.instancing.textures_dir` | `null` | — |
| `runtime` | *(section)* | Not fingerprinted: how a run executes, never what it produces. |
| `runtime.workers` | `8` | LiDAR tiles in parallel |
| `prepare` | *(section)* | plan §6.2 |
| `prepare.raster_pad_m` | `256` | DEM/DSM extent: AOI + halo + pad, aligned to integer metres |
| `prepare.dem_res_m` | `1.0` | — |
| `prepare.nodata_max_share` | `0.005` | — |
| `prepare.seam_blend_m` | `50.0` | ADR 0145: an observed height source over the modelled fallback is blended across this strip inside the edge of its data; a median step along the seam above seam_max_step_m stops the build as a probable datum error (geoid-sized; smaller datum errors are caught by the per-process probe; Basel's real bias is 1.42 m). |
| `prepare.seam_max_step_m` | `5.0` | — |
| `prepare.ortho` | *(section)* | — |
| `prepare.ortho.res_m` | `0.16` | 4x overview of the 0.04 m source: only overview bytes are read |
| `prepare.ortho.resampling` | `cubic` | — |
| `prepare.ortho.jpeg_quality` | `85` | — |
| `prepare.ortho.window_m` | `500` | JPEG 2000 of one codestream tile (ACT, ADR 0042): windows of this size, this many at a time; OpenJPEG holds about 6 GB per window. |
| `prepare.ortho.window_workers` | `2` | — |
| `prepare.ortho.align_m` | `4.0` | extent aligned to 4 m, a whole number of 0.16 m pixels |
| `prepare.reclass` | *(section)* | Classification -> 6 where in {1, 6}, HAG > 2 m, inside footprints + 0.5 m |
| `prepare.reclass.buffer_m` | `0.5` | — |
| `prepare.reclass.hag_min_m` | `2.0` | — |
| `prepare.reclass.from_classes` | `[1, 6]` | — |
| `prepare.reclass.to_class` | `6` | — |
| `prepare.reclass.noise_tops` | `{from_classes: [7, 18], cell_m: 1.5, over_m: 3.0, min_points: 50, min_share: 0.15, min_cover: 0.1}` | Tops of tall buildings that the survey marks as noise: taken back where they join the building's other points (touching cubes of cell_m) and those more than over_m above these are at least min_points, at least min_share of the building's other points, and over at least min_cover of its outline. {} turns it off. |
| `prepare.deck_classes` | `{default: [17], act.lidar2024: [13]}` | LiDAR classes that hold bridge decks (ADR 0020): 17 in the ASPRS list. A survey that numbers them otherwise is listed by its source id. |
| `features` | *(section)* | plan §6.3 |
| `features.min_building_area_m2` | `4.0` | — |
| `features.leave_out_route_flags` | `[is_abandoned, is_indoor, is_under_construction]` | Roads, paths and railways are left out where the map flags them as abandoned, not built yet or inside a building (ADR 0152). A disused railway is drawn. [] draws all. |
| `tiles` | *(section)* | plan §5.6 |
| `tiles.gpkg` | `false` | also write metadata/features.gpkg (build --gpkg) |
| `tiles.version` | `"1.1"` | asset.version of every tileset written; only 1.1 for now (ADR 0087) |
| `citymodel` | *(section)* | ADR 0053, ADR 0054: CityJSON 2.0 (+ CityGML 3.0) per level-1 tile, opt-in |
| `citymodel.enabled` | `false` | build --citymodel turns it on |
| `citymodel.layers` | `[buildings, water, terrain]` | — |
| `citymodel.xml` | `false` | also CityGML 3.0 XML (citygml-tools; about 10x the CityJSON size) |
| `citymodel.materials` | `true` | roof and facade colours as materials (theme 3dgeo-tiles) |
| `citymodel.material_palette` | `null` | e.g. 192: at most this many colours per file (median cut), for ninja |
| `citymodel.include_procedural` | `true` | procedural buildings, flagged procedural: true |
| `citymodel.validity` | `true` | val3dity on every file; lod22_valid/lod12_valid attributes (option (a)) |
| `landcover` | *(section)* | ADR 0151: the land map for choosing plants; runs only with vegetation.species_from_land |
| `landcover.res_m` | `10.0` | cell size of the land map (WorldCover's own) |
| `landcover.drafts` | `false` | true: also use mapping files marked draft (testing new sources) |
| `context` | *(section)* | Phase 2 plan B1, ADR 0055: analysis only (3dgeo-tiles analyze-context) |
| `context.cell_m` | `100.0` | analysis cells, aligned to the tiling grid's origin |
| `context.block_min_area_m2` | `500.0` | street blocks smaller than this are left out |
