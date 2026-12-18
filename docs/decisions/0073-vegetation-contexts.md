# ADR 0073: Vegetation contexts

- **Status:** accepted (Phase 2 step 4, D1 part 1). It builds on ADR 0071 (the context layer runs before the mesh stages) and ADR 0072 (the context label at a point).

## Context
- **Plan D1:** "vegetation contexts from land use, LiDAR structure, CGLS/HRL leaf type and LCDB (NZ): street tree, garden, park, shelterbelt, riparian, woodland, wetland, mangrove."
- **Before this ADR,** a tree's appearance depended only on its height band, its seeded draws, the style's shape rules and the mangrove override (ADR 0047, ADR 0068).
  - Nothing recorded whether a tree stood in a street, a park or a shelterbelt.

## Decisions
1. **Every tree gets one context.** The first rule that matches wins, in this order: `mangrove`, `wetland`, `riparian`, `park`, `woodland`, `street_tree`, `shelterbelt`, `garden`, `other`. The rules are in METHODS §8.13. They use:
   - the mapped mangrove area (as before);
   - Overture land and land-use polygons (parks, woods, wetlands);
   - Overture water (lines and polygons, not pools);
   - the transport stage's carriageway surfaces (not paths or service lanes);
   - the context label at the tree (street block, else 100 m cell; ADR 0072), and the cells' WorldCover wetland share;
   - the LiDAR crowns themselves, for rows.
2. **The order puts specific evidence first.**
   - Mapped mangroves and wetlands beat everything.
   - Water beats parks: a river through a park keeps riparian trees.
   - Parks and woods beat streets: a park polygon ends at the road reserve, so a tree inside it within 6 m of a road is a park's edge tree.
   - Streets beat shelterbelts and gardens.
3. **Rows from LiDAR structure.**
   - **Linking:** touching crowns (edge gap ≤ 3 m) form groups.
   - **Group test:** a group of at least 5 trees is a row candidate when its crown union is narrow (2A/P ≤ 12 m), long (P/2 ≥ 50 m), and tall (median height ≥ 6 m).
   - **Straightness:** a tree of a candidate is in the row where the group is locally straight within 25 m (minor/major variance ≤ 0.1).
   - **Meaning:** in rural labels a row is a `shelterbelt`. In built labels, within 12 m of a carriageway, it is an avenue (`street_tree`).
   - **Why each test is there** (all found in the spike below):
     - Without the straightness test, meandering bush along Northland gullies and chains of Catalina desert trees became shelterbelts (both about 21%).
     - Without the height test, 3–6 m desert trees along Catalina driveways did (1,011 trees).
4. **`sparse_built` is built and rural.**
   - It is built for street trees and gardens: a row along a road in a low-density suburb is an avenue, and a lone tree a garden tree.
   - It is rural for shelterbelts: a row away from roads on a lifestyle block is a windbreak.
5. **Recorded, not yet used.**
   - The context goes into each tree's `style_choices` (`vegetation_context`) and into `vegetation_qa.json` (`contexts`, a count per context).
   - Tree appearance is unchanged. Styles that use the context (tree `context_rules`, like ADR 0072's for buildings) are part 2.
   - `style_choices` is a free JSON column (§5.6), so this is not a contract change.
6. **Not used, for now:**
   - **Leaf type** (CGLS forest type is in the context cells; the Copernicus HRL is not locked): it informs species and archetype more than context, so it goes with part 2.
   - **The NZ LCDB:** it is not in any lock; adding it is a new source.
   - **Canopy patches:** they get no context.
7. **Attribution:** the vegetation layer now credits land use and cover, water, transport and the context stage's grids.
8. **Versions:** the vegetation stage is algorithm version 12. Its upstream adds transport, water and context. Parameters: `config/pipeline.yml` → `vegetation.context`.

## Spike
The rules were run on cached stage outputs of six AOIs (19 December 2026), with the trees' positions from the vegetation companions. The maps were checked at whole-AOI and 400 m scales: Kaiapoi's motorway shelterbelt, Christchurch and Tucson street rows, Catalina's suburban desert and Northland's bush and mangroves.

| AOI | Trees | Street | Garden | Park | Riparian | Woodland | Shelterbelt | Other |
|---|---|---|---|---|---|---|---|---|
| Kaiapoi | 16,761 | 9.7% | 52.7% | 9.1% | 12.3% | 6.2% | 2.1% | 8.0% |
| Christchurch | 68,001 | 17.8% | 59.8% | 13.9% | 6.8% | 1.2% | 0.1% | 0.6% |
| Northland rural | 297,952 | – | – | 0.0% | 2.5% | 69.2% | 0.4% | 22.4% |
| Tucson | 21,049 | 20.5% | 59.2% | 4.4% | 8.2% | 0.3% | 0.3% | 7.1% |
| Catalina Foothills | 47,565 | 10.1% | 65.7% | 9.2% | 11.0% | 2.3% | 0.5% | 1.1% |
| Zurich | 14,599 | 30.2% | 49.2% | 7.6% | 8.3% | 2.9% | 0.0% | 1.7% |

Northland also has 5.2% mangrove and 0.3% wetland. The classification took at most 31 s (Northland).

## Results
Full builds at 0.10.0 (19 December 2026). Both pass QA, with validator 0 errors and 0 warnings.

| Product | Trees | Street | Garden | Park | Riparian | Woodland | Shelterbelt | Other | Wetland |
|---|---|---|---|---|---|---|---|---|---|
| Kaiapoi, Canterbury style (`e5a049481251c385`) | 16,761 | 9.7% | 52.7% | 9.1% | 12.3% | 6.2% | 2.0% | 8.0% | 2 trees |
| Tucson, Sonoran style (`caf6c76930b1a968`) | 21,049 | 20.5% | 59.2% | 4.3% | 8.2% | 0.3% | 0.3% | 7.1% | – |

- **Agreement with the spike:** within a few trees. The stage classifies at the crown peak; the spike used the trunk, which may have been moved off a street.
- **Maps:** in `docs/evidence/vegetation-contexts/`.
  - **Kaiapoi:** the Kaiapoi River and streams are riparian, the domain and reserves are parks, and the mapped wood in the north-west is woodland. Street rows follow the main roads, and the motorway shelterbelt is detected along most of its length.
  - **Tucson:** street trees line the streets.

## Consequences
- **Every product with trees changes:** `style_choices` gains the context, the vegetation layer's fingerprint changes, and the attribution credits more sources.
- **Limitations** (METHODS §8):
  - Street trees can include front-garden trees near the road.
  - Belt corners are missed.
  - Parks, woods and wetlands are only as complete as OpenStreetMap.
- **Next (D1 part 2):** tree `context_rules` in the style schema, selecting archetype weights and crown palettes per context; for example, conifer shelterbelts in Canterbury.
