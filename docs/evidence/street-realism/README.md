# Street-level realism: evidence (workstream H, ADR 0109)

Fixed ground-level views, rendered the same way before and after each change.

- **Views:** `viewpoints.json`. Four per site, each standing on a road and looking along it, at two eye heights: 1.7 m looking level, and 20 m looking 15° down.
- **Script:** `scripts/evaluate/street_views.py` (run it under `3dgeo-heavy`).
- **Settings:** the viewer's fixed sun (March equinox, 11:00 local solar time), no HDR, no shadows, 1280 × 800, headless Chromium with SwiftShader.
- **Frame times** in `report.json` are from software rendering. Compare them only between runs on the same machine.

## Before (0.56.0, default style, 23 December 2026)

| Site | AOI | Product | Size | Median frame time, 8 renders |
|---|---|---|---|---|
| Porirua | `aois/porirua.geojson` | `c44ed4736bdc0bf6` | 115.9 MB | 467–1,117 ms |
| Christchurch (500 m sub-area) | `aois/christchurch-square.geojson` | `f0e07bf33b66d797` | 6.3 MB | 217–367 ms |
| Kaiapoi | `aoi.geojson` | `6533ca03fe0c6691` | 158.9 MB | 1,133–1,466 ms |

All three builds passed QA. Sheets: `before/porirua-sheet.jpg`, `before/christchurch-sheet.jpg`, `before/kaiapoi-sheet.jpg` (left 1.7 m, right 20 m). The 24 full-size renders are kept on the development workstation, in `$THREEDGEO_DATA_DIR/street-views/before/`.

**What the renders show:**
- **Ground:** flat, soft colour with no grain. Asphalt, footpath, verge and bare ground differ only in tint. At 1.7 m the nearest 10 m of road is a plain grey ramp. Road markings and car-park bays are the only crisp detail.
- **Blotches:** open ground shows soft blotches a few metres wide from 20 m (Porirua, Kahika Grove: dark patches on the reserve; Christchurch, Cathedral Square and Gloucester Street: mottled bare sites).
- **No contact shadow:** buildings, fences and tree trunks meet the ground along a clean line, and look placed on it.
- **No kerb:** roads, footpaths and verges are one surface. Only colour separates them.
- **Empty streets:** no lamp posts, signs, shelters or benches in any view.
- **Water:** the Porirua stream and the Kaiapoi and Avon rivers have a faint ripple pattern and no reflection.
- **Trees close up:** in Porirua's Huanui Street view the 1.7 m camera stands under a crown, and the crown's flat underside fills the top of the frame. The view stays, as a test of ground under trees.
- **Christchurch:** the 500 m sub-area ends within sight, so the far distance is the globe's base imagery.

## Contact shadows (ADR 0110; `ground.contact_shadow: {"strength": 0.4}`; 23 December 2026)

The default style with contact shadows switched on, against the before set. Code as in PR #93; the pipeline is otherwise 0.59.0.

| Site | Product | Size | Mean frame time, 8 renders | QA / validator |
|---|---|---|---|---|
| Porirua | `d20cc59a1df6b299` | 115.5 MB (−0.3%) | 662 → 677 ms (+2.2%) | pass / 0 errors, 0 warnings |
| Christchurch (500 m sub-area) | `e5f46d5118c87a87` | 6.40 MB (+1.3%) | 285 → 285 ms (0%) | pass / 0 errors, 0 warnings |
| Kaiapoi | `c343949295f95c83` | 160.4 MB (+0.9%) | 1,290 → 1,302 ms (+1.0%) | pass / 0 errors, 0 warnings |

`contact-shadow/before-after-crops.jpg` shows four of the fixed views at full size, before on the left.

**What the renders show:**
- **At walls:** a soft dark band along the foot of buildings (Kaiapoi, Hills Street: along the house; Christchurch, Gloucester Street: along the tower). The buildings sit on the ground instead of on top of it.
- **Under trees:** the ground under a crown is darker (Christchurch, Colombo Street: the planted bed under the street tree; Porirua, Parumoana Street: under the row of trees).
- **Car parks stay clean.** A first run with things from 1 m up casting shade put a dark blob under every parked car, because the surface model shows the cars and the product does not. The default now ignores anything under 2.5 m. One small dark patch remains at the Porirua car park's far corner, where something taller stands in the surface model.
- **Roads are not shaded.** They are a separate layer above the terrain, so the shade stops at the road edge (Colombo Street). Shading the road layer is a follow-up.
- **The effect is modest** at 1.7 m in open streets, where little ground lies near a wall or under a crown.

