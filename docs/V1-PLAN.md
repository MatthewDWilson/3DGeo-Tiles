# 3DGeo-Tiles — plan to version 1.0

**Date:** 27 December 2026 (draft by the Phase 2 agent, for the owner to edit)
**Baseline:** 0.190.0. Phase 2 (`docs/PHASE2-PLAN.md`), M12 and workstreams H and I are running in four agent sessions.
**Inputs:** the owner's requests on the agent hub:
- #24, 22:35 UTC 26 December: plan the OSM coverage doc, the defaults review, a new end-to-end test site and a Zenodo vegetation release;
- #24, 23:32 UTC: two test sites, Carlisle, and OSM trees;
- #41, 23:35 UTC: a Zenodo record for the building styles;
- #24, 03:45–04:04 UTC 27 December: Hilo and Musina, ʻōhiʻa, and ODbL for releases.

`VERSIONING.md` reserves 1.0.0 for the point where the products are **validated against independent reference data across several regions** and the **CLI, API and output contract are stable**. Every item below serves one of those two aims. The owner's independent review agent may add items. They go in section 6 as they come.

## 1. Work items

| # | Item | Lead | With | Depends on |
|---|---|---|---|---|
| V1 | **Defaults review:** every setting's default (stages, styles, budgets, opt-ins), checked against the products and the evidence. A table of setting, default, reason and evidence. Changes go in an ADR, each with a before/after build. Opt-ins stay opt-in (style packs, procedural street detail). | Phase 2 | all | — |
| V2 | **OSM coverage doc:** what OSM gives per site and per feature type (roads, lanes and parking, buildings and parts, trees, street furniture, water), how complete it is, and what the pipeline uses from it. The basis for "use the full detail in OSM" (owner, #24). | workstream H | Phase 2, M12 | ADR 0131 (OSM source) |
| V3 | **OSM trees:** `natural=tree` points with `species`, `genus` or `leaf_type` become a species-points input (as council inventories do, ADR 0091). A LiDAR tree within a small radius takes the OSM taxon, with no duplicate. An OSM point with no LiDAR tree is added only where no canopy covers it. Each tree records its source. | Phase 2 | workstream H (source) | ADR 0131, V2 |
| V3b | **Official-sources catalogue and `--official-sources`:** a versioned, dated catalogue of official sources per country, converted from the M12 agent's country and building scans (about 60 countries). Each entry gives the layer, coverage (bounding box or outline), licence and whether derived products are allowed, access type, whether a key is needed, and the date last checked. With `--official-sources` and no source list, the runner picks the entries covering the AOI, writes them as an ordinary source profile kept in the product and its lock, and falls back per layer to the global sources (Copernicus DEM, Overture, OSM). Entries with unsettled licences, missing keys, manual-only access or no adapter are listed but skipped; user-given sources always win. Aim (owner, hub #41, 27 December 2026): the pipeline runs anywhere in the world with fallbacks, and the catalogue is a good starting point that users can control and extend. | Phase 2 (schema, selection, CLI) | M12 (entries) | V1 |
| V4 | **New test sites:** three sites, about 7 × 7 km each, built end to end with the setting combinations in section 2. Each comes with QA numbers, viewpoints, the validator and a short site report. | Phase 2 | all | V1 |
| V5 | **Validation against independent reference data:** per site, measured against data the pipeline did not use: building heights and roof forms (held-out LiDAR or official 3D models where they exist), tree positions and heights (inventories, field plots), and road widths. One table across all sites. Google Open Buildings footprints and 2.5D heights are compared with LiDAR footprints and heights at Mayagüez, Puerto Rico: Google Open Buildings 2.5D Temporal (2018 and 2019 layers; CC BY 4.0, with the Copernicus Sentinel-2 credit, downloadable without an account) against USGS 3DEP LiDAR PR_PuertoRico_VirginIslands_2018 (public domain). Google's heights do not cover Hawaiʻi or the rest of the US; they do cover South Africa, so the result applies to Musina, (first result, M12 agent, 28 December 2026, against the 2018 layer: 11,815 buildings, bias +0.43 m, MAE 1.17 m, RMSE 1.55 m; MAE 1.10 m under 5 m and 2.54 m at 10–20 m; storeys within ±1 for 98%; 3.1% of footprints missed, mostly under 50 m²; report on hub #24), to estimate how far machine-learned data can be trusted at sites without LiDAR such as Musina. GlobalBuildingAtlas is not used at all (owner, hub #24, 12:12 UTC 27 December 2026: "let's not use GBA data at all - safer that way"). | Phase 2 | M12 (data) | V4 |
| V5b | **Provenance export (W3C PROV):** each product can carry an optional provenance file beside the tileset, mapping features (entities), stages with their fingerprints (activities) and locked sources (what they derive from), queryable with SPARQL. The viewer gets a query panel that loads a JavaScript engine (Oxigraph WebAssembly or Comunica, to be confirmed in a spike) only when opened; per-feature provenance stays in the tile property tables. A prototype on the Kaiapoi fixture and one site measures size, load time and memory, with 5 to 10 example queries for the companion paper. A new product file is an output contract addition (plan §5.6): approved in principle by the owner (hub #41, 27 December 2026), settled at V6. | Phase 2 | M12 (viewer test) | V4 |
| V6 | **Contract freeze:** review of the CLI, the API and the output contract (plan §5.4–5.6). Anything still changing is settled or marked experimental, and a written stability promise goes in `VERSIONING.md`. | Phase 2 | M12 (plugin) | V1, V5 |
| V7 | **Zenodo record: vegetation models.** The tree library's models and textures (CC BY 4.0), with model cards, sources and the form reports. Lawn grass for generic urban use is left out (owner, hub #47). The library is frozen for the record. | M12 | Phase 2 (export tool) | V6 |
| V8 | **Zenodo record: building styles.** The packs, the catalogue, the survey tables and docs, and the contact sheets, under CC BY 4.0 (owner, hub #41). | workstream I | Phase 2 | V6 |

**Order** (owner, #24): V1, then V2 and V3, then V4 and V5, then V6, then V7 and V8. V2 and V3 can overlap with V1, because different agents lead them.

## 2. Test sites

| Site | Why | Elevation and canopy | Buildings | Particular points |
|---|---|---|---|---|
| **Carlisle, U.K.** (7 × 7 km centred on Carlisle Castle) | A new country, and important for the owner's other work | Environment Agency LiDAR composite (OGL) **[verify]** | OSM and Overture; LoD2 from LiDAR | A `gbr` region profile (geoid and grid) **[verify]**. The castle: plain LoD2 plus the opt-in fortified-masonry look (ADR 0133, owner's options A and B). |
| **Hilo, Hawaiʻi** | Vegetation-heavy tropics with LiDAR quality | USGS/NOAA QL1 LiDAR (public domain) **[verify]** | OSM and Microsoft US footprints (ODbL) | ʻōhiʻa (*Metrosideros polymorpha*) as a new form before the build. Banyans, monkeypod and palms are already in the library. |
| **Musina, South Africa** | Africa, and the first test site with no LiDAR at all | Copernicus GLO-30 modelled terrain with a canopy-height raster (Meta/WRI 1 m, CC BY 4.0) **[verify]** | Google Open Buildings with heights | The modelled-terrain path already exists (`sources/modelled_terrain.py`). Trees come from the 1 m canopy raster, so they will be coarser. Baobab and the savanna species are in the library. |

**Setting combinations** (each site, written up in its report):
- **Style packs:** none (the default), the country pack, and the regional pack where one exists (workstream I supplies them).
- **Seasons:** static, and seasonal with the time slider.
- **Vegetation:** the default detail, and the canopy-only far view.
- **Street detail:** the procedural opt-ins off and on: markings, parking strips, furniture, kerbs, grass tufts.

## 3. Licences
- **Products:** products with OSM-derived content are released under ODbL (owner, #24, 27 December 2026), which settles the OSM licence questions.
- **Zenodo records:** CC BY 4.0. The model and texture sources are already recorded per file.
- **Non-commercial data:** CC BY-NC sources, such as GlobalBuildingAtlas, are not used, not even for evaluation (owner, hub #24).

## 4. Checkpoints
- **V1-R1** after V1: the defaults table and before/after builds.
- **V1-R2** after V4 and V5: the three site reports and the validation table.
- **V1-R3** after V6: the contract freeze, then release 1.0.0 with the two Zenodo records.

## 5. Decisions for the owner
1. Is the item list and its order right?
2. **Validation reference data:** which independent data per site is acceptable (section 1, V5)?
3. ~~**GlobalBuildingAtlas:** the evaluation-only comparison at Hilo, yes or no?~~ Answered: no GBA; compare Google Open Buildings with LiDAR instead (hub #24, 27 December 2026).
4. **Zenodo:** one record per library (vegetation, building styles), or a single community with two records?

## 6. Items from the review agent
(None yet.)
