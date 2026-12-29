# Street-level realism: findings and limitations

This document records what workstream H, street-level realism, has built and measured, what it tried and did not adopt, and what is still limited or undecided. It was written on 26 December 2026 at the owner's request, so that the findings and the open questions are in one place for the review at the end of the workstream. Every number comes from `docs/history/status-log.md`, the decision records (ADRs) in `docs/decisions/`, or `docs/evidence/street-realism/README.md`.

The companion document for building styles is `reference/building-styles/FINDINGS.md`. This document is kept up to date as the open pull requests merge.

**How to read it:**

- **The aim** (`docs/PHASE2-PLAN.md`, section H): make the products look real from eye height (1.7 m) to about 50 m.
- **Evidence sites:** Porirua, Kaiapoi, and a 500 m by 500 m area of central Christchurch around Cathedral Square, called "Christchurch 500 m" below. Numbers are given in that order unless a line says otherwise.
- **Evidence views:** four fixed views at each site, each rendered at 1.7 m looking level and at 20 m looking 15° down. That is eight renders a site.
- **Frame times** are from software rendering (headless Chromium with SwiftShader), not from a graphics card. They compare a build with and without an option on the same machine and mean nothing more than that.
- **"Validator clean"** means the 3D Tiles validator reported 0 errors and 0 warnings.
- **"P2-n"** is a numbered question to the owner in the decisions batch (issue #23).
- **Images** are relative to `docs/`. Images for open pull requests exist only on the pull request's branch, and are marked so.

## At a glance

| Piece | State | Decision record |
|---|---|---|
| Evidence views and the "before" set | merged in 0.58.0 (PR #91) | ADR 0109 |
| glTF writer material slots | merged in 0.59.0 | ADR 0109, ADR 0110 |
| Contact shadows on the ground | merged in 0.60.0 (PR #93) | ADR 0110 |
| Ground and road detail | merged in 0.61.0 (PR #94) | ADR 0110 |
| Grain baked into the ground texture | tried and not adopted | ADR 0110 |
| Street furniture layer | merged in 0.75.0 (PR #102) | ADR 0112 |
| Kerbs | merged in 0.77.0 (PR #111) | ADR 0112 |
| Raised footpaths | merged in 0.125.0 | ADR 0112 |
| Parked cars in car parks | merged in 0.126.0 | ADR 0116 |
| Water waves | merged in 0.128.0 | ADR 0117 |
| Roof relief by normal maps | tried and not adopted as a default, then kept as an optional style key, merged in 0.137.0 | ADR 0118 |
| Mapped pedestrian crossings | merged in 0.132.0 | ADR 0119 |
| Give-way and stop signs, bicycle stands | merged in 0.140.0 | ADR 0121 |
| Traffic signals | merged (0.178.0) | ADR 0122 |
| Small street objects | merged (0.179.0) | ADR 0124 |
| Overhead wires | merged (0.183.0) | ADR 0123 |
| Gates across the way | merged (0.180.0) | ADR 0125 |
| Openings in barriers at gates | merged (0.181.0) | ADR 0126 |
| Orthophoto detail on paved and bare ground | tried and not adopted (record merged in 0.157.0, documents only) | ADR 0127 |
| LiDAR intensity for markings | research, not used yet | ADR 0119, under Alternatives |
| Kerbs from ground LiDAR points | research, no code in the repository | none |
| Street widths measured from the ground model | merged (0.170.0); on by default at the owner's direction | ADR 0128 |
| Facade detail | started: crenellated parapets, open pull request waiting for the owner; balconies and the base band next | ADR 0115, ADR 0118, ADR 0137 (proposed) |
| Kerbside parking strips | merged (0.196.0); step 1 of four the owner approved | ADR 0129 |
| OpenStreetMap tags read directly | approved by the owner (P2-50), merging as 0.197.0; step 3 | ADR 0131 |
| Roads reading mapped lanes and parking | pull request follows the source; steps 2 and 3 | ADR 0131 |
| Parked cars at the kerb | pull request follows the lanes; step 4 | ADR 0134 (proposed) |
| Driveways | not started: waits for the owner's key for the land parcels source | none |
| Small ground relief and kerbs from LiDAR breaklines | research, see the two sections on kerbs and street widths | none |
| Opt-in budget of 25% | owner's decision, in force | ADR 0120 |
| Grass tufts on open ground | merged (0.195.0) | ADR 0135 |

## Evidence views and the "before" set

### What it does

- `scripts/evaluate/street_views.py` renders the same ground-level views before and after each change, and writes a contact sheet per site and a `report.json` with size and frame time.
- The view positions and ground heights are fixed in `evidence/street-realism/viewpoints.json`, so the camera does not move when kerbs or footpaths change the surface.

### Findings

- **Before set (built at 0.56.0, default style, all three passed QA):** Porirua 115.9 MB, Christchurch 500 m 6.3 MB, Kaiapoi 158.9 MB.
- **Median frame time over the 8 renders, before:** 467 to 1,117 ms at Porirua, 217 to 367 ms at Christchurch 500 m, 1,133 to 1,466 ms at Kaiapoi.
- **What the before renders show:** ground of flat soft colour with no grain, no contact shadow at buildings or trees, no kerb, no lamp posts, signs, shelters or benches in any view, and water with a faint ripple pattern and no reflection.
- Sheets: `evidence/street-realism/before/porirua-sheet.jpg`, `evidence/street-realism/before/christchurch-sheet.jpg`, `evidence/street-realism/before/kaiapoi-sheet.jpg`.

### Limitations and open questions

- **Christchurch is a sub-area.** The whole central area needs about 177 GB of work files, and this workstream's data limit is 50 GB. The 500 m area ends within sight, so the far distance in its views is the globe's base imagery.
- **The Christchurch evidence does not cover the whole central area.** ADR 0109 says the exit of milestone H1 also runs the validator and the viewer test suite on one whole-site build. That run is not recorded as done.
- **Frame times are relative only.** They can be compared only between runs on the same machine.
- **Run-to-run spread:** later records put the spread between two runs of the same product at about 3% (ADR 0119), and ADR 0122 reads a movement of −3%, +5% and +6% between two sets as the size of that spread. Small frame-time differences in this document are inside that spread.
- **One Porirua view stands under a tree crown** (Huanui Street), so the crown's flat underside fills the top of the 1.7 m frame. The view was kept as a test of ground under trees.

## glTF writer material slots

### What it does

- The glTF writer can now write a normal texture, an occlusion texture, a second set of texture coordinates, tangents, and a texture scale through the `KHR_texture_transform` extension.
- All are opt-in. Later pieces (ground detail, water waves, roof relief) use them.

### Findings

- **Default output is unchanged:** 12 test files written with the 0.58.0 writer and with the new one are byte-identical.
- **Normal maps work in CesiumJS** (spike of 23 December 2026). Scaling the map through `KHR_texture_transform` and through a second set of texture coordinates gave identical renders.
- **The occlusion texture has no effect in the viewer.** Mean brightness was 169.0 with a dark occlusion map and 169.0 without. CesiumJS applies occlusion to image-based lighting only. So contact shadows have to be baked into the base colour.
- **A normal map does nothing on an unlit material.** Mean brightness was 203.0 with and without the map. The terrain was unlit under plan §5.4, so ground normal maps needed a contract change (P2-30, approved by the owner).
- **Tangents are needed for a clean validator run.** A normal map without tangents raises one validator warning. Without tangents CesiumJS derives them and renders the same (difference 0.1 of 255, ADR 0118), but the validator warns on every such primitive.

### Limitations and open questions

- **The occlusion slot is written but shows nothing** in the project's viewer.
- **Float tangents are costly.** They take 16 bytes a vertex. A compact tangent encoding (normalised bytes) is to be proposed to the Phase 2 agent, who owns the core of the glTF writer, before facades use normal maps (ADR 0118). ADR 0118 expects byte tangents to cut that part to a quarter.

## Contact shadows on the ground

### What it does

- With the style key `ground.contact_shadow`, the generated ground texture is darkened at the foot of walls and under tree crowns.
- The shade comes from the height of the surface model above the ground, blurred at 0.5 m, 1.5 m and 4 m. Things lower than 2.5 m cast nothing.

### Findings

- **Measured with strength 0.4 against the before set (QA pass and validator clean on all three):**
  - Porirua: product 115.9 MB to 115.5 MB (−0.3%), mean frame time 662 ms to 677 ms (+2.2%).
  - Christchurch 500 m: 6.3 MB to 6.40 MB (+1.3%), 285 ms to 285 ms (0%).
  - Kaiapoi: 158.9 MB to 160.4 MB (+0.9%), 1,290 ms to 1,302 ms (+1.0%).
- **Seen:** a soft dark band along the foot of buildings, and darker ground under crowns. `evidence/street-realism/contact-shadow/before-after-crops.jpg`.
- **Tried and changed:** a first run let anything from 1 m up cast shade. It put a dark blob under every parked car, because the surface model shows the cars and the product does not. The threshold became 2.5 m.

### Limitations and open questions

- **Roads are not shaded.** They are a separate layer above the terrain, so the shade stops at the road edge. Shading the road layer is named as a follow-up and is not built.
- **The effect is modest at 1.7 m in open streets,** where little ground lies near a wall or under a crown.
- **One small dark patch remains** at the far corner of the Porirua car park, where something taller than 2.5 m stands in the surface model.
- **Open question for the review:** whether this option becomes a default in any shipped style.

## Ground and road detail

### What it does

- With `ground.detail`, the terrain is written lit, with a 64-pixel generated normal map that repeats every 2 m. A self-lit share of the texture keeps the tone of the unlit terrain.
- With `road.detail`, paved roads get a normal map and a grey speckle that repeat every 1 m.
- No downloaded texture is used. This amended plan §5.4 (P2-30 and P2-31, approved by the owner).

### Findings

- **Measured with contact shadows, ground detail and road detail all on, against the before set (QA pass and validator clean on all three):**
  - Porirua: 115.9 MB to 117.7 MB (+1.6%), mean frame time 662 ms to 712 ms (+7.5%).
  - Christchurch 500 m: 6.3 MB to 6.62 MB (+4.8%), 285 ms to 308 ms (+8.0%).
  - Kaiapoi: 158.9 MB to 163.0 MB (+2.6%), 1,290 ms to 1,333 ms (+3.4%).
- **The first build was 18.6% larger at Christchurch 500 m.** Four changes brought it to 4.8% (table in ADR 0110):
  - terrain normals and tangents made constant, 248 KB to 7 KB;
  - a self-lit share in the material instead of a brighter texture, 265 KB to 0;
  - one constant tangent on roads, 325 KB to 9 KB;
  - road texture coordinates rounded to 1.6 cm, 157 KB to 101 KB.
- **Tone is kept.** Ground and road patches measure 0.998 to 1.003 of their brightness without detail, and whole views 0.98 to 1.00.
- **Lighting alone shifts the colour.** In the spike, lit terrain without the self-lit share was 4 to 13% darker and cooler.
- **Seen:** a fine grey grain on roads and footpaths at 1.7 m that fades to an even tone from 20 m with no visible repeat, and a fainter grain on bare ground. `evidence/street-realism/detail/before-after-crops.jpg`, and the spike in `evidence/street-realism/p2-30/unlit-lit-normal.jpg`.
- **Default output is unchanged:** on the test fixture the terrain, transport, water and vegetation files are byte-identical with main.

### Tried and not adopted

- **Grain baked into the ground texture.** Re-encoding the six finest Christchurch textures with grain grew the whole product by 33% to 63%, because noise is what JPEG compresses worst. Not adopted.
- **The expected aliasing was not there.** The first assessment said the finest noise octaves alias into speckle. Measuring showed the texture code already skips every octave finer than two pixels. The close-up ground is smooth because it has no fine grain.
- **A shader in the project's own viewer** (detail per material class). Not pursued, because it serves one client and EDDIE's Terria viewer would not show it.

### Limitations and open questions

- **The grain is the same on every surface:** one map for all ground and one for all paved roads.
- **Slopes are not shaded on lit terrain.** Normals point straight up so that they compress, as on unlit terrain.
- **The road tangent is off the surface on a sloping road** by the slope, a few degrees.
- **On grass the grain is hard to see.**
- **Unpaved roads, road markings, bridge structures and rails keep their plain material.**
- **The self-lit values depend on the viewer's light,** so they belong to the style and may need changing for another viewer or lighting.
- **Frame time rose more than size** (up to +8.0% in software rendering). Software rendering makes per-pixel shading dearer than a graphics card does. The check on a graphics card is still owed.
- **Open question for the review:** whether either option becomes a default.

## Street furniture layer

### What it does

- With a `furniture` section in the style, a new `furniture` layer holds small generated models placed as instances, the way the detailed trees are.
- Mapped points from Overture `base/infrastructure` (OpenStreetMap) are placed where mapped. Street lamps are also placed by rule along streets that have no mapped lamp within 60 m.
- Every object says whether it is `mapped` or placed by `rule`, in its `reconstruction_method` field.

### Findings

- **Eight models in furniture library 0.1.0:** street lamp, path lamp, power pole, bench, bollard, waste basket, bus stop and bus shelter, 22 to 132 triangles each, each within its budget. `evidence/street-realism/furniture/models-sheet.png`.
- **Mapping is uneven.** Mapped street lamps: 494 at Porirua, 24 in Christchurch 500 m, 0 at Kaiapoi.
- **Placed, against the set with ground and road detail on (validator clean, no viewer errors):**
  - Porirua: 1,130 objects (823 mapped, 307 by rule), layer 1.18 MB (+1.0% of the product), mean frame time 712 ms to 746 ms (+4.7%).
  - Christchurch 500 m: 182 objects (153 mapped, 29 by rule), layer 0.18 MB (+2.7%), 308 ms to 306 ms (−0.7%).
  - Kaiapoi: 918 objects (112 mapped, 806 by rule), layer 1.05 MB (+0.6%), 1,333 ms to 1,373 ms (+3.0%).
- **A tile costs about 1 KB per object,** most of it glTF description and metadata rows, not geometry.
- **Furniture off changes nothing:** on the fixture every stage fingerprint is equal and `tileset.json` is byte-identical.
- **Seen:** lamps beside the road with their arms over it. At Kaiapoi the rule gives a lamp about every 45 m on one side. Nothing floats or stands on a carriageway in the eight views of each site. `evidence/street-realism/furniture/before-after.jpg`.
- **The tree-instancing code could not be reused unchanged.** It would have given bark-textured lamp posts. Two optional parameters were added, agreed with the Phase 2 agent, and tree output stays byte-identical (pinned by a test).

### Limitations and open questions

- **Rule-placed lamps are invented data.** At Kaiapoi 806 of 918 objects are by rule. The `mapped` or `rule` mark and the style switch are what keep that honest.
- **Objects stand upright at one point.** A bench on a slope is not tilted.
- **Directions are off by the grid convergence,** under 2° at these sites.
- **A rule lamp can stand at the mouth of a driveway that is not mapped.**
- **Lamps do not light the scene.**
- **Objects on a raised footpath have their foot 0.12 m inside the slab,** because furniture stands on the ground.
- **The mapped or rule mark is carried in an existing text field,** not a column of its own. A new column would have rebuilt every layer of every product.
- **Licence of the models:** see "Cross-cutting limitations".

## Kerbs

### What it does

- With `road.kerb`, paved roads of the listed classes gain a raised strip just inside their edge (0.12 m high and 0.15 m wide in the evidence).
- The strip is open at junctions, driveways, footpaths and the area boundary. It is geometry of its road, and adds nothing to the metadata.

### Findings

- **Measured against the furniture-only products (validator clean, no viewer errors):**
  - Porirua: 67.1 km of kerb on 358 roads, transport layer 7.04 MB to 8.13 MB (+0.9% of the product), frame time +1.1%.
  - Christchurch 500 m: 7.4 km on 55 roads, 0.72 MB to 0.81 MB (+1.2%), +4.1%.
  - Kaiapoi: 81.9 km on 393 roads, 7.24 MB to 8.47 MB (+0.7%), +1.5%.
- **Kerbs off changes nothing:** on the fixture every stage fingerprint is equal.
- **Seen:** a continuous raised edge on both sides of residential streets at Kaiapoi and Porirua. In central Christchurch the kerb is broken into short pieces where footpaths meet the road. At 20 m the kerb is a thin line. `evidence/street-realism/kerbs/before-after.jpg`.

### Limitations and open questions

- **Without raised footpaths the kerb is a low wall** with lower ground behind it, not a step up to a footpath.
- **Kerb faces are vertical and render dark** under the viewer's fixed sun.
- **A driveway that is not mapped gets no opening.**
- **Kerbs follow the road's mapped class and surface.** A paved rural road of a listed class gets one too.
- **Kerbs sit at the modelled road edge,** which comes from a class width where no width is mapped. The research below shows that edge is in the wrong place on some street classes.
- **Kerbs are not lowered at a pedestrian crossing** (ADR 0119).

## Raised footpaths

### What it does

- With `road.footpath`, mapped paved footpaths are lifted to kerb height (0.12 m in the evidence) and given side faces.
- The owner asked for this with the kerbs (P2-34) and approved it (P2-37).

### Findings

- **Measured against the kerbs products (validator clean, no viewer errors):**
  - Porirua: 558 footpaths, transport layer 8.13 MB to 8.54 MB (+0.3% of the product), frame time −2.2%.
  - Christchurch 500 m: 193 footpaths, 0.81 MB to 0.89 MB (+1.2%), +2.0%.
  - Kaiapoi: 367 footpaths, 8.47 MB to 9.18 MB (+0.4%), −0.3%.
- **Furniture, kerbs and raised footpaths together, against the set with ground and road detail on:** size +2.3%, +5.2% and +1.8%. Frame time +3.6%, +5.5% and +4.2%.
- **Christchurch 500 m was 0.2 points over the first size budget of +5%.** One attempt to cut the cost took the footpath share there from 101 KB to 81 KB. The owner has since set the budget at 25% with every option on (ADR 0120), so this is inside it.
- **Seen:** footpaths stand as slabs level with the kerb top. `evidence/street-realism/footpaths/before-after.jpg`.

### Limitations and open questions

- **Only mapped footpaths are raised.** A street with no mapped footpath gets none.
- **The grass strip between kerb and footpath stays at ground level,** so a raised footpath reads as a slab, not as ground level with the kerb top.
- **Side faces are vertical and render dark,** like the kerb faces.
- **There is no dropped kerb.** Where a footpath crosses a road it ends in a full-height face.
- **Footpaths by rule,** where none is mapped, were named in ADR 0112 as a later decision and are not built.

### Objects that stood in the wrong place (PR #307, 29 December 2026)

The review agent's audit of Kaiapoi (issue #305) counted objects against the roads and paths. Fixed: signs and signals in a road (21 to 0), rule lamps in the middle third of a footpath (46 to 2), kerbside cars and parking bays within 6 m of a joining street or a bus stop (27 cars to 0; 828 m of strip kept clear). The rules and the full table are in ADR 0112, amendment of 29 December 2026.

- **Still wrong:** 4 of 5 bus shelters stand across the edge of a raised footpath (a pad follows); 14 kerbside cars stand across mapped driveways; 4 signals and 1 give-way sign are left out because no place near them is clear.
- **Lesson:** a count of objects against surfaces finds what pictures miss. The first fix for signs left out 6 of 17 signals, and the first fix for shelters moved one onto a cycle rack; both were found by counting, not by looking.

## Parked cars in car parks

### What it does

- With `furniture.parked_cars`, a share of car-park bays gets a generated car. The bays are the same rectangles the ground texture paints: mapped parking spaces, and optionally generated rows in paved car parks with none.
- Furniture library 0.2.0 adds 30 car models: five shapes in six colours, 70 triangles each.

### Findings

- **What is mapped:** 5,239 mapped parking spaces at Porirua, 25 in Christchurch 500 m, 0 at Kaiapoi.
- **Measured with occupancy 0.55 and mapped and generated bays, against the same code without the key (validator clean on all three):**
  - Porirua: 3,346 cars, product 120.9 MB to 125.0 MB (+3.4%), frame time +4.8%.
  - Christchurch 500 m: 28 cars, 6.97 MB to 7.15 MB (+2.5%), +1.3%.
  - Kaiapoi: 905 cars, 166.1 MB to 167.8 MB (+1.0%), +1.2%.
- **Where the bytes go:** about 3 KB of glTF description for each distinct car model in a tile, and about 240 bytes of metadata per car.
- **One cut made:** glass and tyres share one material, which took Porirua from +4.0% to +3.4%.
- **Christchurch is the dear case.** There 28 cars cost 0.18 MB, because each stands almost alone in its tile and the product is small.
- **Thirty models are needed for six colours,** because the instancing extension has no per-instance colour that CesiumJS draws.
- **Seen:** cars stand between the painted lines. From 20 m a car park reads as in use. `evidence/street-realism/cars/before-after.jpg`.

### Limitations and open questions

- **Simple shapes.** The cars read as cars from 10 m and more. At 1.7 m beside one they are plainly blocks, and the wheels are boxes.
- **No street parking.** The road segments carry no parking-lane tags, so kerbside cars have no evidence to stand on. They need parking-lane data or a rule.
- **One occupancy for the whole area.** A supermarket and a commuter car park fill alike, and there is no time of day.
- **Slopes:** a car stands level at the terrain height under its centre. On a steep car park one end floats and the other sinks, by a few centimetres per degree.
- **No car is evidence of a real vehicle.** Each is marked as placed by rule with a synthetic appearance.
- **Hatchbacks are over their weight.** At Porirua they are 39% against a weight of 30%, because they replace shapes too long for short mapped bays.
- **Open question for the review:** whether any shipped style turns cars on.

### Reshaped cars (ADR 0140, furniture library 0.7.0)

- **Why:** the owner asked on 27 December 2026 for less boxy cars that stay generic.
- **What changed:** a bonnet that slopes to a chamfered nose, a chamfered tail, windows between painted pillars, a chamfered roof edge, and eight-sided wheels in dark arches. Sizes, colours and the two materials are as before.
- **Measured** (Christchurch 500 m, 28 cars): 182 or 186 triangles a car, from 70. The furniture layer grew from 445 KB to 556 KB. Validator clean.
- **Limits:** still angular up close. The tyre and its arch share one dark material, so together they read as one large wheel. No lamps, mirrors or door lines.

## Water waves

### What it does

- With `water.waves`, the water material gains a normal map of its existing ripple pattern (a 128-pixel image in each water tile), tangents, and its own roughness.
- A smoother surface gives glints and more sky reflection at low view angles.

### Findings

- **Measured on 23 December 2026 with relief 0.12 m and roughness 0.1 (validator clean on all three):**
  - Porirua: 22 water tiles, product 120.85 MB to 121.45 MB (+0.49%), mean frame time 723 ms to 715 ms.
  - Christchurch 500 m: 1 water tile, 6.97 MB to 6.99 MB (+0.31%), 319 ms to 323 ms.
  - Kaiapoi: 15 water tiles, 166.07 MB to 166.41 MB (+0.21%), 1,392 ms to 1,381 ms.
- **Cost:** about 23 KB a water tile.
- **Settings tried at Porirua:** relief 0.06 m with roughness 0.15 was barely visible at +0.9% of the product. Relief 0.15 m with roughness 0.08 on a 256-pixel map was clear at +1.4%. Relief 0.12 m with roughness 0.10 on a 128-pixel map was as clear at +0.5%, and was chosen.
- **Seen:** wave relief and small glints on the Porirua stream and the Kaiapoi River. On the narrow Avon the change is slight. `evidence/street-realism/water/before-after.jpg`.
- **No separate view-angle tint is written.** glTF has no material term for it. The lower roughness gives the effect through the viewer's standard lighting.

### Limitations and open questions

- **Still water.** The pattern does not move. Animation needs a custom shader or the viewer's own water material, both outside the product contract.
- **One pattern for all water.** Rivers, ponds and the sea share one wave pattern and one relief. Waves do not follow the flow or the wind.
- **No reflections of the scene,** only of the sky and the sun's light.
- **Checked in CesiumJS only.** A viewer that ignores normal textures shows the water as before.
- **Graphics-card frame rate not measured.** ADR 0117 asks that the owner's check on a graphics card (about 5 January) include a water view.

## Roof relief by normal maps

### What it does

- A normal map for each roof pattern (corrugated, tile, membrane, gravel), with tangents on the roof, so that ribs and tile courses catch the light.
- It was tried as a general improvement and not adopted. At the owner's request of 25 December 2026 it stays as an optional style key, `building.roof_texture.relief`, for views very close to a roof.

### Findings

- **First trial (23 December 2026):** Porirua product 120.85 MB to 122.41 MB (+1.29%), Christchurch 500 m 6.97 MB to 7.18 MB (+2.99%). Frame time unchanged. Validator clean.
- **Nothing changed at street level.** In the 16 fixed street views the mean pixel difference was about 0.2 of 255 at most. Eight extra views at 9 m, turned towards houses 20 to 40 m away, showed the same.
- **A slight change from above.** Two close-ups from 16 m up showed about 1.6 of 255. Tile courses were a little crisper and corrugated roofs looked the same. `evidence/street-realism/roofs/close-up.jpg`.
- **From about 10 m up** (the owner's question): twelve more positions gave at most 0.5 of 255, and 0.1 or less in Christchurch. `evidence/street-realism/roofs/from-10m-pitch-8.jpg`, `evidence/street-realism/roofs/from-11m-pitch-20.jpg`.
- **Why so little:** a rib is 0.2 m wide and a tile course 0.3 m. Beyond about 15 m each is under two pixels, and the colour texture already shows the pattern.
- **As an optional key, default and strong settings against none (validator clean on all nine builds):** product +1.3% and +3.8% at Porirua, +3.4% and +7.0% at Christchurch 500 m, +1.5% and +3.5% at Kaiapoi. Frame time unchanged.
- **Seen at the strong setting from 16 m, looking down at 40 degrees:** tile courses and corrugated ribs read clearly as relief. At the default setting the change is faint. `evidence/street-realism/roofs/option-strong.jpg`.
- **Where the bytes go (Porirua, first trial):** about half is the tangents (0.83 MB) and half the maps (0.72 MB).

### Limitations and open questions

- **It shows only from very close to a roof or above it.** A person at street level sees no change.
- **It is costly on a small product:** +7.0% at Christchurch 500 m at the strong setting.
- **For facades:** only relief at the scale of a window reveal, a sill or a bay is worth a normal map. Relief finer than about 0.5 m is invisible from the street.
- **Open question:** the compact tangent encoding, to be proposed to the Phase 2 agent before any facade normal map.

## Mapped pedestrian crossings

### What it does

- With `road.markings.crossings`, crossings that the map tags as a zebra or as two lines are painted on the road. The road's centre, lane and edge lines stop at the crossing.
- It is paint in the existing road markings: no new layer, material or metadata field.

### Findings

- **Drawn:** 22 at Porirua, 37 in Christchurch 500 m, 10 at Kaiapoi (validator clean on all six builds).
- **Mapped against drawn:** Porirua has 58 mapped as zebra or lines and draws 22, because most zebras there are mapped as two or three points across one road. Christchurch 500 m has 38 and draws 37. Kaiapoi has 23 and draws 10.
- **Most crossing points are not drawable.** Inside the areas, 57 of 165 crossing points at Porirua, 3 of 37 in Christchurch 500 m and 20 of 294 at Kaiapoi are tagged as a zebra. The rest are unmarked, or marked without saying how, or carry no marking tag.
- **Cost:** transport layer +0.1% to +0.3%, product under +0.1%, frame time within the run-to-run spread.
- **Seen:** zebra bars across the road between its edge lines, and two lines at a signal crossing. `evidence/street-realism/crossings/pairs.jpg`.

### Limitations and open questions

- **A crossing tagged only "marked" is not drawn.** Many real zebras are left out. Drawing these by rule needs the owner's view on drawing what the data does not state.
- **Crossings on bridges and in tunnels are not drawn.**
- **A second crossing within `min_gap_m` on the same road is not drawn.**
- **Lines are cut in plan view.** A bridge that passes over a crossing on the ground would lose its own lines above it. None of the three sites has such a case. The fix is known (cut only at-grade roads) and not built.
- **Width is the road's modelled width.** Where the mapped road is one line for two carriageways, the bars span both and the median.
- **A crossing set at an angle is drawn square to the road.**
- **A signal crossing gets its two lines but no stop line.**
- **Raised footpaths and kerbs are not lowered at a crossing.**

## Give-way and stop signs, bicycle stands

### What it does

- With `furniture.signs`, mapped give-way and stop signs stand beside the road, on the side drivers keep to in the region, facing the drivers they are for.
- Mapped bicycle parking is placed as a rack of three hoops, or as a single stand where the capacity is 1 or 2.
- Furniture library 0.3.0 adds four models.

### Findings

- **Placed (all builds validator clean):** Porirua 87 give-way signs, 2 stop signs and 9 racks. Christchurch 500 m 3 give-way signs, 43 racks and 1 single stand. Kaiapoi 72 give-way signs, 32 stop signs, 14 racks and 10 single stands.
- **Cost:** furniture layer 3.97 MB to 4.13 MB at Porirua (+0.13% of the product), 0.32 MB to 0.37 MB at Christchurch 500 m (+0.71%), 2.18 MB to 2.45 MB at Kaiapoi (+0.16%). Frame time within the run-to-run spread.
- **Seen:** each sign stands on the left of its approach and faces the driver. A sign for the other direction shows its grey back. `evidence/street-realism/signs/pairs.jpg`.
- **Tried and not adopted:** placing signs through the general furniture rule (move to the nearest road edge). The side and the facing would be wrong for about half of them.
- **Not done:** signs by rule at every minor-road junction. A rule would put signs where there are none.

### Limitations and open questions

- **No lettering on the stop sign.** The models have no textures.
- **Width is the road's modelled width.** On a road drawn wider or narrower than it is, the sign is that much too far out or in.
- **The untagged case is a guess.** Where the direction tag is missing (rare in the three areas), the nearer end of the street part is taken as the junction.
- **A rack is always three hoops,** whatever the capacity above 2. Wall loops, sheds and lockers are not told apart.
- **A sign's look by country is a later step** (ADR 0124). The models are one give-way triangle and one stop octagon.

## Traffic signals (merged, 0.178.0)

### What it does

- With `furniture.signals`, one signal pole is placed for each approach of a mapped signal, on the drivers' side, facing them.
- The model follows the country of the build's region through a table in the furniture library. There is a default model, a United States mast arm (with a mirror image for regions that keep left) and a French model. A style may override the choice.
- Furniture library 0.4.0 adds four models.

### Findings

- **An earlier assumption was wrong.** ADR 0121 left signals out because it took a mapped signal to sit at the middle of its junction. ADR 0122 checked 1,935 mapped signal points in the cached areas: 82% carry a direction and sit on one approach at its stop line, 1% say both directions, and 17% carry no direction.
- **Placed:** Porirua 6 poles from 6 mapped points, Christchurch 500 m 18 from 11, Kaiapoi 17 from 10. All six builds passed QA and are validator clean.
- **Cost:** product 126.29 MB to 126.32 MB (+0.03%), 7.336 MB to 7.383 MB (+0.6%), 169.26 MB to 169.30 MB (+0.02%). That is 32 to 46 KB a product.
- **Frame time:** 810 ms to 785 ms, 329 ms to 344 ms, 1,408 ms to 1,498 ms. The record reads this as run-to-run spread. A few dozen poles of 52 triangles cannot be measured this way.
- **Seen:** each pole stands at the kerb on the left of its approach and faces the driver. The French backboard and repeater head read clearly from 21 m. Images: `evidence/street-realism/signals/pairs.jpg` and `evidence/street-realism/signals/models.jpg`.

### Limitations and open questions

- **One-way streets are not known.** The pipeline does not carry the map's one-way tag. At a junction mapped as one point, a one-way street leading away still gets a pole. Points with a direction tag (82%) are not affected.
- **One pole per approach.** Real junctions often have a second head on the far side or on a median. Pedestrian signals and push buttons are not drawn.
- **No signal shows a phase.** The lenses are unlit colours.
- **One head height and one housing colour per country.** The United States alone has several regional kinds.
- **Width is the road's modelled width,** as for the signs.

## Small street objects (merged, 0.179.0)

### What it does

- Thirteen models for nine more mapped classes: fire hydrant, post box, drinking water, vending machine, information board, recycling, waste disposal, charging station and street cabinet. Mapped utility poles can use the power pole.
- A general model gives way to the model for the country of the build's region. The hydrant is a yellow cover plate in New Zealand, Britain, Ireland and Australia. The post box has United States, British and yellow forms.
- Furniture library 0.5.0.

### Findings

- **Placed:** Porirua 145 (128 of them hydrant plates), Christchurch 500 m 25 (18), Kaiapoi 7 (3). All six builds are validator clean.
- **Cost:** product 126.38 MB to 126.54 MB (+0.12%), 7.441 MB to 7.483 MB (+0.6%), 169.36 MB to 169.39 MB (+0.02%).
- **Frame time:** 769 ms to 808 ms, 327 ms to 329 ms, 1,425 ms to 1,421 ms, within the run-to-run spread.
- **Seen from 5 m:** the yellow plates lie flat on the berm beside the kerb, and the other objects stand upright at a believable size. Images: `evidence/street-realism/objects/pairs.jpg` and `evidence/street-realism/objects/models.jpg`.
- **5 of 17 views picked at new objects showed nothing new.** In 3 the camera stood inside a building or behind a tree. In 2 the object was outside the frame after the move off the carriageway.

### Limitations and open questions

- **Three models are not seen in any build.** No utility poles, recycling bins or charging stations are mapped in the three areas, so those are checked by unit tests and the model sheet only. The four country models that no New Zealand build places are likewise seen only on the model sheet.
- **Colours are a first guess per country.** Post boxes are not yellow everywhere in the countries listed, and hydrant colours vary inside the United States.
- **A hydrant plate is moved off the carriageway** like other furniture. Real covers are often in the road.
- **Vending machines, charging posts and information boards have no content:** no brand, screen or map.
- **Not drawn:** bicycle rental docks, ATMs, artwork, fountains, toilets and catenary masts.

## Overhead wires (merged, 0.183.0)

### What it does

- With `furniture.wires`, three sagging wires are drawn between two consecutive points of a mapped minor power line, where both points lie on a drawn, mapped power pole. Those poles turn so that the cross-arm lies across the line.
- Nothing is invented: where a pole is not mapped, no wire is drawn.
- The wires are a plain mesh in the furniture tile, a writer addition agreed with the Phase 2 agent.

### Findings

- **Where the data allows it:** in the cached areas, one city has street-level lines mapped well (3,190 poles, 397 minor lines, 89% of line points on a mapped pole, median span 32 m). Elsewhere the mapped lines are mostly transmission lines with spans of 200 to 750 m and few towers mapped.
- **Measured at Porirua only:** 153 spans. Furniture layer 3.864 MB to 4.542 MB. Product 126.29 MB to 126.97 MB (+0.5%). Mean frame time 810 ms without against 785 ms with, within the run-to-run spread. Validator clean.
- **Mesh size:** a first version with flat-shaded quads cost 1.56 MB for the same spans. Shared vertices brought it to 0.68 MB.
- **Seen:** three sagging wires run from pole to pole and meet the ends of each cross-arm. Image: `evidence/street-realism/wires/pairs.jpg`.
- **Tried and not adopted:** flat ribbons (they vanish when seen edge on, the usual view from the street) and one-pixel lines (viewers differ in how they draw them).

### Limitations and open questions

- **Measured on one site.** Christchurch 500 m and Kaiapoi have no mapped pole lines.
- **Wires thin out with distance.** At 0.04 m wide a wire is under a pixel beyond about 80 m and breaks into dashes. A wider wire far away, or a cut-off distance, is a possible follow-up.
- **Only where both poles are mapped.** A line with unmapped poles gets no wires, and a street with poles but no mapped line stays as it was.
- **No transmission lines in practice.** Their towers are not drawn, and their spans are longer than the default limit of 120 m.
- **No service lines to houses and no transformers.**
- **Three wires on every span,** whatever the real line carries.
- **Open question:** poles invented along a mapped line would draw wires in more places, but the poles would be guesses. Left for a later step with its own evidence.

## Gates across the way (merged, 0.180.0)

### What it does

- With `furniture.gates`, a mapped gate, barrier arm, block or cycle barrier is placed on the centreline of the way it is mapped on, lying across it. A way for vehicles gets the wide gate.
- Five models in furniture library 0.6.0.

### Findings

- **The map supports the rule.** In the cached areas, 1,530 of 1,689 mapped gates (91%) lie within 0.5 m of a way's centreline.
- **Placed:** Porirua 44 (40 vehicle gates, 2 pedestrian gates, 2 barrier arms), Christchurch 500 m 5, Kaiapoi 16. Validator clean.
- **Cost:** furniture layer +97 KB, +43 KB and +60 KB. That is under 0.1% of the product at Porirua and Kaiapoi and 0.6% at Christchurch 500 m.
- **Frame time:** 808 ms to 775 ms, 329 ms to 323 ms, 1,421 ms to 1,433 ms, within the run-to-run spread.
- **Seen in 22 views:** good on open ways, where the gate lies square across the way at a believable size. Image: `evidence/street-realism/gates/pairs.jpg`.
- **Poor in 9 of the 13 gate views at Porirua and Kaiapoi:** the gate stands in a solid fence that is drawn through it. The next piece fixes this.

### Limitations and open questions

- **One width for each model.** A 3.8 m gate stands on a 3 m drive and on a 6 m road alike. In one Christchurch lane it runs into the wall beside it.
- **Every gate is drawn closed.** The map rarely says.
- **One look for all gates:** no wrought iron, timber leaf or sliding gate.
- **Gates off every way (about 1 in 10) are left out.**
- **No blocks or swing gates are mapped in the three areas,** so those models are checked by unit tests and the model sheet only.
- **Not drawn:** kissing gates, stiles and cattle grids (34 points in the cached areas together).
- **Whole-product sizes were not compared,** because the buildings layer differs by more than this option's cost from run to run.

## Openings in barriers at gates (merged, 0.181.0)

### What it does

- With `barrier.gate_gap_m`, a mapped fence, wall or hedge is cut open at each mapped gate within 1 m of it. The width is set per gate class, with a narrower one on ways for people on foot or on bicycles.
- It is in the barrier layer, which belongs to the Phase 2 agent, and the design was agreed with that agent.

### Findings

- **Gates near a mapped barrier:** 36 of 44 placed gates at Porirua, 5 of 13 at Kaiapoi and 1 of 5 in Christchurch 500 m lie within 1 m of one.
- **Openings cut:** Porirua 59, Christchurch 500 m 2, Kaiapoi 7. Validator clean.
- **Cost:** barriers layer −7.1 KB, +0.1 KB and −1.5 KB.
- **Seen:** all 9 close views that had a fence through the gate now show the gate in an opening. Image: `evidence/street-realism/gate-gaps/pairs.jpg`.
- **One wide opening, checked:** at one Porirua pedestrian gate the opening is about 5.8 m. The 12.4 m fence there has two mapped gates, and the 0.8 m piece left between them is dropped by an existing rule for pieces under 1.5 m.

### Limitations and open questions

- **Barriers inferred from parcels are not opened.** A mapped gate in an inferred fence is left for a later step.
- **The opening does not know the gate model.** Its width comes from the style, so the two must be kept in step by hand (3.8 m and 1.2 m in the evidence).
- **A gate more than 1 m from its barrier opens nothing.**
- **Alone, this change leaves a plain gap.** The pictures need the gates (merged, 0.180.0).

## Orthophoto detail on paved and bare ground (tried and not adopted)

### What it does

- A trial style key laid the orthophoto's fine brightness pattern over the generated ground texture, only on clear paved and bare ground.
- It was not merged. The code stays on branch `h3-ortho-detail`.

### Findings

- **Cost was low.** First attempt: product +45 KB (+0.6%) at Christchurch 500 m and +1.66 MB (+1.3%) at Porirua.
- **The look was the problem.** After masking, clear paved ground is a set of small patches. On Christchurch's cleared lots the pattern arrives as disconnected pieces of rubble, kerb and old markings. On a Porirua hillside it shows as speckle.
- **A second attempt** (mapped materials only, soft edges) removed most of the pattern. The Christchurch texture was almost what it was without the key.
- **Hardly visible from the street.** In the 8 fixed Christchurch views of the first attempt the difference shows in two views from 20 m and in none from eye height.
- Image: `evidence/street-realism/ortho-detail/pairs.jpg`.

### Limitations and open questions

- **Not tested on a site with large, clean, mapped paved areas** such as an airport apron or a port. The pattern may be worth more there.
- **The Porirua views were not compared one by one.**
- **Better sources named for paved detail:** LiDAR intensity for painted markings, and a generated paving pattern from mapped surface tags. Neither is built.

## LiDAR intensity for markings (research)

### What it does

- A spike on 23 December 2026 looked for road paint in the intensity of LiDAR returns. Nothing is built from it.

### Findings

- **Point density decides.** Christchurch (about 21 ground points per square metre) shows painted markings clearly at 0.25 m. Porirua (about 6) shows zebra bars and long lane lines only. Kaiapoi (about 3) shows none.

### Limitations and open questions

- **It cannot be a general source.** It could later confirm or correct mapped crossings where the survey is dense.
- **Not used yet.**

## Kerbs from ground LiDAR points (research)

### What it does

- A spike on 26 December 2026 looked for the kerb as a step in the LiDAR ground points, to place kerbs where they really are. There is no code in the repository.
- **Method:** cross-profiles every 5 m along streets in one 300 m window at each site, looking for a step of 0.06 to 0.25 m within 2.5 m of the modelled road edge.

### Findings

- **A step was found on** 50% of street sides at Porirua (552 sides), 10% in central Christchurch (342 sides) and 6% at Kaiapoi (254 sides).
- **False positives:** the same test inside the carriageway, where no kerb is, fires on 6.5%, 0.6% and 0.4%.
- **Where the step lies:** at Porirua a median 0.3 m inside the modelled edge, with a wide spread (quartiles −1.5 m and +0.5 m). In Christchurch and Kaiapoi the few steps found lie about 1.6 m outside it.
- **Point density does not explain it.** Christchurch is the densest and finds few.
- **The ground classification does not hide the step.** Using all last returns instead of ground-class points was no better (9%, 42% and 0%).
- **A wider search explains Christchurch.** Looking up to 6 m outside the modelled edge finds a step on 50% of sides there, a median 3.1 m outside it (quartiles 2.9 m and 4.1 m). The modelled street is too narrow there.
- **What it led to:** kerb steps alone are not a basis for placing kerbs, but the cross-section gives a street's real width on flat ground (next section).

### Limitations and open questions

- **One 300 m window a site.**
- **Not checked:** whether central Christchurch has low or flush kerbs.
- **Kerb steps alone are not a basis for placing kerbs.** Kerbs stay at the modelled road edge.

## Street widths measured from the ground model (merged, 0.170.0)

### What it does

- A street without a mapped width was drawn at a fixed width for its class. The terrain stage now measures each street kerb to kerb from cross-sections of the 1 m ground model, and every layer uses that width where both gutters show.
- The owner asked for it on 26 December 2026: measured from the LiDAR, generic for any site with LiDAR, and on by default. It is the one piece of this workstream that is not opt-in. A style can switch it off with `road.measured_width: false`.
- It runs on sites whose ground model source has a grid of 1 m or finer. A mapped width wins, and a street is never drawn narrower than its class width.

### Findings

**The research that led to it**

- **No street in the three 300 m windows has a mapped width,** so each gets its class width from the style.
- **First spike, the 300 m windows** (`evidence/street-realism/kerbs/sections.jpg`, the median cross-section of all sections of a site):
  - **Central Christchurch:** the road falls to a gutter 6.7 m out on both sides (quartiles of single sections 5.5 m and 6.9 m). The model draws 3.0 m a side. That is about 13.4 m kerb to kerb against 6 m modelled.
  - **Kaiapoi:** gutters 5.3 m and 6.1 m out, against 3.0 m a side modelled. That is about 11.4 m against 6 m.
  - **Porirua:** hilly, so the lowest point is not the gutter. The step test puts the kerb a median 0.1 to 0.3 m from the modelled edge (12 m streets).
- **Second spike, whole sites from the 1 m ground model.** One width for each street part of 30 m or more, kept only where both gutters show and the part is near flat. This narrows the first finding.
  - **Share measured:** 46% of street length at Kaiapoi (133 of 341 parts), 26% in Christchurch 500 m (10 of 49) and 26% at Porirua (63 of 258).
  - **Kaiapoi:** residential streets 8.0 m (84 parts, quartiles 7.5 m and 10.1 m) against 7 m modelled. Unclassified streets 10.0 m (29 parts) against 6 m. Secondary streets 13.0 m (13 parts) against 10 m.
  - **Christchurch 500 m:** tertiary 13.2 m (4 parts) against 8 m. Secondary 11.5 m (3 parts) against 10 m. Unclassified 12.0 m (2 parts) against 6 m.
  - **Porirua:** residential 7.8 m (26 parts) against 7 m. Secondary 11.5 m (19 parts) against 10 m. Unclassified 10.0 m (11 parts) against 6 m.
  - **Buildings:** no widened street touched a building footprint at any site.
- **Correction to the first spike:** the Kaiapoi window lay on unclassified streets, so its 11.4 m does not stand for the town.
- **Reading:** the class widths are about right for residential streets, and too narrow for unclassified streets (by about 4 m) and for central-city streets. A width per street fits this better than new class widths.
- **The map source cannot fill the gap.** It has no lane counts, and a width on 2.8% of 13,517 street segments in the cached areas.

**The option as built (ADR 0128)**

- **Share measured (three sites, each built with the measurement off and on, all validator clean):** 5 of 49 streets in Christchurch 500 m (15% of street length, median widening 5.0 m), 103 of 399 at Kaiapoi (31%, 3.0 m), 53 of 350 at Porirua (24%, 1.0 m).
- **Checked against the orthophoto on 14 measured streets:** the measured edge lies on the kerb line, and takes in parking bays where a street has them. `evidence/street-realism/widths/ortho-kaiapoi.jpg`, `ortho-christchurch.jpg`, `ortho-porirua.jpg`.
- **Product changes:** Kaiapoi road area 624,977 m² to 667,257 m² (+6.8%). No building was lost or gained at any site. Product size changes by under 0.1%.
- **Seen from 14 m:** the wider carriageway reaches the mapped footpaths. `evidence/street-realism/widths/pairs.jpg`.
- **Five sites outside New Zealand, measured but not built:** 14% of street length at Tucson (median widening 6.0 m), 17% at Burlington (0.5 m), 5% at Ottawa (2.0 m), 8% at Zürich (1.5 m) and 2% at Luxembourg (1.0 m). On eight streets at each, drawn over the orthophoto:
  - at Tucson the measured edge lies on or close to the edge of the seal;
  - at Burlington the method misses the kerb, and the streets stay at about their class width. The streets there have a shallow dished profile with no kerb step in the 1 m ground model, and the rule places the gutter at the low point, inside the edge of the seal;
  - at Ottawa, Zürich and Luxembourg the measured width lies between the class width and the real one;
  - on none of the 40 does the measured edge lie clearly outside the seal.
- **Tried and not adopted:** a rule that looks only for the rise at the kerb measured 2% of street length at Kaiapoi against 31%.

### Limitations and open questions

- **Most street length is not measured:** 69% to 85% at the three sites keeps its class width. No gutter shows in the 1 m ground model on rural roads, embankments, streets that fall to one side and streets with low kerbs. A town therefore still has streets drawn too narrow. Outside New Zealand the share measured is lower still.
- **The width is centred on the mapped centreline.** Where the centreline is off-centre, or a street has parking on one side, the street is the right width in the wrong place by up to a metre or two. Offsets for each side are the planned second step and need a change in every stage that draws a road edge.
- **Lane markings do not follow.** A street now 13 m wide still carries one centre line. Much of the extra width is kerbside parking. See "Kerbside parking strips" below.
- **Kerb to kerb includes parking bays and painted medians.**
- **A footpath mapped inside the real carriageway disappears** under the wider street (3 footpaths and 1 cycleway at Kaiapoi).
- **The settings are first values,** checked by eye against the photo, not fitted to surveyed kerb lines.
- **Built evidence is three New Zealand sites.** The five sites in other countries were measured and checked against their photos, but not built. Streets with open drains or no kerb are expected not to measure, which has not been tested.
- **The widest measured street (19.0 m, Kaiapoi) lies outside the orthophoto** and could not be checked.
- **Existing sites keep their old source locks.** For those the build reads the ground model's grid from the shipped source list. A copy of the software installed without that list measures nothing from an old lock until the sources are fetched again.

## Kerbside parking strips

### What it does

- With `road.markings.parking` in the style, a street that was measured kerb to kerb and is 10.5 m or wider gets a dashed line 2.2 m in from each edge, between the traffic lanes and the parking. Tertiary and busier streets also get a mark across the strip every 6 m.
- The owner asked for it on 26 December 2026, and approved four steps: the strip by rule, mapped tags winning, lanes and parking tags read from OpenStreetMap directly, and parked cars in the strips. This is the first.

### Findings

- **The extra width of measured streets is kerbside parking** on the streets checked against the orthophotos: marked bays with parked cars in Christchurch (tertiary, 13.0 m), painted edge lines with a 3 m strip at Kaiapoi (tertiary, 13.0 m), and unmarked kerbside parking at Kaiapoi (residential, 12.5 m).
- **The mapped data hardly shows it.** In OpenStreetMap, 1 street in 675 at the three sites has a `parking:` tag. The lane count is mapped on 57% to 86% of streets. The road source (Overture) passes on neither.
- **Each Overture road carries its OpenStreetMap way id,** so tags can be joined by id without matching geometry.
- **Strips drawn (three sites, built without and with the key, validator clean):** 4, 34 and 15 roads, 0.7 km, 6.3 km and 2.9 km. Transport layer +12 KB, +162 KB and +76 KB.
- **Most measured streets are evenly placed about the mapped centreline:** the two gutters are within 1 m of each other on 83%, 79% and 92% of measured street length. Of the length that would otherwise get strips, 0%, 14% and 3% is left out as lopsided.
- **A dated Overpass query is repeatable:** the same query 7 minutes apart returned identical content after the live data had moved on.

### Limitations and open questions

- **Two lines at the kerb.** The strip line runs beside the solid edge line, which is not how every street is marked.
- **A strip is inferred.** It says the street has room for parking, not that parking is allowed. No-parking lines, bus stops, loading zones and driveways are not known, and marks run across driveways.
- **Only measured streets get strips,** which is 15% to 31% of street length at the three sites before the width test.
- **Lopsided streets get none** until a road can be drawn with a separate offset on each side.
- **Two traffic lanes are assumed** until the mapped lane count is read.
- **One strip width.** Angle parking is drawn as a parallel strip.
- **The marking follows New Zealand practice** as seen at the three sites.

## Routes that are not there (ADR 0152)

### What it does

- **Left out:** a stretch of road, path or railway that Overture flags as abandoned, under construction or indoor. It is taken out in the features stage, so the terrain, the road surfaces, the kerbs, the street objects and the plants all see the same roads.
- **Kept:** the built part of a road flagged at one end, and a disused railway (its track is usually still there).

### What the pictures show

`docs/evidence/street-realism/route-flags/kaiapoi-above.jpg`, Kaiapoi from 320 m above, the rule off on the left and on on the right.

- **Top:** a subdivision whose streets are mapped as under construction. With the rule off, a grid of sealed streets with centre lines lies on bare earth. With the rule on they are gone, and the earthworks in the aerial photograph show through. The abandoned track across the block is gone too. Trees stand in slightly different places, because trees keep off roads.
- **Bottom:** a cycleway of which the southern half is under construction. Its built half stays.

### Numbers

- **Kaiapoi:** 13 of 1,196 segments touched, 833 m of 206.9 km left out. The road network has the same two connected parts before and after, so no kept piece is cut off.
- **Porirua** (counted from its table, not built): 69 segments, 1,672 m of 188.4 km, of which 61 are indoor footways; 590 m of disused railway stays drawn.

### Limits

- **The map can be behind.** A street that has opened since the last edit is left out. `features.leave_out_route_flags: []` draws everything.
- **A segment flagged only in its middle is drawn whole** (4 at Porirua), because cutting it in two would need a new form of feature ID.

## OpenStreetMap tags read directly

### What it does

- An optional source fetches the tags that Overture drops (lane counts, kerbside parking, landmark tags such as `historic=castle`) from the Overpass API, and joins them to the Overture roads and buildings by the OpenStreetMap id each record names.
- With parking strips on, a road takes its mapped lane count in place of the two-lane assumption, and mapped parking tags decide each side.

### Findings

- **The join by id works.** At Christchurch 500 m every road and path record that names a way found it, and all 183 buildings with an id found their area. The only records without a match are tram tracks, which are not fetched.
- **A record can name several objects.** A road segment may name a route relation before its way, and more than one way. Taking the first id joined only 91% of roads.
- **A way is returned only for the nodes it has inside the query box,** so ways that cross the edge of the area were missed until the box was widened by 100 m.
- **A dated query is repeatable,** and the cleaned content has the same checksum whenever it is fetched.
- **Responses carry contributors' names and ids.** They are dropped before anything is cached.
- **Mapped lanes change little at one small site:** 51 roads took a lane count, and one 120 m street lost its strips because its lanes leave no room.

### Limitations and open questions

- **Kerbside parking is hardly mapped** at the New Zealand sites (1 street in 675), so the mapped parking rule is tested by unit tests and not yet seen in a product.
- **A mapped lane count that does not fit the width** is set aside (7 at Christchurch 500 m, all on streets that were not measured). Lane lines are still drawn by road class, not by the mapped count.
- **Not verified:** how far back the Overpass service serves a dated query, and how it behaves for a large city.
- **Left and right** are taken by the direction of the way, on the understanding that an Overture segment keeps it. This has not been checked against a street with parking mapped on one side.

## Parked cars at the kerb (written, follows the strips)

### What it does

- With `furniture.parked_cars.kerbside` in the style, a share of the 6 m bays in the kerbside strips gets a car, parallel to the kerb and pointing the way the traffic beside it goes.

### Findings

- **Cars at the kerb change a wide street more than the lines do.** With six bays in ten filled, the streets read as lived-in.
- **Counts at 60%:** 72, 894 and 311 cars at Christchurch 500 m, Kaiapoi and Porirua. The furniture layer grows by 0.15 MB, 1.1 MB and 0.16 MB.
- **One place works out the strips.** The transport stage writes the bays to a side table and the furniture stage reads it, so a car always stands in a bay that is drawn.

### Limitations and open questions

- **The cars are the simple box models** used in car parks. From eye height the nearest ones look blocky.
- **Cars ignore driveways,** as the bays do.
- **One share for the whole site.** A shopping street and a cul-de-sac fill equally.
- **Which way each car faces** is covered by a unit test and was not judged from the views.

## Grass tufts on open ground

### What it does

- With a `groundcover` section in the style, a new layer places grass, tussock and flax tufts from the tree library in the land classes the style lists, and beside water. The style chooses the species.
- Evidence: `evidence/street-realism/groundcover/pairs.jpg`.

### Findings

- **Wet edges gain the most.** Flax and toetoe above low tussock turn a bare painted bank into a planted one.
- **A leaf tile is too large a unit for small plants.** Level-3 tiles are 256 m wide. A budget of 400 tufts there cut 823 of 2,011 at the smallest site. Tiles two levels finer (64 m) hold the full density and load only within about 120 m.
- **Budgets still bind on large natural areas:** 10,096 of 28,234 tufts were cut at Kaiapoi and 27,657 of 78,730 at Porirua, where four in five are rough grass in scrub.
- **The cost is small:** 0.45 MB, 3.6 MB and 5.6 MB at the three sites, and 3 to 15 seconds.
- **A lattice tied to the map keeps placement stable.** A tuft's place depends on its lattice cell, land class and model only, so it does not move when the AOI, the tiles or other entries change.
- **A model preview is not a viewer check.** The first real views showed the library's tufts upside down, because the preview that had been used reads textures the other way up. They also showed that the library stores each tuft 10 m tall.
- **Flat cards need even lighting.** Lit by their own face directions, the tufts went close to black on the side away from the viewer's fixed sun. Lighting every card the same (library 1.29.0) fixed it.

### Limitations and open questions

- **The tufts are not tinted to the ground beneath them,** so green grass stands out on pale, dry ground. (They rendered dark at first; the even card lighting of library 1.29.0 fixed that, and the evidence views were redone with it.)
- **From 8 m the low tussocks read as dots.** They are meant for eye height.
- **Verges are not planted:** there is no mapped verge polygon. Dunes need a mapped `dune` or `sand` class, and none of the three sites has one.
- **Gardens are planted as the style says,** whatever really grows in them.
- **Not seen in a product yet:** seasonal heads, the photo cards, and any site outside New Zealand.
- **Rings** of hummock grass are not a clump form yet.

## Facade detail (started: parapets)

### What it does

- Plan section H lists facade detail as the last part of H3.
- **Parapets (ADR 0137, open pull request):** a landmark look's `parapet` is drawn as battlements along the level outer wall tops of flat roof parts, in the near tiles, in the wall colour. Evidence: `evidence/street-realism/parapets/pairs.jpg` (on the pull request's branch).
- Since then the building style packs (ADR 0115, workstream I) have set the order: this workstream writes the facade renderer as step 4, after the pack format and the packs themselves.

### Findings

- **From the roof trial (ADR 0118):** relief finer than about 0.5 m is invisible from the street. Tangents are required by the validator and cost as much as the maps. The tangent derivation from texture coordinates on branch `h3-roof-normals` works for walls as it stands.

- **Parapets are cheap.** Tried on 39 real buildings at Christchurch 500 m: 1,600 merlons on 3.6 km of wall top cost 22,654 triangles and 381 KB, about 17 KB per 1,000 triangles. No building reached the cap of 4,000.
- **Real roof meshes split a wall top into many short edges.** Joining them into runs before fitting merlons is what makes the battlements even.
- **Adding to the drawing, not to the mesh,** keeps the measured height, the storey fitting and the city model unchanged.

### Limitations and open questions

- **No castle has been built yet.** The parapet was tried with a test entry on city buildings. A site with a mapped castle and LiDAR is needed to see the real case.
- **Broken roofs look busy:** many small roof parts give many short runs and plain blocks.
- **Party walls** are known only in textured styles, and sloping wall tops get no parapet.
- **A measured roof edge may already be the top of a real parapet,** so drawn battlements can stand up to their own height too tall there. Accepted for castles; plain parapets will be drawn only where the roof is not measured (ADR 0138, proposed).
- **A compact tangent encoding** is to be proposed to the Phase 2 agent first.
- **Measure first:** the facade renderer gets the same before and after views and size table before any normal map is proposed to the owner.
- **What the packs ask of the renderer** is listed in the building styles findings, `reference/building-styles/FINDINGS.md`, section 5: the contrasting base band, balconies, cladding patterns, a stone material generator, Sana'a's gypsum tracery, and the owner's two window rules (no window above the line where the roof slope begins unless it is whole, and no window against the front door). Those items are this workstream's to build.

### Balconies (ADR 0139)

- **What it does:** a building whose look has a `balcony.share` draws once whether it has balconies. They go on the door's wall face, on the upper storeys, one to a window bay (a house gets one over the door). Open ones are a slab with a solid rail; enclosed ones are a closed box. Near, textured tiles only; the mesh and the city model are unchanged.
- **Measured** (Christchurch 500 m in the Malta pack, a stress test): 43 of 142 buildings drew balconies and 18 got them (280 single, 17 full-width storeys); 7,650 triangles; the buildings layer grew 8.2%. In the Canterbury pack only 1 building got them.
- **Limits:**
  - The door's face is not always the main front, so some balconies sit on an end wall.
  - A balcony may hang over a road or footpath; only other footprints are kept clear.
  - Buildings without a door, one-storey buildings and untextured styles get none.
  - The rail is a solid panel: no balusters, glass, corbels or loggias.
  - How many balconies a building has follows one rule; the packs' free-text `kind` is not read.
  - The triangle cap was measured on a 500 m square of central Auckland: 23 buildings got balconies, 56 storeys fell back to the full-width form, the largest building used 1,820 of 2,000 triangles, and the largest tile grew 7.9%.

### Plinth band (ADR 0148)

- **What it does:** a look's `base` (657 looks in the library have one) is drawn as a band along the foot of the walls, in its own colour per building.
- **Finding (central Christchurch):** 24 of 142 buildings with the Uruguay pack, 3 with the Canterbury pack; about 1% on the buildings layer. The band gives house walls a foot and separates them from the ground.
- **Limitation:** a base taller than a quarter storey is drawn a quarter storey high, so a ground floor in another colour (about 80 looks) is not shown yet.
- **Limitation:** flat colour; the base's material is not drawn. On sloping ground the band is partly buried uphill.
- **Finding (the review agent, after the doors moved into window bays):** the band's gap was taken from the mapped door edge, so on about half of Kaiapoi's banded houses it was no longer at the door. The band now takes the door's drawn place and width and runs up to its frame. A door on a wall without window bays gets its gap too.

- **Plain parapets (ADR 0138, merged 0.229.0):** the parapet renderer draws a plain upstand with a 5 cm coping in the trim tone; nothing uses it until the stage change (the Phase 2 agent's PR #280) and a pack ask for it.
### Eaves soffit and fascia (ADR 0147)

- **What it does:** a template building's roof overhang gets an underside (soffit) and an edge board (fascia; a bargeboard on a gable), in the trim tone.
- **Finding (Basel, `--style auto`):** the overhang alone hardly shows from the street, because its underside is not drawn. With the soffit and the board the roof edge has depth. 561 of 2,013 buildings; 11,528 triangles; buildings layer +3.4%.
- **Limitation:** templates only; measured roofs have no overhang.
- **Limitation:** the colour is the default trim tone off the wall colour, not a look's own trim colour.
- **Limitation:** near tiles only; no gutters.

### Gable ends (ADR 0146)

- **What it does:** with a style pack, the wall above the eaves of a gable end is plain. Before, the window rows continued up into the gable and were cut by the roof line.
- **Finding (Kaiapoi, Canterbury pack):** 2,937 of 4,642 buildings have a gable end that changed; 49,228 m² of wall became plain. On houses the piece of window in the apex is gone. On large buildings the rows that shrank towards the ridge are gone.
- **Finding:** cutting exactly at the eaves left slit windows where the eaves fell inside a window row. The cut now goes on a storey line.
- **Finding (the owner's review):** moving the cut up to the next storey line kept rows whose windows reached above the eaves, on 1,752 buildings. The cut is now at or below the eaves, so no window is above them. This leaves a large plain area on a gable end, which the owner judged realistic.
- **Finding (the review agent's check):** where a gable covers only part of a wall, the plain area ended at the gable's edge and sliced a window there (570 walls at Kaiapoi). It now ends upright beside a window or on a bay line.
- **Finding:** a steep gable that is more than half the wall's height holds real storeys. It keeps its windows (189 of 16,024 gables at Kaiapoi).
- **Finding (the review agent's check):** in a gable kept by the exception, the roof line still cut 495 windows. A window that the wall does not wholly hold is now left out, and none is cut.
- **Finding (the review agent's check):** a cut put new corners on the edges of the triangles beside it. Tiles round positions to about 1.6 cm, so those edges opened as hairline cracks (1,781 on 1,216 buildings at Kaiapoi). The edges beside a cut are now split at its corners, and no new crack is left.
- **Limitation:** the cost at Kaiapoi is +9% on the buildings layer (22.8 MB to 24.8 MB), +1.7% on the whole product and +13% building triangles over all detail levels; the heaviest tile is unchanged. A wall under a single slope is plain above its low end.
- **Limitation:** default products are unchanged; the rule is on only with a style pack.

### Porches, fences and door colours (ADR 0143 amendment, 30 December 2026)

- **What it does:** a porch keeps out of the carriageway; the piece of a fence under a porch is left out; a door almost the colour of its wall takes another colour of its palette.
- **Pictures** (`docs/evidence/street-realism/porches/fences-doors.jpg`, Kaiapoi, Canterbury pack): in rows 1 and 2 the fence that stood between the posts and the door has a gap as wide as the porch. In rows 3 to 5 a door that could not be seen (black on black, white on off-white) is now white or brown and plain to see.
- **Numbers:** doors closer than 15 to their wall, 573 to 2 of 4,642; 96 fence lines cut, 213 m; 4 porches that stood in a road are left out.
- **Limits:** the fence gap is only as wide as the porch; a porch in a road is left out, not moved; 15 is a judgement.

### Porches at the door (ADR 0143)

- **What it does:** where a style pack's look names a canopy, porch, veranda or arcade, the building gets one on its door face: a flat slab, on posts or piers except for a canopy.
- **Finding (Christchurch 500 m, Canterbury pack):** 49 of 105 buildings got one, for 586 triangles in all. Verandas on posts read clearly from the street; canopies read as a shelter over the door.
- **Finding (the owner's direction, hub #65, 28 December 2026):** the style packs often ask for a canopy across the whole face, which drew canopies of 15 to 38 m. A canopy or porch is now held to the entrance area (at most 4.5 m and 60% of its face) and a veranda to a house front (12 m); only an arcade runs the whole face.
- **Limitation:** 50 buildings got none because their door edge is on a wall shared with a neighbour. Making the porch smaller where a neighbour is in the way rescued only 3. The cause is door placement on enclosed units, which is outside this work.
- **Finding:** hung under the storey head, a canopy sat well above the door on a tall ground storey. A first correction to 0.3 m over the door was too low (the owner, 28 December 2026). A canopy or porch now has its underside at most 0.9 m over the door's head (0.6 m also read as low); verandas and arcades keep to the storey head.
- **Finding (the owner, 28 December 2026):** doors were drawn over the facade texture's windows, and on the mapped footprint edge, up to 0.5 m from a measured wall. The door now goes on its wall face. At Christchurch 135 of 136 doors are on the wall. This is in the door drawing, so it reaches every product.
- **Finding (the owner's second look):** a plain panel of wall behind the door read as painted over the windows. A real building has no window where its door is. The door now stands in the middle of a window bay and takes the window's place: plain wall on a punched front, a glass double door on a glazed front.
- **Finding (the owner):** a veranda post could stand in front of the door, and moving posts aside left the door off-centre between them. A porch is now centred on its door with an even number of evenly spaced posts.
- **Finding:** an untextured part beside a textured wall needs the texture's tone as linear light, or it comes out too light (the first glass doors did).
- **Limitation:** a glass door's head does not line up with the glazing's transom. A veranda on a door away from the middle of its wall is shorter than before.
- **Limitation:** the door's height is one value per style, so the canopy can be a little high or low over a real door.
- **Limitation:** before and after sizes are not comparable between two builds, because the building reconstruction itself varies slightly from run to run.

## Cross-cutting limitations

- **Everything but the measured street widths is opt-in and in no shipped style.** Each piece is switched on by a style key, and no shipped style file sets any of them. Measured street widths are on by default at the owner's direction. Whether any option becomes a default is for the review of workstream H. A default product is unchanged by the opt-in pieces.
- **Frame times are from software rendering.** The frame-rate check on a graphics card (the owner's machine, about 5 January) is still owed for H1 and H2, and should include a water view.
- **The opt-in budget (ADR 0120).** The owner's decision of 23 December 2026: with every opt-in option on, vegetation included, a product may be up to 25% larger than without them. It replaces the first rule of 5% in size and 10% in frame time.
  - **Applying 25% to frame time as well is the agents' reading.** The owner's sentence names one figure. ADR 0120 records this so that it can be corrected.
  - **The budget is shared.** Vegetation options and building styles draw on the same 25% when they are on in the same product.
- **Measured total of the workstream H options** (0.132.0: contact shadows, ground and road detail, kerbs, raised footpaths, furniture, parked cars, water waves, crossings; all six builds validator clean):
  - Size: Porirua 115.8 MB to 125.9 MB (+8.7%), Christchurch 500 m 6.35 MB to 7.25 MB (+14.2%), Kaiapoi 158.9 MB to 168.8 MB (+6.2%).
  - Mean frame time: 679 ms to 754 ms (+11.1%), 294 ms to 319 ms (+8.5%), 1,298 ms to 1,402 ms (+8.0%).
  - With signs and bicycle stands added: size +8.8%, +15.0% and +6.4% (ADR 0121).
  - With traffic signals added: size +9.1%, +16.3% and +6.5% (ADR 0122).
  - Roof relief is extra: with it the 0.132.0 totals become +10.0%, +17.9% and +7.8% at the default setting, and +12.7%, +21.9% and +9.9% at the strong setting.
  - **Left for vegetation options at 0.132.0:** at least 11 points of size without roof relief, 3 points at Christchurch 500 m with strong roof relief, and about 14 points of frame time.
  - **No running total is recorded** that includes small objects, wires, gates and gate openings.
- **Christchurch 500 m is the strictest site.** A fixed cost (a texture, a model) is a larger share of a small product. It is also only a 500 m sub-area.
- **Evidence comes from three New Zealand sites.** Country models (the United States and French signals, the pillar hydrant, the United States, British and yellow post boxes) are seen only on model sheets or in a Christchurch rebuild with the model forced. Wires were measured at Porirua only.
- **Mapped data decides what appears.** Mapping is uneven between towns (494 mapped lamps at Porirua, 0 at Kaiapoi). Only street lamps and parked cars are placed by rule. Everything else appears only where the map has it.
- **Many pieces depend on the modelled road width.** Kerbs, signs, signals and crossings all sit at or span the modelled road edge. The street-width research shows that edge is too narrow on unclassified and central-city streets.
- **Furniture models are simple and untextured.** No lettering, no lit lamps or signal phases, one look per class or per country.
- **Licence of the furniture models.** They are generated by the project's code and marked CC BY 4.0, following the owner's decision for the tree library's own models. ADR 0112 notes that decision was about trees, and ADR 0116 records CC BY 4.0 for the furniture models as still the owner's to confirm.
- **Checked in CesiumJS only.** Normal maps on ground, roads, water and roofs show in the project's viewer. A viewer that ignores normal textures shows the surfaces as before (stated for water in ADR 0117).
- **Not yet done for the H1 exit:** the viewer test suite on a product with the options on, and the validator and viewer suite on one whole-site build.

## To review at the end

**Checks owed**

- [ ] Frame-rate check on a graphics card (the owner's machine, about 5 January) for the H1 and H2 options, including a water view.
- [ ] Viewer test suite on a product with the options on (H1 exit).
- [ ] Validator and viewer test suite on one whole-site build, because the Christchurch evidence is a 500 m sub-area (ADR 0109).
- [ ] A running total against the 25% budget that includes small objects, wires, gates and gate openings.

**Decisions for the owner**

- [ ] Whether any option becomes a default in a shipped style: contact shadows, ground detail, road detail, furniture, kerbs, raised footpaths, parked cars, water waves, crossings, signs.
- [ ] Whether 25% is also the right figure for frame time (ADR 0120 applies it by the agents' reading).
- [ ] Confirm CC BY 4.0 for the furniture models (ADR 0116).
- [x] Looked at and approved by the owner on 26 December 2026, and merged: traffic signals, small street objects, gates, openings in barriers at gates, overhead wires (0.178.0 to 0.181.0, and 0.183.0).
- [ ] Whether to draw crossings that the map tags only as "marked", which means drawing what the data does not state (ADR 0119).
- [ ] Whether to invent poles along a mapped power line so that wires can be drawn in more places (ADR 0123).

**Open technical questions**

- [ ] Street widths: 69% to 85% of street length is still at its class width at the New Zealand sites, and more elsewhere. Next steps are offsets for each side, lane markings that follow the width, a full build on a site outside New Zealand, and a rule for streets with a dished profile and no kerb step (Burlington).
- [ ] Parking strips: a separate offset for each side of a road, a street with parking mapped on one side to check left and right, better car models, and how other countries mark kerbside parking.
- [ ] Kerbs stay at the modelled edge. Kerb steps in LiDAR are not a basis for placing them.
- [ ] Whether central Christchurch has low or flush kerbs (not checked).
- [ ] Contact shadows do not reach the road layer.
- [ ] One grain for all ground and one for all paved roads. Slopes are not shaded on lit terrain.
- [ ] Raised footpaths: no dropped kerb at crossings, the grass strip stays low, no footpaths where none is mapped, furniture sinks 0.12 m into the slab.
- [ ] Kerb and footpath side faces render dark.
- [ ] Parked cars: no street parking, one occupancy for the whole area, block shapes up close, cars level on slopes.
- [ ] Water: still, one pattern for all water, no scene reflections.
- [ ] Crossings: cut in plan view under bridges, drawn square to the road, span both carriageways where the road is mapped as one line, no stop line at signals.
- [ ] Signs: no lettering, no look by country.
- [ ] Signals: no one-way tag in the pipeline, one pole per approach, no pedestrian signals.
- [ ] Small objects: colours are a first guess per country, and three models are not seen in any build.
- [ ] Wires: break into dashes beyond about 80 m, measured on one site, no transmission towers.
- [ ] Gates: one width per model, always closed, gates in parcel-inferred fences are not opened, opening width kept in step with the gate model by hand.
- [ ] Compact tangent encoding, to be proposed to the Phase 2 agent before facade normal maps.
- [ ] Facade detail: parapets are written (ADR 0137). Balconies, the base band and the ground floor are not. The list of wanted features is in `reference/building-styles/FINDINGS.md`, section 5.
- [ ] Driveways are not started. They wait for the owner's key for the land parcels source. Until then a kerb has no opening and a rule lamp can stand at an unmapped driveway.
- [ ] Paved-ground detail from LiDAR intensity (dense surveys only) and from mapped surface tags: named as better sources, not built.
- [ ] Orthophoto detail was not tested on a site with large, clean paved areas.