## Ground and road detail (ADR 0110, P2-30; 23 December 2026)

The default style with all three street-level options on, against the before set: `ground.contact_shadow` (strength 0.4), `ground.detail` (period 2 m, relief 5 mm, self-lit 0.39, 0.34, 0.27) and `road.detail` (period 1 m, relief 2 mm, speckle 0.06). Code as in PR #94.

| Site | Product | Size | Mean frame time, 8 renders | QA / validator |
|---|---|---|---|---|
| Porirua | `6e110e95f1268a9b` | 117.7 MB (+1.6%) | 662 → 712 ms (+7.5%) | pass / 0 errors, 0 warnings |
| Christchurch (500 m sub-area) | `a7a45db4f4ef3fcb` | 6.62 MB (+4.8%) | 285 → 308 ms (+8.0%) | pass / 0 errors, 0 warnings |
| Kaiapoi | `48dc0f4b7bdf4990` | 163.0 MB (+2.6%) | 1,290 → 1,333 ms (+3.4%) | pass / 0 errors, 0 warnings |

The sizes include the contact shadows (−0.3% to +1.3% of each). The frame times are from software rendering, which makes per-pixel shading dearer than a graphics card does; the check on a graphics card is part of the H1 exit.

`detail/before-after-crops.jpg` shows five of the fixed views at full size, before on the left.

**What the renders show:**
- **Roads and footpaths** have a fine grey grain at 1.7 m, where they were flat colour. It reads as asphalt or chip seal. From 20 m it fades to an even tone, with no visible repeat.
- **The ground** has a finer, fainter grain, clearest on bare and paved ground close to the camera. On grass it is hard to see.
- **The tone is kept.** Ground and road patches measure 0.998 to 1.003 of their brightness without detail, and whole views 0.98 to 1.00.
- **Limits:** the grain is the same on every surface (one map for all ground, one for all paved roads); there is still no kerb, so road and verge meet in a flat line.

## Furniture (H2, ADR 0112)

`furniture/`: the furniture layer on the three sites.

- `models-sheet.png`: the eight models of furniture library 0.1.0.
- `before-after.jpg`: three fixed views, without and with the layer. Before is the H1 "after" set; after adds the `furniture` section to the same style.
- `report.json`: per site, the objects placed (mapped and by rule, by model), the layer's size, the product's size and the frame times.

The builds used `scripts/evaluate/street_views.py` as the earlier sets did. The style was the default profile with `ground.contact_shadow`, `ground.detail`, `road.detail` and the `furniture` section shown in `styles/README.md`.


## Kerbs (H2, ADR 0112)

Before is the furniture set above. After adds `road.kerb` to the same style (same id), built at 0.75.0 plus the kerbs branch.

![before and after](kerbs/before-after.jpg)

| Site | Kerb length | Kerbed roads | Triangles | Transport layer | Share of the product | Frame time (software) | Validator |
|---|---|---|---|---|---|---|---|
| Porirua | 67.1 km | 358 | 85,399 | 7.04 → 8.13 MB | +0.9% | +1.1% | 0 errors, 0 warnings |
| Christchurch, 500 m | 7.4 km | 55 | 7,305 | 0.72 → 0.81 MB | +1.2% | +4.1% | 0 errors, 0 warnings |
| Kaiapoi | 81.9 km | 393 | 98,292 | 7.24 → 8.47 MB | +0.7% | +1.5% | 0 errors, 0 warnings |

- **Seen at 1.7 m:** a continuous raised edge on both sides of residential streets at Kaiapoi and Porirua, open at side roads and driveways. In central Christchurch the kerb is broken into short pieces where footpaths meet the road. At 20 m the kerb is a thin line.
- **Limits:** see ADR 0112.
- `kerbs/report.json` holds the poses and frame times.

## Water waves (ADR 0117; style key `water.waves`)

Before: the same code and style without the key. After: `relief_m` 0.12, `roughness` 0.1. Views from 20 m: the Porirua stream, the Kaiapoi River, the Avon in Christchurch.

