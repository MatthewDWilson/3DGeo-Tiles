# ADR 0101: Vegetation detail distance, a user setting with a mid-range form

- **Status:** accepted (the owner on hub #32, 2026-12-21: "yes, approval including the
  detailed trees, #79"; plan §5.4–5.6)
- **Date:** 2026-12-21
- **Context:**
  - **The owner's requests:** on hub #24 (2026-12-21): "the generalised views of
    vegetation are only really effective at ~1 km distance, and the transition between
    generalised and detailed is also abrupt if it happens too close". On hub #32 (the
    Porirua laptop test): "the distance at which the detailed vegetation is shown needs
    to increase substantially, perhaps to about 1 km. I think this could also be a
    user-configurable value."
  - **The constraint:** if instanced trees out to about 1 km don't fit the GPU budget, use
    a cheaper tree form at mid-range rather than surfaces.

## Where the switch is today

- **The L3 vegetation tiles** (merged far-form trees) refine to the instanced detail
  tiles with a geometric error of 2.0 (`vegetation.instancing.l3_error`).
- **What that means on screen:** with CesiumJS's default maximum screen-space error of
  16, a 1080 px viewport and a 60° field of view, a tile refines at about 58 × its
  geometric error. That is about 117 m, so the switch happens close to the camera.
- **Shape and colour change at the switch:** the far form (pale green blobs and cones)
  looks very different from the detailed trees.

## Measurements (Windows Edge on the development workstation, RTX 5070, D3D11)

The same product was measured twice: as built, and with the L3 errors raised from 2.0 to
17.0 (about 1 km). Each run used the same camera, pitch −20°, in the densest L3 cell, at
three ranges. Frames are capped at 60 fps by vsync.

| Site, range | fps, switch at 117 m | fps, switch at ~1 km | Tileset memory (MB), 117 m → 1 km |
|---|---|---|---|
| Ottawa Rockcliffe (23,682 trees), 300 m | 60 | 20.2 | 407 → 891 |
| Ottawa, 700 m | 60 | 19.8 | 289 → 893 |
| Ottawa, 1,200 m | 60 | 24.9 | 257 → 754 |
| Tapajós TAP_A03 (50,555 trees), 300 m | 60 | 33.1 | 325 → 411 |
| Tapajós, 700 m | 60 | 29.4 | 289 → 396 |
| Tapajós, 1,200 m | 60 | 31.2 | 266 → 381 |

`docs/evidence/vegetation-lod/switch-117m-vs-1km.jpg` shows the 700 m views. The detailed
trees look far better at 700 m. But full detail out to 1 km roughly halves the frame rate
on the owner's GPU class (P95 frame times 31–52 ms). The instanced Amazon trees also render
dark blue-grey, while their far form is green, so the colours don't match across the
switch.

## Decision (proposed)

1. **A user setting, `vegetation.detail_distance_m`, default 1000,** in the pipeline config
   and fingerprinted. It replaces setting `instancing.l3_error` by hand. The geometric
   errors are derived from it, and documented, for the default viewer (maximum
   screen-space error 16).
2. **Three forms instead of two:**
   - **Near (up to about 250 m):** today's instanced models.
   - **Mid-range (about 250 m to the detail distance):** a low-poly instanced variant
     of each model (about 60–120 triangles: a crown hull and a trunk), with the same
     colours and size, from the same library.
   - **Far (beyond the detail distance):** today's merged trees and canopy surfaces.
3. **Matched colours across the switch:** the far and mid forms take each tree's crown
   colour from the same per-tree choice as the near form. The dark Amazon instanced
   trees get fixed first.
4. **Acceptance:**
   - at least 45 fps at 300 m, 700 m and 1.2 km on the RTX 5070, in Ottawa and Tapajós;
   - before-and-after views from the same cameras;
   - a viewer test that the geometric errors follow the setting.
