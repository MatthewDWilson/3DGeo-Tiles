# ADR 0091: Species-point input and style species weights for detail trees (plan)

- **Status:** accepted: the owner approved the plan on hub #22 (2026-12-20 13:32 UTC, "good to go exactly as outlined"), after asking for it there (04:18 UTC). The implementation follows in its own PRs.
- **Builds on:**
  - ADR 0088: models as data;
  - ADR 0090: `"by_shape": false`;
  - ADR 0068: archetypes from shape rules;
  - the M12 agent's tree scan (hub `agents/3dgeo-tiles/outbox/tree-scan/`, `SUMMARY.md`, `SUPPLEMENT.md`, `db/`).
- **Scope:** still opt-in. A build without species input and without weights is byte-identical to today's.

## Context
The tree stage detects each crown in the LiDAR, then gives it an archetype in one of two ways:
- the style's `tree.shape_rules`, by measured height and crown ratio;
- otherwise, a seeded draw from the style's height-band `archetype_weights`.

Within the archetype, `choose_model` picks a model by crown/height ratio (ADR 0088). Nothing knows the species, so:
- a regional form is drawn wherever the crown shape fits: 8,115 pōhutukawa in Christchurch, tī kōuka in Tucson (ADRs 0089, 0090);
- four models (weeping, rain tree, crownshaft palm, tree fern) are never used;
- the feather palm loses every Tucson palm to the fan palm.