![before and after](water/before-after.jpg)

| Site | Water tiles | Water layer | Largest water tile | Product | Mean frame time (software) | Validator |
|---|---|---|---|---|---|---|
| Porirua | 22 | 1.57 → 2.07 MB | 404 → 435 KB | 120.85 → 121.45 MB (+0.49%) | 723 → 715 ms | 0 errors, 0 warnings |
| Christchurch, 500 m | 1 | 0.04 → 0.07 MB | 44 → 66 KB | 6.97 → 6.99 MB (+0.31%) | 319 → 323 ms | 0 errors, 0 warnings |
| Kaiapoi | 15 | 1.06 → 1.40 MB | 128 → 152 KB | 166.07 → 166.41 MB (+0.21%) | 1,392 → 1,381 ms | 0 errors, 0 warnings |

- **Seen:** wave relief that follows the ripple colour, and small glints towards the light, on the Porirua stream and the Kaiapoi River. The change on the narrow Avon is slight.
- **Limits:** see ADR 0117.
- `water/report.json` holds the poses and frame times, before and after.

## Parked cars (ADR 0116; style key `furniture.parked_cars`)

Before: the same code and style without the key. After: `occupancy` 0.55, mapped and generated bays.

![before and after](cars/before-after.jpg)

| Site | Cars | Car models used | Furniture tiles | Largest tile | Product | Frame time (software) | Validator |
|---|---|---|---|---|---|---|---|
| Porirua | 3,346 | 30 | 1.09 → 3.72 MB | 34 → 189 KB | 120.9 → 125.0 MB (+3.4%) | +4.8% | 0 errors, 0 warnings |
| Christchurch, 500 m | 28 | 15 | 0.13 → 0.18 MB | 31 → 51 KB | 6.97 → 7.15 MB (+2.5%) | +1.3% | 0 errors, 0 warnings |
| Kaiapoi | 905 | 30 | 0.96 → 1.94 MB | 21 → 123 KB | 166.1 → 167.8 MB (+1.0%) | +1.2% | 0 errors, 0 warnings |

- **Seen:** cars stand between the painted lines of mapped bays (Porirua) and of generated rows (Kaiapoi), in five shapes and six colours. From 20 m a car park reads as in use. Up close the cars are plainly simple blocks.
- **Limits:** see ADR 0116.
- `cars/report.json` holds the poses and frame times.

### Reshaped cars (ADR 0140; furniture library 0.7.0; 28 December 2026)

- `cars-reshaped/pairs.jpg`: three views of the same parked cars at Christchurch 500 m, with furniture library 0.6.0 and with 0.7.0. Built on the development workstation from `main` (0.203.0) and the branch `h13-smooth-cars`, and rendered through the real viewer.

![Parked cars, before and after](cars-reshaped/pairs.jpg)

## Raised footpaths (H2, ADR 0112)

Before is the kerbs set above. After adds `road.footpath` (`footway` and `pedestrian`, 0.12 m) to the same style.

![before and after](footpaths/before-after.jpg)

| Site | Raised footpaths | Face triangles | Transport layer | Share of the product | Frame time (software) | Validator |
|---|---|---|---|---|---|---|
| Porirua | 558 | 32,952 | 8.13 → 8.54 MB | +0.3% | −2.2% | 0 errors, 0 warnings |
| Christchurch, 500 m | 193 | 7,022 | 0.81 → 0.89 MB | +1.2% | +2.0% | 0 errors, 0 warnings |
| Kaiapoi | 367 | 59,186 | 8.47 → 9.18 MB | +0.4% | −0.3% | 0 errors, 0 warnings |

- **All of H2 together (furniture, kerbs, raised footpaths) on the H1 "after" set:** size +2.3% at Porirua, **+5.2% at Christchurch** and +1.8% at Kaiapoi; frame time +3.6%, +5.5% and +4.2%.
- **Christchurch is over the +5% size budget by 0.2 points.** It is the smallest and densest product (6.6 MB), where the three options add 345 KB. One attempt to cut the cost (side faces follow the edge to 3 cm, with fewer and longer faces) took the footpath share there from 101 KB to 81 KB. The overrun is put to the owner with the merge question; the budget is not changed here. Since then the owner has set the opt-in budget at 25% with every option on (ADR 0120), so this is inside it.