5. **Implemented (PR #79), on by default once approved:**
   - `vegetation.instancing.detail_distance_m`, default 1000 (null: `l3_error` as before). The error is
     distance ÷ 58.5 (1080 px viewport, 60° field of view, maximum screen-space error 16),
     so 1,000 m gives 17.1.
   - `vegetation.instancing.mid_range: {enabled: true, near_distance_m: 150}`. Each library
     model gets a twin, `<name>_mid`, at the model's own height and crown radius: an
     opaque crown ellipsoid fitted to its leaves (48 triangles) on a five-sided trunk (10
     triangles); a cone for needle leaves (26 in all), so conifers keep their shape; a
     column for columnar cacti (16); and the model itself when it has no leaves (snags,
     stumps, dead trees: at most 684). Crowns use an opaque neutral texture
     (`leaf_mid.png`) tinted like the leaves. Each L3 cell gets a
     `.mid.trees.glb` (and `.mid.patches.glb`) node that refines to the detail tiles at
     `near_distance_m`. A library with the twins is `1.4.0-mid6` and alone carries
     `leaf_mid.png`, so the plain library stays byte for byte as it was; `MID_VERSION` is
     bumped whenever the twins change, so a stored shared library never mismatches.
   - **Colour match, measured:** the same Ottawa trees at 150–250 m from a 300 m camera,
     rendered detailed and then as twins, average luminance 0.211 and 0.294 (0.72): the
     leaf cards' cutout shows shaded interior and gaps. The viewer reads the texture as
     linear and writes sRGB, so screen brightness goes as factor^(1/2.2) (a 0.74 texture
     gave 0.88 on screen). Darkening the twins to 0.72^2.2 matched them to the detailed
     trees, but moved the step to the far switch: in Tapajós the twins at 1.0–1.4 km
     came out at 0.65 of the far form. So the detailed leaf cards are brightened instead
     (`LEAF_GAIN` = (1/0.72)^2.2 = 2.06 on the tint, all channels scaled down together
     when one passes 1, so the hue is kept), and the twins keep the palette brightness,
     like the far form. Vegetation algorithm 19. The season shader's brightness clamp
     widens from 0.4–1.6 to 0.4–2.5 to pass it.
   - **Measured after the gain** (real builds; screen luminance of the trees that change
     between two builds with the switch moved; twins at a factor of 1):

     | Switch | Ottawa | Tapajós |
     |---|---|---|
     | Detailed → mid (150–250 m, camera at 300 m) | 1.29 | 1.09 |
     | Far → mid (1.0–1.4 km, camera at 1.2 km) | 1.03 | 1.2 |

     The rest of the Ottawa gap at 150 m is the dark conifer cards and bright autumn
     colours that clip under the gain; at the far switch Ottawa's hue differs too (the
     far form has no seasons yet, PR #72). The twins are set to 0.9 on screen (`mid4`),
     which puts every step within about 16%. Their crown normals are lifted towards up (`MID_NORMAL_LIFT`), as the opaque ellipsoids' shaded sides read blue-grey against the far form in Tapajós. (Editing the geometric errors in a
     hard-linked copy of a product broke the seasonal renders, so only real builds count.)
   - **Switch to full detail at 150 m** (`near_distance_m`): at 250 m, the 300 m camera
     ran at 41 fps (P95 25.6 ms); at 150 m, 59.5 fps (P95 18.1 ms).
   - The colour finding: the dark detailed crowns come from the leaf cards' alpha cutout
     (30–46% opaque), not from the textures or the winding.
6. **This changes the vegetation layer's geometric errors and adds a tile level in every
   product with instancing on.** That is the output contract (plan §5.4–5.6), so the PR
   waits for the owner's approval before merging.

## Result

| | 300 m | 700 m | 1,200 m |
|---|---|---|---|
| Ottawa, fps, before → after | 60 → 59.9 | 60 → 59.9 | 60 → 59.4 |
| Tapajós, fps, before → after | 60 → 59.9 | 60 → 60 | 60 → 59.6 |

Before: detailed trees from 117 m. After: detailed from 150 m, twins to 1 km, the far
form beyond. The frame rate is capped at 60 by vsync; one earlier Ottawa 300 m run gave
49.6. Tileset memory is unchanged in Ottawa and up 6–13% in Tapajós. Evidence:
`docs/evidence/vegetation-lod/ottawa-before-after.jpg` and `tapajos-before-after.jpg`.

## Amendment, 31 December 2026: a model may draw its own twin

