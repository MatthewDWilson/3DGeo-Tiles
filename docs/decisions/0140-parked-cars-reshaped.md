# ADR 0140: Parked cars reshaped

- **Status:** proposed (the merge waits for the owner's look at pictures, because it changes a model that products show).
- **Date:** 28 December 2026
- **Workstream:** H (street-level realism)
- **Related:** ADR 0116 (parked cars), ADR 0112 (the furniture library), ADR 0134 (cars at the kerb)

## Context

The parked cars of ADR 0116 are a body box, a cabin and four wheel boxes. On 27 December 2026 the owner asked on hub #41 whether they could be sharpened or smoothed for more realism, while staying generic so that no real model's design is copied.

## Decision

The 30 `car_*` models (five shapes in six colours) are rebuilt in code, with the same sizes, shapes, colours and two materials:

- **Body:** a side profile pushed across the car's width. The bonnet slopes down from the windscreen to a chamfered nose, the tail is chamfered, and the bumpers turn under.
- **Cabin:** the windows lean in between painted pillars, and a painted chamfer joins them to the roof.
- **Wheels:** eight-sided, standing 12 mm proud of a dark wheel arch.
- **Generic:** no badge, grille, lamp shape or body line of any make. The five shapes differ only in the numbers of `CAR_SHAPES` and in how far the nose and tail drop.

**Cost:** 182 or 186 triangles a car, from 70. The budget in `models.json` rises from 100 to 200. Cars are instanced, so a tile stores each model once.

**Library:** furniture library 0.7.0. The furniture stage's fingerprint carries the library version, so products with furniture rebuild that stage.

## Alternatives considered

- **Lamps and number plates.** Not done: each extra material costs about 0.6 KB per model per tile (ADR 0116), and lamps in the dark material would not read.
- **Smooth shading.** Not done: the library is flat-shaded throughout, and smooth normals on so few faces look puffy.
- **Downloaded car models.** Rejected, as in ADR 0116: licences, and the owner's wish to avoid real designs.

## Limitations

- The tyre and its arch share the dark material and read as one large wheel.
- Still angular up close: eight-sided wheels, flat panels, no mirrors, lamps or door lines.
- One profile per shape, so every hatchback is the same hatchback.
- The body's sides are vertical; real cars curve in below the windows.

## Results

Christchurch, the 500 m central square, with `furniture.parked_cars` (28 cars), built from `main` and from this branch. Pictures: `docs/evidence/street-realism/cars-reshaped/pairs.jpg`, from the real viewer.

| | Before (library 0.6.0) | After (library 0.7.0) |
|---|---|---|
| Triangles a car | 70 | 182 or 186 |
| Furniture layer, bytes | 445,135 | 556,269 |
| Validator | 0 errors, 0 warnings | 0 errors, 0 warnings |

**What the pictures show:**

- The bonnet, the leaning windows with pillars and the round wheels make each shape read as a car from 5 to 20 m.
- The tyre and its arch are the same dark material, so together they read as one large wheel.
- Panels are still flat and edges sharp at very close range.

**Not measured:** frame time. The largest site so far has 3,346 cars (Porirua), which would be about 390,000 more triangles across the whole site.

