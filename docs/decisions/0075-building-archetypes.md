# ADR 0075: Building archetypes

- **Status:** accepted (Phase 2 step 4, C2 part 1). It builds on ADR 0072 (context rules) and prepares C4 (the Swiss building register).

## Context
- **Plan C2:** "building archetypes from form, context and (where available) register attributes, with confidence."
- **Before this ADR,** a building's only type was its facade group, taken from its mapped class. Most footprints have no class: in Kaiapoi only 17 of 4,642 do. So nearly every NZ building was in the group `other`.

## Decisions
1. **Eleven archetypes:**
   - houses: `detached_house` and `attached_house`;
   - `apartment_block`;
   - commercial: `shop_office_lowrise`, `commercial_midrise` and `tower`;
   - `industrial_shed`, `farm_building`, `civic` and `outbuilding`;
   - `unknown`.
   - They are generic, so they work in every region. Regional variety comes from the style.
2. **Use first, then form** (METHODS §5.8a).
   - **Use:** taken from the strongest evidence available. In order:
     - the mapped class (0.9);
     - a small footprint, which makes an outbuilding (0.5);
     - the land use under the footprint (0.7);
     - the context label (0.5).
     - Without any of these, the building is `unknown` (0.2).
   - **Form:** the footprint area, the LiDAR height, mapped floors and the shared-wall share then split the use into an archetype.
3. **Confidence is the evidence level,** recorded with the evidence name (`class`, `land`, `label`, `form` or `none`). It is not a calibrated probability: there is no ground truth yet.
4. **Recorded, and available to styles:**
   - Each building's `style_choices` gains `archetype`, `archetype_confidence` and `archetype_evidence`.
   - Building `context_rules` can match on `when.archetype`.
   - The facade group is unchanged. Deriving it from the archetype would recolour most NZ buildings, so that is left to a later, opt-in style switch.
5. **Computed where the height is known:**
   - Shared walls, land use and the class are computed for all footprints at once.
   - The archetype is classified inside each building's job, once roofer has given the height.
   - Official buildings (swissBUILDINGS3D) use their mesh height.
6. **Parameters** are in `config/pipeline.yml` → `buildings.archetypes`.
   - **Tower threshold:** 40 m. At 30 m, Zurich's six-storey blocks with steep roofs became towers (4.7% instead of 0.6%).
   - **Label cap:** a context label alone decides only footprints up to 3,000 m². Without the cap, the largest Zurich footprint (30,202 m², by its position the main station; no class or land use, in a `compact_lowrise` block) became an apartment block; now it is `unknown`.
7. **Versions:** the buildings stage is algorithm version 23.

## Spike
METHODS §5.8a has the table for Kaiapoi, Christchurch, Tucson and Zurich (cached stage outputs, 19 December 2026). The Christchurch map was checked by eye:
- a commercial core of low-rise and mid-rise buildings;
- apartment blocks in the inner residential frame;
- detached houses at the edges;
- civic buildings, including the stadium.

## Results
Full builds at 0.12.0 (19 December 2026). Both pass QA, with validator 0 errors and 0 warnings. Maps are in `docs/evidence/building-archetypes/`.

- **Kaiapoi, Canterbury style** (`329bcf8a709a9730`, 4,642 buildings).
  - **Archetypes:** detached 73.6%, outbuilding 18.5%, industrial 2.3%, attached 1.9%, civic 1.4%, shop/office 1.0%, apartments 0.7%, farm 0.3%, unknown 0.3%.
  - **Evidence:** land 3,517, form 859, label 231, class 23, none 12.
  - **On the map:** suburbs of houses, schools as civic, an industrial area in the south-east, and shops in the town centre.
- **Zurich, Swiss style** (`e29b6c7fbdd77b32`, 5,121 buildings, mostly swissBUILDINGS3D).
  - **Archetypes:** apartments 76.4%, attached 10.8%, civic 4.1%, mid-rise commercial 2.7%, outbuilding 2.6%, unknown 0.9%, detached 0.9%, shop/office 0.8%, tower 0.6%, industrial 0.3%.
  - **Evidence:** land 4,697, label 234, class 75, form 71, none 44.
  - **On the map:** the university district is civic. Much of the commercial old town and the Bahnhofstrasse area are apartment blocks, because Overture's land use there is residential. The register (C4) should correct this.

## Consequences
- **Every product changes:** the buildings fingerprint changes and `style_choices` gains the archetype. Colours change only where a style rule uses it, and no shipped style does yet.
- **Limitations:** the evidence is sparse. A shop in a residential zone becomes a house, and mixed use is one or the other.
- **Next:**
  - C4 (Swiss GWR) gives Zurich a register class to use as evidence, and a ground truth to measure the rules against.
  - An opt-in style switch to take the facade group from the archetype.