The owner set two inputs, which must fit without a redesign (hub #9, 03:32 UTC):
1. **Species points:** a tree inventory gives the taxon of trees it records.
2. **Style species weights:** a style says which taxa are common where no inventory exists.

### Test sets
All were read and their licences checked in the scan (SUPPLEMENT S2, S3.5).

| Set | Records | Taxon fields | Size fields | Licence |
|---|---|---|---|---|
| CCC Tree layer, Christchurch | 132,680 live | `Genus`, `BotanicName`, `Cultivar` | height, spread (field estimates) | CC BY 4.0 |
| City of Tempe Tree Inventory | 26,264 | `Species_Name` | DBH only | CC BY 4.0 |
| City of Gold Coast Urban Forest | 499,793 | `GENUS`, `SPECIES` (about 66% blank) | height, spread, DBH | CC BY 3.0 AU |
| Arbolado Urbano, Bogotá (SIGAU) | 1,481,685 | `Nombre_Esp` | total height | CC BY 4.0 |
| Taipei street trees | 89,631 | `TreeType` (Chinese common name) | height, diameter | Open Government Data Licence v1.0 |
| ALTO, Auckland | genus for street and park trees without a recorded species | modelled genus (score ≥ 0.55) | none | CC BY 4.0 |

- **CCC** is the truth set: it covers a site we already build.
- **ALTO** gives an estimate only, not points to place (owner, hub #22).
- **Tempe** gives counts, the nearest open inventory to Tucson.

## Decision

### 1. One taxon resolver, data-driven
A tree's taxon is resolved through three layers, species → crown form → model, as the owner set out (hub #9): `tree_taxa.json` maps each genus (with species and cultivar rules) to one of the scan's 31 crown **forms**; a form names its archetype and the models to choose among by shape. The order:
0. **A cultivar rule:** a fastigiate cultivar is `columnar`, a pendulous one `weeping`, whatever its species ('Fastigiata' oaks are not drawn as oaks).
1. **Exact species**, in a model's `species` list in `tree_models.json`.
   - The field exists today and becomes the matching key. Names are normalised: genus capitalised, epithet lower case, author and cultivar dropped, `×` kept.
   - This is where `"by_shape": false` models are reached (*Salix babylonica* → `weeping`, *Cyathea* → `tree_fern`).
2. **Genus**, in a model's `species` list (a bare genus such as `Archontophoenix`).
3. **Genus → form → archetype**, in a new table `vegetation/tree_taxa.json` (with species rules such as *Pinus radiata* and *Cupressus sempervirens*, checked after step 1's exact species). The model is then chosen by shape among the form's models (all of the archetype's if it names none). The table:
   - is seeded from the scan's `archetypes.csv` and `genus_counts.csv`;
   - holds genus-level rules, with species overrides where a genus spans forms (*Phoenix* vs *Washingtonia*; *Cupressus sempervirens* columnar);
   - maps the scan's 31 form classes to our archetypes (`broad_round` → `round_broadleaf`, `palm_fan` → `palm`, `columnar_cactus` → `columnar_succulent`, …);
   - leaves a form with no archetype yet (`bamboo_clump`) unmapped: such a tree keeps its shape-rule archetype;
   - does not call *Betula pendula* (silver birch) weeping, unlike the scan: its twigs hang but its crown is upright, and 4,015 Christchurch birches would otherwise be drawn as willows.
4. **Unknown taxon:** the tree is treated as having no taxon.

Common names (Taipei, Bogotá) go through a per-source `aliases` table that maps a name to a taxon, kept with the source descriptor. They are never guessed.

**Taxon over shape:** a resolved taxon sets the archetype, even against the shape rules. A *Washingtonia* point on a crown the rules called `round_broadleaf` becomes a palm. The model is still scaled to the LiDAR height and crown, since the LiDAR remains the truth for geometry and position.

**Evergreen:** a taxon's leaf habit (`D`/`E` in the scan) becomes the leaf-off rule (ADR 0081). The rule's height and archetype proxy stays only for trees with no taxon.

### 2. Species points: a source role `tree_points`
- **Remote inventories:** a new adapter, `arcgis_feature` (CCC, Tempe, Gold Coast and Bogotá are all ArcGIS FeatureServer layers). It works like `lds_wfs`:
  - `resolve` records the query (layer URL, bbox, `where`, out fields);
  - `acquire` pages with `resultOffset` and `orderByFields` on the object ID, sorts by ID, and writes one GeoJSON file;
  - the file's sha256 goes in the lock.
- **Files of your own:** a `local_file` entry with role `tree_points`.
- **Descriptor:** gives the taxon fields (`genus`, `species` or a single `name`, an optional `aliases` table) and a `where` filter (CCC: `ServiceStatus` Current, Defects Liability or Special tree).
- **Credentials:** none needed, so builds succeed with no keys.
- **Region defaults:** `nz.yml` may list `ccc.trees` only for Christchurch AOIs, and only when the style opts in (`tree.species_points: true`). Styles stay opt-in.

**Matching points to crowns** is deterministic and one-to-one:
- A point is a candidate for a detected tree when it lies within `max(crown_radius, 1.5 m)` of the tree's position.
- Pairs are taken greedily by distance, ties by `feature_id` then point ID.
- An unmatched point adds no tree: the LiDAR decides where trees are.
- An unmatched tree falls back to weights or shape.

Inventories record trees the LiDAR may merge, split or miss, and their positions are surveyed with errors. The QA report gives the match rates (trees matched, points matched), so a poor match shows.

### 3. Style species weights: `tree.species_weights`
A style may give taxon weights, at genus or species level, optionally per height band like `archetype_weights`:

```json
"species_weights": {"Parkinsonia": 15, "Prosopis": 15, "Acacia": 7, "Washingtonia": 7, "Phoenix": 4, "Pinus": 6}
```

For a tree with no matched point:
1. Keep the weighted taxa whose resolved archetype equals the tree's archetype.
2. Of those, keep the taxa with a model that fits its height range.
3. Draw one, seeded by `feature_id` (plan §5.10).
4. Resolve it as in §1.

If no weighted taxon fits, the model is chosen by shape as today. The weights thus set composition within an archetype and never move a tree between archetypes; the shape rules and archetype weights still do that.

**Weight sources:**
- `sonoran` from the Tempe counts;
- `canterbury` from the CCC genus counts;
- an Auckland weighting from ALTO, labelled as an estimate.

Each style's `evidence` block cites its source and date, as for the existing palettes.

### 4. What the product records (contract)
- **Model choice only.** Steps 1–3 change only which library model a tree is drawn with. They add no tile property and no companion column, so they need no change to plan §5.4–5.6.
- **Attribution:** an inventory used by a build is a source, so it is credited in the product's attribution like any other source. That uses the existing mechanism; no new field.
- **Recording the taxon** on tree features (`taxon`, and `taxon_source`: inventory, style or shape) would let users query trees by species. It adds companion columns (§5.6), so it waits for the owner's approval as a separate decision (P2-19), asked when step 2 lands.

### 5. Evaluation on the test sets
1. **CCC as truth (Christchurch):**
   - match rates;
   - agreement between the shape-rule archetype and the taxon archetype on matched trees, a confusion table: this is the first check of the shape rules against ground truth;
   - model composition with points vs with `canterbury` weights alone, as the share of trees per model and the total variation distance between the two.
2. **Tempe (counts):** a Tucson build with `sonoran` weights. Expected: the feather palm finally gets the *Phoenix* share, and pōhutukawa and tī kōuka drop to zero (no weighted taxon maps to them).
3. **Gold Coast, Bogotá, Taipei:** no LiDAR sites yet, so these test the resolver, not builds. Report the share of records whose taxon resolves to an archetype, and the top unresolved genera. That list is the backlog for `tree_taxa.json` and the next models (rain tree, flame tree, banyan).
4. **ALTO (Auckland):** weights only, labelled as an estimate (genus model over a biased subset).

Inventory extracts are never committed. Unit tests use a synthetic inventory. Integration tests use a small synthetic `tree_points` file beside the `kaiapoi_small` fixture. The fixture budget applies.

## Plan of PRs
1. **Resolver and `tree_taxa.json`**, with unit tests and the resolver-coverage report for the five test sets (§5.3). No product change. *Done in 0.28.0 (PR #66): `docs/assessments/taxa-coverage.md`.*
2. **`tree.species_weights` in the style schema and `choose`**, with `sonoran` and `canterbury` weights. Evidence: Tucson and Christchurch builds (validator, QA, budget, renders), §5.2. *Done in 0.29.0 (PR #67):*
   - weights come from `scripts/evaluate/species_weights.py`: a species is a key only where it draws differently from its genus; keys up to 95% of trees, per thousand (`sonoran` 0.2.0: 29 keys from Tempe; `canterbury` 0.15.0: 64 keys from CCC);
   - the draw uses its own `species` stream; a fixture test checks that, with the same style id and version, archetypes, colours and contexts are unchanged and every drawn taxon matches its tree's archetype;
   - **Tucson** (sonoran 0.2.0): validator 0/0, QA pass, 447 detail tiles, max 1,984,114 triangles, none over budget; 23,785 of 24,628 trees drew a taxon. Cabbage tree 4.2% → 0, pōhutukawa 3.8% → 0, feather palm 0 → 0.6%, weeping 0 → 1.7% (desert-willow acacias), palo verde : mesquite 48.7% : 6.0% → 33.0% : 21.8%;
   - **Christchurch** (canterbury 0.15.0): validator 0/0, QA pass, 1,333 detail tiles, max 1,991,432, none over budget; 56,797 of 68,001 trees drew a taxon (the 11,204 others are columnar: no columnar taxon made the 95% cut). Pōhutukawa 11.9% → 0.5%, cabbage tree 10.8% → 2.0%, oak 11.6% → 19.1%, ash 10.0% → 17.9%, multi-stem 5.7% → 9.2%, weeping 0 → 0.2%;
   - **not yet done:** the "with points vs with weights" comparison (§5.1) needs step 3.
3. **The `arcgis_feature` adapter, role `tree_points`, matching and match-rate QA.** Evidence: Christchurch with CCC points, §5.1. Ask P2-19 here.

Each PR bumps the version and is reported on #38 and hub #7.

## Consequences
- The four species-only models are used where a point or weight names their taxon. Regional forms stop appearing where they do not grow.
- Composition becomes data (style weights, taxon tables, source aliases) with no code per region, as the owner asked.
- The CCC comparison gives the first ground-truth measure of the archetype rules.
- **Risks:**
  - Inventories are biased (CCC: 90% council trees, large private trees over-represented). The weights inherit that bias, and the evidence blocks say so.
  - A wrong genus-to-archetype rule would move trees between archetypes. The confusion table (§5.1) is the check.

## Amendment, 28 December 2026: a genus's modelled species stands in for its other species

The owner asked for this on hub #41 (27 December 2026), after the M12 agent's OSM tree-tag survey.

**The gap:** the model index holds only the names listed in `models.json`. A tree tagged with a bare genus, or with an unmodelled species of a modelled genus, therefore skipped that genus's model and went to the genus form's general models. About 220,000 OSM trees were affected: for example, 118,000 *Fraxinus* drew oak, ash or jacaranda rather than the ash model.

**The new step** sits between "genus in a model's `species` list" and "the genus's form": the models that list another species of the same genus.
- **Archetype guard:** a model is kept only if it belongs to the genus form's archetype. A genus whose crown differs from its one modelled species therefore falls through to its form. Kauri, for example, isn't drawn for a conical *Agathis*.
- **Curated list first:** where the form's own model list names some of these models, only those are kept. A bare *Metrosideros* therefore stays pōhutukawa rather than also drawing the Hawaiian ʻōhiʻa.
- **Size groups:** each model brings its size group, as for a named model.
- **Genus entry required:** a genus with no entry in `taxa.json` isn't changed by this step.
- **Recording:** the resolution records `via: "genus_model"`.

**Effect on the shipped library 1.32.0:** 29 genera take the new step, and 21 of them now draw different models than before. Among them: *Fraxinus* draws the ash; *Populus* the broad black poplar; *Artocarpus*, *Cassia*, *Kigelia* and *Pterocarpus* their own models; *Mauritia*, *Euterpe*, *Attalea* and *Ceroxylon* their palms; *Taxodium* the Montezuma cypress; *Dracaena* the dragon blood tree. Products whose trees carry those names change.
- **Fingerprint:** products that draw tree models (instancing on) carry `taxa_resolve: 2` in the vegetation stage's fingerprint, so they rebuild once with the new order.