- **Seen at 1.7 m:** footpaths stand as slabs level with the kerb top. The grass strip beside them stays lower. Limits: see ADR 0112.
- `footpaths/report.json` holds the poses and frame times.

## Roof relief by normal maps: tried, not adopted (ADR 0118)

![roofs from 16 m up, before and with roof relief](roofs/close-up.jpg)

- **Measured:** Porirua +1.29% and Christchurch 500 m +2.99% in product size; frame time unchanged; validator clean.
- **Seen:** nothing changes in the 16 fixed street views or in eight views turned towards houses. From 16 m up, looking down on roofs, tile courses are slightly crisper (above).
- **Result:** not adopted. See ADR 0118 for the reasons and what carries over to facades.

### From about 10 m up (owner's question, hub #41, 23 December 2026)

Twelve more positions (eight in Porirua, four in Christchurch), each from 10 m looking 8° down and from 11 m looking 20° down. Left without roof relief, right with it.

![roofs from 10 m, 8° down](roofs/from-10m-pitch-8.jpg)

![roofs from 11 m, 20° down](roofs/from-11m-pitch-20.jpg)

- **Measured:** the mean pixel difference is at most 0.5 of 255 (the second pair above is the largest), and 0.1 or less in Christchurch.
- **Seen:** flat roofs within about 20 m gain a faint mottled grain. Corrugated and tiled roofs look the same, because their lines already come from the colour texture.

### As an optional style key (owner, hub #41, 25 December 2026)

Roof relief stays available through `building.roof_texture.relief`, for views very close to a roof. Left: no relief. Right: the strong setting (corrugated 0.08 m, tile 0.10 m, 256 px maps), from 16 m looking down at 40 degrees.

![Roof relief, off and strong](roofs/option-strong.jpg)

- **Seen:** tile courses and corrugated ribs read as relief at the strong setting.
- **Cost:** product +1.3% to +3.4% at the default setting and +3.5% to +7.0% at the strong one; frame time unchanged. Numbers are in ADR 0118.

## Mapped pedestrian crossings (ADR 0119; `road.markings.crossings`; 25 December 2026)

Without (left) and with (right) the style key, from 8 m up: a zebra crossing and a signal crossing in central Christchurch, and two zebra crossings at a Porirua roundabout.

![Crossings, without and with](crossings/pairs.jpg)

- **Seen:** zebra bars across the road between its edge lines; two lines across the road at a signal crossing; the centre and edge lines stop at each crossing.
- **Cost:** transport layer +0.1% to +0.3%, product under +0.1%, frame time within the run-to-run spread. Numbers are in ADR 0119.

## Give-way and stop signs, bicycle stands (ADR 0121; `furniture.signs`, `furniture.classes`; 25 December 2026)

Without (left) and with (right): a stop sign and a give-way sign at Kaiapoi, a give-way sign and a bicycle rack in central Christchurch. Eye height 1.7 m; the camera stands on the road 9 m before each sign.

![Signs and bicycle stands, without and with](signs/pairs.jpg)

- **Seen:** each sign stands on the left of its approach and faces the driver. A sign for the opposite direction shows its grey back.
- **Cost:** at most +0.7% of product size; frame time within the run-to-run spread. Numbers are in ADR 0121.

## Traffic signals (ADR 0122; `furniture.signals`; 26 December 2026)

Without (left) and with (right): central Christchurch, Kaiapoi and Porirua. Eye height 1.7 m; the camera stands on the road 11 m before a signal pole.

![Traffic signals, without and with](signals/pairs.jpg)

