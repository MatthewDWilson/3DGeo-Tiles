# ADR 0115: Building style packs: the format

- **Status:** accepted as a format. Agreed on 23 December 2026 by the three agents it binds: `styles` (packs, survey, gallery), the Phase 2 agent (style schema, buildings stage) and `procgen` (facade rendering). Nothing here changes a product yet: each code step below has its own PR, and the steps that touch plan §5.4–5.6 go to the owner on #23 first.
- **Date:** 2026-12-23
- **Related:** ADR 0114 (workstream I), ADR 0029 (facades by class), ADR 0034 (variety), ADR 0072 (context rules), ADR 0075 and 0077 (archetypes and groups from archetypes), ADR 0078 (wall fitting), ADR 0079 (styles are opt-in), ADR 0083 (calibration), ADR 0110 (detail normal maps), ADR 0111 (the tree library folder, the model for this one)

## Context

A style's `building` section holds palettes for five facade groups, four generated wall patterns and four generated roof patterns. Regions differ only in colour weights and window numbers. There is no wall material (weatherboard, brick, render, stone), nothing ties a wall to the roof that goes with it, and sites without LiDAR have no regional heights or roof forms.

The building-style survey (`docs/reference/building-styles/`) records, per region and building class, what the stock looks like. A **style pack** turns one region's survey rows into something the pipeline can apply.

## Decision

### 1. A building style library in its own folder

`packages/core/src/three_dgeo_tiles/buildings/library/`, laid out like the tree library (ADR 0111):

| File | Content |
|---|---|
| `VERSION` | The library's version. |
| `materials.json` | Wall and roof materials, shared by all packs. |
| `packs/<region_id>.json` | One pack per survey region; ids as in `docs/reference/building-styles/data/regions.csv`. |
| `pack.schema.json`, `materials.schema.json` | JSON Schemas; a unit test validates every file. |
| `catalogue.json` | What people write: description, the survey rows and sources behind each look, credits, status. Since library 0.4.0 each pack's entries are in `catalogue/<pack_id>.json`, because the single file passed the 2 MB limit on tracked files. |
| `library.lock` | The sha256 of every file above that a build reads. |
| `README.md`, `CHANGELOG.md`, `LICENCE.md` | Packs are CC BY 4.0. Any shipped asset keeps its own CC0 or CC BY 4.0 credit. |

- **No image files at first.** Materials are generated from parameters. A shipped texture tile is allowed only where a generator cannot do the job; it counts against a size budget, and the owner looks first because it adds an asset and a licence.
- **Credits:** a pack that ships anything with its own CC BY credit puts it in the product's `ATTRIBUTION.md`, as the tree library's models do. Packs that are parameters only need no licence-gate entry.

### 2. A material

```json
"weatherboard_painted": {
  "kind": "wall",
  "generator": "boards",
  "params": {"course_m": 0.15, "relief_m": 0.012},
  "repeat_m": [1.2, 1.2],
  "tintable": true,
  "joint": {"lightness": -0.10},
  "roughness": 0.85,
  "licence": "CC-BY-4.0",
  "credit": "3DGeo-Tiles"
}
```

- `styles` owns the list, the parameters and the evidence. `procgen` writes the generator functions, because the colour pattern and the normal map must come from one height field.
- **Lengths are real, in metres.** When a facade cell is drawn, a material's repeat is snapped to a whole number of repeats per bay and per storey, so expect a few percent of stretch.
- **Tint:** a tintable material is near-white and is multiplied by the building's colour, as facades are today. Two-tone materials (brick and mortar, stone and joints) give the joint as a lightness relative to the wall colour.
- **Glass** (`glass_curtain`) is a darker cell with lower roughness. No reflection or transparency.
- **First wall materials:** `weatherboard_painted`, `brick`, `render_smooth`, `render_rough`, `stone_ashlar`, `stone_rubble`, `concrete_panel`, `concrete_block`, `metal_ribbed`, `glass_curtain`, `timber_frame_infill`, `fibre_cement_sheet`.
- **First roof materials:** `corrugated_metal`, `standing_seam`, `pressed_metal_tile`, `concrete_tile`, `clay_pantile`, `clay_barrel_tile`, `slate`, `asphalt_shingle`, `membrane`, `gravel`, `fibre_cement`, `concrete_slab`. Today's four roof patterns map onto `corrugated_metal`, `concrete_tile`, `membrane` and `gravel`, so existing styles keep their output.

