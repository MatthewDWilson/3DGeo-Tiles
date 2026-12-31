# Our models of single buildings

Models of well-known buildings that the project has made itself. [ADR 0156](../decisions/0156-models-of-single-buildings.md) has the rules for making one, and the [landmark policy](landmark-policy.md#64-models-we-make-ourselves) has the rights checks.

**No build uses them yet.** Putting a model in place of the reconstructed building is a later, opt-in step. A model doesn't need one of our sites: each stands at its real position, ready for when someone builds there.

| Building | Place | Fit to LiDAR (RMSE) | What we draw today | Triangles | Conditions |
|---|---|---:|---:|---:|---|
| Sky Tower | Auckland | 0.32 m ([ADR 0156](../decisions/0156-models-of-single-buildings.md#the-pilot-the-sky-tower)) | 1.27 m | 11,192 | In copyright: opt-in, removed on request |
| St Patrick's Cathedral | Auckland | 0.17 m | 0.90 m | 6,648 | Mostly out of copyright; one annex may not be: opt-in, removed on request |
| St Matthew-in-the-City | Auckland | 0.14 m | 0.66 m | 8,916 | Out of copyright |
| Dunedin Railway Station | Dunedin | 0.15 m | 0.70 m | 13,796 | Out of copyright |
| The Beehive (Executive Wing) | Wellington | 0.28 m; 0.11 m without railings | 0.44 m | 14,884 | In copyright, perhaps the Crown's; its rights are still being checked: opt-in, removed on request |
| Larnach Castle | Otago Peninsula, Dunedin | 0.22 m | 0.41 m | 4,216 | Out of copyright; the name is a registered trade mark |
| Church of the Good Shepherd | Lake Tekapo | 0.07 m; 0.10 m on a survey not used for the shape | 0.25 m on both | 1,744 | In copyright by our test: opt-in, removed on request |
| First Church of Otago | Dunedin | 0.14 m | at least 2.50 m; the spire is missing | 14,182 | Out of copyright |
| Ferry Building | Auckland | 0.16 m | 0.30 m | 14,976 | Mostly out of copyright; the fifth storey of 1988 may not be: opt-in, removed on request |
| Old Government Buildings | Wellington | 0.23 m | 0.44 m | 14,908 | Out of copyright; the building's owner has terms on images, so opt-in and removed on request |

"What we draw today" is the shape the current code makes from the same LiDAR. Every model has a record beside its code, in `packages/core/src/three_dgeo_tiles/buildings/models/`, with its position, sources, credits, accuracy and rights.

## St Patrick's Cathedral, Auckland

![Left, a plain grey church with a short, blunt tower. Right, the model with its tall spire, windows and slate roofs](../evidence/building-models/st-patricks-current-code.jpg)

*From the south-west. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Toitū Te Whenua Land Information New Zealand and partners, CC BY 4.0.*

![The cathedral in the Auckland product: left, a brick block with a short tower; right, the model with its spire, slate roofs and red doors](../evidence/building-models/st-patricks-viewer.jpg)

*In the viewer, from the north-west. Left: our December build of Auckland, made before the fixes to roofs and tall blocks (#350, #360, #372). Right: the model in the building's place. © OpenStreetMap contributors and Overture Maps Foundation (ODbL). Contains data sourced from Auckland Council, Regional Software Holdings Limited and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

Distance from all 5,494 points of the 2024 Auckland LiDAR (CC BY 4.0) on the building, in metres, by height above the ground at its foot:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole building | 5,494 | 0.07 | 0.28 | **0.17** | 0.07 | 0.81 | **0.90** |
| Walls, porches and low roofs, below 9 m | 1,713 | 0.08 | 0.37 | 0.22 | 0.11 | 0.61 | 0.42 |
| Main roofs, 9 to 18 m | 3,156 | 0.07 | 0.25 | 0.14 | 0.05 | 0.40 | 0.39 |
| Tower, 18 to 27 m | 381 | 0.12 | 0.28 | 0.17 | 0.11 | 1.30 | 0.77 |
| Spire, above 27 m | 244 | 0.08 | 0.20 | 0.12 | 1.51 | 7.19 | 3.79 |

- **The gain is in the spire.** The main roofs are already drawn well today.
- **This isn't an independent test:** the model was shaped from the same points. Against the older 2016 to 2018 survey, a 1 m grid, the model and today's shape do about equally well on the roofs (median differences of 0.31 and 0.27 m).
- **Read from photographs:** windows, doors, buttresses and colours. Twelve photographs by Bjankuloski06 on Wikimedia Commons, CC BY 4.0, each listed in the record.
- **Plain:** the parts behind the transepts, which no open photograph shows.

## St Matthew-in-the-City, Auckland

![Left, a plain grey church with a flat-topped tower. Right, the model with four pinnacles on the tower, turrets, windows and slate roofs](../evidence/building-models/st-matthews-current-code.jpg)

*From the north-west. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Toitū Te Whenua Land Information New Zealand and partners, CC BY 4.0.*

![The church in the Auckland product: left, a white block with rows of windows; right, the model with its pinnacled tower and tall windows](../evidence/building-models/st-matthews-viewer.jpg)

*In the viewer, from the north-west. Left: our December build of Auckland, made before the fixes to roofs and tall blocks (#350, #360, #372). Right: the model in the building's place. © OpenStreetMap contributors and Overture Maps Foundation (ODbL). Contains data sourced from Auckland Council, Regional Software Holdings Limited and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

Distance from all 21,366 points of the 2024 Auckland LiDAR (CC BY 4.0) on the building, in metres, by height above the lowest ground beside it:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole building | 21,366 | 0.05 | 0.16 | **0.14** | 0.04 | 0.46 | **0.66** |
| Walls and porch, below 9 m | 650 | 0.13 | 0.39 | 0.25 | 0.23 | 0.45 | 0.32 |
| Aisles and low roofs, 9 to 18 m | 7,850 | 0.06 | 0.21 | 0.16 | 0.04 | 0.34 | 0.22 |
| Main roofs, 18 to 27 m | 10,955 | 0.04 | 0.11 | 0.11 | 0.04 | 0.18 | 0.49 |
| Tower, above 27 m | 1,911 | 0.06 | 0.23 | 0.14 | 0.46 | 3.59 | 1.81 |

- **The gain is in the tower,** with its pinnacles, and in the turrets and porch. The main roofs are already drawn well today.
- **This isn't an independent test:** the model was shaped from the same points. Against the older 2016 to 2018 survey, a 1 m grid, both shapes have a median difference of 0.06 m on the roofs.
- **Read from photographs:** windows, doors, buttresses and colours, from nine open photographs, each listed in the record.
- **Least certain:** the south and east sides, which no open photograph shows from outside.

## Dunedin Railway Station

![Left, a plain grey shape with rough blocks for the towers. Right, the model with its clock tower, arcade, dormers, turret and red roofs](../evidence/building-models/dunedin-station-current-code.jpg)

*From the north-west, across the square. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Otago Regional Council and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

Dunedin isn't one of our sites. For the comparison, we ran the project's roof reconstruction on the station's OpenStreetMap outline. Distance from the points of the 2021 Dunedin LiDAR (CC BY 4.0), in metres, by height above the platform:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| All points on the building | 40,243 | 0.03 | 0.18 | **0.15** | 0.03 | 1.21 | **0.70** |
| Points inside the outline | 35,347 | 0.03 | 0.17 | 0.15 | 0.02 | 0.84 | 0.62 |
| of these, balcony and porch, below 8 m | 3,352 | 0.08 | 0.29 | 0.17 | 0.02 | 0.77 | 0.40 |
| of these, eaves and north wing, 8 to 11.5 m | 5,347 | 0.04 | 0.18 | 0.12 | 0.05 | 0.73 | 0.39 |
| of these, main roofs, 11.5 to 17 m | 23,885 | 0.02 | 0.12 | 0.12 | 0.02 | 0.50 | 0.46 |
| of these, cupolas, turret and gable, 17 to 24 m | 1,581 | 0.04 | 0.22 | 0.27 | 0.24 | 2.98 | 1.53 |
| of these, clock tower, above 24 m | 1,182 | 0.10 | 0.33 | 0.32 | 1.00 | 3.03 | 1.78 |

- **The outline matters:** the model reaches past OpenStreetMap's outline in places, so the first row is harder on today's shape. The second row compares the two fairly.
- **This isn't an independent test:** the model was shaped from the same points, and no older open survey of the station was found.
- **Read from photographs:** arches, columns, windows, clocks and colours, from seven open photographs, each listed in the record.
- **Left out:** the platform and its long canopy, the footbridge, statues, carving and the frieze.
- **Least certain:** the side towards the tracks, and the windows of the north wing.

## The Beehive (Executive Wing)

![Left, a grey cone broken into many small blocks. Right, the model: five storeys of fins under a copper crown, on a ring of columns, with a flagpole](../evidence/building-models/beehive-current-code.jpg)

*From the north-east. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Wellington City Council and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

Wellington isn't one of our sites. For the comparison, we ran the project's roof reconstruction on three OpenStreetMap outlines: the round part, the podium and the long block behind. Distance in metres from a random 20,000 of the 107,944 points of the 2019 to 2020 Wellington City LiDAR (CC BY 4.0) inside those outlines:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| All points | 20,000 | 0.03 | 0.19 | **0.28** | 0.07 | 0.55 | **0.44** |
| Without the railings | 18,993 | 0.03 | 0.13 | **0.11** | 0.06 | 0.45 | **0.41** |
| Podium and rear block | 7,008 | 0.05 | 0.16 | 0.11 | 0.05 | 0.15 | 0.10 |
| Terrace to balcony | 3,012 | 0.02 | 0.13 | 0.08 | 0.05 | 0.78 | 0.55 |
| Storeys | 5,044 | 0.02 | 0.08 | 0.05 | 0.12 | 0.64 | 0.37 |
| Crown and roof | 3,890 | 0.02 | 0.15 | 0.17 | 0.09 | 0.43 | 0.29 |

- **Railings:** the model leaves them out, so LiDAR points on them count against it. That is why the first row is worse than the second.
- **An independent test:** the 2025 Wellington City survey (a 1 m grid, CC BY 4.0) wasn't used for the shape. Away from edges, the median difference is 0.05 m for the model and 0.06 m for today's shape. A 1 m grid can't show the fins and floor edges, where the two differ most.
- **Counted:** 30 columns and six groups of 11 fins on the crown, from LiDAR. The 140 to 180 fins on each storey come from few points and could be a few out.
- **Read from photographs:** the depth of the bands and beams, the rear block's windows and all colours, from six open photographs, each listed in the record.
- **Left out:** railings, entrances, vents, stairs, retaining walls and the flag. It is a government building in use, so the model shows only what open LiDAR and public photographs show of its outside.

## Larnach Castle, Dunedin

![Left, a plain grey block with a jagged roof. Right, the model with its battlements, tower and turret, front stairs and two-storey verandah](../evidence/building-models/larnach-castle-current-code.jpg)

*From the south-west. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Otago Regional Council and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

The castle isn't in one of our sites. For the comparison, we ran the project's roof reconstruction on its OpenStreetMap outline. Distance from the points of the 2021 Otago LiDAR (CC BY 4.0) inside that outline, in metres, by height above the ground in front:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole building | 13,385 | 0.07 | 0.26 | **0.22** | 0.06 | 0.57 | **0.41** |
| Low wings, below 4 m | 4,518 | 0.09 | 0.19 | 0.17 | 0.03 | 0.21 | 0.21 |
| Verandah roofs and ballroom, 4 to 9 m | 5,546 | 0.05 | 0.18 | 0.18 | 0.08 | 0.43 | 0.32 |
| Upper storey, 9 to 13 m | 1,378 | 0.09 | 0.56 | 0.35 | 0.16 | 0.81 | 0.52 |
| Middle roof and chimneys, 13 to 17 m | 1,627 | 0.10 | 0.49 | 0.27 | 0.05 | 1.01 | 0.64 |
| Tower top, above 17 m | 316 | 0.18 | 0.65 | 0.38 | 0.84 | 1.35 | 1.20 |

- **The gain is in the front:** the battlements, turret, chimneys, verandah and stairs. Large plain roofs are already drawn well today.
- **Trees:** 406 points on trees that lean over the castle were left out for both shapes.
- **This isn't an independent test:** the model was shaped from the same points, and no older open survey was found.
- **Read from photographs:** the front's windows, door, verandah and colours, from three open photographs, each listed in the record.
- **Plain:** the sides, the back and the low wings, which no open photograph we found shows.
- **Left out:** the stone lions and eagles, lace ironwork, lamps, the garden and the flag.

## Church of the Good Shepherd, Lake Tekapo

![Left, a plain grey house shape. Right, the model with its stone gables, slate roof, bell gable, buttresses and arched windows](../evidence/building-models/good-shepherd-current-code.jpg)

*From the south-west. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Environment Canterbury and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

Lake Tekapo isn't one of our sites. For the comparison, we ran the project's roof reconstruction on the church's OpenStreetMap outline, with the 2016 to 2017 Canterbury LiDAR prepared by the rule a build uses. Distance from each survey's points on the church, in metres (both CC BY 4.0):

| Survey | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Canterbury 2016 to 2017, used for the shape | 340 | 0.02 | 0.09 | **0.07** | 0.06 | 0.37 | **0.25** |
| Mackenzie 2015, **not used for the shape** | 116 | 0.07 | 0.16 | **0.10** | 0.12 | 0.27 | **0.25** |

- **The second row is an independent test,** though with few points.
- **The gain is in the detail:** the raised gable ends, bell gable, buttresses, windows and door. Today's code already draws the plain roof well.
- **Read from photographs:** everything below the roof, and all colours, from four open photographs that show all four sides, each listed in the record.
- **Left out:** single stones, glazing bars, the plaque, paving and boulders. The inside, where the church does not allow filming, isn't modelled.

## First Church of Otago, Dunedin

![Left, a plain grey church without a tower. Right, the model with its tall spire, pinnacles, gables, windows and two rear turrets](../evidence/building-models/first-church-otago-current-code.jpg)

*From the west-north-west. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Otago Regional Council and Toitū Te Whenua Land Information New Zealand, CC BY 4.0.*

Dunedin isn't one of our sites. For the comparison, we ran the project's roof reconstruction on the church's OpenStreetMap outline, with the 2021 Dunedin LiDAR (CC BY 4.0) prepared by the rule a build uses. Distance from all points inside that outline, in metres, by height above the ground:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole building | 8,456 | 0.07 | 0.19 | **0.14** | 0.04 | 2.57 | **2.50** |
| Below 6 m | 637 | 0.06 | 0.21 | 0.14 | 0.21 | 0.53 | 0.32 |
| Rear wing, gables and eaves, 6 to 12 m | 3,310 | 0.08 | 0.21 | 0.16 | 0.04 | 1.00 | 0.72 |
| Main roofs, 12 to 20 m | 3,889 | 0.07 | 0.15 | 0.10 | 0.03 | 0.38 | 1.00 |
| Tower and spire, above 20 m | 620 | 0.11 | 0.28 | 0.18 | 10 or more | 10 or more | 8.71 |

- **The gain is the tower and spire.** Today's shape stops 18 m above the ground; the church is 54 m high. Distances over 10 m were counted as 10 m, so today's shape is worse than its numbers say.
- **This isn't an independent test:** the model was shaped from the same points.
- **Measured from photographs:** the windows, doors, buttresses and thin tips. We worked out where the camera stood for one photograph of 1906 and one of 2023, from points that LiDAR also measured. Most sizes read from both agree within about 0.4 m, and the tower's highest windows within 0.7 m.
- **Copied:** the east side below the roofs, from the west side. No open photograph we found shows it.
- **Left out:** window tracery, carvings, the smallest spirelets, the ridge ornaments, the bell, fences and lamps.

## Ferry Building, Auckland

![Left, a plain grey block with a pointed tower. Right, the model with its brick and stone fronts, columns, arches, clock tower and terrace](../evidence/building-models/ferry-building-current-code.jpg)

*From the harbour, north-north-west. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Toitū Te Whenua Land Information New Zealand and partners, CC BY 4.0.*

Distance from the points of the 2024 Auckland LiDAR (CC BY 4.0) inside the building's OpenStreetMap outline, in metres, by height above the ground:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole building | 12,440 | 0.06 | 0.22 | **0.16** | 0.07 | 0.44 | **0.30** |
| Ground storey, below 6.5 m | 1,052 | 0.08 | 0.25 | 0.15 | 0.25 | 0.56 | 0.35 |
| Second and third storeys, 6.5 to 16 m | 1,684 | 0.10 | 0.31 | 0.18 | 0.26 | 0.56 | 0.35 |
| Fourth storey, 16 to 21 m | 1,129 | 0.13 | 0.34 | 0.20 | 0.28 | 0.59 | 0.37 |
| Roof, 21 to 25 m | 7,406 | 0.04 | 0.13 | 0.08 | 0.04 | 0.12 | 0.10 |
| Tower, above 25 m | 1,169 | 0.14 | 0.57 | 0.36 | 0.19 | 0.74 | 0.67 |

- **The gain is in the fronts and the tower.** Today's code already draws the roof well.
- **An independent test:** the older 2016 to 2018 survey, a 1 m grid, wasn't used for the shape. Away from edges, the median difference is 0.08 m for the model and 0.09 m for today's shape. The grid shows mainly the roof, where the two are alike.
- **Measured from photographs:** windows, columns, arches and clock faces, in three photographs of 2007 whose camera positions we worked out from LiDAR points. The bays are drawn evenly about the middle.
- **Copied:** the east end, from the west end. No open photograph we found shows it.
- **Left out:** statues, lettering, ornament, signs, and the furniture on the terrace. A flag on the mast in the LiDAR isn't modelled, which is the largest difference in the tower row.

## Old Government Buildings, Wellington

![Left, grey blocks with a good roof and plain walls. Right, the model with its rows of windows, porches, pediment and chimneys](../evidence/building-models/old-government-buildings-current-code.jpg)

*From the north. Left: the shape that today's code makes, without colours. Right: the model. Drawn with a simple script, not in the viewer. Contains data sourced from Toitū Te Whenua Land Information New Zealand and partners, CC BY 4.0.*

We have no Wellington site yet. For the comparison, we ran the project's roof reconstruction on the building's OpenStreetMap outline with the 2019 to 2020 Wellington LiDAR (CC BY 4.0). Distance from the survey's points on the building, in metres, by height above the ground:

| Part | Points | Model: median | 90% within | RMSE | Today: median | 90% within | RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Whole building | 51,413 | 0.08 | 0.20 | **0.23** | 0.04 | 0.36 | **0.44** |
| Below 5 m | 1,899 | 0.16 | 1.49 | 0.70 | 0.77 | 2.07 | 1.19 |
| Walls, 5 to 15 m | 3,085 | 0.08 | 0.28 | 0.18 | 0.55 | 1.90 | 1.08 |
| Eaves and lower roof, 15 to 17 m | 19,295 | 0.09 | 0.19 | 0.15 | 0.04 | 0.19 | 0.19 |
| Upper roof, 17 to 19 m | 23,497 | 0.06 | 0.13 | 0.14 | 0.03 | 0.09 | 0.09 |
| Chimneys and mast, above 19 m | 3,294 | 0.08 | 0.21 | 0.19 | 0.09 | 0.36 | 0.42 |

- **The gain is in the walls, porches and chimneys.** On the main roof, today's code is a little closer than the model.
- **Left out of the comparison:** 3,350 points that the survey marks as plants.
- **An independent test:** the 2025 survey, a 1 m grid, wasn't used for the shape. Away from edges, the median difference is 0.20 m for the model and 0.18 m for today's shape. A survey of 2013 to 2014 differs by 0.44 and 0.36 m. Both shapes lie to the same side of it, so most of that is an offset between the surveys.
- **Measured from photographs:** walls, windows and porches, in a view of 1916, and the long side's windows also in one of 2011. The restoration of 1994 to 1996 went back to the appearance of 1907, so the old view still fits. The north-east half is the mirror image of the other.
- **Not seen:** the walls to the rear court and the rear ends, which have plain, evenly spaced windows in the model.
- **Left out:** weatherboards, corner blocks, brackets, the coat of arms, urns and railings.
