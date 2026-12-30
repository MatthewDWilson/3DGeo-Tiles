# ADR 0156: models of single buildings

- **Status:** accepted, 31 December 2026: "Merge #397, it is our model and known provenance" (hub #65, 20:02 UTC 30 December). The owner asked for the models and approved the pilot on the agent hub (#65, 15:39 and 16:00 UTC, 30 December 2026): "we can find and create iconic building models, based on images under CC-BY or CC0, or in the public domain"; "Let's create the models first."
- **Date:** 31 December 2026
- **Related:** ADR 0133 and ADR 0136 (landmark looks), ADR 0154 (building parts), `docs/reference/landmark-policy.md`
- **Amends:** the scope lines of ADR 0133 and ADR 0136, which say that a landmark look never models one building. That stays true of looks. This ADR adds models as a separate thing. It also amends two rules of the landmark policy, for models that we make ourselves:
  - section 1, check 3, which allows a design still in copyright only with permission, or where a lawyer has confirmed that freedom of panorama reaches 3D models;
  - section 7.2, which assumes no freedom of panorama.

## Context
The buildings stage extrudes or reconstructs a shape straight up from a footprint. That can't draw a tower whose pod overhangs its shaft. The Sky Tower's published height is 328 m:
- **In our last Auckland build** (15 December 2026, version 0.1.6) it was a plain block 196 m high.
- **With the current code** (0.281.2, roofer 1.1.0-beta.2; this batch run by itself on 31 December 2026) it is a stepped tower. Its top is 288 m above the anchor, and it keeps the pod's full width of 40 m down to the ground, where the real shaft is 12 m wide.

Our survey of existing models (`docs/reference/3d-buildings-landmarks.md`) listed two of it, both under proprietary terms. It missed two openly labelled ones, which the owner found on 30 December 2026, after our model was made. They are compared below.

## Decision
- **Where:** `three_dgeo_tiles/buildings/models/`. Each building is one Python module, `<name>.py`, that builds its shape in code, with a record beside it, `<name>.json`.
- **No build uses them.** Nothing in the pipeline imports the package. Putting a model in place of a reconstructed building is a later step, after v1.0, with its own ADR. It will be opt-in, keep the reconstructed building, and credit each model.
- **What a model is made from,** in this order:
  1. open measurements: LiDAR that we may redistribute results from, and official footprints;
  2. photographs under CC BY, CC0 or in the public domain, for what LiDAR can't see, and for colours;
  3. published dimensions, as a check.
- **What it is never made from:** another 3D model, unless that model has an open licence and a clear origin and the record names it; Google, Apple or Bing imagery; or photographs under any other licence, including share-alike.
- **OpenStreetMap:** a record names the building's OpenStreetMap ids for matching only. No model takes its geometry from OpenStreetMap, whose licence (ODbL) has terms of its own. A building that OpenStreetMap's parts describe well enough should use ADR 0154 instead.
- **What a model leaves out:** signs, logos, artworks and night lighting. No photograph is used as a texture. The building's name and shape are not used in our branding, product names, logos or thumbnails.
- **Credit:** the record credits every input. A product that uses a model also credits the LiDAR and any CC BY photograph.
- **Shape:** a list of closed solids, each of one plain material, at most 15,000 triangles in all. The foot goes a little below the anchor, so that no gap shows on uneven ground.
- **Record:** `models.Record` checks it. It holds:
  - the OpenStreetMap, Wikidata and Overture ids that a build can match on;
  - the anchor, in WGS84 and in the region's map grid, with its height and height system;
  - every input, with its author, licence, address, date and use;
  - how the shape was captured, which parts were measured, which were read from photographs, and how far off they may be;
  - who made it, and with what AI model;
  - the rights checks of the policy's section 6.3, and the decision with its conditions. The conditions are fields, not only text: what lets us model the design, opt-in, removed on request, and whether the model may be released on its own. A record of a design in copyright doesn't load without the conditions below, so later code can rely on them.
- **Tests, for every model:** watertight; the same bytes on every run; within the triangle limit; the record agrees with the shape; and every input has an open licence and an address.
- **Licence:** our work is CC BY 4.0, and the code is AGPL-3.0-or-later. Neither covers the building's design, which may still be in copyright.
- **Buildings still in copyright:** a model may be made where the Wikimedia Commons freedom-of-panorama table allows commercial use for buildings. This is the owner's rule: "We should be guided by this for Freedon of Panorama rules" (hub #24, 02:03 UTC 27 December 2026), confirmed for these models "with the panorama license issue noted" (hub #65, 16:00 UTC 30 December 2026). Such a model is opt-in and removed on request. It is not released on its own, for example on Zenodo, before we have written to the architects and the owner of the building.

- **Trade marks:** the national register is searched before a model is made, by name, and by the owner's picture and shape marks. A live mark that shows the building goes to the project's owner to decide, and the record lists it under `open_points`.
- **Search first:** before a model is made, look for an open one on Sketchfab, ImmersiveMap, the OpenStreetMap 3D Model Repository and Wikimedia Commons, by name, by other spellings and by place. The record says what was found and why it was or wasn't used.
- **Third-party models:** one may be used if its licence is CC BY, CC0 or public domain, and what it was made from is known and carries no share-alike terms. It is fitted to our LiDAR first, which gives its position and scale and shows how good it is. Its record says whose it is, and a build can leave out all third-party models.
- **No share-alike models,** in builds or in the library: the owner's decision (hub #65, 20:02 UTC 30 December 2026), because their terms don't fit with OpenStreetMap's (ODbL). Loading such models live, outside the tiles, is a possible later development. ImmersiveMap's list still shows which buildings to look at, to make our own from open photographs.
- **Open points:** no build may use a model whose record has any, or that has no second check.

## The pilot: the Sky Tower
The 2024 Auckland LiDAR (CC BY 4.0) covers the whole tower, up to its top at 355.2 m NZVD2016. The model has 11,192 triangles. This is how far the LiDAR points are from its surface, in metres:

| Part, by height above the anchor | Points | Median | 90% within | RMSE |
|---|---|---|---|---|
| Legs and collar, 15 to 40 m | 3,149 | 0.07 | 0.16 | 0.10 |
| Shaft, 40 to 150 m | 8,534 | 0.03 | 0.10 | 0.17 |
| Pod, 150 to 200 m | 19,806 | 0.16 | 0.43 | 0.31 |
| Cones, 200 to 233 m | 8,357 | 0.09 | 0.19 | 0.42 |
| Mast, above 233 m | 1,852 | 0.15 | 0.83 | 0.52 |
| **All** | **41,698** | **0.10** | **0.31** | **0.32** |

- **What was counted:** points within 21 m of the axis, or 10.5 m below a height of 45 m, where the roofs of neighbouring buildings come close. Points under 15 m were left out for the same reason, so the foot is not checked.
- **Not an independent check:** the model was measured from these same points. The table shows that the simple shapes fit, not that the LiDAR is right.
- **Where it is worst:** the plant on the pod's roof and most antennas, which the model leaves out.
- **Against the current code:** on the same points, the reconstructed shape has a median distance of 0.25 m, 90% within 2.08 m, and an RMSE of 1.27 m, four times the model's. This flatters the reconstruction: the measure doesn't count walls that stand where there is nothing.
- **Neighbours under the pod:** three small structures beneath the overhang were 191 to 192 m high in the December build, because the LiDAR points above them hit the pod. With the current code, two of them still have parts above 100 m (25 of 90 m², and 143 of 593 m² of roof), and the third gets no detailed shape. A build that uses the model has to correct them too, not only replace the tower.
- **From photographs:** the bands of glass and cladding on the pod. LiDAR from above sees few of them, so the table says little about them. The record gives our estimate of the error.

![Our December build of Auckland (left) and the same view with the model (right): from the harbour, level with the pod, and from the south](../evidence/building-models/sky-tower.jpg)

*Pictures made with `scripts/evaluate/building_model_shots.py`, in the viewer. Left: the December build, made before the fixes to roofs and tall blocks (#350, #360, #372). Right: the model in place of the block, with the three small neighbours hidden.*

![The shape that the current code makes (top) and the model (bottom), from the north-west, level with the pod, and from the south](../evidence/building-models/sky-tower-current-code.jpg)

*Drawn with a simple script, not in the viewer: a new Auckland build has not been made.*

## Alternatives considered
- **A third-party model.** Neither of the two that the owner found was used for ours. Both were read on 31 December 2026:
  - **ImmersiveMap, "Sky Tower"** (CC0, 7,544 triangles). An AI agent makes these models from OpenStreetMap outlines and photographs. The only photographs listed for this one are on the websites of Beca and SkyCity, with no licence given, so it fails our rule on photographs. Placed as well as we could on 2,500 of the LiDAR points, it has an RMSE of 1.07 m. Ours has 0.29 m on the same points.
  - **Sketchfab, "City campus with Skytower"** by nick.young (CC BY 4.0). A 2018 scene of central Auckland. Its description names LINZ aerial photographs, but not where the tower's shape came from. The file needs an account to download, so it was not measured.
  - Others publishing a model is evidence of what is usual. It is not permission, and it settles neither the design's copyright nor the trade mark.
- **Building parts from OpenStreetMap** (ADR 0154): these suit stacked blocks and simple roofs, and they are the first choice where they are good enough. They can't give raking legs, a ring on spokes or a cone that widens upwards.
- **A mesh from photographs** (photogrammetry): it needs many photographs, brings their textures and licences with it, and gives a heavier and less regular shape than the measured one.

## Consequences
- **Publishing everywhere:** the Commons table answers only for the country where the building stands. A product on the web can be opened in countries with narrower rules, and no court decision on a 3D city model was found. The owner has accepted this risk. The opt-in and the removal on request limit it.
- **The code is public:** this repository is open, so merging a model publishes its shape as code, before any letter is sent. "Not released on its own" means no separate download, such as a file on Zenodo.
- **The Sky Tower's trade marks:** SkyCity has a live picture mark of the tower's silhouette (New Zealand 1116462). It names casino-gaming software and data media, not maps or 3D models. The owner approved the merge knowing of the mark, on the terms that the model is opt-in and removed on request. SkyCity gets a letter before the model is released on its own.
- Each model takes work by hand, so the list stays short. The candidate list gives the order.
- The LiDAR has to be dense enough on the building. Where it isn't, a model rests on photographs and published dimensions, and its record must say so.
- A model shows the building on the date of its LiDAR and photographs. Later changes need a new version.
- **Open:** how a build matches and swaps a model, what it does with neighbours under an overhang, how it is credited in the product, and coarser versions for distant views. These belong to the step that uses the models.