The owner asked for the organ pipe cactus to be fixed (hub #65, 30 December 2026). The general
rule drew its sixteen columns as one ball on a trunk, and the soaptree yucca's three heads as
another. The cholla was one cylinder about 5 m wide.

- **The hook:** a generated model's module may name a function for a model in `MID_TWINS`.
  `mid_model` uses it, scaled to the model's full height so nothing jumps at the switch, and
  otherwise follows the general rule as before.
- **First users:** `organ_pipe_cactus` (eight thick columns, 128 triangles),
  `yucca_soaptree` (three stems with a head each, 120 triangles) and `cholla` (its own
  trunk and arms with thick joints, 364 triangles; drawn by the M12 agent). The limit stays 700.
- **Light:** the crowns' normals are lifted towards the sky (`MID_NORMAL_LIFT`), which is too
  much for upright columns. A module may give a smaller lift in `MID_LIFTS`: none for the
  cholla, half for the organ pipe cactus. Brightness against the full model, measured through
  the viewer at 150 m on the sunlit side: cholla +28% with the crowns' lift, now -9%; organ
  pipe cactus +7%, now -4%; yucca -5% (it keeps the crowns' lift). The limit is about 16%.
- **Everything else is unchanged:** the twins of the other generated models are byte for byte
  the same (`test_mid_twins.py`).
- **`MID_VERSION` is 7**, so every site with twins builds its vegetation layer once more. No
  key or layout in a product changes.

## Amendment, 1 January 2027: two crown colours per model at mid range

The owner asked for faster display first (hub #65, 31 December 2026), and chose this option on
1 January 2027. A tile draws each model once per crown colour, up to six times, and most of the
plants' share of a frame is the number of draw calls beyond 150 m.

- **The rule** (`vegetation/mid_tints.py`): over the whole site, each model's crown colours are
  put in order of luminance and cut in two where the trees' colours change least. Each half is
  drawn in its trees' mean colour, in linear light. Trees nearer than the switch keep every
  colour, and so do the patch shrubs.
- **Measured at Kaiapoi** (full site, 5 views, graphics card through WSL): the mean frame went
  from 66.6 to 60.3 ms (-9%), the draw commands per view from 1,418-2,346 to 710-1,528, and the
  product from 198 to 196 MB. At most 0.04% of a picture's pixels changed visibly.
- **Not chosen:** one colour per model (56.2 ms, but bluish conifers turn green), and a colour
  per tree in the shader (about 56 ms by estimate; it changes the output contract and is kept
  for later).
- **Rebuild:** the rule's version is in the vegetation fingerprint where the mid-range level is
  on, so those sites build their vegetation once more. No key or layout in a product changes.

## Amendment, 2 January 2027: a middle version of each tree, off by default

The owner agreed to the display-speed plan on hub #65 (14:01Z, 31 December 2026): "This is foundational work so should be done now rather than later."

**Why.** Within 150 m every tree is drawn in full, with up to 26,000 triangles, and the next step down has about 60. At Kaiapoi a tile near the camera held a median of 656,000 triangles and up to 2 million.

**What.** A model over 2,500 triangles gets a middle version, `<name>_middle`, drawn from about 40 to 150 m where `mid_range.close_distance_m` is set, unless it would save less than a quarter of the triangles. It is worked out from the full model by one rule for every model (`vegetation/middle.py`), and uses the same materials and textures:

- **Leaves, flowers and fruit:** 1,000 triangles of leaf cards are kept, spread evenly through the crown, and the flowers and fruit by the same share. A crown where more than 40% of the cover would move, or whose cards would be enlarged more than 2.2 times, gets more, up to 1,800. Each card is enlarged about its centre until the tree covers as much of the view as the full one, matched over 60 and 120 m together.
- **Leaf size:** an enlarged card shows its picture two or three times over, so the leaves stay near their true size. Stretched pictures gave elms and cabbage trees giant leaves at 60 m in the real viewer, though every cover figure was good. Long blades (three times longer than wide: cabbage tree, pandanus) are each drawn as one flat strip, or two where they bend over, and get 1.8 times the triangles, so most of them stay. Those left get wider, never longer, and at most twice their own width: past that they looked like planks in the viewer. Repeating a blade's picture made solid plates. A rosette whose leaves touch at the foot is thinned leaf by leaf.
- **Branches built from rings:** three sides each, widened to look as thick, with the fewest segments that follow the line. They start at 1,000 triangles and grow to at most 2,600, until at most half of the bare tree's cover has moved and at least 93% of it is there. A leafless elm needs that.
- **Other branches, and the solid stems of cacti:** simplified with `fast_simplification` (MIT).

**Models that keep their full version.** Of 469 models, 174 do: those already light, and those the rule can't thin without the change being seen. Each of these rules came from a fault seen in the real viewer:

- the cover is off by more than a fifth at 60 or 120 m, or the cards need more than 2.5 times their size, or a blade more than twice its width (frangipani, wax palm);
- the cards all hang one way, so their repeated pictures line up in rows over the crown (jacaranda, *Maytenus*, *Schinus*, black poplar);
- the crown stands in tiers and the larger cards fill the gaps between them (spruce, fir, hemlock, larch, Douglas fir, redwood, arborvitae, terminalia). The line is low on purpose: a few crowns that would pass by eye, such as Lawson's cypress, stay whole with them. Neither more cards, up to 6,996 triangles, nor flatter ones brought a spruce's tiers back;
- the leaves alone cover less than 70% of what they did, hidden in the total by the branches (brazilwood).

**The check** is the share of each pixel covered, from three sides, leaf cut-outs included, read from the leaf pictures at the size a graphics card would use. The enlargement is found with it.

**Off by default.** On its own the level didn't make Kaiapoi faster (66.8 ms against 67.5), because triangles weren't the main cost: draw calls beyond 150 m were. Those are now fewer (the amendment above), so it will be timed again before any site uses it.

**Known limit:** trees with hundreds of branches (`combretum_imberbe`, `cassia_fistula`) reach the 2,600 limit before their bare outline settles.

`MIDDLE_VERSION` joins the library version of sites that use the level. Sites without it don't change.