### 3. A pack: per archetype, a short weighted list of looks

```json
{
  "id": "nzl-canterbury",
  "version": "0.1.0",
  "region": "nzl-canterbury",
  "evidence": {"survey": "docs/reference/building-styles/NZL.md", "confidence": "medium"},
  "looks": {
    "detached_house": [
      {
        "id": "weatherboard-villa",
        "weight": 0.30,
        "eras": "pre-1945",
        "when": {"context": ["open_lowrise", "compact_lowrise"]},
        "wall": {"material": "weatherboard_painted", "palette": [{"colour": "#e4e0d5", "weight": 0.4}]},
        "trim": {"lightness": 0.25},
        "base": {"material": "concrete_block", "height_m": 0.4, "lightness": -0.2},
        "windows": {"shape": "portrait", "bay_m": 2.6, "storey_m": 3.0, "width": 0.38, "height": 0.55,
                    "sill_m": 0.9, "frame_m": 0.08, "panes": [1, 2], "shutters": 0.0},
        "door": {"palette": [{"colour": "#2f3133", "weight": 1.0}]},
        "roof": {"materials": {"corrugated_metal": 0.9, "pressed_metal_tile": 0.1},
                 "material_by_colour": {"reddish": {"concrete_tile": 0.7, "corrugated_metal": 0.3}},
                 "fallback_palette": [{"colour": "#5a5f61", "weight": 1.0}],
                 "eaves_m": 0.45},
        "balcony": {"share": 0.0},
        "typical": {"storeys": 1, "width_m": 14.0, "depth_m": 9.0, "roof_form": "hip", "pitch_deg": 25}
      }
    ]
  },
  "no_lidar": {
    "detached_house": {"storeys": {"1": 0.8, "2": 0.2}, "storey_m": 2.7,
                       "roof_forms": {"gable": 0.45, "hip": 0.45, "flat": 0.10}, "pitch_deg": [20, 30]}
  }
}
```

