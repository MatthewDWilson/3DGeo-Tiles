# What is in a product

This page is for anyone who receives a 3DGeo-Tiles product, or writes software that reads one. It describes every file, every column of the feature table, and the keys inside the JSON columns.

It describes what the code writes at version 0.246.0. The binding contract is the [implementation plan](IMPLEMENTATION-PLAN.md), §5.4 to §5.6. [Differences from the contract](#differences-from-the-contract) are listed at the end. Older products may lack some fields.

**On this page:** [the folder](#the-folder) · [the tiles](#the-tiles) · [the feature table](#the-feature-table) · [values](#values) · [`style_choices`](#style_choices) · [`reconstruction_params`](#reconstruction_params) · [manifest, credits and lock](#manifest-credits-and-lock) · [the QA report](#the-qa-report)

## Three things to know first

- **Join on `feature_id`.** The same id is in the tiles and in `metadata/features.parquet`. A feature can appear in several tiles; the table has one row for it.
- **Measured or generated?** `height_source` says where a height came from. `synthetic_appearance` is 1 when the colour or texture is generated. In `style_choices`, a value such as `taxon_drawn` is drawn at random from weights. It is not an observation.
- **Two kinds of height.** Tiles use ellipsoidal heights, as 3D Tiles requires. The columns of the table use the region's height system, named in `vertical_datum`.

## The folder

A build writes `<output>/<aoi_id>/<fingerprint>/`. The fingerprint is 16 hexadecimal digits that stand for the inputs, settings and code. Building with another version or git commit of the software therefore gives a new folder, even when the data and settings are the same. A published product's content never changes. Building the same product again may rewrite its `qa/` folder.

`<output>/<aoi_id>/latest.json` names the newest product that passed QA: `{"aoi_id": "...", "product": "<fingerprint>"}`.

**Always there:**

| Path | What it is |
|---|---|
| `tileset.json` | The root tileset. Open this one in a viewer. |
| `layers/<layer>/tileset.json` | One tileset for each layer |
| `layers/<layer>/tiles/<level>/<ix>_<iy>.glb` | The tiles |
| `layers/<layer>/<stage>_qa.json` | The layer's own QA figures, also copied to `qa/stages/` |
| `metadata/features.parquet` | The feature table (GeoParquet) |
| `metadata/FIELDS.md` | A short description of each column |
| `manifest.json` | What the product was built from, with a checksum for each file |
| `source_lock.json` | The exact version of every source |
| `style_profile.json` | The style, as used |
| `ATTRIBUTION.md`, `attribution.json` | The credits. **Keep these with the product: the source licences require them.** |
| `qa/qa-report.md`, `qa/qa-report.json` | The QA report |
| `qa/stages.json`, `qa/stages/*_qa.json` | Times and figures for each stage |

**Only sometimes:**

| Path | When |
|---|---|
| `layers/transport/`, `layers/water/`, `layers/barriers/` | When the area has any |
| `layers/terrain/street_widths.parquet` | When street widths were measured, which needs a ground model of 1 m or finer |
| `qa/validator-report.json` | Unless the build used `--no-validate` |
| `metadata/features.gpkg` | With `--gpkg`. The same table as a GeoPackage, with lists as JSON text |
| `citymodel/` | With `--citymodel`. See [CITYMODEL.md](CITYMODEL.md) |
| `layers/furniture/`, `layers/groundcover/` | When the style has a section of that name. Of the shipped styles, only `detailed` has furniture, and none has ground cover. |
| `layers/vegetation/tiles/.../*.trees.glb`, `*.patches.glb`, `*.mid.trees.glb`, `*.mid.patches.glb` | With detailed trees: `--style detailed`, `--detail`, `--season time-slider`, or `vegetation.instancing.enabled` |
| `layers/<layer>/assets/` | The shared models that furniture, ground cover and detailed trees point to |

**To copy or host a product,** take the whole folder. With `vegetation.instancing.library.mode: shared`, the tree models are outside it, in `<output>/libraries/`, and must be copied too.

## The tiles

The tiles are 3D Tiles 1.1 with glTF 2.0 (GLB) content. Each layer is a quadtree. Its cells are 2048 m wide at level 0, 1024 m at level 1, 512 m at level 2 and 256 m at level 3.

| Layer | Levels with content | Refinement |
|---|---|---|
| `terrain` | 0–3 | Replace |
| `buildings` | 1 (plain blocks), 3 (full models) | Replace |
| `transport` | 2 | Add |
| `water` | 2 | Add |
| `vegetation` | 1–2 (canopy surface), 3 (trees), 4 and finer with detailed trees | Replace |
| `barriers` | 3 | Add |
| `furniture` | 3 | Add |
| `groundcover` | 3 and 5 | Add |

**Position.** Each layer's root has a transform that places it on the globe. It is built at the centre of the area, the *anchor*, which `manifest.json` records. Inside a tile, coordinates are metres east, up and south of the anchor (glTF x, y and z).

**Metadata.** Each feature has a feature ID, which is a row of the tile's property table (`EXT_mesh_features` and `EXT_structural_metadata`). The schema is `three_dgeo_tiles`, version 1.6.0; seasonal vegetation tiles use 1.7.0. Products built before version 0.296.0 of the software have 1.4.0 and 1.5.0, without the evidence and tree model properties below.

| Property | Type | Meaning |
|---|---|---|
| `feature_id` | string | The key to the feature table |
| `feature_type` | string | See [Feature types](#feature-types) |
| `name` | string | The name in the source data |
| `class` | string | The kind of feature, by layer. See [Classes](#classes) |
| `source_provider`, `source_record_id` | string | Where the feature came from, and its id there |
| `height_m` | float | Height above the ground, in metres |
| `height_confidence` | float | 0 to 1. See [Height sources](#height-sources) |
| `height_source` | string | How the height was found |
| `lod` | string | Level of detail of a building. See [Building detail](#building-detail) |
| `reconstruction_method` | string | How the shape was made, in words |
| `synthetic_appearance` | 0 or 1 | 1 when the colour or texture is generated |
| `style_profile` | string | The style, as `<id>@<version>` |
| `evidence_position`, `evidence_shape`, `evidence_height`, `evidence_appearance` | string | Whether each was observed, modelled or invented. See [Evidence](#evidence) |
| `species_source` | string | Trees: how the species was chosen. See [Species sources](#species-sources) |
| `model_name`, `model_version` | string | Trees: the library model drawn, and its version |
| `product_version` | string | Declared, but not filled in. Only the synthetic test products have it |

**Reading unknown values.** An unknown string is empty, and an unknown number is NaN. **A string property that is empty for every feature in a tile is left out of that tile,** so your code must accept a missing property.

**Buildings at level 1.** These tiles hold plain blocks, and `lod` says so. Their other properties describe the full model at level 3.

## The feature table

`metadata/features.parquet` has one row for each feature, sorted by `feature_id`. Terrain has no rows. Geometry is in the region's map projection, which is EPSG:2193 in New Zealand and something else elsewhere, so read it from the file.

A column that doesn't apply to a layer is null. A column that no layer in the product fills may be missing, or have no type.

The table has all the tile properties above except `product_version`, and these columns:

**All layers**

| Column | Meaning |
|---|---|
| `geometry` | Building footprint, road, rail or water surface, tree point, canopy outline, barrier line, furniture point (a line for wires), or the points of a group of tufts |
| `tile_ids` | The tiles that hold the feature |
| `vertical_datum` | EPSG code of the height system of every `*_elev_*` column |
| `licence_refs` | JSON list of the sources whose licences apply to this feature. The names are those in `attribution.json`. |
| `reconstruction_params` | JSON. [See below](#reconstruction_params) |
| `style_choices` | JSON. [See below](#style_choices). Null for canopy |
| `algorithm_version` | Version of the code that made it: a number such as `26`, or `furniture@1` and `groundcover@1` |
| `fallback_reason` | Why a simpler method was used. Empty when none was; null for official buildings. [See below](#fallback-reasons) |

**Heights and size** (metres)

| Column | Layers | Meaning |
|---|---|---|
| `area_m2` | building, road, rail, water, tree, canopy | Plan area in m². For a tree, the area of its crown |
| `ground_elev_m` | building, tree, canopy, barrier, furniture, groundcover | Elevation of the ground |
| `base_elev_m` | building, tree, canopy, furniture, groundcover | Elevation of the bottom of the model |
| `roof_elev_max_m` | building | Highest point of the roof |
| `roof_elev_at_point_m` | building | Roof elevation at a point inside the footprint |
| `surface_elev_at_point_m` | road, rail, water, tree | Elevation of the drawn surface at one point. For a tree, its top |
| `top_elev_m` | tree, canopy | Top of the crown or canopy |

**Source record** (building, road, rail and water)

| Column | Meaning |
|---|---|
| `source_release` | Release of the source data |
| `source_properties` | JSON: the original record |
| `subtype` | Overture subtype (not for buildings) |

**Buildings**

| Column | Meaning |
|---|---|
| `roof_colour` | The roof colour used |
| `roof_colour_observed` | True when it was measured in the imagery |
| `roof_dsm_median_abs_m` | Median difference between the roof and the surface model, for measured roof shapes |
| `base_gap_max_m` | Largest gap between the walls and the ground. Above 0, part of the building floats. |

**Roads and rail**

| Column | Meaning |
|---|---|
| `width_m` | Width drawn: from the map data, else measured, else the style's width for the class |
| `road_surface` | Surface tag in the source (roads) |
| `structure` | `bridge` or empty |
| `deck_length_m`, `deck_height_max_m` | Length of bridge deck, and its greatest height above the ground model |
| `deck_profile_source` | How the deck's height was found: `dsm_median`, `rail_profile` or `fallback` |
| `deck_parts` | JSON list, one entry for each part of the deck |
| `tunnel_skipped_m` | Length in tunnel, which is not drawn |

**Water**

| Column | Meaning |
|---|---|
| `water_level_m` | Water level. Null for a dry bed |
| `level_source` | `lidar_class9_median` (LiDAR water points), `dem_p5` (ground model), `dem_drape` (a channel laid on the ground) or `dry_bed` |
| `confidence_level` | 0 to 1: confidence in the level, or in the decision that it is dry |
| `class9_points` | Number of LiDAR water points inside it |
| `terrain_above_share` | Share of the surface where the ground is above the water |
| `draped_vertex_share` | Share of the surface that was lifted onto the ground |
| `is_intermittent` | As tagged in the source |

**Trees**

| Column | Meaning |
|---|---|
| `crown_radius_m`, `crown_area_m2` | Size of the crown |
| `model_sha256` | Checksum of the library model. Not in the tiles; `models` in the manifest has it too. Empty for a model that isn't released yet |

`model_name`, `model_version` and `model_sha256` are null for a tree that no library model draws, for example in a build without detailed trees.

**Barriers**

| Column | Meaning |
|---|---|
| `length_m` | Length inside the area |
| `barrier_role` | `mapped`, or the side of the plot that a rule placed it on: `front`, `side` or `edge` |
| `hedge_evidence_share` | Share of samples along it that look like a hedge |

**Random choices**

| Column | Layers | Meaning |
|---|---|---|
| `style_seed` | building, tree, barrier, furniture, groundcover | The seed of the feature's random choices, as text |

## Values

### Feature types

| `feature_type` | `feature_id` |
|---|---|
| `building` | `bldg:overture:<id>`, or `bldg:<provider>:<id>` for an official 3D building, such as `bldg:swisstopo:` |
| `road` | `road:overture:<id>` |
| `rail` | `rail:overture:<id>` |
| `water` | `water:overture:<id>`, or `water:worldcover:<n>` for water found in a land-cover map |
| `tree` | `tree:<lidar source>:<easting>_<northing>` |
| `canopy` | `canopy:<lidar source>:<cell>:<n>` |
| `barrier` | `barrier:overture:<id>`, or `barrier:rule:<easting>_<northing>` for one placed by rule |
| `furniture` | `furniture:overture:<id>` (with `:<k>` added for a wire), or `furniture:rule:...` |
| `groundcover` | `groundcover:<land>:<model>:<tile>` |
| `terrain` | `terrain:<tile>`, in the tiles only |

Ids from map data stay the same while the source keeps its id. Ids of trees and of anything placed by rule can change when the data, the style or the code does.

### Height sources

| `height_source` | Meaning | Usual confidence |
|---|---|---|
| `lidar_roofer` | Building shape reconstructed from LiDAR | 0.9, or 0.7 where the fit is looser |
| `lidar_percentile` | Building block, or tree height, from LiDAR | 0.8 |
| `dsm` | From the surface model | 0.6 (hedges 0.5) |
| `overture` | From the map record's height or storeys | 0.4 (barriers 0.7) |
| `official` | A published official 3D building | 1.0 |
| `model` | Measured on modelled data, not on a survey. Used where there is no LiDAR. For a building this is unreliable: the modelled surface doesn't show buildings | As if it had been surveyed |
| `procedural` | Estimated, because the data doesn't show the building | See the note |
| `not_observed` | The data disagrees with the footprint, for example a building newer than the LiDAR | See the note |
| `default` | A standard value: 6 m for a building, or the style's or model's height | 0.2–0.3 |
| empty or null | The feature has no height: road, rail, water and terrain | |

**Be careful with `height_confidence`** in three cases: `procedural`, `not_observed`, and `overture` where the footprint is newer than the LiDAR. There it is the confidence of the measurement that was replaced, not of the height given. Treat those heights as estimates. For `model`, the confidence doesn't allow for the error of the modelled data.

### Evidence

Four properties say how far you can trust each part of a feature: its position, its shape, its height, and its appearance (colour and material).

| Value | Meaning |
|---|---|
| `observed` | Measured or mapped at this place: LiDAR, an official model, a mapped outline or point, a mapped height or number of storeys, or a colour from the imagery |
| `modelled` | Worked out from such data by a rule, such as a road laid on the ground, or taken from a less accurate global product |
| `invented` | Made by a rule or at random, with no measurement here, such as a parked car, a default height or a wall colour from the style |

They are worked out from the other properties, by one table in the code (`three_dgeo_tiles/evidence.py`, [ADR 0150](decisions/0150-v1-output-fields.md)). Three cases need care:

- **A building's appearance is about its roof.** `observed` means that the roof colour came from the imagery. The walls follow the style, unless the building is an official one with its own textures.
- **A tree's shape is the size of its crown.** The branches and leaves you see are a generic form or a library model, even when the shape is `observed`.
- **The ground's appearance** should be `observed` only when the imagery itself is laid on it (`terrain.texture: ortho`), and `invented` for the default ground, which is drawn from the land map and only tinted from the imagery. Products built before [#461](https://github.com/MatthewDWilson/3DGeo-Tiles/pull/461) say `observed` for both.

`qa-report.json` gives the share of each value for each feature type, in `features.evidence`.

### Species sources

| `species_source` | How the tree's species was chosen |
|---|---|
| `user` | From an area that you drew, with its own species |
| `recorded` | From a record of this tree, in a tree list or on the map |
| `city` | From the mix of species for the city or region |
| `global_land_cover` | From a mix for this kind of land, from global land cover |
| `local_land_cover` | The same, from a national land map. No build writes this yet |
| `generic` | No species: the tree has a general form |

Only `recorded` says what the tree is. With the others, the species is a likely one for the place.

### Building detail

| `lod` | Meaning |
|---|---|
| `LoD2.2` | Real roof shape, from LiDAR or an official model |
| `LoD2` | A typical building with a pitched roof, from a style pack. The shape is not measured. |
| `LoD1.2` | A block with the main height steps |
| `LoD1` | One plain block |
| `n/a` | Not a building |

### Classes

| Layer | `class` |
|---|---|
| building, road, rail, water | The Overture class. Most buildings have none. |
| tree | The form drawn: `round_broadleaf`, `conifer`, `columnar`, `mangrove`, `palm`, `desert_broadleaf`, `desert_shrub` or `columnar_succulent`. This is not a species. |
| canopy | `canopy_patch` (low or merged vegetation) or `canopy_surface` (the distant view) |
| barrier | `paling_fence`, `picket_fence`, `hedge`, `low_wall`, `wall`, `retaining_wall` or `guard_rail` |
| furniture | The mapped class, such as `street_lamp` or `bench`; `parked_car`; `minor_line` or `power_line` for wires |
| groundcover | The plant model, such as `tussock_silver` |

### Fallback reasons

| `fallback_reason` | Meaning |
|---|---|
| `not in roofer output`, `roofer success=false` | The reconstruction tool, roofer, gave no result |
| `roofer extrusion_mode=...` | roofer didn't model the building normally |
| `LoD2.2: ...`, `LoD1.2: ...` | roofer's shape couldn't be read |
| `LoD2.2 rejected: ...` | The shape failed a plausibility check |
| `<n> class-9 points (< 20)` | Too few LiDAR water points, so the level came from the ground model |
| `no LiDAR vegetation classes in the AOI: ...` | The LiDAR doesn't label vegetation, so trees were found from unlabelled points |

A building replaced by an estimate keeps the reason it had before.

## `style_choices`

This column records what the style chose for each feature. Only keys that apply are present.

### Buildings

| Key | Meaning | Present when |
|---|---|---|
| `facade_group` | Kind of facade: `residential`, `commercial`, `industrial`, `stadium` or `other` | Always, except on official buildings that have their own textures |
| `facade_colour` | Wall colour | As above |
| `facade_palette_colour` | The palette colour before random variation | The style varies colours |
| `facade_variant` | Which of the group's wall textures | There is more than one |
| `door_colour` | Door colour | The style draws doors |
| `roof_pattern` | `corrugated`, `tile`, `membrane` or `gravel`; `glass` where the building's look has a glass roof | The style has roof textures |
| `roof_material` | `glass` | The building's look has a glass roof (a glasshouse, with `--style`) |
| `roof_fallback_colour` | Roof colour from the palette | None was measured, or the look has a glass roof (its colour is the look's, never the photo's, and `roof_colour_observed` is false) |
| `roof_colour_rejected` | Why a measured colour was not used | A tall building's roof colour was unreliable |
| `context` | Kind of neighbourhood, such as `open_lowrise` | It could be labelled |
| `context_rule` | The style rule that the neighbourhood matched | A rule matched |
| `archetype` | Kind of building, such as `detached_house` or `tower` | Archetypes are on, as they are by default |
| `archetype_confidence`, `archetype_evidence` | 0 to 1, and the evidence: `register`, `class`, `land`, `label`, `form` or `none` | As above |
| `register_egid`, `register_class`, `register_storeys`, `built_period`, `built_year` | From the national building register | The site uses one and the building is in it |

**With a building style pack** (`building.pack` or `--style auto`):

| Key | Meaning |
|---|---|
| `pack`, `pack_version` | The pack, and its version (from 0.259.0) |
| `look`, `wall_material` | The look chosen from the pack, and its wall material |
| `pack_by` | With `--style auto`: how the pack was found. `gss`, `subdivision`, `local`, `country`, `generic` or `none` |
| `iso3166_1`, `iso3166_2`, `iso3166_2_local`, `gss` | With `--style auto`: the codes of the place |
| `look_by`, `landmark_source`, `landmark_index`, `landmark_id` | The look was chosen because of what the building is, such as a castle |
| `base` | Colour and height of the band at the foot of the walls |
| `balcony`, `porch`, `parapet` | Their form and colours. **For a balcony or porch, this is what the look asked for, not proof that it was drawn.** `buildings_qa.json` counts those drawn. |
| `storeys`, `roof_form`, `roof_pitch_deg`, `roof_pitch_fitted` | For an estimated building: the shape chosen |

### Other layers

| Layer | Key | Meaning |
|---|---|---|
| road, rail | `surface_colour`, `width_m` | Colour and width drawn |
| water | `colour`, `alpha` | Colour and opacity |
| | `shore_colour`, `gradient_m`, `far_colour`, `far_gradient_m` | Colours near and far from the shore, and how far they reach |
| | `sediment`, `ripple`, `observed_colour` | Settings of these effects, where the style has them. `observed_colour` includes the colour measured in the imagery (`rgb`), the pixels used, how far inside the outline they are (`inset_used_m`) and the share of the water they cover (`share`). Parts of one river that are read together all give the same values, for all the parts together, so don't add them up |
| | `dry_bed` | For a dry bed, in place of all the others |
| tree | `archetype`, `detail`, `crown_colour` | Form, mesh detail (`high` or `low`) and colour |
| | `vegetation_context` | `street_tree`, `garden`, `park`, `woodland`, `riparian`, `wetland`, `mangrove`, `shelterbelt` or `other` |
| | `context_rule` | The style rule that the context matched |
| | `taxon_drawn` | Genus or species **drawn at random** from the weights for the area |
| | `detail_model` | The detailed tree model used |
| | `leaf_off` | `true` when drawn without leaves |
| barrier | `type`, `colour`, `owner` | Type, colour, and the building whose plot it bounds |
| furniture | `model`, `library`, `source`, `road` | The model, its library, `mapped` or `rule`, and the street it belongs to |
| | `bay` | For a parked car: `mapped`, `generated` or `kerbside` |
| | `wires`, `span_m` | For wires, in place of the others: how many, and the distance between poles |
| groundcover | `model`, `land`, `tufts`, `library` | Plant model, kind of land, number of plants, and library |

## `reconstruction_params`

This column records the settings and measurements behind each shape.

| Layer | Keys |
|---|---|
| building | `rf_*`: the attributes that [roofer](https://github.com/3DBAG/roofer) reports, copied unchanged. This project doesn't define them. |
| | `template`, for an estimated building with a pitched roof: `form`, `pitch_deg`, `eaves_m`, and the roof overhang in `overhang_m` and `overhang_kinds` |
| road, rail | `width_m`, `drape_offset_m` (height above the ground), `segment_m` and `steiner_m` (point spacing) |
| | `bridges`: the bridge settings, where there is a deck |
| water | `surface_offset_m`, `min_class9_points`, `channel_width_m` |
| | `state` and `rule`, for a dry bed: the evidence that it is dry, and the limits used |
| tree, canopy | `chm_res_m` (grid size of the canopy heights) |
| | `classes`: the LiDAR classes used. Or `fallback`: the settings used when the LiDAR has no vegetation classes |
| barrier | `evidence` and `rules`: the settings of the hedge test and of the plot rules |
| furniture, groundcover | The style's settings for the layer, the same on every row |

An empty `{}` means that there is nothing to record.

## Manifest, credits and lock

**`manifest.json`**

| Key | Meaning |
|---|---|
| `kind` | `product` |
| `aoi_id`, `aoi_sha256` | The area, and the checksum of its file |
| `generator`, `software_version` | The software version |
| `software_commit` | The git commit of the software. `+dirty` means that it had changes that weren't committed, and `unknown` that it didn't run from a git checkout. An installed copy can give the commit in `$THREEDGEO_SOFTWARE_COMMIT` |
| `licence` | The overall licence of the product, and in `reason` the sources that led to it. See [licences.md](licences.md) |
| `schema` | The metadata schema, `three_dgeo_tiles@1.6.0` |
| `style_profile` | The style's `ref` and `sha256` |
| `grid` | The tiling grid |
| `anchor` | The centre point: `projected`, `projected_crs`, `H` (height in the region's system), `vertical_crs`, `lon`, `lat` and `h_ellipsoidal`. In North America also `ellipsoid_step_m`, the difference between the region's ellipsoid and the global one, which is taken off before placing the tiles ([ADR 0153](decisions/0153-global-ground-and-height-datums.md)) |
| `layers` | The layers in the product |
| `stages` | The fingerprint of each stage |
| `files` | The sha256 of each file, except the manifest and `qa/` |
| `models` | The library models that the trees use, each once: `name`, `scientific_name`, `version`, `sha256`, `licence` and `credit`. Left out when there are none |
| `libraries`, `citymodel`, `output_licence` | Only with shared tree models, a city model, or a restricted licence |

**`tileset.json`** at the top of the product repeats the main facts in `asset.extras`, so that a program that reads only the tiles has them: `licence` (the licence only, without the reason), `credits` (one line; the full credits are in `ATTRIBUTION.md`), `software_version`, `software_commit` and `product_id`.

**`attribution.json`** lists each source in `sources`, with its `source_id`, `title`, `licence` and `attribution`. `licence` is the overall licence, as in the manifest. `assets` credits the photographs used as tree textures, if any. `output_licence` is there only when a source's licence restricts what you may do with the product. If it is, read it before you use or share the product.

**`source_lock.json`** has an entry for each source, with its version, licence, coverage, retrieval time, and the address and checksum of each file. A build with this lock uses the same data again.

## The QA report

`qa/qa-report.md` is for reading, and `qa/qa-report.json` holds the same results for software. `status` is `pass` when the list `blockers` is empty.

| Key | Content |
|---|---|
| `thresholds`, `budgets` | Each check, with its value, limit and status |
| `features` | Counts by type, source of heights, level of detail, fallbacks, and [evidence](#evidence) |
| `integrity` | Whether the tiles and the feature table match |
| `attribution`, `sources`, `modelled_sources` | Credits, sources, and which sources are modelled |
| `expected_ground_error` | For ground from GEDTM30: its error against LiDAR at other sites, by land class, as the lowest and highest site (median and RMSE, in metres). It is not a measurement of this product. Empty for other ground sources |
| `validator` | Results of the 3D Tiles validator. Null if it was not run |
| `output`, `runtime`, `stage_qa` | Sizes, times, and each stage's figures |
| `source_bytes`, `missing_source_roles`, `empty_layers` | Size of the source data, kinds of source that the build didn't have, and layers with nothing in them |
| `limitations` | Known limits that apply to every product |

A threshold with the status `fail` blocks the product. A budget with the status `fail` is only a warning until it passes twice its limit. `info` means that the check didn't apply, or that it compared modelled data with itself.

A blocked product is still written, but `latest.json` keeps naming the previous one.

## Differences from the contract

These are the places where the code at 0.297.4 differs from plan §5.4 to §5.6, or goes further than it says. Readers of the plan should know them.

| Contract | Code |
|---|---|
| The schema id is `3dgeo_tiles` | `three_dgeo_tiles` ([ADR 0011](decisions/0011-metadata-schema-id.md)) |
| `lod` has four values | Also `LoD2` |
| `product_version` is a column | It is declared but never written |
| `height_source` may be `osm` | It is never written. A height tagged in OpenStreetMap is recorded as `overture`. |
| Unknown strings are empty | A string property that is empty in a whole tile is left out |
| Four property types | Seasonal vegetation tiles also have a second table, `phenology`, with an INT8 property |
| One schema version for a product | A seasonal product's manifest says 1.6.0, and its vegetation tiles say 1.7.0 |
| Geometry in EPSG:2193, heights in EPSG:7839 | The region's own systems |
| The list of id forms | Also wires, `bldg:act:` and `bldg:swisstopo:`, `water:worldcover:`, and canopy surfaces |
| The product layout | Also `layers/<layer>/<stage>_qa.json`, `street_widths.parquet`, the `assets/` folders, and the `.patches` and `.mid` tiles of detailed trees |
| `qa/screenshots/` | Not written |
| `synthetic_appearance` is 1 for generated appearance | Terrain says 0, although its default texture is generated. So its `evidence_appearance` is `observed`. [#461](https://github.com/MatthewDWilson/3DGeo-Tiles/pull/461) corrects it |
| `roof_material` follows in `style_choices` | Written only as `glass`, for a look with a glass roof. Other keys from style packs are written and not listed. |
