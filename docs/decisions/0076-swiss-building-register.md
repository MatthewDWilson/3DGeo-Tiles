# ADR 0076: The Swiss building register (GWR) as archetype evidence

- **Status:** accepted (Phase 2 step 4, C4; P2-7 approved in #16: "Swiss GWR now; other registers later"). It builds on ADR 0075 (building archetypes).

## Context
- **Plan C4:** "register attributes (use, storeys, construction period) where a public register exists, starting with the Swiss GWR."
- **ADR 0075 left Zurich weak:** the commercial old town and Bahnhofstrasse came out as apartment blocks, because Overture's land use there is residential.
- **The source:** the Federal Statistical Office (FSO) publishes the public part (level A) of the Federal Register of Buildings and Dwellings per canton, replaced daily: `https://public.madd.bfs.admin.ch/zh.zip` for Zurich (122 MB on 19 December 2026). It holds one row per building, with its coordinates (LV95), status, category, class, storeys, construction period and footprint area, plus code lists and specifications.
- **Licence (checked 19 December 2026 at the source,** in `license.txt` of the FSO's package at `data.geo.admin.ch/ch.bfs.gebaeude_wohnungs_register/data.zip`): "Freie Nutzung. Quellenangabe ist Pflicht": non-commercial and commercial use allowed; the source (author, title, link) must be cited. Compatible with AGPL code and with our products, which credit every source.

## Decisions
1. **A new adapter, `http_file`:** one file at a fixed URL that the publisher replaces in place.
   - There is no release to pin, so (as for the LDS layers and udata) the cached file and its sha256 are the replay record.
   - `resolve` downloads the file and locks its sha256 and size. `acquire` reuses the cached file, or downloads it again and checks it against the lock, so a changed upstream file fails loudly rather than changing a build.
   - Coverage: the convex hull of the register's points in the halo, as a share of the AOI (minimum 90%).
2. **A new role, `building_register`,** and the source `bfs.gwr_zh` (optional), added to the `ch-zurich` profile. The buildings layer credits it.
3. **Register evidence ranks first** (METHODS §5.8a, item 4):
   - Points of existing buildings (`GSTAT` 1004) are joined to the footprints they fall in; where several fall in one footprint, the one with the largest register footprint area wins.
   - The class (`GKLAS`) gives the use, with evidence `register` (0.95). Class 1274 ("other") gives none, and the ADR 0075 evidence decides.
   - Dwellings decide house or flats: one or two dwellings is a house whatever its size; three or more, or communal, is an apartment block.
   - The register's storeys (`GASTW`) replace the height-derived floor count.
4. **Recorded per building** in `style_choices`: `register_egid`, `register_class`, `register_storeys`, `built_period` and `built_year`. The construction period is not used by any rule yet; styles can use it later (e.g. facades by era).
5. **Versions:** the buildings stage is algorithm version 24.

## Spike
Against the register (19 December 2026 extract), the 0.12.0 rules (no register) on the Zurich product `e29b6c7fbdd77b32`:
- 4,932 of 5,121 footprints (96%) contain at least one register point; 4,578 of them have a class with a use.
- **Use agreement: 56.6%.** Residential is right (2,353 of 2,395), but 1,382 of 1,533 commercial buildings, 128 of 139 industrial and 195 of 356 civic buildings were called residential.
- Within residential, house versus flats agrees for 86.4% (the register has 87% flats; the rules gave 97%).

## Results
Full Zurich build at 0.13.0 (19 December 2026; `d6aace85cc22ce01`, Swiss style): QA pass, validator 0 errors and 0 warnings; the register is credited in `ATTRIBUTION.md`. Map: `docs/evidence/building-register/zurich.png` (before: `docs/evidence/building-archetypes/zurich.png`, 0.12.0).

- **Register records:** 4,932 of 5,121 buildings (96%) carry the register's EGID, class, storeys and construction period. 4,578 take their use from it (evidence `register`); the rest fall back to land use 317, class 73, label 69, form 63 and none 21.
- **Archetypes:**

  | | Apartments | Midrise commercial | Attached | Civic | Outbuilding | Shop/office | Industrial | Detached | Unknown | Tower | Farm |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | 0.12.0 | 76.4% | 2.7% | 10.8% | 4.1% | 2.6% | 0.8% | 0.3% | 0.9% | 0.9% | 0.6% | – |
  | 0.13.0 | 41.1% | 27.1% | 10.8% | 8.0% | 5.2% | 3.1% | 2.9% | 0.8% | 0.4% | 0.3% | 0.3% |

- **On the map:** the commercial city west of the Limmat, around Bahnhofstrasse, is now mid-rise commercial; the largest footprint (by its position the main station; register class 1241, transport) and the university district are civic; the old town east of the river is a mix of flats and shops.
- **Construction period:** 3,017 buildings before 1919, 611 from 1919 to 1945, 364 from 1946 to 1960.
- **Agreement with the register** is 100% for the buildings it decides, by construction; the measure of the rules without it is the spike above (56.6%).
- **Towers** fall from 0.6% to 0.3%: the register's storeys replace estimates from height, which counted steep roofs as floors.

## Consequences
- **Zurich products change** (buildings fingerprint, archetypes and `style_choices`). Other sites change only through the buildings algorithm version.
- **Register points are entrances or centroids,** not footprints: a point can fall in a neighbour's footprint in dense blocks, or outside any footprint (4% of Zurich's footprints get no record).
- **Other registers later** (P2-7): the adapter and the join are generic; a new register needs its own code mapping.