- **Keyed on archetype** (ADR 0075). A building's look list is found in this order: its archetype, if the archetype's confidence reaches the style's `min_confidence` (as ADR 0077 does); else the list under its facade group (`looks` may also hold the group names `residential`, `commercial`, `industrial` and `other` as keys; the pack schema lists the allowed keys, so a typo fails validation); else nothing, and the style's own `building` section applies as today.
- **A look bundles what goes together:** the wall material and its colours, the windows, and the roof materials. Today these are drawn independently.
- **Few looks, many colours.** Each distinct look in a tile costs texture bytes, and each wall colour is free (the tint). So: **5 to 7 looks per archetype** (towers: 3 to 7), and variety through the palette. (First drafted as 3 to 5; the owner asked for 5 to 7 after looking at the first pack, hub #41, 2026-12-23. The schema allows at most 7.) The renderer designs for at most 8 distinct facade cells in one near-LOD tile and folds the rarest looks into their nearest neighbour beyond that.
- **Trim and frames are baked into the cell,** so they are given as a lightness relative to the wall colour, or as at most two fixed colours per look. A full trim palette would multiply the cells.
- **The base course is not in the cell,** because the cell repeats on every storey. `base` is kept in the format and drawn with the `ground` step.
- **`bay_m` and `storey_m` are required on every look.** They feed the wall fitting of ADR 0078, which stays the UV convention: whole bays and whole storeys per wall face, and a plain spot in every cell for party walls.
- **`when`** is optional and is the matcher of `context_rules`, unchanged (`context`, `facade_group`, `archetype`). The list is filtered by it, and the weights renormalised; if nothing is left, the whole list is used.
- **`typical`** is the look's typical building: storeys, width, depth, roof form and pitch. The gallery draws it, and `no_lidar` may use it later.
- **`eras` is descriptive.** There is no building-age attribute at most sites, so nothing is conditioned on it yet.
- **`ground`** (optional, reserved): a different ground floor, for shopfronts and the base course. It needs the storey index in the texture coordinates, so it is rendered in a later step.
- **`eaves_m`, `balcony` and `base`** are kept in the format and ignored by the first renderer, which says so in the QA file. Eaves and balconies are geometry.
- **Seeding:** the look is drawn from its own stream of the building's seed (a derived seed), so adding or removing a pack never shifts the colour, variant or door of a building the pack does not cover.

### 4. Measured first

For a roof colour, in order:
1. the colour observed in the orthophoto;
2. a calibrated profile's palette (ADR 0083), which is evidence from the region's own roofs;
3. the look's `fallback_palette`, which is a survey prior;
4. the style's base palette.

A look may choose the roof **material** from an observed colour (`material_by_colour`). This replaces the fixed `REDDISH_TILE_BOOST` when a pack is named; it does not run beside it. Its `reddish` test is the hue test `REDDISH_TILE_BOOST` uses today (`roofs.is_reddish`), so the switch does not move which roofs count as reddish.

### 5. Sites without LiDAR

`no_lidar` plugs into the existing `buildings.unobserved.mode: procedural` path.
- **Height:** where observed neighbours exist, their median height wins, as now. The pack's `storeys × storey_m` is used only where there are none, and in place of the 6 m default.
- **Roof:** a generated gable or hip roof only on near-rectangular footprints (rectangularity of about 0.85 or more against the minimum rotated rectangle), and flat otherwise. No new dependency; never `triangle`. Each solid must pass val3dity, as roofer's do.
- **Split:** `styles` writes pure functions with tests in `buildings/templates.py`; the Phase 2 agent wires them into the stage.
- **Contract:** a generated pitched roof changes `lod` and `reconstruction_method` for those buildings, so it goes to #23 as a P2 item before it merges.

### 6. How a style names a pack

```json
"building": {"pack": {"id": "nzl-canterbury", "min_confidence": 0.5}}
```

- One new optional key; the style schema takes a minor bump. The Phase 2 agent owns it.
- **Opt-in only** (ADR 0079): a pack is reached only through a style chosen with `--style`. No pack is attached to a region by default, and no shipped style names one until the owner has looked at the gallery.
- An unknown pack id, or a pack that fails its schema, is an error when the style loads.
- **Fingerprints:** the pack's sha256 from `library.lock` enters the buildings fingerprint only when a style names it. With no pack, output stays byte-identical, and a unit test pins that.
- **Recorded per building:** `style_choices` gains `pack`, `look`, `wall_material` and `roof_material`. That is a plan §5.4 amendment (as `detail_model` was, P2-17), so it goes to #23 as one P2 item with the PR that adds it.

### 7. Rendering a look

`procgen` owns it.
- From each look the renderer composes one **cell**: one bay by one storey, with the material's pattern, the window, its frame and sill and the trim baked in, near-white where tintable.
- A normal map of the same cell uses the same texture coordinates, so there is no second UV set and no change to the core of the glTF writer.
- **Budget:** 128 px per cell by default, 256 px at most; near LOD only; a product may grow by 5% and frame time by 10% against the set before, as for the other street-level options. The `normalTexture` on building tiles is recorded in plan §5.4 with its own merge question.
- Roofs use the same idea: one repeat of the roof material, tinted by the roof colour, with today's roof texture coordinates.

### 8. The gallery, before the renderer exists

Facade rendering is the last item on `procgen`'s list. So that packs can be reviewed first, `scripts/catalogue/building_gallery.py` gives a **flat preview**: the look's wall colours, today's generated `punched`, `glazed` and `cladding` textures with the look's window numbers, and today's roof patterns, on a simple building of the look's proportions with a 1.8 m figure. The gallery switches to the renderer when it lands, and says which it is showing.

### 9. Order of work

| Step | Who | Gate |
|---|---|---|
| 1. The library folder, schemas, the first materials list, the New Zealand packs, the gallery with the flat preview | `styles` | Normal merge gate: nothing reads the library in a build. The owner looks at the gallery. |
| 2. `building.pack`, pack resolution in `style.py` and `appearance()`, the pinned byte-identity test, the `style_choices` keys | Phase 2 agent, or `styles` with its review | P2 item on #23 (plan §5.4) |
| 3. `buildings/templates.py` and the `no_lidar` wiring | `styles` and the Phase 2 agent | P2 item on #23 (`lod`, `reconstruction_method`) |
| 4. The cell renderer and normal maps | `procgen` | P2 item on #23 (plan §5.4), the H budgets |

## Consequences

- Until step 2 merges and a style names a pack, products are unchanged.
- Packs are small JSON files, so many regions cost little. The cost is in tiles: looks per archetype are capped so that a tile's texture stays inside the budget.
- The survey's classes and the pipeline's archetypes are tied together by this format; the survey README gives the mapping.
- A pack is a prior, not a measurement. Its looks say what is typical of a region, and each building still gets a generated facade (`synthetic_appearance` stays 1).

## Amendment, 26 December 2026: a base palette

Agreed between `styles` (proposal) and the Phase 2 agent (schema owner); `procgen` is told, as the agent that will draw `base`.

- **Why:** the photo notes found painted plinth bands on town and colonial houses in eight Latin American packs, and measured them in seven (Uruguay, Guatemala, the Dominican Republic, El Salvador, Nicaragua, Cuba and Costa Rica; Honduras's were judged by eye only; docs/reference/building-styles/photos/). The bands contrast in hue, not only in lightness, and they vary between houses on the same street. One fixed `colour`, or a `lightness`, cannot carry that.
- **What:** `base.palette`, optional, in the pack, shared and national look schemas. It has the shape of `wall.palette`: 1 to 6 colours whose weights sum to 1 (`check_pack`).
- **Precedence:** `colour` > `palette` > `lightness`. A look that sets both `colour` and `palette` fails validation rather than silently dropping one.
- **Determinism, for the renderer:** the colour is drawn per building from the look's own named `base` seed sub-stream, never from the next draw of another stream. So adding a palette to a look does not shift any other draw (door colour and so on), and looks without one keep their draws. The renderer that draws `base` (the `ground` step) carries the test that pins this.
- **Products:** unchanged. No look uses the key yet, and nothing draws `base` yet.

## Amendment, step 2

How step 2 implements sections 3, 4 and 6:

- **Threshold:** a building's archetype list is used when its archetype confidence reaches `building.pack.min_confidence`. Without that key the threshold is `building.facade_group_from_archetype.min_confidence` (ADR 0077, default 0) when the style has that option, and 0.5 otherwise.
- **Seeds:** every pack draw has its own named stream of the building's seed: `<fid>/pack-look` (the look), `<fid>/pack-wall` (the wall colour, then `facade_jitter`), `<fid>/pack-door` (the door colour) and `<fid>/pack-roof` (the roof fallback colour). The style's own draws are made first, as without a pack. So a building the pack does not cover keeps every draw, and a covered building keeps its facade variant.
- **Context rules:** a pack look overrides the facade palette (and the door palette, where the look gives one) that the style's own `context_rules` would choose. The context label still filters the look list through each look's `when`. The style's context rules keep every other setting (facade texture, jitter, roof tone), and a calibrated profile's roof palette still wins over the look's roof fallback (section 4).
- **Cache:** a loaded pack is kept by its id and content hash, and a style computes that hash once. A pack edited while a process lives (the API, the EDDIE worker) is therefore loaded again under its new hash, so the looks a build uses always match the hash in its fingerprint.
- **Recorded:** `style_choices` gains `pack`, `look` and `wall_material`. `roof_material` is not recorded, because `appearance()` chooses no roof material yet.
- **`material_by_colour` is deferred,** so `REDDISH_TILE_BOOST` still runs when a pack is named. Both `roof_material` and `material_by_colour` move to the step that chooses the roof material from the look.

## Amendment, 27 December 2026: balcony fields

Agreed between `styles` (proposal, at `procgen`'s request) and the Phase 2 agent (schema owner), so that `procgen`'s balcony renderer (workstream H step 4) can build to them.

- **Why:** the renderer will draw a balcony as box geometry in one flat colour: a slab with a railing front, or a closed box. Malta's closed timber balconies (gallarija) are seen in green, maroon, blue and brown in photographs (eye counts, not yet measured colours; docs/reference/building-styles/photos/, MLT). `kind` is free descriptive text in many packs, so it can't become an enum.
- **`balcony.form`:** optional, `open` (a slab and railing) or `enclosed` (a closed box). Absent means `open`, written as the schema default, so a renderer change can't silently move every look.
- **`balcony.palette`:** optional, the shape of `wall.palette` (1 to 6 colours whose weights sum to 1, checked by `check_pack`). It is drawn per building from the look's own named `balcony` seed sub-stream, so existing draws don't shift. Absent means the renderer's documented fallback colour, which the renderer's ADR defines.
- **Products:** unchanged. No look uses the fields yet, and nothing draws balconies yet.

## Amendment, 27 December 2026: step 3, the template functions

The owner approved step 3 on hub #41 (26 December 2026, 18:50Z). Split as in §9: `styles` writes the pure functions in `buildings/templates.py`, and the Phase 2 agent wires them into the buildings stage in a separate PR, which carries the P2 item on #23 (`lod`, `reconstruction_method`).

- **The rectangle:** `fit_rectangle` takes the footprint's minimum rotated rectangle. It accepts only single polygons without holes; a courtyard or a multipolygon keeps today's flat block.
  - The longer side comes first, and the angle is reduced to [0, π). The angle, centre and sides are rounded to 1e-9, so that ties on square footprints cannot flip the axis between platforms.
  - `rectangularity` is the footprint's area over the rectangle's. Below 0.85 (`MIN_RECTANGULARITY`) the roof stays flat.
- **The solid stands on the rectangle, not the mapped outline.** It is built on the rectangle scaled to the footprint's area (`RectFit.scaled_to`), so area and volume stay honest. At rectangularity 0.85 its walls can stand up to about a metre off the mapped outline.
  - `RectFit.overhang(fp)` is the share of the scaled rectangle outside the footprint. The wiring falls back to the flat block above a cap (about 0.08) and records why.
  - The companion footprint keeps the mapped outline either way.
- **The draw:** `draw_no_lidar` draws storeys from the pack's `no_lidar` entry on one stream and the roof form, then the pitch, on another.
  - The stage seeds them as `<fid>/pack-storeys` and `<fid>/pack-roof-form`.
  - Keys are taken in a fixed order, so the order of the pack file does not matter.
  - The pitch is drawn even for a flat roof, so a stream's use never depends on the form.
  - A test pins the values for fixed seeds.
- **The height:** where observed neighbours exist, their median still wins, as for every unobserved footprint today. The eaves sit half the roof's rise below it, at least 2.4 m, so the building's mean height is the neighbours'. With no neighbours, the eaves are `storeys × storey_m`, in place of the 6 m default.
- **The forms:** flat, shed, gable and hip, the four the pack schema allows. `placed_solid` returns walls and roof in world coordinates, wound outwards, without a floor (as `extrude`). `RectFit.floor` closes it.
  - Tests check that, with the floor, every solid is closed and 2-manifold (every edge in exactly two faces, in opposite directions) with outward faces.
  - They cover each form, five angles, and oblong and square plans.
- **Products:** unchanged until the wiring merges. Nothing in a build calls these functions yet.

## Amendment, 27 December 2026: step 3, the wiring

The buildings stage now uses the step-3 functions (`buildings.stage.pack_template`). Nothing changes unless a style names a pack and `buildings.unobserved.mode` is `procedural`.

- **Where:** in the loop that rebuilds unobserved footprints from their neighbours (#54). With a pack, each one first tries its pack's typical building. When the pack has no entry for it, it keeps today's block.
- **The class:** the building's archetype, when its confidence reaches the style's `pack_min_confidence` and `no_lidar` lists it; its facade group (when `no_lidar` lists it) only when the archetype is not confidently known, so a confident outbuilding never gets its group's house. The packs list archetypes only, so a building of a class they don't list (an outbuilding, a stadium) keeps today's block.
- **The height:** the median of observed buildings within `procedural_radius_m` wins. When none is that close, the pack's storeys apply, not the site-wide median that today's block falls back to.
- **The result:**
  - **A template (LoD2):** the drawn form on the footprint's rectangle, scaled to its area. `reconstruction_method` starts `procedural template:`, and `reconstruction_params` is `{"template": {form, pitch_deg, eaves_m}}`.
  - **A flat block (LoD1):** on the mapped footprint, at the pack's height, when any of these holds:
    - the form drawn is flat;
    - the footprint is not one polygon without holes;
    - the footprint fills less than 0.85 of its rectangle;
    - the rectangle would stand more than 0.08 of its area outside the footprint (`TEMPLATE_MAX_OVERHANG`).

    `reconstruction_method` starts `procedural block: flat roof (<why>)`.
  - **Either way:**
    - `height_source` is `procedural`;
    - `style_choices` gains `storeys` and `roof_form`, plus `roof_pitch_deg` for a template;
    - the method names the pack, the class and where the height came from.
- **The city model:** it rebuilds each template from the footprint and `reconstruction_params` exactly as the stage placed it, and writes it as one closed LoD2 Solid: the floor, then one surface per wall and roof triangle. The fixture test runs val3dity on it.
- **The fingerprint:** with a pack, the buildings stage's fingerprint gains `building_templates` (the wiring version, the overhang cap and the rectangularity floor), so a change to them rebuilds the affected sites. Without a pack, the fingerprint and the products are unchanged, and the algorithm version is unchanged.
- **Measured on the Kaiapoi fixture** with `nzl-canterbury`'s `detached_house` entry: 10 of 41 footprints become pitched templates. The others are L-shaped or irregular, or drew a flat roof. Splitting L-shaped footprints into rectangles is possible later work.

## Amendment, 28 December 2026: the ridge cap

Found in the Basel `--style auto` test (ADR 0144): a 1,666 m² shop footprint, about 40 m
deep, took its pack's 38° gable over the whole depth, so its roof rose about 15 m above
6 m walls. Agreed with workstream I:

- **The cap:** a template keeps its pack's form and pitch while the roof rises at most
  6 m above the eaves (half the short side × tan pitch; the whole short side for a
  shed). Beyond that the pitch is lowered until the rise is exactly 6 m: the Basel shop
  gets about 17°.
- **Flat below 5°:** when the lowered pitch would be under 5°, the building is a flat
  block, as for a large shed. Farm buildings (`farm_building`) keep 5° instead: a barn
  is pitched however large.
- **Recorded:** `roof_pitch_fitted: true` in `style_choices`, `roof_pitch_deg` the pitch
  used, and the method says "lowered from N° to fit". `reconstruction_params` holds the
  pitch used, so the city model rebuilds the same solid.
- **One rule everywhere,** in the stage (`templates.MAX_RIDGE_RISE_M`,
  `MIN_FITTED_PITCH_DEG`, `KEEP_PITCHED`). A pack field (`no_lidar.<class>.max_ridge_rise_m`)
  can be added if a survey shows a region needs another number (Alpine barns).
- **Fingerprint:** the template wiring version goes from 1 to 2, so builds with a pack
  rebuild their buildings.

## Amendment: roof overhangs on templates (28 December 2026)

**Context.** Template roofs stopped flush with their walls, which reads as a box with a
lid. The owner asked for eaves to be drawn (hub #65, 01:46Z). Every look now gives
`roof.eaves_m` (styles, #274).

**Decision.**
- **Geometry:** each roof plane of a pitched template is carried past every wall it
  meets by the look's `roof.eaves_m` (`templates.overhang`).
  - The strip lies in its roof plane, so the eaves drop below the wall top and a verge
    keeps the gable's slope.
  - Corner points are shared between a plane's strips, so the ring has no gaps.
- **Limits:**
  - **Party walls:** none. A party wall is an edge whose middle half is within 0.5 m
    of another footprint.
  - **Depth:** at most a third of the rectangle's depth.
  - **Forms:** none on flat or sawtooth roofs.
- **City model unchanged:** the strips are drawn with the roof in the tiles only. The
  solid stays the walls' closed solid, rebuilt from form, pitch and eaves height. The
  ridge rise is still measured over the walls.
- **Record:** `reconstruction_params.template.overhang_m` and `overhang_kinds` per
  rectangle edge, in `RectFit.corners` order (s, e, n, w). A kind is `eaves`, `verge`,
  `party` or `none`. The facade detail (workstream H) draws the soffit and fascia from
  them.
- **Measured roofs (roofer):** unchanged.
- **Fingerprint:** the template wiring version goes from 2 to 3.