The three models at the same two Christchurch junctions, from 21 m: the default, the French one and the US one (`furniture.signals.model`; in a build the model follows the region's country). New Zealand keeps left, so the US mast arm is the mirror image.

![The default, French and US signal models](signals/models.jpg)

- **Seen:** each pole stands at the kerb on the left of its approach and faces the driver. Signals for other approaches show their dark backs. The mast arm reaches over the lane.
- **Cost:** at most +0.6% of product size; frame time within the run-to-run spread. Numbers are in ADR 0122.

## Small street objects (ADR 0124; more `furniture.classes`; 26 December 2026)

Without and with ten more mapped classes, camera 5 m from the object: hydrant cover plates, a drinking fountain, an information board, a waste container, a vending machine (side on) and a post box.

![Small street objects, without and with](objects/pairs.jpg)

The 13 new models. A New Zealand build uses the cover plate for a hydrant and the red box on a post; the pillar hydrant and the other three post boxes are for other countries (`furniture/library/countries.json`).

![The 13 new models](objects/models.jpg)

## Gates across the way (ADR 0125; `furniture.gates`; 26 December 2026)

Without and with gates, barrier arms and cycle barriers, camera on the way 7 m before the object. The last pair shows the main limit: where a fence is drawn through the gate, the gate barely shows.

![Gates, without and with](gates/pairs.jpg)

The five models.

![The five gate models](gates/models.jpg)

## Openings at mapped gates (ADR 0126; `barrier.gate_gap_m`; 26 December 2026)

Porirua with the gates of ADR 0125 drawn, without and with the opening in the mapped fence.

![A fence through its gate, and the fence opened](gate-gaps/pairs.jpg)

## Overhead wires (ADR 0123; `furniture.wires`; 26 December 2026)

Porirua without and with wires between mapped power poles, three views from the street. The poles that carry wires have turned so that the cross-arm lies across the line.

![Overhead wires, without and with](wires/pairs.jpg)

## Kerbside parking strips (ADR 0129; `road.markings.parking`; 27 December 2026)

- `parking/pairs.jpg`: four views, each without the key and with `"parking": true`. Kaiapoi (a residential street measured 15.0 m, from 14 m and from eye height), Christchurch (13.5 m) and Porirua (a tertiary street measured 12.0 m, with bay marks and a zebra crossing the strips stop at).
- Products: built on the development workstation on 27 December 2026 from the pull request's code, Christchurch 500 m, Porirua and Kaiapoi. Validator: 0 errors, 0 warnings.

## Parked cars at the kerb (ADR 0134; `furniture.parked_cars.kerbside`; 27 December 2026)

- `kerbside-cars/pairs.jpg`: four views, each with strips only and with `"kerbside": 0.6`. Porirua (a street measured 11.5 m, from 14 m and from eye height; a tertiary street with bay marks and a crossing) and Kaiapoi (a residential street measured 15.0 m).
- Products: built on the development workstation on 27 December 2026 from the branch's code. Validator: 0 errors, 0 warnings.

## Crenellated parapets (ADR 0137; a landmark look's `parapet`; 27 December 2026)

- `parapets/pairs.jpg`: three views at Christchurch 500 m, each with the pack's ordinary look and with the castle look and its parapet. No castle site is built yet, so a temporary test entry (never committed) gave the castle look to mapped offices, hotels, civic buildings and churches.
- Products: built on the development workstation on 27 December 2026 from the branch's code, with the OpenStreetMap tags source in the lock. Validator: 0 errors, 0 warnings.

![Parapets, without and with](parapets/pairs.jpg)

## Balconies on the street front (ADR 0139; a look's `balcony`; 28 December 2026)

- `balconies/pairs.jpg`: three views at Christchurch 500 m in the Malta pack, without and with the balcony renderer. This is a stress test, not a real place: the pack was chosen because its looks have high balcony shares.
- Products: built on the development workstation on 28 December 2026 from the branches `h9-parapet` (without) and `h12-balconies` (with), and rendered through the real viewer with `scripts/evaluate/street_views.py`.

![Balconies, without and with](balconies/pairs.jpg)

## Routes that are not there (ADR 0152)

- `route-flags/kaiapoi-above.jpg`: Kaiapoi from 320 m above, default style. Left with `features.leave_out_route_flags: []`, right with the default (abandoned, under construction and indoor stretches left out). Top: a subdivision that is not built. Bottom: a cycleway whose southern half is under construction.
- Products: built on the development workstation on 30 December 2026 from the branch `h25-route-flags`. Validator: 0 errors, 0 warnings. Rendered through the real viewer with `scripts/evaluate/street_views.py`.

![Routes left out, before and after](route-flags/kaiapoi-above.jpg)

## Plinth band (ADR 0148; 28 December 2026)

- `plinth/pairs.jpg`: four views in central Christchurch with the Uruguay style pack. Left main (0.229.0), right with the plinth band of each building's look.
- Products: built on the development workstation on 28 December 2026 from `origin/main` and from the branch `h21-plinth`, same style file. Validator: 0 errors, 0 warnings. Rendered through the real viewer with `scripts/evaluate/street_views.py`.

![Plinth band, before and after](plinth/pairs.jpg)
## Eaves soffit and fascia (ADR 0147; 28 December 2026)

- `eaves/pairs.jpg`: six views of template houses at the Basel tripoint (`--style auto`, global sources). Left the roof overhang alone (the Phase 2 agent's PR #276), right with soffit and fascia.
- Products: built by the Phase 2 agent on the development workstation on 28 December 2026, from `eaves-overhang` and from `h19-eaves-soffit`. Validator: 0 errors, 0 warnings. Rendered through the real viewer with `scripts/evaluate/street_views.py`.

![Eaves, before and after](eaves/pairs.jpg)

## Gable ends (ADR 0146; 28 December 2026)

- `gables/pairs.jpg`: five views at Kaiapoi in the Canterbury pack, with the rule off (left) and on (right), as built on 29 December 2026: no window is above the eaves, and the edges beside each cut are split so the walls do not crack. Rows 1 and 2 are large buildings, row 3 a two-storey gable end, rows 4 and 5 houses.
- Products: built on the development workstation on 29 December 2026 from the branch `h18-gable-windows`, the left one with `buildings.walls.gable_plain: false` in a copy of the pipeline config. Validator: 0 errors, 0 warnings. Rendered through the real viewer with `scripts/evaluate/street_views.py`.

![Gable ends, before and after](gables/pairs.jpg)

## Porches (ADR 0143)

- `porches/pairs.jpg`: four views at Christchurch 500 m in the Canterbury pack, without (left) and with (right) the porch renderer, with porches held to the entrance area. Row 1 is a veranda (12 m), rows 2 to 4 canopies over the door.
- Products: built on the development workstation on 28 December 2026 from the branches `h12-balconies` (without) and `h14-porches` (with), rendered through the real viewer with `scripts/evaluate/street_views.py` from sampled ground heights.

![Porches, without and with](porches/pairs.jpg)

- `porches/doors-corrected.jpg`: the owner's corrections (ADR 0143 amendment). Left 0.224.0; right corrected, built from the branch `h17-canopy-height` on 29 December 2026. Christchurch 500 m, Canterbury pack: row 1 a veranda with four posts and the door in the middle gap; rows 2, 4 and 5 canopies over glass double doors on glazed fronts; row 3 a door in plain wall on a punched front. Same site and pack, seen from in front of each door; validator 0 errors, 0 warnings.

![Doors and porches, before and after](porches/doors-corrected.jpg)

- `porches/fences-doors.jpg`: the review agent's points on #327 (ADR 0143 amendment of 30 December 2026). Five views at Kaiapoi in the Canterbury pack, left main (0.260.8), right with the change: two porches that had a fence through them, and three doors that were almost the colour of their wall. Built on the development workstation on 30 December 2026; validator 0 errors, 0 warnings; rendered through the real viewer with `scripts/evaluate/street_views.py`.

![Fences and doors, before and after](porches/fences-doors.jpg)

- `porches/doors-default.jpg`: the same door rule in the default style, four views at Kaiapoi. Left a default-style product with main's buildings code (0.260.2), right with the change. Built and rendered as above.

![Door colours in the default style, before and after](porches/doors-default.jpg)

## Grass tufts on open ground (ADR 0135; `groundcover`; 27 December 2026)

- `groundcover/land-map.jpg` (30 December 2026, ADR 0135 amendment): plants chosen by the land map at Kaiapoi, with the library trees. A river margin with raupō and kuawa, a bank with pūrei, wīwī and oioi, a wetland from 12 m, and a paddock left plain. A trial build: this branch with the mixes and wetland models from their own branches.
- `groundcover/pairs.jpg`: five views, each without and with tufts. Kaiapoi (a river edge, grassland, and scrub from 8 m), Christchurch 500 m (a river edge) and Porirua (a wetland).
- Products: built on the development workstation on 27 December 2026 with library 1.29.0 (tufts lit evenly, 0.198.0), each with a style that lists the species for its site. Validator: 0 errors, 0 warnings.

## Orthophoto detail on paved and bare ground: not adopted (ADR 0127; 26 December 2026)

Ground textures seen from above, without and with the photo's fine pattern. It arrives as scraps on cleared lots and as speckle on open ground, and hardly shows from the street.

![Orthophoto detail, without and with](ortho-detail/pairs.jpg)

## Street cross-sections from ground LiDAR points (research note; 26 December 2026)

The median cross-section of all street sections in a 300 m window at each site (sections every 5 m, ground-class points, cross slope removed). In these windows the gutter lies about twice as far from the centreline as the modelled road edge. A whole-site check on the 1 m ground model (in `docs/history/status-log.md`) narrows this: residential streets are close to their modelled width, and unclassified and central-city streets are too narrow.

![Median street cross-sections against the modelled road edge](kerbs/sections.jpg)

## Street widths measured from the ground model (ADR 0128; 26 December 2026)

Each site was built twice from the same code: with the measurement switched off, and with the default. All six builds are validator clean.

| | Streets measured | Share of street length | Median widening |
|---|---|---|---|
| Christchurch 500 m | 5 of 49 | 15% | 5.0 m |
| Kaiapoi | 103 of 399 | 31% | 3.0 m |
| Porirua | 53 of 350 | 24% | 1.0 m |

Views from 14 m above four measured streets. In each pair the class width is on the left and the measured width on the right. The wider carriageway now reaches the mapped footpaths, and it carries the same single centre line.

![Class width against measured width](widths/pairs.jpg)

The check against the orthophoto. Red is the class width and yellow the measured width, on crops 56 m across.

![Kaiapoi](widths/ortho-kaiapoi.jpg)

![Christchurch](widths/ortho-christchurch.jpg)

![Porirua](widths/ortho-porirua.jpg)

**Five sites outside New Zealand.** The measurement was run on the cached ground model and road features of each site. Nothing was built.

| Site | Ground model grid | Streets measured | Share of street length | Median widening |
|---|---|---|---|---|
| Tucson central (United States) | 1 m | 172 of 1,139 | 14% | 6.0 m |
| Burlington (United States) | 1 m | 24 of 142 | 17% | 0.5 m |
| Ottawa, Rockcliffe (Canada) | 1 m | 17 of 428 | 5% | 2.0 m |
| Zürich central (Switzerland) | 0.5 m | 52 of 846 | 8% | 1.5 m |
| Luxembourg central | 0.5 m | 10 of 705 | 2% | 1.0 m |

Eight measured streets at each site, from the narrowest to the widest:

- **Tucson:** the measured edge lies on or close to the edge of the seal on all eight, including residential streets measured at 14.5 m to 16 m against a class width of 7 m.
- **Burlington:** the streets measure at or near their class width, although the seal in the photo is about 2 m wider. The method misses the kerb there, and the street is drawn as before. The median cross-profile of its residential streets explains it: a shallow dish with no kerb step, lowest 3 m to 4 m from the centreline and rising gently from 5 m. The rule places the gutter at the low point, which is inside the edge of the seal.
- **Ottawa, Zürich and Luxembourg:** the measured width lies between the class width and the real one. The widest streets (tram streets in Zürich, a four-lane road in Luxembourg) are still drawn too narrow.
- **On none of the 40 streets does the measured edge lie clearly outside the seal.** Away from New Zealand the method errs towards too narrow, which is the safe side: buildings, fences and trees keep their place.

![Tucson](widths/ortho-tucson.jpg)

![Burlington](widths/ortho-burlington.jpg)

![Ottawa](widths/ortho-ottawa.jpg)

![Zürich](widths/ortho-zurich.jpg)

![Luxembourg](widths/ortho-luxembourg.jpg)

**Imagery in these crops:**
- Kaiapoi, Christchurch and Porirua: Waimakariri District Council, Environment Canterbury and Porirua City Council, via Toitū Te Whenua LINZ, CC BY 4.0.
- Tucson and Burlington: National Agriculture Imagery Program (NAIP), USDA, public domain.
- Ottawa: contains information licensed under the Open Government Licence - Ontario (Digital Raster Acquisition Project 2024).
- Zürich: SWISSIMAGE 10 cm © swisstopo.
- Luxembourg: Orthophoto 2025 © Administration du cadastre et de la topographie, CC0.
